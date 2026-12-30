"""Accès aux fichiers CSV et aux données Yahoo Finance."""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any
from uuid import uuid4

import pandas as pd
import yfinance as yf

from dashboard.config import PRIX_EUR_PATH


def telecharger(
    symboles: Sequence[str],
    noms: Sequence[str],
    debut: str,
    fin: str,
) -> pd.DataFrame:
    """Télécharge et normalise des séries de clôtures ajustées.

    Principe:
        Yahoo Finance fournit une colonne de clôture par symbole. Les colonnes
        sont remises dans l'ordre demandé, renommées avec les noms métier et
        l'index est converti en dates sans fuseau horaire.

    Étapes:
        1. Télécharger les clôtures ajustées sur la période.
        2. Réordonner et renommer les colonnes.
        3. Normaliser l'index à minuit sans fuseau horaire.

    Args:
        symboles: Symboles Yahoo Finance à télécharger.
        noms: Noms de colonnes associés, dans le même ordre.
        debut: Date de début incluse au format ISO.
        fin: Date de fin transmise à Yahoo Finance.

    Returns:
        Un tableau indexé par date, avec une colonne par série.
    """
    if len(symboles) != len(noms):
        raise ValueError("Chaque symbole doit posséder un nom de colonne.")

    donnees = yf.download(
        list(symboles),
        start=debut,
        end=fin,
        auto_adjust=True,
        progress=False,
    )["Close"]
    if donnees.empty:
        raise ValueError("Yahoo Finance n'a renvoyé aucune observation.")
    symboles_manquants = set(symboles) - set(donnees.columns)
    if symboles_manquants:
        liste = ", ".join(sorted(symboles_manquants))
        raise ValueError(f"Séries absentes du téléchargement : {liste}")

    donnees = donnees[list(symboles)]
    donnees.columns = list(noms)

    dates = pd.to_datetime(donnees.index)
    if dates.tz is not None:
        dates = dates.tz_localize(None)
    donnees.index = dates.normalize()
    return donnees


def lire_csv(fichier: str | Path) -> pd.DataFrame:
    """Lit un CSV de séries temporelles avec les dates en index.

    Args:
        fichier: Chemin du fichier CSV à lire.

    Returns:
        Les données du fichier avec un ``DatetimeIndex``.
    """
    return pd.read_csv(Path(fichier), index_col=0, parse_dates=True)


def ecrire_csv_atomique(donnees: pd.DataFrame, fichier: str | Path) -> None:
    """Écrit un DataFrame sans exposer de fichier partiellement construit.

    Principe:
        Les données sont d'abord écrites dans un fichier temporaire situé à
        côté de la destination. Une fois l'écriture terminée, un remplacement
        atomique publie la nouvelle version.

    Args:
        donnees: Tableau à enregistrer.
        fichier: Chemin du CSV définitif.
    """
    chemin = Path(fichier)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    temporaire = chemin.with_name(f".{chemin.name}.{uuid4().hex}.tmp")
    try:
        donnees.to_csv(temporaire)
        temporaire.replace(chemin)
    finally:
        temporaire.unlink(missing_ok=True)


def charger_prix_eur(fichier: str | Path = PRIX_EUR_PATH) -> pd.DataFrame:
    """Charge et valide les prix convertis en euros utilisés par le dashboard.

    Principe:
        Le dashboard s'appuie sur un jeu de données préparé. Cette fonction
        vérifie tôt sa présence et sa structure pour produire des erreurs
        explicites plutôt qu'un échec tardif dans un callback.

    Args:
        fichier: Chemin du CSV des prix en euros.

    Returns:
        Les prix triés par date, avec des colonnes numériques.

    Raises:
        FileNotFoundError: Si le fichier n'existe pas.
        ValueError: Si le fichier est vide, dupliqué ou non numérique.
    """
    chemin = Path(fichier)
    if not chemin.is_file():
        raise FileNotFoundError(f"Fichier de prix introuvable : {chemin}")

    prix = lire_csv(chemin)
    if prix.empty or prix.shape[1] == 0:
        raise ValueError(f"Le fichier de prix est vide : {chemin}")
    if prix.index.has_duplicates:
        raise ValueError("Le fichier de prix contient des dates dupliquées.")
    if prix.columns.has_duplicates:
        raise ValueError("Le fichier de prix contient des colonnes dupliquées.")
    if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in prix.dtypes):
        raise ValueError("Toutes les colonnes de prix doivent être numériques.")
    return prix.sort_index()


def csv_utilisables(
    fichier_prix: str | Path,
    fichier_fx: str | Path,
    noms: Sequence[str],
) -> bool:
    """Vérifie que les deux CSV bruts couvrent tous les actifs demandés.

    Args:
        fichier_prix: CSV des clôtures en devises locales.
        fichier_fx: CSV des taux de change.
        noms: Colonnes attendues dans les deux fichiers.

    Returns:
        ``True`` si les fichiers existent et contiennent toutes les colonnes.
    """
    chemin_prix = Path(fichier_prix)
    chemin_fx = Path(fichier_fx)
    if not (chemin_prix.is_file() and chemin_fx.is_file()):
        return False

    try:
        colonnes_prix = pd.read_csv(chemin_prix, nrows=0, index_col=0).columns
        colonnes_fx = pd.read_csv(chemin_fx, nrows=0, index_col=0).columns
    except (OSError, UnicodeError, pd.errors.ParserError):
        return False
    return set(noms) <= set(colonnes_prix) and set(noms) <= set(colonnes_fx)


def charger_donnees_brutes(
    actifs: Mapping[str, Mapping[str, Any]],
    fichier_prix: str | Path,
    fichier_fx: str | Path,
    debut: str,
    fin: str,
    forcer_telechargement: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Charge les données brutes disponibles ou les télécharge si nécessaire.

    Principe:
        Les CSV locaux constituent le cache du pipeline. Un téléchargement est
        déclenché uniquement si un fichier manque ou si une colonne attendue
        est absente.

    Étapes:
        1. Vérifier la couverture des CSV locaux.
        2. Lire le cache ou télécharger les indices et les taux de change.
        3. Enregistrer un éventuel téléchargement.
        4. Restreindre les deux tableaux à la période demandée.

    Args:
        actifs: Configuration des actifs et de leurs symboles Yahoo.
        fichier_prix: Destination ou source des prix bruts.
        fichier_fx: Destination ou source des taux de change bruts.
        debut: Première date conservée.
        fin: Dernière date conservée.
        forcer_telechargement: Ignorer le cache local lorsqu'il vaut ``True``.

    Returns:
        Un couple ``(prix, taux_de_change)`` aligné sur les colonnes d'actifs.
    """
    chemin_prix = Path(fichier_prix)
    chemin_fx = Path(fichier_fx)
    noms = list(actifs)

    if not forcer_telechargement and csv_utilisables(
        chemin_prix, chemin_fx, noms
    ):
        prix = lire_csv(chemin_prix)[noms]
        fx = lire_csv(chemin_fx)[noms]
    else:
        chemin_prix.parent.mkdir(parents=True, exist_ok=True)
        chemin_fx.parent.mkdir(parents=True, exist_ok=True)
        prix = telecharger(
            [actif["indice"] for actif in actifs.values()], noms, debut, fin
        )
        fx = telecharger([actif["fx"] for actif in actifs.values()], noms, debut, fin)
        ecrire_csv_atomique(prix, chemin_prix)
        ecrire_csv_atomique(fx, chemin_fx)

    return prix.loc[debut:fin], fx.loc[debut:fin]

