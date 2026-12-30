"""Configuration centralisée du projet.

Ce module ne réalise aucun calcul et n'a aucun effet de bord. Il rassemble les
chemins, paramètres financiers et choix visuels partagés par l'application.
"""

from pathlib import Path


# Équipe affichée dans l'en-tête de chaque page (ordre alphabétique des noms).
GROUPE = "Groupe 7"
MEMBRES = (
    "Eugène KEUMANG TCHATAT",
    "Mathieu Leonel MBA",
    "Jean Marie Vianney MEDEGOUN",
)

# Chemins du projet. Ils restent valides quel que soit le dossier courant.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
PRIX_BRUTS_PATH = DATA_DIR / "prix_indices_bruts.csv"
FX_BRUTS_PATH = DATA_DIR / "taux_change_bruts.csv"
PRIX_EUR_PATH = DATA_DIR / "prix_eur.csv"
POIDS_PATH = DATA_DIR / "poids_portefeuilles.csv"
STATISTIQUES_PATH = DATA_DIR / "statistiques.csv"
VAR_PATH = DATA_DIR / "resultats_var.csv"

# Période et règles de préparation des données.
DEBUT = "2015-01-01"
FIN = "2026-10-31"
FENETRE_MEDIANE = 11
SEUIL_ERREUR_FX = 0.05
SCENARIO_FX = "A"
SEUIL_OUVERTS = 8
LIMITE_REPORT = 10

# Actifs : symbole de l'indice, devise locale et symbole du taux EUR/devise.
ACTIFS = {
    "Nikkei225": {"indice": "^N225", "devise": "JPY", "fx": "EURJPY=X"},
    "HangSeng": {"indice": "^HSI", "devise": "HKD", "fx": "EURHKD=X"},
    "SSE": {"indice": "000001.SS", "devise": "CNY", "fx": "EURCNY=X"},
    "KOSPI": {"indice": "^KS11", "devise": "KRW", "fx": "EURKRW=X"},
    "TAIEX": {"indice": "^TWII", "devise": "TWD", "fx": "EURTWD=X"},
    "ASX200": {"indice": "^AXJO", "devise": "AUD", "fx": "EURAUD=X"},
    "NZX50": {"indice": "^NZ50", "devise": "NZD", "fx": "EURNZD=X"},
    "Sensex": {"indice": "^BSESN", "devise": "INR", "fx": "EURINR=X"},
    "StraitsTimes": {"indice": "^STI", "devise": "SGD", "fx": "EURSGD=X"},
    "Jakarta": {"indice": "^JKSE", "devise": "IDR", "fx": "EURIDR=X"},
}

# Paramètres financiers.
JOURS_AN = 252
FENETRE_VOL = 21
FENETRES_COMPARAISON = (21, 63, 252)
VALEUR_INITIALE = 1_000_000
REPARTITIONS = ("Poids égaux", "Inverse vol.", "Markowitz")

CRISES = {
    "Krach chinois": "2015-06-12",
    "Covid-19": "2020-02-20",
    "Inflation, hausse des taux": "2022-01-03",
    "Yen (carry trade)": "2024-08-01",
    "Droits de douane US": "2025-04-02",
}

# Simulation à un an.
HORIZON = 252
N_SCENARIOS = 100_000
NIVEAU_VAR = 0.995
GRAINE = 76

# Régimes de marché et tests statistiques.
PTF_REGIMES = "Poids égaux"
NOMS_REGIMES = ("Hausse calme", "Baisse", "Crise")
K_TESTES = tuple(range(2, 7))
SEUIL_TEST = 0.05

# Présentation Plotly. Palette colorblind de Seaborn, figée pour éviter un
# effet de bord et une dépendance de style au démarrage du dashboard.
COULEURS = (
    "#0173b2",
    "#de8f05",
    "#029e73",
    "#d55e00",
    "#cc78bc",
    "#ca9161",
    "#fbafe4",
    "#949494",
    "#ece133",
    "#56b4e9",
)
MARQUEURS = (
    "circle",
    "square",
    "triangle-up",
    "diamond",
    "triangle-down",
    "cross",
    "x",
    "star",
    "pentagon",
    "hexagon",
)
HACHURES = ("", "/", "x")
COULEURS_REGIMES = ("#0173b2", "#de8f05", "#111827")
MARQUEURS_REGIMES = ("circle", "square", "x")
STYLE_PLOTLY = {
    "modele": "plotly_white",
    "hauteur": 450,
    "epaisseur": 2.5,
    "epaisseur_choisie": 4.5,
    "taille_marqueur": 8,
    "nb_marqueurs": 15,
    "couleur_crise": "dimgray",
}

