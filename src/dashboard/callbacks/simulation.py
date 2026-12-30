"""Callback de simulation à un an."""

from dash import Dash, Input, Output, State, no_update
import numpy as np
import pandas as pd

from dashboard.config import NIVEAU_VAR, N_SCENARIOS
from dashboard.services.dashboard_service import (
    euros_et_pourcentage,
    lancer_simulation,
    preparer,
    verifier_selection,
)
from dashboard.ui.figures.simulation import figure_pertes


def register_simulation_callbacks(app: Dash, prix_eur: pd.DataFrame) -> None:
    """Enregistre le lancement explicite de la simulation.

    Args:
        app: Application Dash cible.
        prix_eur: Historique complet capturé par le callback.
    """

    @app.callback(
        Output("carte-var", "children"),
        Output("carte-es", "children"),
        Output("carte-proba", "children"),
        Output("carte-duree", "children"),
        Output("fig-pertes", "figure"),
        Input("simuler", "n_clicks"),
        State("actifs", "value"),
        State("periode", "value"),
        State("repartition", "value"),
        State("methode", "value"),
        State("n-scenarios", "value"),
        State("niveau", "value"),
        prevent_initial_call=True,
    )
    def simuler(
        _n_clics: int,
        actifs: list[str] | None,
        periode: list[str | None] | None,
        repartition: str,
        methode: str,
        n_scenarios: int | None,
        niveau: str | None,
    ) -> list[object] | tuple[object, ...]:
        """Simule le portefeuille sélectionné et formate ses mesures de risque."""
        if verifier_selection(prix_eur, actifs, periode):
            return [no_update] * 5

        assert actifs is not None and periode is not None
        assert periode[0] is not None and periode[1] is not None
        niveau_float = float(niveau or NIVEAU_VAR)
        nombre_scenarios = int(n_scenarios or N_SCENARIOS)
        donnees = preparer(prix_eur, actifs, periode[0], periode[1])
        log_rendements_ptf = np.log1p(donnees["rend_ptf"][repartition])
        resultat = lancer_simulation(
            log_rendements_ptf,
            methode,
            nombre_scenarios,
            niveau_float,
        )

        return (
            euros_et_pourcentage(resultat["var"]),
            euros_et_pourcentage(resultat["es"]),
            f"{resultat['proba_perte'] * 100:.1f} %",
            f"{resultat['duree']:.2f} s",
            figure_pertes(resultat, niveau_float),
        )

