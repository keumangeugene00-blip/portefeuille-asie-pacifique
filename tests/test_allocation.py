"""Tests des allocations de portefeuille."""

import numpy as np
import pytest

from dashboard.services.dashboard_service import DonneesSelection


def test_les_allocations_somment_a_un(
    donnees_selection: DonneesSelection,
) -> None:
    """Chaque méthode doit investir exactement la totalité du capital."""
    sommes = donnees_selection["poids"].sum().to_numpy()
    np.testing.assert_allclose(sommes, np.ones(3), atol=1e-12)


def test_markowitz_reproduit_les_poids_de_reference(
    donnees_selection: DonneesSelection,
) -> None:
    """Le déplacement de code ne doit pas modifier l'optimisation de référence."""
    poids = donnees_selection["poids"]["Markowitz"]
    assert poids["NZX50"] == pytest.approx(0.3443322023, abs=1e-7)
    assert poids["StraitsTimes"] == pytest.approx(0.2442144456, abs=1e-7)
    assert (poids >= 0).all()

