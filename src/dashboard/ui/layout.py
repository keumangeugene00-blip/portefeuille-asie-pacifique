"""Construction déclarative de la page et des six onglets du dashboard."""

import dash_ag_grid as dag
import dash_mantine_components as dmc
from dash import dcc, html
import pandas as pd

from dashboard.config import (
    ACTIFS,
    FENETRE_VOL,
    GROUPE,
    MEMBRES,
    NIVEAU_VAR,
    NOMS_REGIMES,
    N_SCENARIOS,
    PTF_REGIMES,
    REPARTITIONS,
    VALEUR_INITIALE,
)
from dashboard.ui.components import carte, graphe
from dashboard.ui.figures.common import figure_vide


def creer_reglages(prix_eur: pd.DataFrame) -> dmc.Paper:
    """Construit le panneau latéral des paramètres utilisateur.

    Args:
        prix_eur: Historique servant à initialiser les actifs et bornes de date.

    Returns:
        Le panneau Mantine contenant sélection, simulation et bouton d'action.
    """
    noms = list(prix_eur.columns)
    date_min = prix_eur.index[0]
    date_max = prix_eur.index[-1]
    return dmc.Paper(
        dmc.Stack(
            [
                dmc.Group(
                    [
                        dmc.Text("PARAMÈTRES", className="eyebrow"),
                        dmc.Badge(f"{len(noms)} marchés", variant="dot", color="teal"),
                    ],
                    justify="space-between",
                ),
                dmc.Title("Réglages", order=3),
                dmc.CheckboxGroup(
                    id="actifs",
                    label="Indices du portefeuille",
                    value=noms,
                    children=dmc.Stack(
                        [dmc.Checkbox(label=nom, value=nom) for nom in noms],
                        gap=4,
                    ),
                ),
                dmc.DatePickerInput(
                    id="periode",
                    label="Période",
                    type="range",
                    valueFormat="DD/MM/YYYY",
                    value=[str(date_min.date()), str(date_max.date())],
                    minDate=str(date_min.date()),
                    maxDate=str(date_max.date()),
                ),
                dmc.Select(
                    id="repartition",
                    label="Répartition",
                    data=list(REPARTITIONS),
                    value="Inverse vol.",
                    clearable=False,
                    allowDeselect=False,
                ),
                dmc.Divider(
                    label="Simulation à un an", labelPosition="center", mt="sm"
                ),
                dmc.Text("Méthode", size="sm", fw=500),
                dmc.SegmentedControl(
                    id="methode",
                    data=["Bootstrap", "Normale"],
                    value="Bootstrap",
                    fullWidth=True,
                ),
                dmc.NumberInput(
                    id="n-scenarios",
                    label="Nombre de scénarios",
                    value=N_SCENARIOS,
                    min=1_000,
                    max=500_000,
                    step=10_000,
                    thousandSeparator=" ",
                ),
                dmc.Select(
                    id="niveau",
                    label="Niveau de la VaR et de l'ES",
                    value=str(NIVEAU_VAR),
                    clearable=False,
                    allowDeselect=False,
                    data=[
                        {"label": "95 %", "value": "0.95"},
                        {"label": "99 %", "value": "0.99"},
                        {
                            "label": "99,5 % (Solvabilité II)",
                            "value": "0.995",
                        },
                    ],
                ),
                dmc.Button(
                    "Simuler",
                    id="simuler",
                    n_clicks=0,
                    fullWidth=True,
                    mt="sm",
                    color="teal",
                ),
            ],
            gap="sm",
        ),
        p="md",
        withBorder=True,
        className="settings-panel",
    )


def creer_onglet_evolution() -> dmc.TabsPanel:
    """Construit l'onglet des performances et valeurs historiques."""
    return dmc.TabsPanel(
        [
            dmc.SimpleGrid(
                cols={"base": 1, "sm": 2, "lg": 4},
                children=[
                    carte("Rendement annualisé", "carte-rendement"),
                    carte(
                        "Volatilité annualisée", "carte-volatilite", "orange"
                    ),
                    carte("Perte maximale", "carte-perte-max", "red"),
                    carte(
                        (
                            f"Valeur finale (départ : {VALEUR_INITIALE:,.0f} €)"
                        ).replace(",", " "),
                        "carte-valeur",
                        "teal",
                    ),
                ],
            ),
            graphe("fig-valeur"),
            graphe("fig-base100"),
        ],
        value="evolution",
        pt="md",
    )


def creer_onglet_risque() -> dmc.TabsPanel:
    """Construit l'onglet des mesures historiques de risque."""
    return dmc.TabsPanel(
        [
            graphe("fig-volatilite"),
            graphe("fig-drawdown"),
            graphe("fig-correlations"),
            graphe("fig-poids"),
        ],
        value="risque",
        pt="md",
    )


def creer_onglet_distribution() -> dmc.TabsPanel:
    """Construit l'onglet de forme des distributions et de test de normalité."""
    return dmc.TabsPanel(
        [
            dmc.Group(
                [
                    dmc.Text(
                        "Forme des rendements quotidiens comparée à la loi "
                        "normale, que suppose l'une des deux méthodes de "
                        "simulation.",
                        c="dimmed",
                    ),
                    dmc.Select(
                        id="serie-distribution",
                        label="Série détaillée",
                        data=[
                            {"group": "Portefeuilles", "items": list(REPARTITIONS)},
                            {"group": "Indices", "items": list(ACTIFS)},
                        ],
                        value=PTF_REGIMES,
                        clearable=False,
                        allowDeselect=False,
                        w=240,
                    ),
                ],
                justify="space-between",
                align="end",
            ),
            dmc.SimpleGrid(
                cols={"base": 1, "sm": 2, "lg": 4},
                mt="sm",
                children=[
                    carte("Asymétrie (0 si normale)", "carte-asymetrie"),
                    carte(
                        "Kurtosis en excès (0 si normale)",
                        "carte-kurtosis",
                        "orange",
                    ),
                    carte(
                        "Jours au-delà de 3 σ",
                        "carte-jours-extremes",
                        "red",
                    ),
                    carte(
                        "Jarque-Bera (H0 : loi normale)",
                        "carte-jarque-bera",
                        "grape",
                    ),
                ],
            ),
            # graphiques empilés : côte à côte dans une grille, deux graphiques
            # « responsive » se redimensionnent l'un l'autre en boucle
            graphe("fig-histogramme"),
            graphe("fig-qqplot"),
            dmc.Text(
                "Comment lire : si les rendements étaient normaux, l'histogramme "
                "suivrait la courbe en tirets et les points du QQ-plot resteraient "
                "sur la droite. Des points qui s'en écartent aux deux bouts "
                "signalent des queues épaisses : plus de jours extrêmes que ne le "
                "prévoit la loi normale.",
                c="dimmed",
                size="sm",
                mt="sm",
            ),
            dmc.Title(
                "Forme des distributions de toutes les séries", order=4, mt="md"
            ),
            dag.AgGrid(
                id="grille-distribution",
                rowData=[],
                columnDefs=[{"field": "Série", "pinned": "left"}]
                + [
                    {"field": colonne}
                    for colonne in [
                        "Asymétrie",
                        "Kurtosis en excès",
                        "Pire jour (%)",
                        "Meilleur jour (%)",
                        "Jours à plus de 3 σ",
                        "Attendus si normal",
                        "Statistique JB",
                        "p-value",
                        "Décision",
                    ]
                ],
                defaultColDef={
                    "sortable": True,
                    "resizable": True,
                    "flex": 1,
                    "wrapHeaderText": True,
                    "autoHeaderHeight": True,
                },
                style={"height": "480px"},
            ),
        ],
        value="distribution",
        pt="md",
    )


def creer_onglet_regimes() -> dmc.TabsPanel:
    """Construit l'onglet de classification des régimes de marché."""
    return dmc.TabsPanel(
        [
            dmc.Group(
                [
                    dmc.Text(
                        f"Régimes trouvés par KMeans sur le portefeuille {PTF_REGIMES} "
                        "des indices choisis (volatilité et rendement sur une "
                        "fenêtre glissante).",
                        c="dimmed",
                    ),
                    dmc.Stack(
                        [
                            dmc.Text(
                                "Fenêtre glissante (jours)", size="sm", fw=500
                            ),
                            dmc.SegmentedControl(
                                id="fenetre-regimes",
                                data=["10", "21", "63"],
                                value=str(FENETRE_VOL),
                            ),
                        ],
                        gap=2,
                    ),
                ],
                justify="space-between",
            ),
            dmc.SimpleGrid(
                cols={"base": 1, "sm": 2, "lg": 4},
                mt="sm",
                children=[
                    carte("Régime du dernier jour", "carte-regime-actuel"),
                    carte(
                        f"Jours en régime « {NOMS_REGIMES[-1]} »",
                        "carte-jours-crise",
                        "dark",
                    ),
                    carte(
                        f"Volatilité en régime « {NOMS_REGIMES[-1]} »",
                        "carte-vol-crise",
                        "orange",
                    ),
                    carte(
                        "Corrélation moyenne : "
                        f"{NOMS_REGIMES[0]} → {NOMS_REGIMES[-1]}",
                        "carte-corr-crise",
                        "grape",
                    ),
                ],
            ),
            graphe("fig-nuage"),
            graphe("fig-valeur-regimes"),
            dmc.Title("Portrait des régimes", order=4, mt="md"),
            dag.AgGrid(
                id="grille-regimes",
                rowData=[],
                columnDefs=[{"field": "Régime", "pinned": "left"}]
                + [
                    {"field": colonne}
                    for colonne in [
                        "Nombre de jours",
                        "Part des jours (%)",
                        "Nombre d'épisodes",
                        "Durée moyenne (jours)",
                        "Volatilité (%)",
                        "Rendement (%)",
                        "Corrélation moyenne",
                    ]
                ],
                defaultColDef={
                    "resizable": True,
                    "flex": 1,
                    "wrapHeaderText": True,
                    "autoHeaderHeight": True,
                },
                style={"height": "200px"},
            ),
            dmc.Title(
                "Le régime du jour annonce-t-il le risque du lendemain ?",
                order=4,
                mt="md",
            ),
            dmc.Text(
                "Tests sur la valeur absolue du rendement du lendemain. "
                "H0 : même loi (ou même moyenne) dans les trois régimes ; "
                "p-value < 5 % : H0 rejetée.",
                c="dimmed",
                size="sm",
            ),
            dag.AgGrid(
                id="grille-tests",
                rowData=[],
                columnDefs=[
                    {"field": colonne}
                    for colonne in ["Test", "Statistique", "p-value", "Décision"]
                ],
                defaultColDef={"resizable": True, "flex": 1},
                style={"height": "140px"},
            ),
        ],
        value="regimes",
        pt="md",
    )


def creer_onglet_simulation() -> dmc.TabsPanel:
    """Construit l'onglet de simulation et de risque prospectif."""
    return dmc.TabsPanel(
        [
            dmc.Text(
                "Choisissez la méthode, le nombre de scénarios et le niveau à "
                "gauche, puis cliquez sur « Simuler ».",
                c="dimmed",
            ),
            dmc.SimpleGrid(
                cols={"base": 1, "sm": 2, "lg": 4},
                mt="sm",
                children=[
                    carte("VaR", "carte-var", "red"),
                    carte("Expected Shortfall (ES)", "carte-es", "grape"),
                    carte("Probabilité de perte", "carte-proba", "orange"),
                    carte("Durée du calcul", "carte-duree", "gray"),
                ],
            ),
            dcc.Loading(
                graphe(
                    "fig-pertes",
                    figure_vide("Cliquez sur « Simuler »"),
                )
            ),
        ],
        value="simulation",
        pt="md",
    )


def creer_onglet_donnees() -> dmc.TabsPanel:
    """Construit l'onglet tabulaire des statistiques et poids."""
    return dmc.TabsPanel(
        [
            dmc.Text(
                "Statistiques de chaque indice et des trois portefeuilles sur "
                "la période choisie (cliquer sur un titre de colonne pour trier).",
                c="dimmed",
                mb="sm",
            ),
            dag.AgGrid(
                id="grille",
                rowData=[],
                columnDefs=[{"field": "Série", "pinned": "left"}]
                + [
                    {"field": colonne}
                    for colonne in [
                        "Rendement annualisé (%)",
                        "Volatilité annualisée (%)",
                        "Perte maximale (%)",
                        "Poids (%)",
                    ]
                ],
                defaultColDef={
                    "sortable": True,
                    "filter": True,
                    "resizable": True,
                    "flex": 1,
                },
                style={"height": "520px"},
            ),
        ],
        value="donnees",
        pt="md",
    )


def creer_onglets() -> dmc.Tabs:
    """Assemble la navigation et les six panneaux fonctionnels."""
    return dmc.Tabs(
        [
            dmc.TabsList(
                [
                    dmc.TabsTab("Évolution", value="evolution"),
                    dmc.TabsTab("Risque historique", value="risque"),
                    dmc.TabsTab("Distribution", value="distribution"),
                    dmc.TabsTab("Régimes", value="regimes"),
                    dmc.TabsTab("Simulation", value="simulation"),
                    dmc.TabsTab("Données", value="donnees"),
                ],
                className="tabs-list",
            ),
            creer_onglet_evolution(),
            creer_onglet_risque(),
            creer_onglet_distribution(),
            creer_onglet_regimes(),
            creer_onglet_simulation(),
            creer_onglet_donnees(),
        ],
        value="evolution",
    )


def creer_bandeau_equipe() -> dmc.Group:
    """Construit la ligne qui affiche le numéro du groupe et ses membres."""
    return dmc.Group(
        [
            dmc.Badge(GROUPE, color="teal", variant="filled", size="lg"),
            dmc.Text(" · ".join(MEMBRES), size="sm", fw=600),
        ],
        gap="sm",
        mb="xs",
    )


def build_layout(prix_eur: pd.DataFrame) -> dmc.MantineProvider:
    """Construit la page complète à partir des données disponibles.

    Args:
        prix_eur: Prix chargés au démarrage de l'application.

    Returns:
        L'arbre de composants assigné à ``app.layout``.
    """
    date_min = prix_eur.index[0].strftime("%d/%m/%Y")
    date_max = prix_eur.index[-1].strftime("%d/%m/%Y")
    return dmc.MantineProvider(
        dmc.Container(
            [
                html.Header(
                    [
                        creer_bandeau_equipe(),
                        dmc.Text("ANALYSE MULTI-MARCHÉS", className="eyebrow"),
                        dmc.Title(
                            "Portefeuille Asie-Pacifique en euros",
                            order=1,
                            className="page-title",
                        ),
                        dmc.Group(
                            [
                                dmc.Text(
                                    "Évolution, risque historique et simulation "
                                    "de trois stratégies d'allocation.",
                                    c="dimmed",
                                    className="page-subtitle",
                                ),
                                dmc.Badge(
                                    f"{date_min} — {date_max}",
                                    variant="light",
                                    color="gray",
                                    size="lg",
                                ),
                            ],
                            justify="space-between",
                            align="end",
                        ),
                    ],
                    className="dashboard-header",
                ),
                dmc.Text(id="message", c="red", fw=700, mt="xs"),
                dmc.Grid(
                    [
                        dmc.GridCol(
                            creer_reglages(prix_eur),
                            span={"base": 12, "md": 3},
                        ),
                        dmc.GridCol(
                            creer_onglets(),
                            span={"base": 12, "md": 9},
                        ),
                    ],
                    mt="md",
                ),
            ],
            fluid=True,
            py="lg",
            className="dashboard-shell",
        )
    )


def build_data_error_layout(message: str) -> dmc.MantineProvider:
    """Construit une page de diagnostic lorsque les données sont indisponibles.

    Args:
        message: Explication produite par le pipeline de données.

    Returns:
        Une page autonome indiquant comment relancer la préparation.
    """
    return dmc.MantineProvider(
        dmc.Container(
            [
                creer_bandeau_equipe(),
                dmc.Text("DONNÉES INDISPONIBLES", className="eyebrow"),
                dmc.Title(
                    "Le dashboard n'a pas pu préparer les données",
                    order=1,
                    className="page-title",
                ),
                dmc.Alert(
                    message,
                    title="Préparation interrompue",
                    color="red",
                    variant="light",
                    mt="lg",
                ),
                dmc.Text(
                    "Vérifiez la connexion internet, puis exécutez la commande :",
                    mt="lg",
                ),
                html.Pre(
                    "python -m dashboard.data_pipeline --minimal",
                    className="diagnostic-command",
                ),
                dmc.Text(
                    "Pour reconstruire également les poids, statistiques et "
                    "résultats VaR :",
                    c="dimmed",
                    mt="md",
                ),
                html.Pre(
                    "python -m dashboard.data_pipeline --force",
                    className="diagnostic-command",
                ),
            ],
            size="md",
            py="xl",
            className="dashboard-shell",
        )
    )

