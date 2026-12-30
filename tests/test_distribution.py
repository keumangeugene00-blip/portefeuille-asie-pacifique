"""Tests de l'onglet de forme des distributions."""

import numpy as np
import pandas as pd

from dashboard.analytics.risk import quantiles_qqplot
from dashboard.services.dashboard_service import (
    DonneesSelection,
    calculer_distribution,
)


def test_qqplot_d_une_loi_normale_suit_la_droite() -> None:
    """Pour un échantillon normal, les quantiles observés suivent les théoriques."""
    rng = np.random.default_rng(0)
    qq = quantiles_qqplot(pd.Series(rng.standard_normal(20_000)))
    ecart = (qq["quantile observé"] - qq["quantile théorique"]).abs()
    assert ecart.iloc[100:-100].max() < 0.1          # hors des toutes premières et dernières valeurs


def test_distribution_rejette_la_normalite_des_portefeuilles(
    donnees_selection: DonneesSelection,
) -> None:
    """Jarque-Bera rejette la normalité, et une série absente est remplacée."""
    resultat = calculer_distribution(donnees_selection, "Série inconnue")
    assert resultat["serie"] == "Poids égaux"
    assert len(resultat["tableau"]) == 13              # 10 indices + 3 portefeuilles
    assert (resultat["tableau"]["Décision"] == "H0 rejetée").all()
    assert resultat["tableau"].loc["Poids égaux", "Jours à plus de 3 σ"] == 37
