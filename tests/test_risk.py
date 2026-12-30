"""Tests des statistiques et validations de risque historique."""

import pandas as pd

from dashboard.services.dashboard_service import verifier_selection


def test_verifier_selection_couvre_les_cas_invalides(
    prix_eur: pd.DataFrame,
) -> None:
    """Les trois erreurs utilisateur principales doivent rester lisibles."""
    assert verifier_selection(prix_eur, [], None) == "Choisissez au moins 2 indices."
    assert verifier_selection(prix_eur, ["A", "B"], None) == (
        "Choisissez une date de début et une date de fin."
    )
    periode_courte = [
        str(prix_eur.index[0].date()),
        str(prix_eur.index[10].date()),
    ]
    assert "au moins 252 jours" in verifier_selection(
        prix_eur, list(prix_eur.columns[:2]), periode_courte
    )

