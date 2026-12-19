# TP04 — Versionnement des données avec DVC

## Questions du compte rendu

### Question 1

**Pourquoi la taille du dépôt .git ne redescend-elle pas après suppression du gros fichier ?**

Git conserve l'historique des modifications apportées aux fichiers du projet.

Lorsqu'un fichier volumineux est ajouté puis supprimé dans un nouveau commit, il disparaît du répertoire de travail, mais ses anciennes versions restent présentes dans l'historique Git.

Les objets correspondants sont toujours conservés dans le dossier `.git`.

Par conséquent, la suppression du fichier ne suffit pas à réduire la taille du dépôt.

Pour supprimer réellement un fichier volumineux de l'historique, il faudrait réécrire les commits concernés, puis nettoyer les objets devenus inutilisés.

Cette opération doit être réalisée avec précaution, particulièrement lorsque le dépôt est partagé.

DVC permet d'éviter ce problème en conservant les données volumineuses en dehors de l'historique Git et en versionnant uniquement leurs métadonnées.

### Question 2

**Que contient le fichier .dvc, et où se trouvent réellement les données ?**

Le fichier `.dvc` contient les métadonnées nécessaires pour identifier et retrouver une version particulière des données.

Dans notre projet, le fichier `data/transactions.csv.dvc` contient notamment :

- L'empreinte MD5 du fichier.
- La taille du fichier en octets.
- Le type d'empreinte utilisé.
- Le chemin du fichier de données.

Git versionne ce fichier de métadonnées, mais pas directement le contenu du CSV.

Les données sont conservées dans le répertoire de travail et dans le cache local de DVC. Elles peuvent également être transférées vers un stockage distant avec la commande `dvc push`.

Dans notre environnement Windows, nous avons configuré un stockage DVC local dans `C:\dvcstore`.

Les commandes principales sont :

| Commande | Rôle |
| --- | --- |
| dvc add | Ajouter un fichier au suivi DVC. |
| dvc push | Transférer les données vers le stockage distant configuré. |
| dvc pull | Récupérer les données depuis ce stockage. |
| dvc checkout | Restaurer les données correspondant aux métadonnées courantes. |

Cette organisation permet de versionner des fichiers volumineux sans augmenter inutilement la taille du dépôt Git.

### Question 3

**Un collègue lance git checkout v1 mais oublie dvc checkout. Que risque-t-il concrètement ?**

La commande `git checkout v1` restaure le code source et les fichiers de métadonnées DVC correspondant à la version Git sélectionnée.

Cependant, en l'absence d'un mécanisme automatique de synchronisation, elle ne garantit pas que le contenu réel des données soit restauré.

Le collègue risque donc d'utiliser un ancien code source avec une version plus récente des données.

Cela peut provoquer :

- Des résultats incohérents.
- Des performances différentes.
- Des erreurs liées à la structure des données.
- Une impossibilité de reproduire les expérimentations précédentes.
- Un entraînement effectué avec une version inattendue du dataset.

La procédure correcte consiste à exécuter :

    git checkout v1
    dvc checkout

Si les données nécessaires ne sont pas présentes dans le cache local, il faut les récupérer depuis le stockage DVC configuré avec :

    dvc pull

Git et DVC doivent ainsi être synchronisés pour garantir la cohérence entre le code source et les données.

### Question 4

**Vous modifiez uniquement max_depth. Pourquoi l'étape de préparation n'est-elle pas rejouée ?**

DVC utilise un graphe de dépendances pour organiser les différentes étapes du pipeline.

Le fichier `dvc.yaml` décrit notamment les commandes, les dépendances, les paramètres et les sorties de chaque étape.

Le fichier `dvc.lock` conserve les informations relatives aux dépendances, aux paramètres et aux sorties de la dernière exécution du pipeline.

Lorsque le paramètre `max_depth` est modifié, seule la configuration de l'entraînement du modèle est directement affectée.

Les données sources et les paramètres de préparation restent inchangés.

DVC peut donc réutiliser les données déjà préparées et relancer uniquement l'entraînement ainsi que les étapes suivantes affectées par les nouvelles sorties.

La commande utilisée est :

    dvc repro

Cette approche présente plusieurs avantages :

- Réduction du temps d'exécution.
- Réutilisation des résultats intermédiaires.
- Économie de ressources informatiques.
- Automatisation des dépendances.
- Amélioration de la reproductibilité.

Cette optimisation suppose que les dépendances et les paramètres de chaque étape soient correctement déclarés dans `dvc.yaml`.

### Question 5

**DVC et MLflow se recouvrent-ils ? Précisez ce que chacun apporte et pourquoi on utilise les deux.**

DVC et MLflow possèdent certaines fonctionnalités complémentaires, mais leurs objectifs principaux sont différents.

| Critère | DVC | MLflow |
| --- | --- | --- |
| Objectif principal | Versionnement des données et reproductibilité des pipelines | Suivi des expérimentations et gestion des modèles |
| Données | Gestion des versions de fichiers et datasets | Journalisation des références et informations relatives aux données |
| Paramètres | Versionnement des configurations avec Git | Journalisation des paramètres par exécution |
| Métriques | Suivi et comparaison des métriques versionnées | Suivi et comparaison des métriques des expérimentations |
| Pipeline | Gestion des dépendances et reproduction des étapes | Suivi des exécutions et organisation des expériences |
| Modèles | Suivi des fichiers de modèles | Model Registry, versions et alias |
| Stockage | Cache local et stockage distant DVC | Backend de suivi et stockage des artefacts |

DVC permet de retrouver les fichiers exacts utilisés pendant une expérimentation et de reproduire les étapes du pipeline.

MLflow permet de comparer les expérimentations, de consulter les métriques, de conserver les artefacts et de sélectionner les modèles destinés à la production.

Git complète ces outils en versionnant le code source et les fichiers de configuration.

L'utilisation conjointe de Git, DVC et MLflow garantit une meilleure traçabilité du processus de Machine Learning.

Elle permet de répondre aux questions suivantes :

- Quel code a été utilisé ?
- Quelle version des données a été utilisée ?
- Quels paramètres ont été sélectionnés ?
- Quels résultats ont été obtenus ?
- Quel modèle a été enregistré et déployé ?

## Conclusion

Ce TP montre l'importance du versionnement des données dans une démarche MLOps.

DVC permet de gérer efficacement les fichiers volumineux, de restaurer différentes versions des datasets et de reproduire les étapes d'un pipeline.

Son intégration avec Git et MLflow facilite la collaboration, la reproductibilité et la traçabilité des projets de Machine Learning.
