"""Tests statistiques utilisés dans l'analyse des rendements et régimes."""

from collections.abc import Sequence

import pandas as pd
from scipy import stats

from dashboard.config import NOMS_REGIMES, SEUIL_TEST


def lire_p_value(
    p_value: float,
    seuil: float = SEUIL_TEST,
) -> tuple[str, str]:
    """Formate une p-value et formule la décision au seuil choisi.

    Args:
        p_value: Probabilité obtenue sous l'hypothèse nulle.
        seuil: Risque de première espèce retenu.

    Returns:
        Le texte d'affichage et la décision sur l'hypothèse nulle.
    """
    if p_value < 1e-16:
        texte = "< 1e-16"
    elif p_value < 0.001:
        texte = f"{p_value:.1e}"
    else:
        texte = f"{p_value:.3f}"
    decision = "H0 rejetée" if p_value < seuil else "H0 non rejetée"
    return texte, decision


def test_jarque_bera(
    log_rendements: pd.DataFrame,
    seuil: float = SEUIL_TEST,
) -> pd.DataFrame:
    """Teste la normalité de chaque série avec le test de Jarque-Bera.

    Args:
        log_rendements: Log-rendements, une colonne par série.
        seuil: Seuil de rejet de l'hypothèse de normalité.

    Returns:
        Statistique, p-value formatée et décision pour chaque série.
    """
    resultats: dict[str, dict[str, str | int]] = {}
    for nom in log_rendements.columns:
        test = stats.jarque_bera(log_rendements[nom].dropna())
        p_texte, decision = lire_p_value(float(test.pvalue), seuil)
        resultats[nom] = {
            "Statistique JB": round(float(test.statistic)),
            "p-value": p_texte,
            "Décision": decision,
        }
    return pd.DataFrame(resultats).T


def comparer_regimes(
    valeurs: pd.Series,
    regimes: pd.Series,
    noms_regimes: Sequence[str] = NOMS_REGIMES,
    seuil: float = SEUIL_TEST,
) -> pd.DataFrame:
    """Compare une mesure entre régimes avec ANOVA et Kruskal-Wallis.

    Principe:
        L'ANOVA compare les moyennes conditionnelles et Kruskal-Wallis compare
        plus généralement les distributions sans hypothèse de normalité.

    Args:
        valeurs: Mesure observée à chaque date.
        regimes: Régime correspondant à chaque date.
        noms_regimes: Groupes à comparer et ordre d'affichage.
        seuil: Seuil de rejet des hypothèses nulles.

    Returns:
        Une ligne par test avec statistique, p-value et décision.
    """
    groupes = [valeurs[regimes == nom].dropna() for nom in noms_regimes]
    tests = {
        "ANOVA (F)": stats.f_oneway(*groupes),
        "Kruskal-Wallis (H)": stats.kruskal(*groupes),
    }
    resultats: dict[str, dict[str, str]] = {}
    for nom_test, test in tests.items():
        p_texte, decision = lire_p_value(float(test.pvalue), seuil)
        resultats[nom_test] = {
            "Statistique": f"{test.statistic:.1f}",
            "p-value": p_texte,
            "Décision": decision,
        }
    return pd.DataFrame(resultats).T

