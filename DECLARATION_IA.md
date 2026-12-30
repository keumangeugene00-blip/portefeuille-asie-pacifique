# Déclaration d'utilisation de l'IA

**Groupe 7** : Eugène KEUMANG TCHATAT, Mathieu Leonel MBA, Jean Marie Vianney MEDEGOUN.

Assistant utilisé : Claude (Anthropic).

## 1. Pour quoi avons-nous utilisé l'IA ?

**Compréhension et recherche**

- Recherche documentaire sur les notions financières du projet.
- Explication des modèles, des formules et des notions mathématiques utilisés.
- Analyse des jours fériés propres à chaque marché, les indices n'étant pas fermés aux mêmes dates.

**Code**

- Génération de la première version du tableau de bord.
- Identification et correction de bugs.
- Optimisation des fonctions de calcul et des algorithmes.
- Restructuration du code.
- Intégration dans le code des remarques et suggestions des membres du groupe.
- Génération des tests unitaires qui vérifient les résultats des fonctions.

**Relecture**

- Contrôle de la cohérence entre les différentes parties du notebook.
- Relecture de la documentation, mise en forme et correction des coquilles.

## 2. Qu'est-ce qui était faux ou inadapté ?

**Exemple 1 : un tableau de bord sous la mauvaise forme.**
Nous avions demandé une première version minimale d'un projet Dash. L'IA a produit à la place un notebook contenant plusieurs blocs de code Dash, assemblés et lancés par une fonction. Cela ne correspondait pas à ce que nous attendions : un projet Dash structuré, lancé comme une application.

**Exemple 2 : une source de taux de change inadaptée.**
Pour corriger les taux de change de Yahoo Finance, l'IA a proposé de les remplacer par les taux de référence de la BCE. Or ces taux sont fixés vers 14 h 15 (heure de Paris), alors que nos marchés asiatiques ferment vers 10 h : les deux données ne correspondent pas au même moment de la journée. De plus, certaines journées n'avaient pas de taux BCE. Cette proposition ne résolvait donc pas le problème.

**Exemple 3 : des commentaires reformulés en contradiction avec les résultats.**
Certains commentaires reformulés avec l'IA ne correspondaient pas aux sorties du notebook : graine aléatoire 42 citée alors que le code utilise 76, rapport décrit comme « plus de trois fois » alors qu'il est proche de quatre, chiffres de pertes maximales erronés.

## 3. Comment l'avons-nous vu et corrigé ?

| Problème | Comment nous l'avons vu | Correction |
|---|---|---|
| Tableau de bord livré sous forme de notebook | Lecture du code produit, comparée à notre demande | Le tableau de bord est organisé en package Python (`src/dashboard`), lancé avec `python -m dashboard` |
| Taux de change BCE | Comparaison des heures de fixation avec les heures de clôture de nos marchés, et constat de jours sans données | Nous avons conservé les taux Yahoo Finance. Un taux qui s'écarte de plus de 5 % de la médiane de ses voisins est considéré comme erroné et remplacé par la dernière valeur correcte |
| Reformulations de commentaires fausses dans le notebook | Relecture croisée du notebook par un membre du groupe, chiffre par chiffre | Commentaires réécrits à partir des sorties réelles |
