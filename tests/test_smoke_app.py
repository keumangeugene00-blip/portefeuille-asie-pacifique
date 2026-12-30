"""Test de construction de l'application Dash."""

import importlib

from dash import Dash
import pandas as pd
import pytest

from dashboard.app import create_app
from dashboard.data_pipeline.exceptions import DataPreparationError


def test_create_app_construit_layout_et_callbacks(prix_eur: pd.DataFrame) -> None:
    """La fabrique doit produire une application complète sans lancer le serveur."""
    app = create_app(prix_eur)
    assert isinstance(app, Dash)
    assert app.layout is not None
    assert app.title == "Portefeuille Asie-Pacifique"
    assert len(app.callback_map) == 4


def test_create_app_affiche_un_diagnostic_si_la_preparation_echoue(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Une panne réseau ne doit plus empêcher le serveur Dash de démarrer."""
    module_app = importlib.import_module("dashboard.app")

    def echouer() -> pd.DataFrame:
        """Simule une indisponibilité de la source distante."""
        raise DataPreparationError("Source distante indisponible")

    monkeypatch.setattr(module_app, "obtenir_ou_preparer_prix_eur", echouer)
    app = module_app.create_app()

    assert isinstance(app, Dash)
    assert app.layout is not None
    assert len(app.callback_map) == 0

