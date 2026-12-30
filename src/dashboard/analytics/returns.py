"""Calcul des rendements et des indices rebasés."""

import numpy as np
import pandas as pd


def rendements(prix: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Calcule les rendements simples et logarithmiques quotidiens.

    Principe:
        Le rendement simple mesure la variation relative entre deux prix ; le
        log-rendement est la différence des logarithmes de prix.

    Args:
        prix: Prix par date et par actif.

    Returns:
        Un couple ``(rendements_simples, log_rendements)`` sans première ligne
        incomplète.
    """
    rendements_simples = prix.pct_change().dropna()
    log_rendements = np.log(prix).diff().dropna()
    return rendements_simples, log_rendements


def niveaux_base100(
    rendements_simples: pd.DataFrame | pd.Series,
    date_depart: str | pd.Timestamp,
) -> pd.DataFrame:
    """Transforme des rendements en niveaux cumulés partant de 100.

    Étapes:
        1. Cumuler multiplicativement les rendements.
        2. Ajouter une première observation égale à 100 à la date de départ.

    Args:
        rendements_simples: Rendements d'une ou plusieurs séries.
        date_depart: Date portant le niveau initial de 100.

    Returns:
        Les niveaux cumulés, une colonne par série.
    """
    rendements_df = (
        rendements_simples.to_frame()
        if isinstance(rendements_simples, pd.Series)
        else rendements_simples
    )
    niveaux = 100 * (1 + rendements_df).cumprod()
    depart = pd.DataFrame(
        100.0,
        index=[pd.Timestamp(date_depart)],
        columns=rendements_df.columns,
    )
    return pd.concat([depart, niveaux])

