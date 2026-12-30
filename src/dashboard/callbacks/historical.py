"""Callback des onglets Évolution, Risque historique et Données."""

from dash import Dash, Input, Output, no_update
import numpy as np
import pandas as pd

from dashboard.analytics.portfolio import valeur_portefeuille
from dashboard.analytics.returns import niveaux_base100
from dashboard.analytics.risk import (
    calculer_drawdown,
    tableau_statistiques,
    volatilite_glissante,
)
from dashboard.config import FENETRE_VOL
from dashboard.services.dashboard_service import (
    indicateurs_historiques,
    preparer,
    verifier_selection,
)
from dashboard.ui.figures.historical import (
    figure_correlations,
    figure_poids,
    figure_series,
)


def register_historical_callbacks(app: Dash, prix_eur: pd.DataFrame) -> None:
    """Enregistre le recalcul de l'historique sur l'application.

    Args:
        app: Application Dash cible.
        prix_eur: Historique complet capturé par le callback.
    """

    @app.callback(
        Output("message", "children"),
        Output("carte-rendement", "children"),
        Output("carte-volatilite", "children"),
        Output("carte-perte-max", "children"),
        Output("carte-valeur", "children"),
        Output("fig-valeur", "figure"),
        Output("fig-base100", "figure"),
        Output("fig-volatilite", "figure"),
        Output("fig-drawdown", "figure"),
        Output("fig-correlations", "figure"),
        Output("fig-poids", "figure"),
        Output("grille", "rowData"),
        Input("actifs", "value"),
        Input("periode", "value"),
        Input("repartition", "value"),
    )
    def actualiser_historique(
        actifs: list[str] | None,
        periode: list[str | None] | None,
        repartition: str,
    ) -> list[object]:
        """Recalcule les indicateurs, figures et lignes de données historiques."""
        erreur = verifier_selection(prix_eur, actifs, periode)
        if erreur:
            return [erreur] + [no_update] * 11

        assert actifs is not None and periode is not None
        assert periode[0] is not None and periode[1] is not None
        donnees = preparer(prix_eur, actifs, periode[0], periode[1])
        rendements = donnees["rend"]
        rendements_ptf = donnees["rend_ptf"]
        poids = donnees["poids"]
        date_depart = donnees["prix"].index[0]

        valeur = valeur_portefeuille(rendements_ptf) / 1e6
        fig_valeur = figure_series(
            valeur,
            "Valeur des trois portefeuilles",
            "millions d'euros",
            repartition,
        )
        fig_base100 = figure_series(
            niveaux_base100(rendements, date_depart),
            "Indices en euros (base 100 au départ)",
            "base 100",
        )

        volatilite = volatilite_glissante(np.log1p(rendements_ptf)) * 100
        fig_volatilite = figure_series(
            volatilite,
            f"Volatilité glissante annualisée des portefeuilles ({FENETRE_VOL} jours)",
            "%",
            repartition,
        )
        drawdown = (
            calculer_drawdown(niveaux_base100(rendements_ptf, date_depart)) * 100
        )
        fig_drawdown = figure_series(
            drawdown,
            "Drawdown des portefeuilles (baisse depuis le plus haut)",
            "%",
            repartition,
        )

        statistiques = tableau_statistiques(
            pd.concat([rendements, rendements_ptf], axis=1), date_depart
        )
        statistiques["Poids (%)"] = poids[repartition] * 100
        lignes = (
            statistiques.round(2)
            .reset_index(names="Série")
            .to_dict("records")
        )

        return [
            "",
            *indicateurs_historiques(donnees, repartition),
            fig_valeur,
            fig_base100,
            fig_volatilite,
            fig_drawdown,
            figure_correlations(rendements),
            figure_poids(poids, repartition),
            lignes,
        ]

