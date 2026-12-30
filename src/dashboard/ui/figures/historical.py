"""Figures des onglets Évolution et Risque historique."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from dashboard.config import COULEURS, HACHURES, MARQUEURS, STYLE_PLOTLY
from dashboard.ui.figures.common import ajouter_crises, mettre_en_forme


def figure_series(
    donnees: pd.DataFrame,
    titre: str,
    titre_y: str,
    mise_en_avant: str | None = None,
) -> go.Figure:
    """Trace une courbe datée par colonne et souligne une série facultative.

    Étapes:
        1. Ajouter une trace avec couleur et marqueur stables par colonne.
        2. Accentuer la série choisie et atténuer les autres.
        3. Ajouter les crises et un survol synchronisé par date.

    Args:
        donnees: Séries à tracer, avec les dates en index.
        titre: Titre de la figure.
        titre_y: Libellé de l'axe vertical.
        mise_en_avant: Colonne affichée plus épaisse.

    Returns:
        La figure Plotly finalisée.
    """
    figure = go.Figure()
    for index, nom in enumerate(donnees.columns):
        choisie = mise_en_avant is None or nom == mise_en_avant
        figure.add_trace(
            go.Scatter(
                x=donnees.index,
                y=donnees[nom],
                name=nom,
                mode="lines+markers",
                opacity=1 if choisie else 0.6,
                line={
                    "color": COULEURS[index % len(COULEURS)],
                    "width": (
                        STYLE_PLOTLY["epaisseur_choisie"]
                        if nom == mise_en_avant
                        else STYLE_PLOTLY["epaisseur"]
                    ),
                },
                marker={
                    "symbol": MARQUEURS[index % len(MARQUEURS)],
                    "size": STYLE_PLOTLY["taille_marqueur"],
                    "maxdisplayed": STYLE_PLOTLY["nb_marqueurs"],
                    "line": {"color": "black", "width": 1},
                },
                hovertemplate="%{y:.1f}",
            )
        )
    ajouter_crises(figure, donnees.index[0], donnees.index[-1])
    figure.update_layout(hovermode="x unified")
    return mettre_en_forme(figure, titre, titre_y)


def figure_correlations(rendements: pd.DataFrame) -> go.Figure:
    """Affiche le triangle inférieur de la matrice de corrélation.

    Args:
        rendements: Rendements quotidiens par actif.

    Returns:
        Une carte thermique annotée et sa corrélation moyenne dans le titre.
    """
    correlations = rendements.corr()
    triangle = correlations.where(
        np.tril(np.ones(correlations.shape, dtype=bool), k=-1)
    )
    textes = triangle.map(lambda valeur: "" if np.isnan(valeur) else f"{valeur:.2f}")
    figure = go.Figure(
        go.Heatmap(
            z=triangle.values,
            x=triangle.columns,
            y=triangle.index,
            zmin=-1,
            zmax=1,
            colorscale="RdBu_r",
            text=textes.values,
            texttemplate="%{text}",
            hoverongaps=False,
            hovertemplate="%{y} / %{x} : %{z:.2f}<extra></extra>",
        )
    )
    figure.update_yaxes(autorange="reversed")
    moyenne = correlations.values[
        np.tril_indices(len(correlations), k=-1)
    ].mean()
    return mettre_en_forme(
        figure,
        f"Corrélations des rendements quotidiens (moyenne : {moyenne:.2f})",
        "",
    )


def figure_poids(poids: pd.DataFrame, repartition: str) -> go.Figure:
    """Compare les poids par actif des trois méthodes d'allocation.

    Args:
        poids: Poids des actifs, une colonne par allocation.
        repartition: Allocation rendue opaque pour la mettre en avant.

    Returns:
        Un diagramme en barres groupées exprimé en pourcentage.
    """
    figure = go.Figure()
    for index, nom in enumerate(poids.columns):
        figure.add_trace(
            go.Bar(
                x=poids.index,
                y=poids[nom] * 100,
                name=nom,
                opacity=1 if nom == repartition else 0.45,
                marker={
                    "color": COULEURS[index],
                    "pattern": {"shape": HACHURES[index]},
                    "line": {"color": "black", "width": 1},
                },
                hovertemplate="%{x} : %{y:.1f} %",
            )
        )
    figure.update_layout(barmode="group")
    return mettre_en_forme(
        figure, "Poids des indices dans les trois répartitions", "%"
    )

