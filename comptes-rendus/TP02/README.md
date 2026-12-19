# TP02 — Construire un pipeline MLOps simple

## Questions du compte rendu

### Question 1

**Pourquoi l'étape d'entraînement ne doit-elle jamais refaire elle-même le découpage train / test ?**

Le découpage des données doit être réalisé dans une étape de préparation indépendante afin de garantir que toutes les expérimentations utilisent les mêmes données d'entraînement et de test.

Si chaque entraînement effectue un nouveau découpage, les modèles risquent d'être évalués sur des observations différentes. Leurs performances ne seraient alors plus directement comparables.

La séparation des étapes permet également de limiter les risques de fuite de données, de faciliter la reproductibilité et d'éviter de répéter inutilement la préparation.

Dans notre pipeline, les données préparées sont utilisées par l'étape d'entraînement sans effectuer un nouveau découpage.

### Question 2

**Quel intérêt y a-t-il à structurer les exécutions en parent et enfants plutôt qu'en une seule ?**

Les exécutions imbriquées permettent d'organiser le suivi du pipeline dans MLflow.

L'exécution parent représente l'exécution globale du pipeline, tandis que les exécutions enfants représentent ses différentes étapes, comme la préparation, l'entraînement et l'évaluation.

Cette organisation permet :

- De visualiser les différentes étapes du pipeline.
- De retrouver les paramètres et les métriques propres à chaque étape.
- D'identifier plus rapidement l'origine d'une erreur.
- De comparer plusieurs exécutions complètes du pipeline.
- D'améliorer la traçabilité des expérimentations.

Une exécution unique mélangerait toutes ces informations et rendrait leur analyse moins claire.

### Question 3

**Le seuil de validation est fixé à 0,82. Comment le choisiriez-vous dans un vrai projet ?**

Dans un projet réel, le seuil de validation doit être défini en fonction des besoins métier, des performances d'un modèle de référence et des conséquences des erreurs de prédiction.

Dans le contexte de la détection de fraude, il faut prendre en compte :

- Le coût des transactions frauduleuses non détectées.
- Le coût des fausses alertes.
- La précision et le rappel du modèle.
- Le F1-score obtenu par un modèle de référence.
- Les exigences opérationnelles de l'entreprise.

Le seuil doit être déterminé à partir des données de validation, puis fixé avant l'évaluation finale sur le jeu de test.

Un modèle ne doit être accepté que s'il respecte les critères définis.

Le seuil de 0.82 est donc un critère pédagogique de validation du F1-score, et non un seuil universel ni un seuil de probabilité de classification.

### Question 4

**Que se passe-t-il si deux étudiants lancent le pipeline avec des params.yaml différents sans le versionner ?**

Les deux étudiants peuvent obtenir des modèles et des performances différents sans pouvoir identifier précisément l'origine des différences.

Le fichier `params.yaml` contient les paramètres utilisés par le pipeline, notamment les hyperparamètres du modèle et les paramètres de préparation des données.

Sans versionnement, il devient difficile de :

- Reproduire une expérimentation.
- Retrouver les paramètres utilisés précédemment.
- Comparer correctement les résultats.
- Identifier les modifications responsables d'une variation des performances.

La solution consiste à versionner `params.yaml` avec Git et à journaliser les paramètres utilisés dans MLflow à chaque exécution.

Cette pratique garantit une meilleure traçabilité des configurations.

### Question 5

**Quelle étape du pipeline serait la plus coûteuse sur un vrai jeu de données, et que cela implique-t-il ?**

L'étape d'entraînement est souvent la plus coûteuse en temps de calcul et en ressources informatiques, notamment lorsque le jeu de données est volumineux ou que plusieurs configurations sont testées.

Cependant, selon le projet, la collecte, le nettoyage et la préparation des données peuvent également représenter une part importante du coût.

Cela implique de :

- Séparer les étapes du pipeline.
- Réutiliser les données intermédiaires déjà préparées.
- Éviter de relancer les étapes dont les entrées n'ont pas changé.
- Surveiller le temps d'exécution et la consommation des ressources.
- Utiliser des mécanismes de cache et des outils d'orchestration.

DVC permet notamment de rejouer uniquement les étapes affectées par une modification de leurs dépendances ou de leurs paramètres.

### Question 6

**Avec stratify=df['fraude'], le F1 passe de 0,8636 à 0,7849. Le modèle est-il devenu moins bon ? Que mesure-t-on réellement ?**

Non, cette diminution du F1-score ne signifie pas nécessairement que l'algorithme est intrinsèquement devenu moins performant.

L'ajout de `stratify=df['fraude']` modifie la composition des jeux d'entraînement et de test afin de conserver approximativement les mêmes proportions de transactions frauduleuses et non frauduleuses que dans le jeu de données initial.

Les deux F1-scores de référence ont donc été calculés sur des jeux de test différents :

| Méthode de découpage | F1-score de référence |
| --- | ---: |
| Sans stratification | 0.8636 |
| Avec stratification | 0.7849 |

L'écart est de 0.0787, soit 7.87 points de pourcentage.

Le F1-score mesure la moyenne harmonique entre la précision et le rappel pour les prédictions réalisées sur un ensemble de test donné.

La différence observée peut provenir de la composition des ensembles d'entraînement et de test ainsi que de la difficulté des observations sélectionnées.

Le découpage stratifié permet de mieux respecter la distribution des classes, ce qui est particulièrement important pour un problème de détection de fraude où les classes sont déséquilibrées.

Pour comparer correctement deux modèles, il faut utiliser le même protocole d'évaluation et, idéalement, les mêmes données de test ou les mêmes partitions de validation croisée.

## Conclusion

Ce TP montre l'intérêt de structurer un projet de Machine Learning sous forme de pipeline reproductible.

La séparation des étapes, le versionnement des paramètres et le suivi des exécutions avec MLflow permettent d'améliorer la fiabilité, la traçabilité et la maintenance des expérimentations.
