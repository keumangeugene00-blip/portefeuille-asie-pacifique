"""Mesures de risque historique et statistiques descriptives."""

import numpy as np
import pandas as pd
from scipy import stats

from dashboard.analytics.returns import niveaux_base100
from dashboard.config import FENETRE_VOL, JOURS_AN


def volatilite_glissante(
    log_rendements: pd.DataFrame | pd.Series,
    fenetre: int = FENETRE_VOL,
    jours_an: int = JOURS_AN,
) -> pd.DataFrame | pd.Series:
    """Calcule la volatilité annualisée sur une fenêtre glissante.

    Args:
        log_rendements: Log-rendements quotidiens.
        fenetre: Nombre d'observations de chaque fenêtre.
        jours_an: Nombre de jours utilisé pour annualiser.

    Returns:
        L'écart-type glissant multiplié par la racine de ``jours_an``.
    """
    return log_rendements.rolling(fenetre).std() * np.sqrt(jours_an)


def calculer_drawdown(niveaux: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    """Mesure la baisse courante par rapport au plus haut historique.

    Args:
        niveaux: Niveaux ou valeurs cumulées d'une ou plusieurs séries.

    Returns:
        Le ratio ``niveau / maximum_cumulé - 1``, toujours inférieur ou égal à
        zéro.
    """
    return niveaux / niveaux.cummax() - 1


def tableau_statistiques(
    rendements_simples: pd.DataFrame,
    date_depart: str | pd.Timestamp,
    jours_an: int = JOURS_AN,
) -> pd.DataFrame:
    """Synthétise performance annualisée, volatilité et perte maximale.

    Étapes:
        1. Reconstruire les niveaux cumulés à partir de 100.
        2. Annualiser géométriquement la performance observée.
        3. Annualiser la volatilité et calculer le drawdown minimal.

    Args:
        rendements_simples: Rendements quotidiens par série.
        date_depart: Date du niveau initial.
        jours_an: Nombre de séances utilisé pour annualiser.

    Returns:
        Une ligne par série et trois indicateurs exprimés en pourcentage.
    """
    niveaux = niveaux_base100(rendements_simples, date_depart)
    n_observations = len(rendements_simples)
    return pd.DataFrame(
        {
            "Rendement annualisé (%)": (
                (niveaux.iloc[-1] / niveaux.iloc[0])
                ** (jours_an / n_observations)
                - 1
            )
            * 100,
            "Volatilité annualisée (%)": np.log1p(rendements_simples).std()
            * np.sqrt(jours_an)
            * 100,
            "Perte maximale (%)": calculer_drawdown(niveaux).min() * 100,
        }
    )


def tableau_forme(log_rendements: pd.DataFrame) -> pd.DataFrame:
    """Décrit la forme et les extrêmes des distributions de rendements.

    Args:
        log_rendements: Log-rendements quotidiens par série.

    Returns:
        Asymétrie, kurtosis en excès, jours extrêmes et nombre d'observations
        dépassant trois écarts-types.
    """
    forme = pd.DataFrame(
        {
            "Asymétrie": log_rendements.skew(),
            "Kurtosis en excès": log_rendements.kurt(),
            "Pire jour (%)": (np.exp(log_rendements.min()) - 1) * 100,
            "Meilleur jour (%)": (np.exp(log_rendements.max()) - 1) * 100,
            "Jours à plus de 3 σ": (
                (log_rendements - log_rendements.mean()).abs()
                > 3 * log_rendements.std()
            ).sum(),
        }
    )
    forme["Attendus si normal"] = round(
        len(log_rendements) * 2 * stats.norm.sf(3), 1
    )
    return forme


def quantiles_qqplot(log_rendements: pd.Series) -> pd.DataFrame:
    """Calcule les points d'un QQ-plot contre la loi normale.

    Principe:
        Les rendements centrés-réduits sont triés, puis comparés aux quantiles
        qu'aurait une loi normale centrée réduite pour le même nombre de points.
        Si la série était normale, les points suivraient la droite y = x.

    Étapes:
        1. Centrer et réduire la série.
        2. Trier les valeurs observées.
        3. Calculer les quantiles théoriques aux probabilités (i - 0,5) / n.

    Args:
        log_rendements: Log-rendements quotidiens d'une seule série.

    Returns:
        Un tableau à deux colonnes : quantile théorique et quantile observé.
    """
    serie = log_rendements.dropna()
    observes = np.sort(((serie - serie.mean()) / serie.std()).to_numpy())
    n = len(observes)
    probabilites = (np.arange(1, n + 1) - 0.5) / n
    return pd.DataFrame(
        {
            "quantile théorique": stats.norm.ppf(probabilites),
            "quantile observé": observes,
        }
    )

