"""Détection et description des régimes de marché."""

from collections.abc import Iterable, Sequence

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler

from dashboard.config import FENETRE_VOL, GRAINE, JOURS_AN, K_TESTES, NOMS_REGIMES


def variables_regimes(
    log_rendements: pd.Series,
    fenetre: int = FENETRE_VOL,
    jours_an: int = JOURS_AN,
) -> pd.DataFrame:
    """Construit les variables annualisées utilisées par KMeans.

    Principe:
        Chaque date est décrite par la volatilité et le rendement moyen du
        portefeuille sur une fenêtre glissante, tous deux annualisés en pourcent.

    Args:
        log_rendements: Log-rendements quotidiens du portefeuille indicateur.
        fenetre: Taille de la fenêtre glissante.
        jours_an: Nombre de jours servant à annualiser.

    Returns:
        Un tableau sans lignes incomplètes contenant les deux variables.
    """
    return pd.DataFrame(
        {
            "Volatilité (%)": log_rendements.rolling(fenetre).std()
            * np.sqrt(jours_an)
            * 100,
            "Rendement (%)": log_rendements.rolling(fenetre).mean()
            * jours_an
            * 100,
        }
    ).dropna()


def criteres_kmeans(
    variables: pd.DataFrame,
    k_valeurs: Iterable[int] = K_TESTES,
    graine: int = GRAINE,
) -> pd.DataFrame:
    """Compare plusieurs nombres de régimes pour le modèle KMeans.

    Étapes:
        1. Centrer et réduire les variables.
        2. Ajuster un KMeans pour chaque nombre de groupes.
        3. Calculer inertie, silhouette et indice de Davies-Bouldin.

    Args:
        variables: Variables quantitatives décrivant chaque date.
        k_valeurs: Nombres de groupes à comparer.
        graine: Graine des modèles KMeans.

    Returns:
        Une ligne de critères par nombre de groupes.
    """
    donnees_normalisees = StandardScaler().fit_transform(variables)
    criteres: dict[int, dict[str, float]] = {}
    for k in k_valeurs:
        modele = KMeans(n_clusters=k, n_init=10, random_state=graine).fit(
            donnees_normalisees
        )
        criteres[k] = {
            "Inertie": modele.inertia_,
            "Silhouette": silhouette_score(donnees_normalisees, modele.labels_),
            "Davies-Bouldin": davies_bouldin_score(
                donnees_normalisees, modele.labels_
            ),
        }
    return pd.DataFrame(criteres).T.rename_axis("nombre de régimes")


def regimes_kmeans(
    variables: pd.DataFrame,
    noms_regimes: Sequence[str] = NOMS_REGIMES,
    graine: int = GRAINE,
) -> tuple[pd.Series, pd.DataFrame]:
    """Classe chaque date et nomme les groupes par volatilité croissante.

    Étapes:
        1. Centrer et réduire les variables.
        2. Ajuster autant de groupes qu'il existe de noms de régime.
        3. Revenir aux unités d'origine pour les centres.
        4. Associer les noms aux groupes, du plus calme au plus volatil.

    Args:
        variables: Volatilité et rendement glissants par date.
        noms_regimes: Noms ordonnés du régime le plus calme au plus agité.
        graine: Graine du modèle KMeans.

    Returns:
        La série des régimes par date et le tableau de leurs centres.
    """
    normalisation = StandardScaler()
    donnees_normalisees = normalisation.fit_transform(variables)
    modele = KMeans(
        n_clusters=len(noms_regimes), n_init=10, random_state=graine
    ).fit(donnees_normalisees)

    centres = pd.DataFrame(
        normalisation.inverse_transform(modele.cluster_centers_),
        columns=variables.columns,
    )
    ordre = centres["Volatilité (%)"].sort_values().index
    nom_du_groupe = dict(zip(ordre, noms_regimes, strict=True))
    regimes = pd.Series(
        modele.labels_, index=variables.index, name="régime"
    ).map(nom_du_groupe)
    centres = centres.loc[ordre].set_axis(list(noms_regimes))
    return regimes, centres


def episodes(regimes: pd.Series) -> pd.DataFrame:
    """Découpe une série de régimes en séquences de jours consécutifs.

    Args:
        regimes: Nom du régime observé à chaque date.

    Returns:
        Le régime, le début, la fin et la durée de chaque épisode.
    """
    numero = (regimes != regimes.shift()).cumsum()
    dates = regimes.index.to_series()
    return pd.DataFrame(
        {
            "régime": regimes.groupby(numero).first(),
            "début": dates.groupby(numero).first(),
            "fin": dates.groupby(numero).last(),
            "durée (jours)": regimes.groupby(numero).size(),
        }
    ).reset_index(drop=True)


def tableau_regimes(
    regimes: pd.Series,
    log_rendements_portefeuille: pd.Series,
    rendements_indices: pd.DataFrame,
    noms_regimes: Sequence[str] = NOMS_REGIMES,
    jours_an: int = JOURS_AN,
) -> pd.DataFrame:
    """Produit le portrait financier et temporel de chaque régime.

    Étapes:
        1. Identifier les épisodes consécutifs.
        2. Sélectionner les dates de chaque régime.
        3. Calculer fréquence, durée, volatilité, rendement et corrélation.

    Args:
        regimes: Régime associé à chaque date.
        log_rendements_portefeuille: Série du portefeuille indicateur.
        rendements_indices: Rendements simples des indices.
        noms_regimes: Ordre des régimes dans le résultat.
        jours_an: Nombre de séances servant à annualiser.

    Returns:
        Une ligne d'indicateurs par régime.
    """
    liste_episodes = episodes(regimes)
    portrait: dict[str, dict[str, float | int]] = {}
    for nom in noms_regimes:
        jours = regimes.index[regimes == nom]
        rendements = log_rendements_portefeuille.loc[jours]
        correlations = rendements_indices.loc[jours].corr().values
        episodes_du_regime = liste_episodes[liste_episodes["régime"] == nom]
        portrait[nom] = {
            "Nombre de jours": len(jours),
            "Part des jours (%)": len(jours) / len(regimes) * 100,
            "Nombre d'épisodes": len(episodes_du_regime),
            "Durée moyenne (jours)": episodes_du_regime["durée (jours)"].mean(),
            "Volatilité (%)": rendements.std() * np.sqrt(jours_an) * 100,
            "Rendement (%)": rendements.mean() * jours_an * 100,
            "Corrélation moyenne": correlations[
                np.tril_indices_from(correlations, k=-1)
            ].mean(),
        }
    return pd.DataFrame(portrait).T.astype(
        {"Nombre de jours": int, "Nombre d'épisodes": int}
    )

