"""Réglages et annotations partagés par les figures Plotly."""

import pandas as pd
import plotly.graph_objects as go

from dashboard.config import CRISES, STYLE_PLOTLY


def ajouter_crises(
    figure: go.Figure,
    debut: str | pd.Timestamp,
    fin: str | pd.Timestamp,
) -> None:
    """Ajoute les dates de crise comprises dans la période d'une figure.

    Args:
        figure: Figure Plotly modifiée sur place.
        debut: Première date visible.
        fin: Dernière date visible.
    """
    borne_gauche = pd.Timestamp(debut)
    borne_droite = pd.Timestamp(fin)
    for nom, date in CRISES.items():
        if borne_gauche <= pd.Timestamp(date) <= borne_droite:
            figure.add_shape(
                type="line",
                x0=date,
                x1=date,
                y0=0,
                y1=1,
                yref="paper",
                line={
                    "color": STYLE_PLOTLY["couleur_crise"],
                    "dash": "dash",
                    "width": 1.5,
                },
            )
            figure.add_annotation(
                x=date,
                y=1,
                yref="paper",
                text=nom,
                textangle=-90,
                showarrow=False,
                xanchor="right",
                yanchor="top",
                font={"size": 10},
                bgcolor="white",
            )


def mettre_en_forme(
    figure: go.Figure,
    titre: str,
    titre_y: str,
) -> go.Figure:
    """Applique les réglages visuels communs à une figure.

    Args:
        figure: Figure Plotly à configurer.
        titre: Titre du graphique.
        titre_y: Libellé de l'axe vertical.

    Returns:
        La même figure, configurée pour le dashboard.
    """
    figure.update_layout(
        title=titre,
        yaxis_title=titre_y,
        template=STYLE_PLOTLY["modele"],
        height=STYLE_PLOTLY["hauteur"],
        margin={"t": 60, "b": 40, "l": 56, "r": 24},
        legend={"orientation": "h", "y": -0.12},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#ffffff",
    )
    return figure


def figure_vide(message: str) -> go.Figure:
    """Construit une figure d'attente contenant un message central.

    Args:
        message: Instruction affichée avant la disponibilité des résultats.

    Returns:
        Une figure sans axes ni données.
    """
    figure = go.Figure()
    figure.add_annotation(text=message, showarrow=False, font={"size": 16})
    figure.update_xaxes(visible=False)
    figure.update_yaxes(visible=False)
    return mettre_en_forme(figure, "", "")

