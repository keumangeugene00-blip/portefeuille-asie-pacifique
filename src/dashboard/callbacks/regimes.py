"""Callback de l'onglet des régimes de marché."""

from dash import Dash, Input, Output, no_update
import pandas as pd

from dashboard.analytics.portfolio import valeur_portefeuille
from dashboard.config import FENETRE_VOL, NOMS_REGIMES, PTF_REGIMES
from dashboard.services.dashboard_service import (
    calculer_regimes,
    preparer,
    verifier_selection,
)
from dashboard.ui.figures.regimes import (
    figure_nuage_regimes,
    figure_valeur_regimes,
)


def register_regime_callbacks(app: Dash, prix_eur: pd.DataFrame) -> None:
    """Enregistre le recalcul des régimes sur l'application.

    Args:
        app: Application Dash cible.
        prix_eur: Historique complet capturé par le callback.
    """

    @app.callback(
        Output("carte-regime-actuel", "children"),
        Output("carte-jours-crise", "children"),
        Output("carte-vol-crise", "children"),
        Output("carte-corr-crise", "children"),
        Output("fig-nuage", "figure"),
        Output("fig-valeur-regimes", "figure"),
        Output("grille-regimes", "rowData"),
        Output("grille-tests", "rowData"),
        Input("actifs", "value"),
        Input("periode", "value"),
        Input("fenetre-regimes", "value"),
    )
    def actualiser_regimes(
        actifs: list[str] | None,
        periode: list[str | None] | None,
        fenetre: str | None,
    ) -> list[object] | tuple[object, ...]:
        """Recalcule les cartes, figures et tableaux des régimes."""
        if verifier_selection(prix_eur, actifs, periode):
            return [no_update] * 8

        assert actifs is not None and periode is not None
        assert periode[0] is not None and periode[1] is not None
        donnees = preparer(prix_eur, actifs, periode[0], periode[1])
        resultat = calculer_regimes(donnees, int(fenetre or FENETRE_VOL))
        portrait = resultat["portrait"]
        calme = NOMS_REGIMES[0]
        crise = NOMS_REGIMES[-1]
        valeur = valeur_portefeuille(donnees["rend_ptf"][PTF_REGIMES]) / 1e6

        return (
            resultat["regimes"].iloc[-1],
            f"{portrait.loc[crise, 'Nombre de jours']} "
            f"({portrait.loc[crise, 'Part des jours (%)']:.1f} %)",
            f"{portrait.loc[crise, 'Volatilité (%)']:.1f} %",
            f"{portrait.loc[calme, 'Corrélation moyenne']:.2f} → "
            f"{portrait.loc[crise, 'Corrélation moyenne']:.2f}",
            figure_nuage_regimes(
                resultat["variables"],
                resultat["regimes"],
                resultat["centres"],
            ),
            figure_valeur_regimes(valeur, resultat["regimes"]),
            portrait.round(2).reset_index(names="Régime").to_dict("records"),
            resultat["tests"].reset_index(names="Test").to_dict("records"),
        )

