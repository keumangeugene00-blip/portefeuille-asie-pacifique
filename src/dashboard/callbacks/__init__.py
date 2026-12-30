"""Enregistrement centralisé des callbacks de l'application."""

from dash import Dash
import pandas as pd

from dashboard.callbacks.distribution import register_distribution_callbacks
from dashboard.callbacks.historical import register_historical_callbacks
from dashboard.callbacks.regimes import register_regime_callbacks
from dashboard.callbacks.simulation import register_simulation_callbacks


def register_callbacks(app: Dash, prix_eur: pd.DataFrame) -> None:
    """Enregistre tous les callbacks sur une instance Dash.

    Args:
        app: Application construite par la fabrique.
        prix_eur: Historique partagé, chargé une seule fois au démarrage.
    """
    register_historical_callbacks(app, prix_eur)
    register_distribution_callbacks(app, prix_eur)
    register_regime_callbacks(app, prix_eur)
    register_simulation_callbacks(app, prix_eur)

