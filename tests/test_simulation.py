"""Tests de non-régression de la simulation."""

import numpy as np
import pytest

from dashboard.services.dashboard_service import (
    DonneesSelection,
    lancer_simulation,
)


def test_bootstrap_reproduit_la_reference(
    donnees_selection: DonneesSelection,
) -> None:
    """La graine et la vectorisation doivent produire les mêmes VaR et ES."""
    log_rendements = np.log1p(
        donnees_selection["rend_ptf"]["Inverse vol."]
    )
    resultat = lancer_simulation(log_rendements, "Bootstrap", 2_000, 0.995)
    assert resultat["var"] == pytest.approx(252_511.80104587, abs=0.1)
    assert resultat["es"] == pytest.approx(297_030.71541407, abs=0.1)
    assert resultat["proba_perte"] == pytest.approx(0.316)

