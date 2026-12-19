# TP05 — Explorer les plateformes AutoML et Low-code

## Questions du compte rendu

### Question 1

**Dans Orange, le kNN obtient 0,904 d'exactitude (CA) mais 0,478 de F1. Expliquez cet écart, puis pourquoi la normalisation le fait passer à 0,780.**

L'exactitude, également appelée Classification Accuracy (CA), représente la proportion totale de prédictions correctes.

Cependant, dans notre problème de détection de fraude, les transactions frauduleuses sont minoritaires.

Un modèle peut donc obtenir une exactitude élevée en prédisant correctement la majorité des transactions normales, tout en détectant mal les transactions frauduleuses.

Le F1-score est la moyenne harmonique de la précision et du rappel. Lorsqu'il est calculé pour la classe positive, il permet de mieux évaluer la capacité du modèle à détecter les fraudes.

Les résultats de référence de l'énoncé sont :

| Configuration | Exactitude | F1-score |
| --- | ---: | ---: |
| kNN avant normalisation | 0.904 | 0.478 |
| kNN après normalisation | Non précisée | 0.780 |

L'algorithme kNN repose sur le calcul des distances entre les observations.

Avant la normalisation, la variable `montant` peut dominer les calculs de distance, car ses valeurs sont beaucoup plus grandes que celles des autres variables.

La normalisation permet de placer les variables sur des échelles comparables et de réduire cette domination.

Le modèle peut ainsi mieux utiliser les différentes caractéristiques des transactions.

Le F1-score augmente de 0.302, soit 30.2 points de pourcentage.

Cette amélioration montre l'importance du prétraitement des données pour les algorithmes fondés sur les distances.

### Question 2

**Sans Replicable training, le F1 de la forêt aléatoire change d'une exécution à l'autre. Pourquoi est-ce un problème en MLOps ? Citez le réglage équivalent dans KNIME et dans scikit-learn / FLAML.**

La forêt aléatoire utilise des mécanismes aléatoires lors de l'entraînement, notamment pour sélectionner les observations et les variables utilisées dans les arbres.

Sans graine aléatoire fixe, plusieurs entraînements réalisés avec les mêmes données et les mêmes hyperparamètres peuvent produire des résultats différents.

Cela représente un problème en MLOps, car il devient difficile de :

- Reproduire exactement les expérimentations.
- Comparer objectivement les configurations.
- Identifier la cause d'une variation des performances.
- Auditer les modèles.
- Valider une nouvelle version avant son déploiement.

Les réglages équivalents sont :

| Outil | Réglage |
| --- | --- |
| Orange | Replicable training |
| KNIME | Fixation de la graine aléatoire dans les noeuds concernés |
| Scikit-learn | random_state=42 |
| FLAML | seed=42 |

Il faut également fixer les graines utilisées pour le découpage des données.

La fixation des graines améliore la reproductibilité, mais elle doit être accompagnée du versionnement des données, du code et des dépendances.

### Question 3

**Matrice du Gradient Boosting (Orange) : 29 fraudes manquées, 15 fausses alertes. Laquelle de ces erreurs coûte le plus cher à une banque ? Quel réglage permettrait de déplacer l'équilibre ?**

Les deux types d'erreurs sont :

| Type d'erreur | Nombre | Conséquence |
| --- | ---: | --- |
| Faux négatifs | 29 | Transactions frauduleuses non détectées |
| Faux positifs | 15 | Transactions légitimes signalées comme frauduleuses |

Dans de nombreux contextes bancaires, les faux négatifs peuvent coûter plus cher, car une fraude non détectée peut provoquer une perte financière directe.

Cependant, les faux positifs ont également un coût : blocage de transactions légitimes, insatisfaction des clients et augmentation du nombre de vérifications manuelles.

Le coût réel dépend notamment du montant des transactions et des procédures de la banque.

Pour réduire les faux négatifs, il est possible de diminuer le seuil de décision de classification.

Par exemple, passer d'un seuil de 0.50 à un seuil de 0.35 rend le modèle plus sensible aux transactions suspectes.

Cela peut augmenter le rappel, mais également le nombre de fausses alertes.

Le seuil optimal doit être sélectionné à partir des données de validation, en étudiant notamment :

- La précision.
- Le rappel.
- Le F1-score.
- La matrice de confusion.
- Le coût métier des erreurs.

Il est également possible d'ajuster le poids des classes pendant l'entraînement.

### Question 4

**Pourquoi KNIME exige-t-il le noeud Number to String ? Quel est le geste équivalent dans Orange, et que se passe-t-il si on l'oublie ?**

Dans notre dataset, la variable cible `fraude` est initialement représentée par les valeurs numériques 0 et 1.

Cependant, ces valeurs représentent des catégories :

- 0 : transaction normale.
- 1 : transaction frauduleuse.

Dans KNIME, les noeuds de classification utilisés dans ce TP nécessitent une variable cible catégorielle compatible.

Le noeud `Number to String` permet de convertir les valeurs numériques de la variable `fraude` en catégories textuelles.

Dans Orange, le geste équivalent consiste à utiliser le widget `Edit Domain` pour définir la variable `fraude` comme catégorielle, puis à vérifier qu'elle est définie comme cible.

| Outil | Opération |
| --- | --- |
| KNIME | Number to String sur la colonne fraude |
| Orange | Edit Domain : type catégoriel et définition de la cible |
| Scikit-learn | Utilisation d'un classificateur avec les étiquettes 0 et 1 |

Si cette conversion est oubliée dans Orange ou KNIME, la variable peut être interprétée comme une valeur continue.

Certains algorithmes de classification deviennent alors indisponibles ou incompatibles avec la cible.

Le problème pourrait également être traité par erreur comme une régression.

Cette étape permet donc de garantir que le workflow réalise bien une classification binaire.

### Question 5

**Comparez le composant AutoML de KNIME et FLAML : qu'est-ce qui est automatisé, qu'est-ce qui reste à votre charge, et quelle trace de la recherche chacun laisse-t-il ?**

Le composant AutoML de KNIME et FLAML permettent d'automatiser la recherche d'un modèle performant.

| Critère | KNIME AutoML | FLAML |
| --- | --- | --- |
| Interface | Graphique, basée sur des noeuds | Code Python |
| Sélection des algorithmes | Automatique parmi les algorithmes autorisés | Automatique parmi les estimateurs configurés |
| Optimisation des hyperparamètres | Automatique | Automatique |
| Critère de recherche | Métrique sélectionnée | Métrique définie dans la configuration |
| Budget de recherche | Configuration du composant | time_budget |
| Résultats | Vue comparative des modèles | Meilleure configuration, scores et journal |
| Export | Workflow KNIME | Modèle Python ou MLflow |
| Traçabilité | Workflow et résultats du composant | Fichier de log et expérimentations MLflow si configurées |

Ces outils automatisent principalement :

- La comparaison de plusieurs algorithmes.
- La recherche des hyperparamètres.
- L'évaluation des configurations.
- La sélection d'un modèle performant.

Cependant, certaines tâches restent à la charge du Data Scientist :

- Définir le problème métier.
- Préparer et nettoyer les données.
- Sélectionner la variable cible.
- Choisir une métrique adaptée.
- Éviter les fuites de données.
- Valider les résultats.
- Contrôler l'équité et l'explicabilité.
- Organiser le déploiement en production.

KNIME conserve le workflow graphique, ses configurations et les résultats de sa recherche.

FLAML fournit les meilleures configurations et peut conserver l'historique de recherche dans `reports/flaml.log`.

L'intégration de FLAML avec MLflow permet de compléter cette traçabilité en enregistrant les expérimentations, les métriques et les modèles.

### Question 6

**Comment versionneriez-vous fraude-tp5.ows, tp5-fraude.knwf et fraude-gb.pkcls (TP 4 et 4 bis) ? Que manque-t-il à Orange et à KNIME Analytics Platform pour servir le modèle en production ?**

Les fichiers produits par les plateformes Low-code doivent également être versionnés.

| Fichier | Description | Versionnement recommandé |
| --- | --- | --- |
| workflows/fraude-tp5.ows | Workflow Orange | Git |
| tp5-fraude.knwf | Workflow KNIME exporté | Git si sa taille est raisonnable, sinon DVC |
| models/fraude-gb.pkcls | Modèle Orange sérialisé | DVC |

Les fichiers de workflow doivent être associés à la version du dataset utilisé, aux paramètres et aux versions des outils.

Un modèle sérialisé volumineux peut être suivi avec DVC, tandis que son fichier de métadonnées est enregistré dans Git.

En complément, MLflow peut conserver les métriques et les artefacts associés aux différentes expérimentations.

Orange permet de construire, entraîner et exporter des modèles, mais il ne fournit pas dans ce TP un service de production complet.

Pour déployer un modèle Orange, il faut notamment :

- Charger le modèle exporté depuis Python.
- Créer une API d'inférence.
- Valider les données d'entrée.
- Sécuriser les requêtes.
- Surveiller les performances.

KNIME Analytics Platform permet de construire et d'exécuter localement des workflows.

Pour exposer et administrer les workflows sous forme de services de production gérés, KNIME propose notamment KNIME Business Hub.

Une infrastructure complémentaire peut également être développée pour industrialiser l'exécution des workflows.

Les plateformes Low-code simplifient donc la conception des modèles, mais la mise en production nécessite une couche supplémentaire de déploiement, de sécurité et de supervision.

### Question 7

**Le réglage manuel (0,8669) et FLAML (0,8636) battent Orange et KNIME sur ce jeu. Cela remet-il en cause l'intérêt du Low-code ? Pour quel public et quel usage le recommanderiez-vous ?**

Non, ces résultats ne remettent pas en cause l'intérêt des plateformes Low-code.

Les scores de référence indiqués dans l'énoncé sont :

| Approche | F1-score de référence |
| --- | ---: |
| Réglage manuel | 0.8669 |
| FLAML | 0.8636 |
| Orange - Gradient Boosting | 0.837 |
| KNIME | Selon le modèle sélectionné |

Le réglage manuel et FLAML offrent davantage de possibilités de personnalisation et d'intégration avec des outils MLOps.

Cependant, les performances ne constituent pas le seul critère de sélection.

De plus, l'énoncé précise que les protocoles de découpage ne sont pas strictement identiques entre FLAML, Orange et KNIME.

Il faut donc éviter de conclure définitivement à la supériorité d'un outil sans utiliser les mêmes partitions et le même protocole d'évaluation.

Le Low-code présente plusieurs avantages :

- Rapidité de prototypage.
- Accessibilité pour les utilisateurs non programmeurs.
- Visualisation claire des workflows.
- Facilité d'apprentissage.
- Réduction du temps de développement.
- Expérimentation rapide de plusieurs algorithmes.

| Public | Approche recommandée | Utilisation |
| --- | --- | --- |
| Étudiants débutants | Orange | Apprentissage des concepts de Machine Learning |
| Analystes métier | Orange ou KNIME | Exploration et prototypage |
| Data Analysts | KNIME | Préparation et automatisation des workflows |
| Data Scientists | FLAML | Recherche automatisée et personnalisable |
| ML Engineers | Python, FLAML et MLflow | Industrialisation et déploiement |

Le Low-code est donc particulièrement adapté à l'apprentissage, à l'exploration des données et à la validation rapide d'une idée.

Pour les systèmes de production complexes, les approches fondées sur Python et les outils MLOps offrent généralement davantage de contrôle et de flexibilité.

## Conclusion

Ce TP montre que les plateformes AutoML et Low-code permettent d'accélérer la création et la comparaison des modèles de Machine Learning.

Orange facilite l'apprentissage et le prototypage, KNIME permet de construire des workflows graphiques et FLAML automatise la recherche de modèles performants avec Python.

Le choix d'un outil dépend non seulement du F1-score, mais également de la reproductibilité, du coût, de l'explicabilité, du temps de développement et des contraintes de déploiement.

Les résultats numériques cités comme références proviennent de l'énoncé du professeur et doivent être distingués des résultats mesurés localement.
