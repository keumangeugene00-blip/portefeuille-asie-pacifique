"""Cas d'usage du dashboard, indépendants des composants Dash."""

from collections.abc import Sequence
import time
from typing import TypedDict

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from dashboard.analytics.allocation import calculer_poids
from dashboard.analytics.portfolio import (
    rendements_portefeuilles,
    valeur_portefeuille,
)
from dashboard.analytics.regimes import regimes_kmeans, tableau_regimes, variables_regimes
from dashboard.analytics.returns import rendements
from dashboard.analytics.risk import (
    quantiles_qqplot,
    tableau_forme,
    tableau_statistiques,
)
from dashboard.analytics.simulation import simuler_portefeuille, var_es
from dashboard.analytics.statistical_tests import (
    comparer_regimes,
    test_jarque_bera,
)
from dashboard.config import JOURS_AN, PTF_REGIMES, VALEUR_INITIALE


class DonneesSelection(TypedDict):
    """Jeu de données calculé pour une sélection utilisateur."""

    prix: pd.DataFrame
    rend: pd.DataFrame
    log_rend: pd.DataFrame
    poids: pd.DataFrame
    rend_ptf: pd.DataFrame


class ResultatSimulation(TypedDict):
    """Résultats affichés après une simulation à un an."""

    pertes_pct: NDArray[np.float64]
    var: float
    es: float
    proba_perte: float
    duree: float


class ResultatRegimes(TypedDict):
    """Résultats calculés pour l'onglet des régimes de marché."""

    variables: pd.DataFrame
    regimes: pd.Series
    centres: pd.DataFrame
    portrait: pd.DataFrame
    tests: pd.DataFrame


def verifier_selection(
    prix_eur: pd.DataFrame,
    actifs: Sequence[str] | None,
    periode: Sequence[str | None] | None,
    min_jours: int = JOURS_AN,
) -> str | None:
    """Valide les actifs et la période choisis dans le panneau de réglages.

    Étapes:
        1. Exiger au moins deux actifs.
        2. Exiger deux bornes de dates renseignées.
        3. Vérifier que la tranche contient assez de jours de cotation.

    Args:
        prix_eur: Historique complet disponible dans l'application.
        actifs: Actifs sélectionnés par l'utilisateur.
        periode: Date de début et date de fin.
        min_jours: Longueur minimale de l'échantillon.

    Returns:
        Un message d'erreur en français ou ``None`` si la sélection est valide.
    """
    if not actifs or len(actifs) < 2:
        return "Choisissez au moins 2 indices."
    if not periode or len(periode) != 2 or not all(periode):
        return "Choisissez une date de début et une date de fin."
    if len(prix_eur.loc[periode[0] : periode[1]]) < min_jours:
        return (
            f"Choisissez une période d'au moins {min_jours} jours de cotation "
            "(environ un an)."
        )
    return None


def preparer(
    prix_eur: pd.DataFrame,
    actifs: Sequence[str],
    debut: str,
    fin: str,
) -> DonneesSelection:
    """Prépare tous les calculs communs aux onglets pour une sélection.

    Étapes:
        1. Remettre les actifs dans l'ordre stable du fichier source.
        2. Extraire les prix de la période.
        3. Calculer rendements et allocations.
        4. Agréger les rendements des trois portefeuilles.

    Args:
        prix_eur: Historique complet des prix en euros.
        actifs: Noms des actifs retenus.
        debut: Première date de la période.
        fin: Dernière date de la période.

    Returns:
        Les prix, rendements, poids et rendements de portefeuilles.
    """
    actifs_ordonnes = [nom for nom in prix_eur.columns if nom in actifs]
    prix = prix_eur.loc[debut:fin, actifs_ordonnes]
    rendements_simples, log_rendements = rendements(prix)
    poids = calculer_poids(rendements_simples, log_rendements)
    rendements_ptf = rendements_portefeuilles(rendements_simples, poids)
    return {
        "prix": prix,
        "rend": rendements_simples,
        "log_rend": log_rendements,
        "poids": poids,
        "rend_ptf": rendements_ptf,
    }


def indicateurs_historiques(
    donnees: DonneesSelection,
    repartition: str,
    valeur_initiale: float = VALEUR_INITIALE,
) -> list[str]:
    """Met en forme les quatre indicateurs de l'onglet Évolution.

    Args:
        donnees: Données préparées pour la sélection courante.
        repartition: Portefeuille à mettre en avant.
        valeur_initiale: Capital initial utilisé pour la valorisation.

    Returns:
        Rendement, volatilité, perte maximale et valeur finale prêts à afficher.
    """
    date_depart = donnees["prix"].index[0]
    statistiques = tableau_statistiques(
        donnees["rend_ptf"][[repartition]], date_depart
    ).iloc[0]
    valeur_finale = valeur_portefeuille(
        donnees["rend_ptf"][repartition], valeur_initiale
    ).iloc[-1]
    return [
        f"{statistiques['Rendement annualisé (%)']:.1f} %",
        f"{statistiques['Volatilité annualisée (%)']:.1f} %",
        f"{statistiques['Perte maximale (%)']:.1f} %",
        f"{valeur_finale:,.0f} €".replace(",", " "),
    ]


def lancer_simulation(
    log_rendements_portefeuille: pd.Series,
    methode: str,
    n_scenarios: int,
    niveau: float,
    valeur_initiale: float = VALEUR_INITIALE,
) -> ResultatSimulation:
    """Exécute une simulation et prépare les mesures affichées.

    Étapes:
        1. Mesurer le temps de simulation des valeurs finales.
        2. Calculer la VaR et l'Expected Shortfall.
        3. Convertir chaque scénario en perte relative et mesurer la fréquence
           des pertes en capital.

    Args:
        log_rendements_portefeuille: Historique du portefeuille choisi.
        methode: Méthode de simulation demandée.
        n_scenarios: Nombre de scénarios.
        niveau: Niveau de la VaR et de l'ES.
        valeur_initiale: Capital initial.

    Returns:
        Les pertes simulées, mesures de risque, probabilité et durée.
    """
    debut = time.perf_counter()
    valeurs_finales = simuler_portefeuille(
        log_rendements_portefeuille,
        methode,
        n_scenarios=n_scenarios,
        valeur_initiale=valeur_initiale,
    )
    duree = time.perf_counter() - debut
    var, es = var_es(valeurs_finales, valeur_initiale, niveau)
    return {
        "pertes_pct": (valeur_initiale - valeurs_finales)
        / valeur_initiale
        * 100,
        "var": var,
        "es": es,
        "proba_perte": float((valeurs_finales < valeur_initiale).mean()),
        "duree": duree,
    }


def calculer_regimes(
    donnees: DonneesSelection,
    fenetre: int,
) -> ResultatRegimes:
    """Orchestre la détection et l'analyse des régimes de marché.

    Étapes:
        1. Convertir en log-rendements le portefeuille indicateur.
        2. Calculer ses variables glissantes et ajuster KMeans.
        3. Construire le portrait des régimes.
        4. Comparer le risque absolu du lendemain entre régimes.

    Args:
        donnees: Données préparées pour la sélection courante.
        fenetre: Fenêtre glissante des variables de régime.

    Returns:
        Variables, labels, centres, portrait et tests statistiques.
    """
    log_rendements_ptf = np.log1p(donnees["rend_ptf"][PTF_REGIMES])
    variables = variables_regimes(log_rendements_ptf, fenetre)
    regimes, centres = regimes_kmeans(variables)
    lendemain = (log_rendements_ptf.shift(-1) * 100).reindex(regimes.index)
    return {
        "variables": variables,
        "regimes": regimes,
        "centres": centres,
        "portrait": tableau_regimes(
            regimes, log_rendements_ptf, donnees["rend"]
        ),
        "tests": comparer_regimes(lendemain.abs(), regimes),
    }


class ResultatDistribution(TypedDict):
    """Résultats calculés pour l'onglet de forme des distributions."""

    serie: str
    log_rendements: pd.Series
    qqplot: pd.DataFrame
    tableau: pd.DataFrame


def calculer_distribution(
    donnees: DonneesSelection,
    serie: str | None,
) -> ResultatDistribution:
    """Décrit la forme des distributions de rendements de la sélection.

    Principe:
        Les indices choisis et les trois portefeuilles sont réunis. Pour chaque
        série, on mesure la forme (asymétrie, kurtosis, jours extrêmes) et on
        teste la normalité avec Jarque-Bera ; la série choisie est détaillée.

    Étapes:
        1. Réunir indices et portefeuilles en log-rendements.
        2. Remplacer une série absente de la sélection par le portefeuille
           indicateur.
        3. Calculer le tableau de forme et le test de Jarque-Bera.
        4. Préparer les points du QQ-plot de la série choisie.

    Args:
        donnees: Données préparées pour la sélection courante.
        serie: Indice ou portefeuille choisi dans le menu.

    Returns:
        Le nom de la série détaillée, ses log-rendements, son QQ-plot et le
        tableau complet (forme et Jarque-Bera) de toutes les séries.
    """
    log_rendements = np.log1p(
        pd.concat([donnees["rend"], donnees["rend_ptf"]], axis=1)
    )
    if serie not in log_rendements.columns:
        serie = PTF_REGIMES
    tableau = pd.concat(
        [tableau_forme(log_rendements), test_jarque_bera(log_rendements)],
        axis=1,
    )
    return {
        "serie": serie,
        "log_rendements": log_rendements[serie],
        "qqplot": quantiles_qqplot(log_rendements[serie]),
        "tableau": tableau,
    }


def euros_et_pourcentage(
    montant: float,
    valeur_initiale: float = VALEUR_INITIALE,
) -> str:
    """Formate un montant en euros accompagné de sa part du capital initial.

    Args:
        montant: Montant à présenter.
        valeur_initiale: Capital servant de dénominateur.

    Returns:
        Un texte tel que ``250 000 € (25.0 %)``.
    """
    return (
        f"{montant:,.0f} € ({montant / valeur_initiale * 100:.1f} %)".replace(
            ",", " "
        )
    )

