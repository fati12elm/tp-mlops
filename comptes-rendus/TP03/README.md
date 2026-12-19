# TP03 — Enregistrer modèles et artefacts dans MLflow

## Questions du compte rendu

### Question 1

**Citez trois éléments contenus dans le dossier model en plus du fichier sérialisé, et leur utilité.**

Le dossier du modèle enregistré par MLflow contient plusieurs fichiers nécessaires à son utilisation et à sa reproductibilité.

| Fichier | Utilité |
| --- | --- |
| MLmodel | Décrit le modèle, ses formats de chargement, ses métadonnées et sa signature lorsqu'elle est enregistrée. |
| requirements.txt | Contient les dépendances Python et leurs versions nécessaires à l'utilisation du modèle. |
| python_env.yaml | Décrit l'environnement Python nécessaire pour recréer un environnement compatible. |

Selon la configuration, MLflow peut également enregistrer un fichier `conda.yaml` et des exemples de données d'entrée.

Ces fichiers permettent de charger le modèle dans un autre environnement sans devoir connaître manuellement toutes ses dépendances.

Le modèle MLflow est donc un ensemble structuré et documenté, et non un simple fichier sérialisé.

### Question 2

**Quelle est la différence entre une version et un alias ? Pourquoi le service d'inférence utilise-t-il un alias ?**

Une version identifie une instance particulière d'un modèle enregistré dans le Model Registry de MLflow.

Chaque nouvel enregistrement reçoit un numéro de version, par exemple :

- Version 1.
- Version 2.
- Version 3.

Un alias est un nom symbolique associé à une version particulière.

Par exemple, l'alias `production` désigne la version actuellement sélectionnée pour être utilisée en production.

Un chargement par numéro de version s'effectue avec :

`models:/fraude-tp1/1`

Un chargement par alias s'effectue avec :

`models:/fraude-tp1@production`

Le service d'inférence utilise un alias afin de pouvoir changer la version du modèle sans modifier son code.

Lorsqu'une nouvelle version est validée, l'équipe réaffecte l'alias `production` puis recharge le modèle dans le service.

Cette approche facilite les mises à jour et le retour à une version précédente en cas de problème.

### Question 3

**Vous devez expliquer une décision prise il y a six mois. Quelles informations journalisées mobilisez-vous ?**

Pour expliquer une décision ancienne, il faut retrouver les informations relatives au modèle et à l'expérimentation correspondante.

Les principaux éléments nécessaires sont :

- Le Run ID de l'expérimentation MLflow.
- Le nom et le numéro de version du modèle utilisé.
- Les paramètres et hyperparamètres du modèle.
- Les métriques d'évaluation.
- La version du code source.
- La version du jeu de données.
- La signature et les dépendances du modèle.
- Les artefacts d'évaluation, comme la matrice de confusion.

Pour expliquer une prédiction individuelle, il faut également disposer des informations journalisées au moment de l'inférence :

- La date de la prédiction.
- Les données d'entrée utilisées.
- La version exacte du modèle ayant effectué la prédiction.
- Le résultat de la prédiction.
- Le score de probabilité et le seuil de décision, lorsqu'ils sont utilisés.

Les outils d'explicabilité comme SHAP et LIME peuvent ensuite aider à identifier les variables ayant influencé la décision.

Les informations personnelles doivent être conservées conformément aux règles de confidentialité et de sécurité.

MLflow facilite la traçabilité du modèle, mais ne journalise pas automatiquement toutes les prédictions individuelles du service d'inférence.

### Question 4

**Pourquoi journaliser le commit Git et la version du jeu de données comme tags de l'exécution ?**

Le commit Git identifie précisément la version du code source utilisée lors de l'entraînement.

La version du jeu de données, identifiée notamment par son empreinte DVC, permet de retrouver les données utilisées lors de cette même expérimentation.

En journalisant ces deux informations sous forme de tags MLflow, il devient possible de :

- Retrouver le code correspondant à une expérimentation.
- Restaurer la version exacte des données.
- Identifier les modifications entre deux entraînements.
- Comparer les résultats dans des conditions reproductibles.
- Faciliter les audits et la maintenance.

Git versionne principalement le code et les configurations, DVC versionne les données et MLflow conserve les informations relatives aux expérimentations et aux modèles.

Ces trois outils sont complémentaires et permettent d'assurer une traçabilité complète du processus d'entraînement.

### Question 5

**Quel est l'intérêt de la signature du modèle pour l'équipe qui développera l'API au TP10 ?**

La signature MLflow représente le contrat entre le modèle et les applications qui l'utilisent.

Elle décrit notamment les noms et les types des variables attendues en entrée ainsi que le format des résultats en sortie.

Dans notre projet de détection de fraude, les variables d'entrée sont :

| Variable | Description |
| --- | --- |
| montant | Montant de la transaction |
| anciennete | Ancienneté du client en mois |
| freq_24h | Nombre de transactions sur les dernières 24 heures |
| nuit | Indicateur de transaction nocturne |

Grâce à cette signature, l'équipe chargée de développer l'API peut connaître la structure des données attendues par le modèle.

Elle peut ainsi :

- Définir le schéma de validation des requêtes.
- Vérifier la présence des variables nécessaires.
- Contrôler les types de données.
- Réduire les erreurs lors des prédictions.
- Documenter le contrat entre le client et le service d'inférence.

Dans le TP10, FastAPI et Pydantic permettent de mettre en place cette validation au niveau de l'API.

Des contraintes métier supplémentaires doivent également être définies, par exemple vérifier que `nuit` vaut uniquement 0 ou 1.

La signature du modèle facilite donc l'intégration, la fiabilité et la maintenance du service d'inférence, sans remplacer entièrement la validation métier.

## Conclusion

Ce TP montre l'intérêt de MLflow pour enregistrer, documenter et versionner les modèles de Machine Learning ainsi que leurs artefacts.

Le Model Registry, les alias, les signatures et les métadonnées permettent de faciliter le passage de l'expérimentation à la production tout en garantissant une meilleure traçabilité et reproductibilité.
