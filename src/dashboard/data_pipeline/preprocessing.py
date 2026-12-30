"""Nettoyage des taux de change et conversion des prix en euros."""

import pandas as pd

from dashboard.config import (
    FENETRE_MEDIANE,
    LIMITE_REPORT,
    SEUIL_ERREUR_FX,
    SEUIL_OUVERTS,
)


def reperer_erreurs_fx(
    fx: pd.DataFrame,
    fenetre: int = FENETRE_MEDIANE,
    seuil: float = SEUIL_ERREUR_FX,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Repère les taux de change éloignés de leur voisinage temporel.

    Principe:
        Une observation est suspecte lorsque son écart relatif à la médiane
        centrée de ses voisins dépasse le seuil choisi.

    Args:
        fx: Taux de change, avec les dates en index.
        fenetre: Taille de la fenêtre médiane centrée.
        seuil: Écart relatif maximal accepté.

    Returns:
        Le masque booléen des erreurs et la médiane locale utilisée.
    """
    mediane = fx.rolling(fenetre, center=True, min_periods=3).median()
    erreurs = (fx / mediane - 1).abs() > seuil
    return erreurs, mediane


def remplacer_erreurs_fx(
    fx: pd.DataFrame,
    erreurs: pd.DataFrame,
    mediane: pd.DataFrame,
    scenario: str,
) -> pd.DataFrame:
    """Remplace uniquement les taux marqués comme erronés.

    Principe:
        Le scénario A reporte la dernière valeur correcte, B utilise la
        médiane locale et C interpole linéairement entre les valeurs valides.

    Args:
        fx: Taux de change originaux.
        erreurs: Masque des observations à remplacer.
        mediane: Médiane locale calculée autour de chaque observation.
        scenario: Méthode de remplacement, parmi ``A``, ``B`` et ``C``.

    Returns:
        Une copie logique des taux avec les seules erreurs remplacées.

    Raises:
        ValueError: Si le scénario n'est pas reconnu.
    """
    sans_erreurs = fx.mask(erreurs)
    if scenario == "A":
        remplacement = sans_erreurs.ffill()
    elif scenario == "B":
        remplacement = mediane
    elif scenario == "C":
        remplacement = sans_erreurs.interpolate(limit_area="inside")
    else:
        raise ValueError(f"Scénario inconnu : {scenario} (choisir A, B ou C)")
    return remplacement.where(erreurs, fx)


def aligner_calendriers(
    prix: pd.DataFrame,
    fx: pd.DataFrame,
    seuil_ouverts: int = SEUIL_OUVERTS,
    limite_report: int = LIMITE_REPORT,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aligne les prix et les taux de change sur un calendrier commun.

    Étapes:
        1. Conserver les jours où assez de marchés ont coté.
        2. Reporter temporairement le dernier prix connu.
        3. Reporter les taux de change sur les mêmes dates.

    Args:
        prix: Prix des indices en devises locales.
        fx: Taux de change EUR/devise.
        seuil_ouverts: Nombre minimal de marchés ouverts pour garder une date.
        limite_report: Nombre maximal de jours consécutifs reportés.

    Returns:
        Les prix et taux de change alignés sur les mêmes dates.
    """
    n_ouverts = prix.notna().sum(axis=1)
    dates = prix.index[n_ouverts >= seuil_ouverts]
    prix_alignes = prix.ffill(limit=limite_report).loc[dates]
    fx_alignes = (
        fx.reindex(fx.index.union(dates))
        .ffill(limit=limite_report)
        .reindex(dates)
    )
    return prix_alignes, fx_alignes


def convertir_en_euros(prix: pd.DataFrame, fx: pd.DataFrame) -> pd.DataFrame:
    """Convertit des prix locaux en euros avec une cotation EUR/devise.

    Principe:
        Pour une cotation au certain EURXXX, le prix en devise locale est
        divisé par le nombre d'unités de devise obtenu pour un euro.

    Args:
        prix: Prix des indices en devises locales.
        fx: Taux EUR/devise alignés sur les prix.

    Returns:
        Les prix en euros, sans les premières lignes encore incomplètes.
    """
    return (prix / fx).dropna()

