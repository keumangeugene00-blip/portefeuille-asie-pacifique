"""Figures Plotly de l'onglet consacré à la forme des distributions."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from dashboard.config import COULEURS
from dashboard.ui.figures.common import mettre_en_forme


def figure_histogramme_normale(
    log_rendements: pd.Series,
    nom: str,
    n_barres: int = 120,
) -> go.Figure:
    """Compare l'histogramme des rendements à la loi normale de mêmes moments.

    Principe:
        Les barres sont normalisées en densité pour être comparables à la
        courbe de la loi normale de même moyenne et même écart-type. Des barres
        plus hautes au centre et aux extrémités signalent des queues épaisses.

    Args:
        log_rendements: Log-rendements quotidiens de la série.
        nom: Nom de la série, repris dans le titre.
        n_barres: Nombre de barres de l'histogramme.

    Returns:
        La figure Plotly prête à afficher.
    """
    serie = log_rendements.dropna() * 100                      # en % par jour
    densites, bords = np.histogram(serie, bins=n_barres, density=True)
    centres = (bords[:-1] + bords[1:]) / 2
    moyenne, ecart_type = serie.mean(), serie.std()
    x = np.linspace(bords[0], bords[-1], 400)
    densite_normale = np.exp(-0.5 * ((x - moyenne) / ecart_type) ** 2) / (
        ecart_type * np.sqrt(2 * np.pi)
    )

    figure = go.Figure()
    figure.add_trace(
        go.Bar(
            x=centres,
            y=densites,
            width=bords[1] - bords[0],
            name="Rendements observés",
            marker_color=COULEURS[0],
            opacity=0.75,
            hovertemplate="%{x:.2f} % : densité %{y:.3f}<extra></extra>",
        )
    )
    figure.add_trace(
        go.Scatter(
            x=x,
            y=densite_normale,
            mode="lines",
            name="Loi normale de même moyenne et même écart-type",
            line={"color": "black", "width": 2.5, "dash": "dash"},
            hoverinfo="skip",
        )
    )
    figure.update_layout(bargap=0, xaxis_title="log-rendement quotidien (%)")
    return mettre_en_forme(
        figure, f"{nom} : histogramme et loi normale", "densité"
    )


def figure_qqplot(qqplot: pd.DataFrame, nom: str) -> go.Figure:
    """Trace le QQ-plot d'une série contre la loi normale.

    Principe:
        Chaque point associe un quantile observé (centré-réduit) au quantile
        qu'aurait une loi normale. Les points qui quittent la droite y = x aux
        deux extrémités signalent des queues plus épaisses que la normale.

    Args:
        qqplot: Quantiles théoriques et observés calculés par l'analytique.
        nom: Nom de la série, repris dans le titre.

    Returns:
        La figure Plotly prête à afficher.
    """
    theoriques = qqplot["quantile théorique"]
    observes = qqplot["quantile observé"]
    borne = float(max(theoriques.abs().max(), observes.abs().max()))

    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=theoriques,
            y=observes,
            mode="markers",
            name="Rendements observés",
            marker={"color": COULEURS[0], "size": 5, "opacity": 0.6},
            hovertemplate=(
                "quantile normal : %{x:.2f}<br>quantile observé : %{y:.2f}"
                "<extra></extra>"
            ),
        )
    )
    figure.add_trace(
        go.Scatter(
            x=[-borne, borne],
            y=[-borne, borne],
            mode="lines",
            name="Droite d'une loi normale (y = x)",
            line={"color": "black", "width": 2, "dash": "dash"},
            hoverinfo="skip",
        )
    )
    figure.update_layout(xaxis_title="quantile d'une loi normale centrée réduite")
    return mettre_en_forme(
        figure, f"{nom} : QQ-plot contre la loi normale", "quantile observé (centré réduit)"
    )
