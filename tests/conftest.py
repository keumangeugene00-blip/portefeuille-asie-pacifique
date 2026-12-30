"""Fixtures partagées par les tests du dashboard."""

import pandas as pd
import pytest

from dashboard.data_pipeline.loader import charger_prix_eur
from dashboard.services.dashboard_service import DonneesSelection, preparer


@pytest.fixture(scope="session")
def prix_eur() -> pd.DataFrame:
    """Charge une seule fois l'historique réel du projet."""
    return charger_prix_eur()


@pytest.fixture(scope="session")
def donnees_selection(prix_eur: pd.DataFrame) -> DonneesSelection:
    """Prépare la sélection complète utilisée pour la non-régression."""
    return preparer(
        prix_eur,
        list(prix_eur.columns),
        str(prix_eur.index[0].date()),
        str(prix_eur.index[-1].date()),
    )

