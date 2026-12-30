"""Tests du chargement et de la préparation des données."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from dashboard.config import ACTIFS
from dashboard.data_pipeline import builder
from dashboard.data_pipeline.builder import (
    generer_tous_les_csv,
    obtenir_ou_preparer_prix_eur,
)
from dashboard.data_pipeline.loader import charger_prix_eur
from dashboard.data_pipeline.loader import ecrire_csv_atomique
from dashboard.data_pipeline.preprocessing import remplacer_erreurs_fx


def _configurer_dossier_temporaire(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> dict[str, Path]:
    """Redirige tous les artefacts du builder vers un dossier de test."""
    chemins = {
        "PRIX_BRUTS_PATH": tmp_path / "prix_indices_bruts.csv",
        "FX_BRUTS_PATH": tmp_path / "taux_change_bruts.csv",
        "PRIX_EUR_PATH": tmp_path / "prix_eur.csv",
        "POIDS_PATH": tmp_path / "poids_portefeuilles.csv",
        "STATISTIQUES_PATH": tmp_path / "statistiques.csv",
        "VAR_PATH": tmp_path / "resultats_var.csv",
    }
    monkeypatch.setattr(builder, "DATA_DIR", tmp_path)
    for nom, chemin in chemins.items():
        monkeypatch.setattr(builder, nom, chemin)
    monkeypatch.setattr(builder, "FICHIERS_DONNEES", tuple(chemins.values()))
    return chemins


def _donnees_synthetiques() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Produit un historique stable de dix actifs sans accès réseau."""
    rng = np.random.default_rng(76)
    dates = pd.bdate_range("2020-01-01", periods=300)
    variations = rng.normal(0.0002, 0.01, size=(len(dates), len(ACTIFS)))
    prix_eur = pd.DataFrame(
        100 * np.exp(np.cumsum(variations, axis=0)),
        index=dates,
        columns=list(ACTIFS),
    )
    taux_change = pd.DataFrame(
        np.tile(np.linspace(1.1, 150.0, len(ACTIFS)), (len(dates), 1)),
        index=dates,
        columns=list(ACTIFS),
    )
    return prix_eur * taux_change, taux_change


def test_charger_prix_eur_depuis_un_autre_dossier(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Le chemin par défaut ne doit pas dépendre du dossier courant."""
    monkeypatch.chdir(tmp_path)
    prix = charger_prix_eur()
    assert prix.shape == (2897, 10)
    assert prix.index.is_monotonic_increasing


def test_remplacer_erreurs_fx_refuse_un_scenario_inconnu() -> None:
    """Un scénario de nettoyage invalide doit produire une erreur explicite."""
    fx = pd.DataFrame({"A": [1.0, 2.0]})
    erreurs = pd.DataFrame({"A": [False, True]})
    with pytest.raises(ValueError, match="Scénario inconnu"):
        remplacer_erreurs_fx(fx, erreurs, fx, "X")


def test_pipeline_minimal_reconstruit_un_dossier_absent(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Un premier lancement doit construire les prix sans réseau réel."""
    chemins = _configurer_dossier_temporaire(tmp_path, monkeypatch)
    prix_bruts, taux_change = _donnees_synthetiques()

    def fausse_source(
        *_args: object,
        **_kwargs: object,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Simule le téléchargement et son cache brut."""
        ecrire_csv_atomique(prix_bruts, chemins["PRIX_BRUTS_PATH"])
        ecrire_csv_atomique(taux_change, chemins["FX_BRUTS_PATH"])
        return prix_bruts, taux_change

    monkeypatch.setattr(builder, "charger_donnees_brutes", fausse_source)
    prix_eur = obtenir_ou_preparer_prix_eur()

    assert prix_eur.shape == (300, 10)
    assert chemins["PRIX_EUR_PATH"].is_file()
    assert chemins["PRIX_BRUTS_PATH"].is_file()
    assert chemins["FX_BRUTS_PATH"].is_file()


def test_pipeline_complet_produit_les_six_csv(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """La commande complète doit produire caches et résultats analytiques."""
    chemins = _configurer_dossier_temporaire(tmp_path, monkeypatch)
    prix_bruts, taux_change = _donnees_synthetiques()

    def fausse_source(
        *_args: object,
        **_kwargs: object,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Simule une source distante déterministe pour le test complet."""
        ecrire_csv_atomique(prix_bruts, chemins["PRIX_BRUTS_PATH"])
        ecrire_csv_atomique(taux_change, chemins["FX_BRUTS_PATH"])
        return prix_bruts, taux_change

    monkeypatch.setattr(builder, "charger_donnees_brutes", fausse_source)
    rapport = generer_tous_les_csv(n_scenarios=20)

    assert all(chemin.is_file() for chemin in chemins.values())
    assert len(rapport.fichiers) == 6
    resultats_var = pd.read_csv(chemins["VAR_PATH"])
    assert len(resultats_var) == 6

