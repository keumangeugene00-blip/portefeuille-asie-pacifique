"""Petits composants Dash réutilisés dans plusieurs onglets."""

import dash_mantine_components as dmc
from dash import dcc
import plotly.graph_objects as go


def carte(titre: str, identifiant: str, couleur: str = "blue") -> dmc.Card:
    """Construit une carte d'indicateur alimentée par un callback.

    Args:
        titre: Libellé court de l'indicateur.
        identifiant: Identifiant Dash de la valeur mise à jour.
        couleur: Couleur Mantine du badge.

    Returns:
        Une carte avec badge et valeur initiale d'attente.
    """
    return dmc.Card(
        [
            dmc.Badge(titre, color=couleur, variant="light"),
            dmc.Title("…", id=identifiant, order=3, mt="xs"),
        ],
        withBorder=True,
        p="md",
        className="metric-card",
    )


def graphe(
    identifiant: str,
    figure: go.Figure | None = None,
) -> dcc.Graph:
    """Construit un graphique Plotly sans logo dans la barre d'outils.

    Args:
        identifiant: Identifiant Dash du graphique.
        figure: Figure initiale facultative.

    Returns:
        Le composant ``dcc.Graph`` configuré.
    """
    return dcc.Graph(
        id=identifiant,
        figure=figure or {},
        config={"displaylogo": False, "responsive": True},
        className="dashboard-graph",
    )

