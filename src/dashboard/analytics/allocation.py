"""Méthodes d'allocation des portefeuilles."""

from collections.abc import Sequence
import warnings

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from dashboard.config import JOURS_AN, REPARTITIONS


def poids_egaux(noms: Sequence[str]) -> pd.Series:
    """Répartit le capital à parts égales entre les actifs.

    Args:
        noms: Noms des actifs du portefeuille.

    Returns:
        Une série de poids dont la somme vaut un.
    """
    if not noms:
        raise ValueError("Au moins un actif est nécessaire.")
    return pd.Series(1 / len(noms), index=list(noms), dtype=float)


def poids_inverse_vol(log_rendements: pd.DataFrame) -> pd.Series:
    """Alloue davantage de capital aux actifs les moins volatils.

    Principe:
        Chaque poids est proportionnel à l'inverse de l'écart-type quotidien.
        L'annualisation est inutile car son facteur est commun à tous les
        actifs et disparaît lors de la normalisation.

    Args:
        log_rendements: Log-rendements quotidiens par actif.

    Returns:
        Les poids inverse-volatilité normalisés.
    """
    inverse_volatilite = 1 / log_rendements.std()
    return inverse_volatilite / inverse_volatilite.sum()


def poids_markowitz(
    rendements_simples: pd.DataFrame,
    jours_an: int = JOURS_AN,
) -> pd.Series:
    """Calcule le portefeuille de variance minimale sans vente à découvert.

    Principe:
        La méthode SLSQP minimise ``w'Σw`` sous les contraintes ``Σw = 1`` et
        ``0 <= w_i <= 1``.

    Étapes:
        1. Annualiser la matrice de covariance.
        2. Optimiser à partir de poids égaux.
        3. Nettoyer les résidus numériques et renormaliser.

    Args:
        rendements_simples: Rendements quotidiens par actif.
        jours_an: Nombre de jours de cotation utilisé pour annualiser.

    Returns:
        Les poids du portefeuille de variance minimale.
    """
    covariance = rendements_simples.cov().values * jours_an
    n_actifs = covariance.shape[0]
    if n_actifs == 0:
        raise ValueError("Aucun actif disponible pour l'optimisation.")

    def variance_portefeuille(poids: np.ndarray) -> float:
        """Évalue la variance annualisée d'un vecteur de poids."""
        return float(poids @ covariance @ poids)

    resultat = minimize(
        variance_portefeuille,
        x0=np.full(n_actifs, 1 / n_actifs),
        method="SLSQP",
        bounds=[(0, 1)] * n_actifs,
        constraints={"type": "eq", "fun": lambda poids: poids.sum() - 1},
        options={"ftol": 1e-12},
    )
    if not resultat.success:
        warnings.warn(
            f"L'optimisation de Markowitz n'a pas convergé : {resultat.message}",
            RuntimeWarning,
            stacklevel=2,
        )

    poids = pd.Series(resultat.x, index=rendements_simples.columns).clip(lower=0)
    return poids / poids.sum()


def calculer_poids(
    rendements_simples: pd.DataFrame,
    log_rendements: pd.DataFrame,
) -> pd.DataFrame:
    """Calcule les trois allocations proposées dans le dashboard.

    Étapes:
        1. Construire l'allocation équipondérée.
        2. Construire l'allocation inverse-volatilité.
        3. Résoudre l'allocation de Markowitz à variance minimale.

    Args:
        rendements_simples: Rendements simples quotidiens par actif.
        log_rendements: Log-rendements quotidiens par actif.

    Returns:
        Un tableau dont les lignes sont les actifs et les colonnes les méthodes
        d'allocation.
    """
    return pd.DataFrame(
        {
            REPARTITIONS[0]: poids_egaux(list(rendements_simples.columns)),
            REPARTITIONS[1]: poids_inverse_vol(log_rendements),
            REPARTITIONS[2]: poids_markowitz(rendements_simples),
        }
    )

