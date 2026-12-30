"""Figures de classification et d'évolution des régimes de marché."""

import pandas as pd
import plotly.graph_objects as go

from dashboard.config import (
    COULEURS_REGIMES,
    MARQUEURS_REGIMES,
    NOMS_REGIMES,
    PTF_REGIMES,
)
from dashboard.ui.figures.common import ajouter_crises, mettre_en_forme


def figure_nuage_regimes(
    variables: pd.DataFrame,
    regimes: pd.Series,
    centres: pd.DataFrame,
) -> go.Figure:
    """Représente les dates et centres dans l'espace rendement-volatilité.

    Args:
        variables: Volatilité et rendement glissants par date.
        regimes: Régime attribué à chaque date.
        centres: Coordonnées moyennes des régimes.

    Returns:
        Un nuage Plotly avec une couleur et un marqueur par régime.
    """
    figure = go.Figure()
    for nom, couleur, marqueur in zip(
        NOMS_REGIMES, COULEURS_REGIMES, MARQUEURS_REGIMES, strict=True
    ):
        jours = regimes == nom
        figure.add_trace(
            go.Scatter(
                x=variables.loc[jours, "Volatilité (%)"],
                y=variables.loc[jours, "Rendement (%)"],
                mode="markers",
                name=f"{nom} ({jours.sum()} jours)",
                marker={
                    "color": couleur,
                    "symbol": marqueur,
                    "size": 6,
                    "opacity": 0.5,
                },
                customdata=variables.index[jours].strftime("%d/%m/%Y"),
                hovertemplate=(
                    "%{customdata}<br>volatilité : %{x:.1f} %"
                    "<br>rendement : %{y:.1f} %<extra></extra>"
                ),
            )
        )
        figure.add_trace(
            go.Scatter(
                x=[centres.loc[nom, "Volatilité (%)"]],
                y=[centres.loc[nom, "Rendement (%)"]],
                mode="markers",
                showlegend=False,
                marker={
                    "color": couleur,
                    "symbol": marqueur,
                    "size": 22,
                    "line": {"color": "black", "width": 2},
                },
                hovertemplate=(
                    f"centre du régime {nom}"
                    "<br>volatilité : %{x:.1f} %"
                    "<br>rendement : %{y:.1f} %<extra></extra>"
                ),
            )
        )
    figure.add_hline(y=0, line_color="gray", line_width=1)
    figure.update_layout(xaxis_title="volatilité annualisée (%)")
    return mettre_en_forme(
        figure,
        "Les régimes de marché : volatilité et rendement sur la fenêtre glissante",
        "rendement annualisé (%)",
    )


def figure_valeur_regimes(
    valeur: pd.Series,
    regimes: pd.Series,
) -> go.Figure:
    """Colore la valeur du portefeuille selon le régime de chaque date.

    Args:
        valeur: Valeur du portefeuille en millions d'euros.
        regimes: Régime associé aux dates affichées.

    Returns:
        Une trajectoire grise recouverte de marqueurs colorés par régime.
    """
    valeur_alignee = valeur.reindex(regimes.index)
    figure = go.Figure(
        go.Scatter(
            x=valeur_alignee.index,
            y=valeur_alignee,
            mode="lines",
            showlegend=False,
            hoverinfo="skip",
            line={"color": "lightgray", "width": 1},
        )
    )
    for nom, couleur, marqueur in zip(
        NOMS_REGIMES, COULEURS_REGIMES, MARQUEURS_REGIMES, strict=True
    ):
        jours = regimes == nom
        figure.add_trace(
            go.Scatter(
                x=valeur_alignee.index[jours],
                y=valeur_alignee[jours],
                mode="markers",
                name=nom,
                marker={
                    "color": couleur,
                    "symbol": marqueur,
                    "size": 8 if nom == NOMS_REGIMES[-1] else 5,
                },
                hovertemplate=(
                    "%{x|%d/%m/%Y} : %{y:.2f} M€<extra>" + nom + "</extra>"
                ),
            )
        )
    ajouter_crises(figure, valeur_alignee.index[0], valeur_alignee.index[-1])
    return mettre_en_forme(
        figure,
        f"Valeur du portefeuille {PTF_REGIMES} selon le régime du jour",
        "millions d'euros",
    )

