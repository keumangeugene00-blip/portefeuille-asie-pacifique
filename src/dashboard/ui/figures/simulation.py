"""Figure de distribution des pertes simulées."""

import numpy as np
import plotly.graph_objects as go

from dashboard.config import COULEURS, VALEUR_INITIALE
from dashboard.services.dashboard_service import ResultatSimulation
from dashboard.ui.figures.common import mettre_en_forme


def figure_pertes(
    resultat: ResultatSimulation,
    niveau: float,
    n_barres: int = 150,
    valeur_initiale: float = VALEUR_INITIALE,
) -> go.Figure:
    """Visualise les pertes et met en évidence la queue au-delà de la VaR.

    Étapes:
        1. Construire un histogramme en pourcentage des scénarios.
        2. Séparer les barres situées avant et après la VaR.
        3. Ajouter les repères verticaux de VaR et d'ES.

    Args:
        resultat: Résultats du service de simulation.
        niveau: Niveau de risque de la VaR et de l'ES.
        n_barres: Nombre d'intervalles de l'histogramme.
        valeur_initiale: Capital utilisé pour exprimer VaR et ES en pourcentage.

    Returns:
        La distribution Plotly des pertes simulées.
    """
    pertes = resultat["pertes_pct"]
    effectifs, bords = np.histogram(pertes, bins=n_barres)
    centres = (bords[:-1] + bords[1:]) / 2
    frequences = effectifs / len(pertes) * 100
    var_pct = resultat["var"] / valeur_initiale * 100
    es_pct = resultat["es"] / valeur_initiale * 100
    queue = centres >= var_pct

    figure = go.Figure()
    largeur = bords[1] - bords[0]
    figure.add_trace(
        go.Bar(
            x=centres[~queue],
            y=frequences[~queue],
            width=largeur,
            name="Scénarios",
            marker_color=COULEURS[0],
        )
    )
    figure.add_trace(
        go.Bar(
            x=centres[queue],
            y=frequences[queue],
            width=largeur,
            name=(
                "Pertes au-delà de la VaR "
                f"({(1 - niveau) * 100:.1f} % des scénarios)"
            ),
            marker_color=COULEURS[1],
        )
    )
    figure.add_vline(x=0, line_color="gray", line_width=1)
    for valeur, nom, trait, hauteur in (
        (var_pct, "VaR", "dash", 1),
        (es_pct, "ES", "dot", 0.88),
    ):
        figure.add_vline(
            x=valeur, line_dash=trait, line_color="black", line_width=2
        )
        figure.add_annotation(
            x=valeur,
            y=hauteur,
            yref="paper",
            text=f"{nom} : {valeur:.1f} %",
            showarrow=False,
            xanchor="left",
            yanchor="top",
            bgcolor="white",
        )
    figure.update_layout(
        bargap=0,
        xaxis_title="perte à un an, en % du capital (négatif = gain)",
    )
    return mettre_en_forme(
        figure, "Distribution des pertes simulées à un an", "% des scénarios"
    )

