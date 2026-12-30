"""Fabrique de l'application Dash du portefeuille Asie-Pacifique."""

from pathlib import Path
import logging

from dash import Dash
import pandas as pd

from dashboard.callbacks import register_callbacks
from dashboard.data_pipeline.builder import obtenir_ou_preparer_prix_eur
from dashboard.data_pipeline.exceptions import DataPreparationError
from dashboard.ui.layout import build_data_error_layout, build_layout

LOGGER = logging.getLogger(__name__)


def create_app(prix_eur: pd.DataFrame | None = None) -> Dash:
    """Crée une application Dash entièrement configurée.

    Principe:
        La fabrique charge les données une seule fois, assemble la page puis
        enregistre les callbacks avec cet historique explicite. Elle permet
        également aux tests de fournir un jeu de données contrôlé.

    Étapes:
        1. Initialiser Dash et son dossier d'assets local.
        2. Charger ou reconstruire les prix si aucun tableau n'est injecté.
        3. Construire le layout normal ou une page de diagnostic.
        4. Enregistrer les callbacks lorsque les données sont disponibles.

    Args:
        prix_eur: Historique facultatif injecté par un test ou un appelant.

    Returns:
        L'application Dash prête à être lancée.
    """
    assets = Path(__file__).resolve().parent / "assets"
    app = Dash(__name__, assets_folder=str(assets))
    app.title = "Portefeuille Asie-Pacifique"

    try:
        donnees = (
            obtenir_ou_preparer_prix_eur()
            if prix_eur is None
            else prix_eur
        )
    except DataPreparationError as erreur:
        LOGGER.exception("Échec de la préparation des données.")
        app.layout = build_data_error_layout(str(erreur))
        return app

    app.layout = build_layout(donnees)
    register_callbacks(app, donnees)
    return app

