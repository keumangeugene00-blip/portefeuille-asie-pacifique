"""Tests de non-régression des régimes de marché."""

from dashboard.services.dashboard_service import (
    DonneesSelection,
    calculer_regimes,
)


def test_regimes_reproduisent_la_classification_complete(
    donnees_selection: DonneesSelection,
) -> None:
    """KMeans doit conserver le régime final et les effectifs historiques."""
    resultat = calculer_regimes(donnees_selection, 21)
    assert resultat["regimes"].iloc[-1] == "Baisse"
    assert resultat["portrait"]["Nombre de jours"].to_dict() == {
        "Hausse calme": 1834,
        "Baisse": 971,
        "Crise": 71,
    }

