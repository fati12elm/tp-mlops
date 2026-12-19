# TP01 — Découvrir la boîte à outils MLOps

## Questions du compte rendu

### Question 1

**Quelle différence faites-vous entre un paramètre et une métrique dans MLflow ? Donnez un exemple de chaque.**

Un paramètre est une valeur de configuration définie avant l'entraînement du modèle. Il influence le fonctionnement de l'algorithme.

Par exemple, pour notre modèle Random Forest, `n_estimators=300` représente le nombre d'arbres et `max_depth=12` représente leur profondeur maximale.

Une métrique est une valeur numérique calculée pendant ou après l'entraînement afin d'évaluer les performances du modèle.

Par exemple, `f1_test=0.8636` représente le F1-score obtenu avec une configuration de 300 arbres et une profondeur maximale de 12.

MLflow permet de journaliser ces informations et de comparer les différentes expérimentations.

### Question 2

**Deux exécutions ont un F1 très proche mais des durées très différentes. Laquelle promouvez-vous, et pourquoi ?**

Je privilégie l'exécution la plus rapide lorsque la différence de F1-score est négligeable et que les deux modèles respectent les exigences de performance.

Dans ce TP, les configurations de 300 et 500 arbres présentent des scores de référence très proches, respectivement 0.8636 et 0.8669.

Si la configuration de 300 arbres nécessite significativement moins de temps et de ressources, elle constitue un meilleur compromis.

La décision de promotion doit également tenir compte de la latence de prédiction, de la consommation de mémoire et de la stabilité du modèle.

### Question 3

**À quoi sert l'alias production plutôt que le numéro de version dans le code du service d'inférence ?**

L'alias `production` permet de désigner la version du modèle actuellement sélectionnée pour la production sans inscrire son numéro de version directement dans le code.

Le service d'inférence utilise par exemple :

`models:/fraude-tp1@production`

Lorsqu'une nouvelle version est validée, il suffit de réaffecter l'alias à cette version dans le Model Registry de MLflow.

Le code de chargement reste inchangé. Le service doit cependant recharger le modèle pour utiliser la nouvelle version.

Cette approche facilite les mises à jour, la maintenance et le retour à une version précédente en cas de problème.

### Question 4

**Que contient exactement le fichier .dvc, et pourquoi Git ne doit-il pas suivre le CSV lui-même ?**

Le fichier `data/transactions.csv.dvc` est un fichier de métadonnées qui contient notamment :

- L'empreinte du fichier de données, calculée avec MD5.
- La taille du fichier en octets.
- Le type d'empreinte utilisé.
- Le chemin du fichier suivi.

Le fichier `.dvc` ne contient pas les transactions elles-mêmes. Les données sont conservées dans le stockage géré par DVC, notamment son cache local et éventuellement un stockage distant.

Git suit uniquement ce petit fichier de métadonnées.

Suivre directement de gros fichiers CSV avec Git augmenterait la taille du dépôt à chaque nouvelle version et compliquerait son clonage.

DVC permet ainsi de gérer efficacement les différentes versions des données tout en conservant la traçabilité avec Git.

### Question 5

**Citez deux informations qu'il faudrait journaliser en plus pour qu'une exécution soit vraiment reproductible.**

Deux informations essentielles sont :

1. La version exacte du code source, identifiée par le hash du commit Git.
2. La version exacte du jeu de données, identifiée par son empreinte DVC.

Ces informations permettent de retrouver le code et les données utilisés lors d'une expérimentation.

Il est également recommandé de conserver les versions de Python et des bibliothèques, la graine aléatoire, les paramètres de découpage des données et la configuration de l'environnement d'exécution.

## Conclusion

Ce TP permet de découvrir les trois fonctions fondamentales du MLOps : le suivi des expérimentations avec MLflow, le versionnement des données et des modèles, ainsi que l'automatisation des entraînements.

Ces pratiques améliorent la traçabilité, la reproductibilité et la maintenance des modèles de Machine Learning.
