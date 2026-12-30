"""Tests de l'agrégation et de la valorisation des portefeuilles."""

import pandas as pd
import pytest

from dashboard.analytics.portfolio import (
    rendements_portefeuilles,
    valeur_portefeuille,
)


def test_rendements_portefeuille_et_valeur() -> None:
    """Le produit matriciel et le cumul doivent suivre les formules attendues."""
    rendements = pd.DataFrame({"A": [0.10, -0.05], "B": [0.00, 0.05]})
    poids = pd.DataFrame({"Mixte": [0.5, 0.5]}, index=["A", "B"])
    portefeuille = rendements_portefeuilles(rendements, poids)["Mixte"]
    assert portefeuille.tolist() == pytest.approx([0.05, 0.0])
    assert valeur_portefeuille(portefeuille, 100).iloc[-1] == pytest.approx(105)

