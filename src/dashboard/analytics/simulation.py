"""Simulation Monte-Carlo et mesure du risque à un an."""

from typing import Literal

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike, NDArray
from scipy import stats

from dashboard.config import (
    GRAINE,
    HORIZON,
    NIVEAU_VAR,
    N_SCENARIOS,
    VALEUR_INITIALE,
)

MethodeSimulation = Literal["Bootstrap", "Normale"]


def simuler_bootstrap_numpy(
    log_rendements: ArrayLike,
    n_scenarios: int = N_SCENARIOS,
    horizon: int = HORIZON,
    valeur_initiale: float = VALEUR_INITIALE,
    graine: int = GRAINE,
) -> NDArray[np.float64]:
    """Simule des valeurs finales par bootstrap historique vectorisé.

    Principe:
        Pour chaque journée future, un rendement historique est tiré avec
        remise pour chacun des scénarios. Les log-rendements sont additionnés,
        puis reconvertis en valeurs finales.

    Args:
        log_rendements: Historique des log-rendements du portefeuille.
        n_scenarios: Nombre de trajectoires indépendantes.
        horizon: Nombre de jours simulés par trajectoire.
        valeur_initiale: Capital au début de la simulation.
        graine: Graine du générateur aléatoire.

    Returns:
        Une valeur finale par scénario.
    """
    rendements = np.asarray(log_rendements)
    if rendements.size == 0:
        raise ValueError("Un historique est nécessaire pour le bootstrap.")
    if n_scenarios <= 0 or horizon <= 0:
        raise ValueError("Le nombre de scénarios et l'horizon doivent être positifs.")

    rng = np.random.default_rng(graine)
    sommes = np.zeros(n_scenarios)
    for _ in range(horizon):
        jours = rng.integers(0, len(rendements), size=n_scenarios)
        sommes += rendements[jours]
    return valeur_initiale * np.exp(sommes)


def simuler_normale_numpy(
    moyenne: float,
    ecart_type: float,
    n_scenarios: int = N_SCENARIOS,
    horizon: int = HORIZON,
    valeur_initiale: float = VALEUR_INITIALE,
    graine: int = GRAINE,
) -> NDArray[np.float64]:
    """Simule des valeurs finales sous une hypothèse de rendement normal.

    Principe:
        Chaque scénario reçoit ``horizon`` tirages de loi normale quotidienne.
        Les tirages sont vectorisés par journée pour limiter la mémoire utilisée.

    Args:
        moyenne: Moyenne quotidienne des log-rendements.
        ecart_type: Écart-type quotidien des log-rendements.
        n_scenarios: Nombre de trajectoires indépendantes.
        horizon: Nombre de jours simulés.
        valeur_initiale: Capital initial.
        graine: Graine du générateur aléatoire.

    Returns:
        Une valeur finale par scénario.
    """
    if n_scenarios <= 0 or horizon <= 0:
        raise ValueError("Le nombre de scénarios et l'horizon doivent être positifs.")

    rng = np.random.default_rng(graine)
    sommes = np.zeros(n_scenarios)
    for _ in range(horizon):
        sommes += moyenne + ecart_type * rng.standard_normal(n_scenarios)
    return valeur_initiale * np.exp(sommes)


def var_es(
    valeurs_finales: ArrayLike,
    valeur_initiale: float = VALEUR_INITIALE,
    niveau: float = NIVEAU_VAR,
) -> tuple[float, float]:
    """Calcule la Value at Risk et l'Expected Shortfall d'une perte.

    Args:
        valeurs_finales: Valeurs du portefeuille à la fin de chaque scénario.
        valeur_initiale: Capital initial servant à définir la perte.
        niveau: Quantile de risque compris strictement entre zéro et un.

    Returns:
        La VaR et l'ES en euros.
    """
    if not 0 < niveau < 1:
        raise ValueError("Le niveau de risque doit être compris entre 0 et 1.")
    pertes = valeur_initiale - np.asarray(valeurs_finales)
    if pertes.size == 0:
        raise ValueError("Au moins une valeur finale est nécessaire.")
    var = float(np.quantile(pertes, niveau))
    es = float(pertes[pertes >= var].mean())
    return var, es


def var_normale_exacte(
    moyenne: float,
    ecart_type: float,
    horizon: int = HORIZON,
    valeur_initiale: float = VALEUR_INITIALE,
    niveau: float = NIVEAU_VAR,
) -> float:
    """Évalue analytiquement la VaR sous l'hypothèse log-normale.

    Args:
        moyenne: Moyenne quotidienne des log-rendements.
        ecart_type: Écart-type quotidien des log-rendements.
        horizon: Nombre de jours de projection.
        valeur_initiale: Capital initial.
        niveau: Quantile de risque.

    Returns:
        La VaR exacte en euros.
    """
    quantile = stats.norm.ppf(1 - niveau)
    return float(
        valeur_initiale
        * (
            1
            - np.exp(
                horizon * moyenne + np.sqrt(horizon) * ecart_type * quantile
            )
        )
    )


def simuler_portefeuille(
    log_rendements: pd.Series | ArrayLike,
    methode: MethodeSimulation | str,
    n_scenarios: int = N_SCENARIOS,
    horizon: int = HORIZON,
    valeur_initiale: float = VALEUR_INITIALE,
    graine: int = GRAINE,
) -> NDArray[np.float64]:
    """Sélectionne et exécute la méthode de simulation demandée.

    Étapes:
        1. Convertir l'historique en tableau NumPy.
        2. Lancer le bootstrap ou estimer les paramètres de la loi normale.
        3. Renvoyer les valeurs finales simulées.

    Args:
        log_rendements: Historique du portefeuille.
        methode: ``Bootstrap`` ou ``Normale``.
        n_scenarios: Nombre de trajectoires.
        horizon: Nombre de jours par trajectoire.
        valeur_initiale: Capital initial.
        graine: Graine aléatoire.

    Returns:
        Une valeur finale par scénario.

    Raises:
        ValueError: Si la méthode est inconnue.
    """
    if methode == "Bootstrap":
        return simuler_bootstrap_numpy(
            log_rendements, n_scenarios, horizon, valeur_initiale, graine
        )
    if methode == "Normale":
        rendements = np.asarray(log_rendements)
        return simuler_normale_numpy(
            float(rendements.mean()),
            float(rendements.std(ddof=1)),
            n_scenarios,
            horizon,
            valeur_initiale,
            graine,
        )
    raise ValueError(f"Méthode inconnue : {methode} (choisir Bootstrap ou Normale)")

