"""Callback de l'onglet consacré à la forme des distributions."""

from dash import Dash, Input, Output, no_update
import pandas as pd

from dashboard.services.dashboard_service import (
    calculer_distribution,
    preparer,
    verifier_selection,
)
from dashboard.ui.figures.distribution import (
    figure_histogramme_normale,
    figure_qqplot,
)


def register_distribution_callbacks(app: Dash, prix_eur: pd.DataFrame) -> None:
    """Enregistre le recalcul de la forme des distributions sur l'application.

    Args:
        app: Application Dash cible.
        prix_eur: Historique complet capturé par le callback.
    """

    @app.callback(
        Output("carte-asymetrie", "children"),
        Output("carte-kurtosis", "children"),
        Output("carte-jours-extremes", "children"),
        Output("carte-jarque-bera", "children"),
        Output("fig-histogramme", "figure"),
        Output("fig-qqplot", "figure"),
        Output("grille-distribution", "rowData"),
        Input("actifs", "value"),
        Input("periode", "value"),
        Input("serie-distribution", "value"),
    )
    def actualiser_distribution(
        actifs: list[str] | None,
        periode: list[str | None] | None,
        serie: str | None,
    ) -> list[object] | tuple[object, ...]:
        """Recalcule les cartes, figures et tableau de la forme des distributions."""
        if verifier_selection(prix_eur, actifs, periode):
            return [no_update] * 7

        assert actifs is not None and periode is not None
        assert periode[0] is not None and periode[1] is not None
        donnees = preparer(prix_eur, actifs, periode[0], periode[1])
        resultat = calculer_distribution(donnees, serie)
        nom = resultat["serie"]                   # série réellement affichée
        ligne = resultat["tableau"].loc[nom]

        return (
            f"{ligne['Asymétrie']:.2f}",
            f"{ligne['Kurtosis en excès']:.2f}",
            f"{ligne['Jours à plus de 3 σ']} (≈ {ligne['Attendus si normal']:.0f} si normal)",
            f"{ligne['Décision']} (p {ligne['p-value']})",
            figure_histogramme_normale(resultat["log_rendements"], nom),
            figure_qqplot(resultat["qqplot"], nom),
            resultat["tableau"]
            .round(2)
            .reset_index(names="Série")
            .to_dict("records"),
        )
