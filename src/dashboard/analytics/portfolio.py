"""Agrégation des actifs et valorisation des portefeuilles."""

import pandas as pd

from dashboard.config import VALEUR_INITIALE


def rendements_portefeuilles(
    rendements_actifs: pd.DataFrame,
    poids: pd.DataFrame,
) -> pd.DataFrame:
    """Agrège les rendements des actifs selon plusieurs allocations.

    Principe:
        Avec un rééquilibrage quotidien, le rendement d'un portefeuille est le
        produit matriciel des rendements d'actifs par ses poids.

    Args:
        rendements_actifs: Rendements quotidiens, une colonne par actif.
        poids: Poids, une ligne par actif et une colonne par portefeuille.

    Returns:
        Les rendements quotidiens, une colonne par portefeuille.
    """
    return rendements_actifs @ poids


def valeur_portefeuille(
    rendements_simples: pd.DataFrame | pd.Series,
    valeur_initiale: float = VALEUR_INITIALE,
) -> pd.DataFrame | pd.Series:
    """Calcule la valeur cumulée d'un ou plusieurs portefeuilles.

    Principe:
        La valeur est le capital initial multiplié par le produit cumulé des
        facteurs quotidiens ``1 + rendement``.

    Args:
        rendements_simples: Rendements quotidiens du ou des portefeuilles.
        valeur_initiale: Capital investi à la date initiale.

    Returns:
        La trajectoire de valeur, de même nature que l'entrée.
    """
    return valeur_initiale * (1 + rendements_simples).cumprod()

