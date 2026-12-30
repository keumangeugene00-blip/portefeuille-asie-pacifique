"""Orchestration de la construction des données et résultats du projet."""

from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
import logging
import os
from pathlib import Path
import time

import numpy as np
import pandas as pd

from dashboard.analytics.allocation import calculer_poids
from dashboard.analytics.portfolio import rendements_portefeuilles
from dashboard.analytics.returns import rendements
from dashboard.analytics.risk import tableau_statistiques
from dashboard.analytics.simulation import (
    simuler_portefeuille,
    var_es,
    var_normale_exacte,
)
from dashboard.config import (
    ACTIFS,
    DATA_DIR,
    DEBUT,
    FIN,
    FX_BRUTS_PATH,
    JOURS_AN,
    NIVEAU_VAR,
    N_SCENARIOS,
    POIDS_PATH,
    PRIX_BRUTS_PATH,
    PRIX_EUR_PATH,
    SCENARIO_FX,
    STATISTIQUES_PATH,
    VALEUR_INITIALE,
    VAR_PATH,
)
from dashboard.data_pipeline.exceptions import DataPreparationError
from dashboard.data_pipeline.loader import (
    charger_donnees_brutes,
    charger_prix_eur,
    csv_utilisables,
    ecrire_csv_atomique,
)
from dashboard.data_pipeline.preprocessing import (
    aligner_calendriers,
    convertir_en_euros,
    reperer_erreurs_fx,
    remplacer_erreurs_fx,
)

LOGGER = logging.getLogger(__name__)
FICHIERS_DONNEES = (
    PRIX_BRUTS_PATH,
    FX_BRUTS_PATH,
    PRIX_EUR_PATH,
    POIDS_PATH,
    STATISTIQUES_PATH,
    VAR_PATH,
)


@dataclass(frozen=True)
class RapportGeneration:
    """Résumé d'une reconstruction complète des données du projet."""

    fichiers: tuple[Path, ...]
    duree_secondes: float


def valider_prix_eur(
    prix_eur: pd.DataFrame,
    noms_attendus: tuple[str, ...] = tuple(ACTIFS),
    min_jours: int = JOURS_AN,
) -> None:
    """Vérifie que les prix préparés sont utilisables par tous les calculs.

    Args:
        prix_eur: Prix convertis à contrôler.
        noms_attendus: Colonnes requises et ordre métier attendu.
        min_jours: Nombre minimal d'observations exigé.

    Raises:
        ValueError: Si une règle d'intégrité n'est pas respectée.
    """
    if prix_eur.empty or len(prix_eur) < min_jours:
        raise ValueError(
            f"Historique insuffisant : {len(prix_eur)} lignes, {min_jours} requises."
        )
    colonnes_manquantes = set(noms_attendus) - set(prix_eur.columns)
    if colonnes_manquantes:
        liste = ", ".join(sorted(colonnes_manquantes))
        raise ValueError(f"Indices absents des prix en euros : {liste}")
    if prix_eur.index.has_duplicates or not prix_eur.index.is_monotonic_increasing:
        raise ValueError("Les dates doivent être uniques et ordonnées.")
    if prix_eur[list(noms_attendus)].isna().any().any():
        raise ValueError("Les prix en euros contiennent des valeurs manquantes.")
    if not all(
        pd.api.types.is_numeric_dtype(dtype)
        for dtype in prix_eur[list(noms_attendus)].dtypes
    ):
        raise ValueError("Les prix en euros doivent être numériques.")
    if (prix_eur[list(noms_attendus)] <= 0).any().any():
        raise ValueError("Les prix en euros doivent être strictement positifs.")


def _charger_prix_valides() -> pd.DataFrame:
    """Charge le CSV préparé et applique les validations métier."""
    prix_eur = charger_prix_eur(PRIX_EUR_PATH)
    prix_eur = prix_eur[list(ACTIFS)]
    valider_prix_eur(prix_eur)
    return prix_eur


@contextmanager
def _verrou_generation(
    timeout_secondes: float = 120,
    duree_obsolete_secondes: float = 3_600,
) -> Generator[None]:
    """Empêche deux processus de reconstruire simultanément les mêmes CSV.

    Args:
        timeout_secondes: Durée maximale d'attente du verrou.
        duree_obsolete_secondes: Âge après lequel un verrou abandonné est retiré.

    Yields:
        Le contrôle lorsque le verrou exclusif est acquis.

    Raises:
        DataPreparationError: Si le verrou reste occupé au-delà du délai.
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    verrou = DATA_DIR / ".generation.lock"
    debut_attente = time.monotonic()
    descripteur: int | None = None

    while descripteur is None:
        try:
            descripteur = os.open(
                verrou,
                os.O_CREAT | os.O_EXCL | os.O_WRONLY,
            )
            os.write(descripteur, str(os.getpid()).encode("ascii"))
        except FileExistsError as erreur:
            try:
                age = time.time() - verrou.stat().st_mtime
                if age > duree_obsolete_secondes:
                    verrou.unlink(missing_ok=True)
                    continue
            except FileNotFoundError:
                continue
            if time.monotonic() - debut_attente >= timeout_secondes:
                raise DataPreparationError(
                    "Une autre préparation des données est déjà en cours."
                ) from erreur
            time.sleep(0.25)

    os.close(descripteur)
    try:
        yield
    finally:
        verrou.unlink(missing_ok=True)


def _construire_prix_eur(forcer_telechargement: bool = False) -> pd.DataFrame:
    """Télécharge ou relit les données brutes puis construit les prix en euros."""
    noms = list(ACTIFS)
    donnees_en_cache = (
        not forcer_telechargement
        and csv_utilisables(PRIX_BRUTS_PATH, FX_BRUTS_PATH, noms)
    )
    LOGGER.info(
        "Lecture des CSV bruts en cache."
        if donnees_en_cache
        else "Téléchargement des indices et taux de change depuis Yahoo Finance."
    )
    prix, taux_change = charger_donnees_brutes(
        ACTIFS,
        PRIX_BRUTS_PATH,
        FX_BRUTS_PATH,
        DEBUT,
        FIN,
        forcer_telechargement=forcer_telechargement,
    )

    LOGGER.info("Nettoyage des taux de change.")
    erreurs, mediane = reperer_erreurs_fx(taux_change)
    taux_corriges = remplacer_erreurs_fx(
        taux_change,
        erreurs,
        mediane,
        SCENARIO_FX,
    )

    LOGGER.info("Alignement des calendriers et conversion en euros.")
    prix_alignes, taux_alignes = aligner_calendriers(prix, taux_corriges)
    prix_eur = convertir_en_euros(prix_alignes, taux_alignes)[noms]
    valider_prix_eur(prix_eur)
    ecrire_csv_atomique(prix_eur, PRIX_EUR_PATH)
    LOGGER.info("Fichier créé : %s", PRIX_EUR_PATH)
    return prix_eur


def obtenir_ou_preparer_prix_eur(force: bool = False) -> pd.DataFrame:
    """Garantit la disponibilité des prix nécessaires au dashboard.

    Principe:
        Un CSV présent et valide est immédiatement relu. Sinon le dossier de
        données est créé, les séries brutes sont relues ou téléchargées, puis
        les taux sont nettoyés et les prix convertis en euros.

    Args:
        force: Reconstruire les prix même si le CSV actuel est valide.

    Returns:
        Les prix en euros validés et ordonnés selon la configuration des actifs.

    Raises:
        DataPreparationError: Si le téléchargement ou un calcul échoue.
    """
    if not force:
        try:
            return _charger_prix_valides()
        except (FileNotFoundError, OSError, ValueError, pd.errors.ParserError) as erreur:
            LOGGER.warning("Données préparées indisponibles : %s", erreur)

    try:
        with _verrou_generation():
            if not force:
                try:
                    return _charger_prix_valides()
                except (
                    FileNotFoundError,
                    OSError,
                    ValueError,
                    pd.errors.ParserError,
                ):
                    pass
            return _construire_prix_eur(forcer_telechargement=force)
    except DataPreparationError:
        raise
    except Exception as erreur:
        raise DataPreparationError(
            "Impossible de préparer les données de marché. Vérifiez la connexion "
            "internet ou relancez `python -m dashboard.data_pipeline`. "
            f"Détail : {erreur}"
        ) from erreur


def _construire_resultats_var(
    rendements_portefeuilles_df: pd.DataFrame,
    n_scenarios: int,
) -> pd.DataFrame:
    """Construit le tableau complet des simulations des trois portefeuilles."""
    lignes: list[dict[str, float | str]] = []
    for nom in rendements_portefeuilles_df.columns:
        log_rendements = np.log1p(rendements_portefeuilles_df[nom]).to_numpy()
        for methode in ("Bootstrap", "Normale"):
            valeurs = simuler_portefeuille(
                log_rendements,
                methode,
                n_scenarios=n_scenarios,
            )
            var, es = var_es(valeurs)
            lignes.append(
                {
                    "portefeuille": nom,
                    "méthode": methode,
                    "VaR 99,5 % (€)": var,
                    "ES 99,5 % (€)": es,
                    "VaR (% de V0)": var / VALEUR_INITIALE * 100,
                    "ES (% de V0)": es / VALEUR_INITIALE * 100,
                    "Valeur médiane dans un an (€)": float(np.median(valeurs)),
                    "Probabilité de perte (%)": float(
                        (valeurs < VALEUR_INITIALE).mean() * 100
                    ),
                    "VaR normale exacte (€)": (
                        var_normale_exacte(
                            float(log_rendements.mean()),
                            float(log_rendements.std(ddof=1)),
                        )
                        if methode == "Normale"
                        else np.nan
                    ),
                }
            )
    return pd.DataFrame(lignes).set_index(["portefeuille", "méthode"])


def generer_tous_les_csv(
    force: bool = False,
    n_scenarios: int = N_SCENARIOS,
) -> RapportGeneration:
    """Reconstruit tous les CSV bruts, préparés et analytiques du projet.

    Étapes:
        1. Garantir la disponibilité des prix en euros et des caches bruts.
        2. Calculer rendements, allocations et rendements de portefeuille.
        3. Produire les poids et statistiques historiques.
        4. Simuler les trois portefeuilles avec les deux méthodes.
        5. Publier atomiquement les trois CSV analytiques.

    Args:
        force: Reconstruire même les fichiers déjà présents.
        n_scenarios: Nombre de scénarios par portefeuille et par méthode.

    Returns:
        Les chemins disponibles et la durée totale de la génération.
    """
    if n_scenarios <= 0:
        raise ValueError("Le nombre de scénarios doit être strictement positif.")

    debut_generation = time.perf_counter()
    prix_eur = obtenir_ou_preparer_prix_eur(force=force)
    fichiers_derives = (POIDS_PATH, STATISTIQUES_PATH, VAR_PATH)
    if not force and all(
        chemin.is_file() and chemin.stat().st_size > 0
        for chemin in fichiers_derives
    ):
        return RapportGeneration(
            fichiers=tuple(Path(chemin) for chemin in FICHIERS_DONNEES),
            duree_secondes=time.perf_counter() - debut_generation,
        )

    try:
        with _verrou_generation():
            LOGGER.info("Calcul des rendements et des allocations.")
            rendements_simples, log_rendements = rendements(prix_eur)
            poids = calculer_poids(rendements_simples, log_rendements)
            rendements_ptf = rendements_portefeuilles(
                rendements_simples,
                poids,
            )
            rendements_tout = pd.concat(
                [rendements_simples, rendements_ptf], axis=1
            )
            statistiques = tableau_statistiques(
                rendements_tout,
                prix_eur.index[0],
            ).round(2)

            LOGGER.info(
                "Simulation des trois portefeuilles (%s scénarios, deux méthodes).",
                f"{n_scenarios:,}".replace(",", " "),
            )
            resultats_var = _construire_resultats_var(
                rendements_ptf,
                n_scenarios,
            )

            ecrire_csv_atomique(poids, POIDS_PATH)
            ecrire_csv_atomique(statistiques, STATISTIQUES_PATH)
            ecrire_csv_atomique(resultats_var, VAR_PATH)
    except DataPreparationError:
        raise
    except Exception as erreur:
        raise DataPreparationError(
            f"Impossible de générer les résultats analytiques : {erreur}"
        ) from erreur

    duree = time.perf_counter() - debut_generation
    LOGGER.info("Tous les CSV sont disponibles en %.2f s.", duree)
    return RapportGeneration(
        fichiers=tuple(Path(chemin) for chemin in FICHIERS_DONNEES),
        duree_secondes=duree,
    )

