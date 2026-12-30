# Risque d'un portefeuille Asie-Pacifique, vu par un investisseur européen

**La question :** un investisseur européen place son argent sur dix indices boursiers d'Asie-Pacifique. Combien peut-il perdre en un an, en euros ?

**Ce que fait le projet :**
- nettoie les prix et les taux de change, aligne les calendriers des dix marchés et convertit tout en euros ;
- compare trois façons de répartir l'argent : poids égaux, inverse de la volatilité, Markowitz ;
- simule un an de marché un grand nombre de fois (Monte-Carlo) pour estimer la perte possible (VaR et Expected Shortfall à 99,5 %) ;
- repère trois régimes de marché : hausse calme, baisse et crise ;
- présente le tout dans un tableau de bord interactif (Dash).

**Ce qu'on retient :** en période de crise, la volatilité est environ multipliée par quatre et les marchés baissent ensemble. La diversification protège donc moins au pire moment. Le régime du jour annonce le risque du lendemain, mais pas sa direction.

**Outils :** Python, Pandas, SciPy, Scikit-learn, Dash, Plotly, pytest.

**Auteurs :** Eugène KEUMANG TCHATAT, Mathieu Leonel MBA, Jean Marie Vianney MEDEGOUN. L'usage de l'IA est décrit dans [DECLARATION_IA.md](DECLARATION_IA.md).

---

Le projet contient deux moyens d'exécution :

1. le notebook d'analyse `notebooks/notebook_final.ipynb` ;
2. le dashboard interactif fourni par le paquet Python `dashboard`.

## 1. Installation commune

### Prérequis

- Python 3.13 ;
- une connexion internet lors du premier téléchargement des données ;
- Cmd pour utiliser les commandes Windows présentées ci-dessous.

Depuis la racine du projet :

```CMD
py -3.13 -m venv .venv
.venv\Scripts\Activate
python -m pip install -r requirements.txt
python -m pip install -e .
```

La dernière commande installe le paquet `dashboard` en mode éditable. Les sources restent dans `src/dashboard/` et les modifications sont immédiatement prises en compte.

Pour vérifier l'environnement :

```CMD
python --version
python -m pip check
```

## 2. Exécuter le notebook

### Exécution interactive avec JupyterLab

Depuis la racine du projet, après activation de l'environnement virtuel :

```CMD
.venv\Scripts\python.exe -m jupyter lab notebooks\notebook_final.ipynb
```

Dans JupyterLab :

1. ouvrir `notebook_final.ipynb` si le fichier n'est pas déjà affiché ;
2. sélectionner le noyau Python de `.venv` ;
3. utiliser le menu `Run`, puis `Run All Cells` ;
4. attendre la fin des téléchargements, calculs et simulations.

Le notebook utilise ou reconstruit les fichiers du dossier `data/`. Lors du premier lancement, le téléchargement Yahoo Finance nécessite une connexion internet.

### Exécution complète sans interface

La commande suivante exécute toutes les cellules et conserve le résultat dans un nouveau notebook. Le fichier source n'est pas écrasé.

```CMD
python -m jupyter notebook notebooks/notebook_final.ipynb
```

Le fichier exécuté est créé dans `notebooks/notebook_final_execute.ipynb`.

## 3. Exécuter le dashboard

Depuis la racine du projet, après activation de l'environnement virtuel :


```CMD
python -m dashboard
```

Ouvrir ensuite l'adresse <http://127.0.0.1:8050> dans un navigateur.

Le chemin de `data/prix_eur.csv` est résolu depuis la racine du projet : la commande peut donc être exécutée depuis un autre dossier après installation du paquet.

Si `data/prix_eur.csv` est absent ou invalide, le premier lancement crée le
dossier, télécharge les indices et taux de change depuis Yahoo Finance, nettoie
les taux, aligne les calendriers et reconstruit automatiquement les prix en
euros. Les deux CSV bruts sont conservés comme cache pour les lancements suivants. Si le téléchargement échoue, le dashboard affiche une page de diagnostic avec la commande à relancer.

### Préparer les données manuellement

Pour préparer uniquement les données indispensables au dashboard :

```CMD
python -m dashboard.data_pipeline --minimal
```

Pour produire les six CSV du projet, y compris les poids, statistiques et
simulations VaR/ES :

```CMD
python -m dashboard.data_pipeline
```

Options utiles :

```CMD
# Tout reconstruire, même si les fichiers existent
python -m dashboard.data_pipeline --force

# Réduire le nombre de scénarios, par exemple pour un contrôle rapide
python -m dashboard.data_pipeline --force --scenarios 10000
```

## 4. Exécuter les tests

```CMD
python -m pytest
```

Les tests couvrent le chargement et la reconstruction des données, les allocations, la valorisation, les mesures de risque, la simulation déterministe, les régimes et la création de l'application.

## 5. Organisation du projet

```text
src/dashboard/
├── analytics/       # calculs financiers purs
├── callbacks/       # réactions aux contrôles Dash
├── data_pipeline/   # chargement et préparation des données
├── services/        # orchestration des cas d'usage
├── ui/              # layout, composants et figures Plotly
├── app.py            # fabrique create_app()
├── config.py         # chemins et paramètres partagés
└── __main__.py       # lancement avec python -m dashboard
```

Les dépendances suivent le sens `config → data/analytics → services → UI/callbacks → app`. Les calculs financiers ne dépendent ni de Dash ni de Plotly.

## 6. Fichiers de données

Le dossier `data/` contient :

- `prix_indices_bruts.csv`, avec les indices en devises locales ;
- `taux_change_bruts.csv`, avec les taux de change téléchargés ;
- `prix_eur.csv`, avec les prix nettoyés, alignés et convertis en euros ;
- `poids_portefeuilles.csv`, avec les trois allocations ;
- `statistiques.csv`, avec les indicateurs historiques ;
- `resultats_var.csv`, avec les résultats des simulations VaR et ES.
