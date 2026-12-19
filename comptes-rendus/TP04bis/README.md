# TP04 bis — Prendre en main Git et ses équivalents DVC

## Questions du compte rendu

### Question 1

**Nommez les quatre zones de Git. Pour chaque commande de l'étape 2 (git add, git commit) et de l'étape 9 (git push, git pull), indiquez de quelle zone vers quelle zone elle déplace les fichiers.**

Git repose sur quatre zones principales :

1. Le répertoire de travail (Working Directory).
2. La zone d'indexation (Staging Area).
3. Le dépôt local (Local Repository).
4. Le dépôt distant (Remote Repository).

| Commande | Zone de départ | Zone de destination |
| --- | --- | --- |
| git add | Répertoire de travail | Zone d'indexation |
| git commit | Zone d'indexation | Dépôt local |
| git push | Dépôt local | Dépôt distant |
| git pull | Dépôt distant | Dépôt local et répertoire de travail |

La commande `git add` prépare les modifications pour le prochain commit.

La commande `git commit` enregistre un instantané des modifications indexées dans l'historique local.

La commande `git push` publie les commits locaux sur le dépôt distant.

La commande `git pull` récupère les modifications distantes puis les intègre dans la branche locale.

Cette organisation permet de contrôler précisément les modifications enregistrées et partagées.

### Question 2

**Pourquoi data/ disparaît-il de git status après la création de .gitignore ? Donnez deux raisons de ne jamais commiter data/transactions.csv dans Git.**

Le fichier `.gitignore` permet de définir les fichiers et dossiers non suivis que Git doit ignorer.

Lorsque le dossier `data/` est ajouté à ce fichier, Git ne présente plus ses fichiers non suivis dans la sortie de `git status`.

Cela ne signifie pas que les fichiers sont supprimés. Ils restent présents sur le disque.

Deux raisons principales justifient de ne pas enregistrer directement `data/transactions.csv` dans Git :

1. Les différentes versions d'un fichier volumineux augmentent progressivement la taille de l'historique Git.
2. Les données peuvent évoluer fréquemment, ce qui rend le clonage et le partage du projet moins efficaces.

DVC permet de suivre les versions des données sans stocker leur contenu directement dans Git.

Il faut également noter que `.gitignore` ne retire pas automatiquement un fichier déjà suivi par Git.

### Question 3

**À l'étape 4, git diff est vide juste après git add. Le changement est-il perdu ? Où est-il, et quelle commande le montre ?**

Non, le changement n'est pas perdu.

La commande `git diff` compare normalement le répertoire de travail à la zone d'indexation.

Après `git add`, les modifications sont déjà présentes dans l'index. Il n'existe donc plus de différence entre le fichier de travail et sa version indexée.

La commande suivante permet de visualiser les modifications préparées pour le prochain commit :

    git diff --cached

La commande équivalente est :

    git diff --staged

Ces commandes comparent la zone d'indexation au dernier commit.

Les modifications sont donc toujours présentes et prêtes à être enregistrées.

### Question 4

**Comparez git restore et git revert : que modifie chacune, laquelle peut faire perdre du travail, laquelle utiliser sur un commit déjà poussé ?**

| Commande | Fonctionnement |
| --- | --- |
| git restore | Restaure le contenu d'un fichier dans le répertoire de travail ou dans l'index, selon les options utilisées. |
| git revert | Crée un nouveau commit qui annule les modifications introduites par un commit précédent. |

La commande `git restore` peut faire perdre des modifications locales non enregistrées si elle remplace leur contenu.

La commande `git revert` conserve l'historique existant et ajoute un nouveau commit d'annulation.

Pour annuler un commit déjà publié sur une branche partagée, il est préférable d'utiliser `git revert`.

Cette commande évite de réécrire l'historique partagé et permet aux autres collaborateurs de récupérer normalement le nouveau commit.

### Question 5

**Que signifie HEAD detached at v1 ? Comment en sortir, et que faudrait-il faire pour y créer de nouveaux commits sans les perdre ?**

L'état `HEAD detached at v1` signifie que HEAD pointe directement vers le commit associé au tag `v1`, au lieu de pointer vers une branche.

Cela permet de consulter une ancienne version du projet sans modifier la branche principale.

Pour revenir vers la branche principale de l'atelier Git :

    git switch main

Si l'on souhaite effectuer des modifications et créer des commits à partir du tag `v1`, il faut créer une nouvelle branche :

    git switch -c essai-v1

Les nouveaux commits seront alors associés à cette branche et resteront accessibles.

Sans branche, les nouveaux commits risquent de ne plus être référencés lorsque l'on quitte l'état détaché.

### Question 6

**Pourquoi la fusion de l'étape 7 est-elle un fast-forward alors que celle de l'étape 8 crée un commit de fusion à deux parents ? Appuyez-vous sur la sortie de git log --graph.**

À l'étape 7, la branche `main` n'a pas reçu de nouveau commit pendant le développement de la branche `essai-profondeur-14`.

La branche principale est donc un ancêtre direct de la branche expérimentale.

Git peut simplement déplacer le pointeur de `main` vers le dernier commit de la branche expérimentale.

Cette opération est appelée une fusion fast-forward.

Schéma représentatif :

    A --- B --- C (essai-profondeur-14)
          ^
         main

Après la fusion :

    A --- B --- C (main)

Aucun commit de fusion supplémentaire n'est nécessaire.

À l'étape 8, les branches `main` et `essai-a` ont évolué indépendamment depuis un ancêtre commun.

La branche `main` modifie la profondeur du modèle à 12, tandis que la branche `essai-a` la modifie à 8.

Comme les deux branches modifient la même ligne du fichier `train.py`, un conflit doit être résolu.

Après sa résolution, Git crée un commit de fusion possédant deux parents.

Schéma représentatif :

    A --- B --- C --- M (main)
           \        /
            D ------ (essai-a)

La sortie de `git log --graph` montre une divergence suivie d'une convergence des branches.

Contrairement au fast-forward, cette fusion conserve les deux historiques de développement.

Ces schémas représentent les situations décrites dans l'énoncé et ne constituent pas une copie des identifiants de nos commits locaux.

### Question 7

**Expliquez le message ! [rejected] ... (fetch first) et la bonne procédure pour s'en sortir. Pourquoi git push --force est-il dangereux sur une branche partagée ?**

Ce message indique que le dépôt distant contient des commits que le dépôt local ne possède pas encore.

Git refuse le push afin d'éviter d'écraser les modifications publiées par un autre collaborateur.

La procédure consiste à récupérer puis intégrer les modifications distantes avant de publier les modifications locales.

Par exemple :

    git pull --rebase origin main

En cas de conflit, il faut résoudre les fichiers concernés, puis poursuivre le rebase :

    git add <fichier>
    git rebase --continue

Enfin, il est possible de publier les commits :

    git push origin main

Une fusion classique avec `git pull --no-rebase` constitue également une solution.

La commande `git push --force` est dangereuse sur une branche partagée, car elle peut remplacer l'historique distant et rendre des commits d'autres collaborateurs inaccessibles depuis cette branche.

Il est donc préférable de synchroniser les historiques plutôt que de forcer la publication.

### Question 8

**Après git clone, le collègue n'a pas de dossier data/. Pourquoi ? Quelles deux commandes lui redonnent le jeu de données, et que prouve la comparaison des empreintes MD5 ?**

Le dossier `data/` n'est pas présent après le clonage initial, car les fichiers de données ont été exclus du suivi Git.

Une fois les données placées sous DVC et les fichiers de métadonnées publiés, le collègue exécute :

    git pull
    dvc pull

La commande `git pull` récupère les nouveaux fichiers de métadonnées DVC ainsi que la configuration du stockage.

La commande `dvc pull` récupère le contenu réel des données puis le restaure dans le répertoire de travail.

Le fichier `transactions.csv` redevient alors disponible.

Sous Windows, son empreinte peut être calculée avec :

    Get-FileHash data/transactions.csv -Algorithm MD5

La comparaison de cette empreinte avec celle enregistrée dans le fichier `.dvc` permet de vérifier que les données récupérées correspondent à la version attendue.

Une empreinte identique constitue une vérification d'intégrité adaptée à cet exercice de versionnement.

### Question 9

**Il n'existe pas de dvc commit au sens de git commit. Qui enregistre la version des données dans l'historique, et sous quelle forme ?**

C'est Git qui enregistre la version des données dans l'historique du projet.

La commande `dvc add` prépare le suivi des données en générant ou en mettant à jour un fichier de métadonnées `.dvc`.

Par exemple :

    dvc add data/transactions.csv

Git enregistre ensuite ce fichier dans son historique :

    git add data/transactions.csv.dvc
    git commit -m "Versionnement des donnees"

Le fichier `.dvc` contient notamment l'empreinte et le chemin des données.

Pour un pipeline DVC, les informations de version sont également enregistrées dans `dvc.lock`.

DVC conserve le contenu réel des données dans son cache et éventuellement dans un stockage distant.

La commande `dvc commit` existe, mais elle sert à enregistrer les contenus suivis dans le cache et à actualiser leurs métadonnées. Elle ne crée pas un commit dans l'historique Git.

Git et DVC assurent donc ensemble le versionnement des données.

### Question 10

**Complétez le tableau de correspondance Git - DVC de l'étape 10.**

| Commande Git | Équivalent DVC | Explication |
| --- | --- | --- |
| git init | dvc init | Initialiser le suivi du projet avec DVC. |
| git config | dvc config | Configurer les options du projet. |
| git status | dvc status | Identifier les modifications des données et du pipeline. |
| git add | dvc add | Placer les fichiers de données sous le suivi DVC. |
| git commit | Délégué à Git | Enregistrer les fichiers de métadonnées dans l'historique. |
| git log | Délégué à Git | Consulter l'historique des versions. |
| git diff | dvc diff | Comparer les versions des données. |
| git restore | dvc checkout | Restaurer les données désignées par les métadonnées courantes. |
| git switch v1 | git switch --detach v1 puis dvc checkout | Restaurer le code et les données associés au tag. |
| git revert | git revert puis dvc checkout | Annuler un commit et restaurer les données correspondantes. |
| git tag | Délégué à Git | Identifier une version du projet et de ses données. |
| git switch -c / git merge | dvc exp run, dvc exp apply, dvc exp branch / Git | Gérer les expériences DVC et les intégrer au travail. La fusion des branches reste gérée par Git. |
| git remote add | dvc remote add | Déclarer un stockage distant. |
| git push | dvc push | Transférer les contenus de données vers le stockage distant. |
| git clone | git clone puis dvc pull | Récupérer le dépôt Git et les données. |
| git fetch | dvc fetch | Télécharger les données dans le cache local. |
| git pull | dvc pull | Télécharger et restaurer les données. |
| git rm / git mv | dvc remove / dvc move | Retirer un suivi ou déplacer un fichier suivi par DVC. |

Ces correspondances sont fonctionnelles et ne signifient pas que Git et DVC possèdent exactement les mêmes mécanismes.

Git gère principalement l'historique du code et des métadonnées, tandis que DVC gère le contenu des données ainsi que les dépendances des pipelines.

## Conclusion

Ce TP permet de comprendre les mécanismes fondamentaux de Git, notamment les commits, les branches, les fusions, les conflits et la collaboration avec un dépôt distant.

L'association avec DVC permet d'étendre ces pratiques au versionnement des données et à la gestion des expérimentations de Machine Learning.

Git et DVC constituent ainsi deux outils complémentaires pour assurer la collaboration, la traçabilité et la reproductibilité dans une démarche MLOps.
