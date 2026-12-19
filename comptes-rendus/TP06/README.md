# TP06 — Créer et déployer un modèle via une plateforme AutoML

## Questions du compte rendu

### Question 1

**Le modèle retenu par H2O est un Stacked Ensemble. Qu'est-ce que c'est, et qu'est-ce que cela change pour expliquer une décision à un client dont la carte a été bloquée ?**

Un Stacked Ensemble est une méthode d'apprentissage automatique qui combine les prédictions de plusieurs modèles à l'aide d'un modèle supplémentaire appelé méta-modèle.

H2O AutoML entraîne et compare plusieurs familles d'algorithmes, notamment :

- Random Forest.
- Gradient Boosting Machine.
- XGBoost.
- Generalized Linear Model.

Les prédictions des modèles de base sont ensuite utilisées comme entrées du méta-modèle.

Le fonctionnement peut être représenté ainsi :

    Données de la transaction
                |
        Modèles de base
                |
    Prédictions intermédiaires
                |
          Méta-modèle
                |
        Prédiction finale

Cette approche permet de combiner les points forts de plusieurs algorithmes et peut améliorer la performance globale.

Cependant, elle rend l'explication d'une décision individuelle plus complexe.

Lorsqu'une carte bancaire est bloquée, il ne suffit pas nécessairement d'examiner un seul arbre ou un seul coefficient pour justifier la décision.

Il faut analyser la contribution des variables et comprendre comment les résultats des différents modèles influencent la prédiction finale.

Des techniques d'explicabilité compatibles avec le modèle, comme certaines méthodes SHAP ou LIME appliquées aux prédictions, peuvent aider à expliquer cette décision.

Une méthode plus simple et légèrement moins performante peut donc être préférable lorsque la transparence constitue une priorité métier.

### Question 2

**Pourquoi avoir fixé max_models, seed et exclu Deep Learning ? Qu'aurait-on perdu avec max_runtime_secs=60 ?**

Dans ce TP, H2O AutoML est configuré avec les paramètres suivants :

| Paramètre | Valeur | Utilité |
| --- | --- | --- |
| max_models | 10 | Limiter le nombre de modèles de base entraînés |
| seed | 42 | Fixer la graine aléatoire |
| exclude_algos | DeepLearning | Exclure un algorithme non reproductible par défaut |
| sort_metric | AUC | Classer les modèles selon leur performance ROC AUC |

La limitation du nombre de modèles permet de disposer d'un budget de recherche plus stable et comparable entre plusieurs exécutions.

La graine aléatoire améliore la reproductibilité des entraînements.

Deep Learning est exclu car son fonctionnement peut introduire des variations supplémentaires entre les exécutions et nécessiter davantage de ressources.

Avec `max_runtime_secs=60`, la recherche serait arrêtée après un budget temporel de 60 secondes.

Le nombre de modèles entraînés pourrait alors varier en fonction :

- De la puissance du processeur.
- De la mémoire disponible.
- De la charge de la machine.
- Du temps nécessaire à chaque entraînement.

Deux ordinateurs exécutant exactement le même script pourraient donc explorer des configurations différentes.

Le budget en nombre de modèles facilite la comparaison des expérimentations, même si la reproductibilité dépend également des versions logicielles, des données et de l'environnement matériel.

### Question 3

**La latence du modèle H2O est environ 50 fois celle du modèle FLAML pour la même décision. D'où vient cet écart ? Quel modèle choisiriez-vous pour autoriser un paiement en temps réel ?**

Dans l'architecture utilisée au TP06, le service H2O s'appuie sur plusieurs composants.

Le chemin d'une requête est approximativement :

    Client HTTP
        |
    API MLflow
        |
    Client Python H2O
        |
    Serveur H2O Java
        |
    Modèle Stacked Ensemble

Pour FLAML, le chemin est plus direct :

    Client HTTP
        |
    API MLflow
        |
    Modèle LightGBM chargé en Python

L'écart de latence s'explique notamment par :

- Les communications supplémentaires entre Python et le serveur H2O.
- La conversion des données en H2OFrame.
- Le transfert des résultats entre les composants.
- La complexité du Stacked Ensemble, qui combine plusieurs modèles.
- Le coût de prédiction et de traitement des données.

Les mesures de référence du professeur sont :

| Modèle | Latence médiane de référence |
| --- | ---: |
| H2O AutoML | 260 à 450 ms |
| FLAML | 6 à 8 ms |

Le rapport annoncé dans l'énoncé est donc un ordre de grandeur et non une valeur constante.

Pour autoriser un paiement en temps réel, je privilégierais FLAML avec LightGBM si ses performances de détection respectent les exigences métier.

Sa latence plus faible et son architecture plus légère facilitent son utilisation dans une application nécessitant une réponse rapide.

Il faut cependant également vérifier le rappel des fraudes, la précision, les latences p95 et p99 ainsi que la stabilité du service sous charge.

### Question 4

**À l'étape 7, que révèle le message Object ... not found sur l'architecture du service H2O ? Comment détecteriez-vous automatiquement cette panne (TP 7) ?**

Le message indique que le modèle recherché n'est plus présent dans la mémoire du serveur H2O.

Dans l'architecture utilisée au TP06, MLflow charge le modèle enregistré dans le serveur H2O.

Lorsque le serveur H2O est arrêté puis redémarré, les objets précédemment conservés en mémoire disparaissent.

Le service d'inférence MLflow peut rester accessible tout en étant incapable d'effectuer une prédiction, car sa référence vers le modèle H2O n'est plus valide.

Cette situation met en évidence la dépendance du service MLflow envers le serveur H2O.

Le service FLAML n'est pas affecté par cette panne, puisqu'il ne dépend pas de H2O.

Pour détecter automatiquement cette situation, il est possible de mettre en place :

- Une surveillance périodique du serveur H2O.
- Un contrôle de disponibilité du service MLflow.
- Une requête de prédiction de test.
- Une vérification du code HTTP et du contenu de la réponse.
- Une alerte automatique en cas d'échec.

Dans le TP07, Prefect peut orchestrer ces vérifications et afficher les échecs dans son interface.

Node-RED peut également effectuer des requêtes HTTP périodiques et déclencher une notification lorsqu'une prédiction échoue.

Un simple contrôle de disponibilité HTTP n'est pas suffisant : il faut vérifier que le modèle est réellement capable de produire une prédiction.

Pour rétablir le service, il faut recharger le modèle dans le serveur H2O, par exemple en redémarrant le service d'inférence MLflow.

### Question 5

**Le réglage manuel du TP 3 a le meilleur F1. Quel modèle déploieriez-vous en production, et sur quels critères autres que le F1 ?**

Les résultats de référence sont :

| Critère | Random Forest manuel | H2O AutoML | FLAML |
| --- | --- | --- | --- |
| F1-score | 0.8669 | 0.8464 | 0.8359 |
| Modèle | Random Forest | Stacked Ensemble | LightGBM |
| Taille indicative | 7.8 Mo | 4.7 Mo | 44 Ko |
| Dépendances | Python | Python et serveur H2O Java | Python |
| Complexité du service | Modérée | Plus élevée | Faible |
| Explicabilité | Possible avec SHAP et LIME | Plus complexe | Possible avec SHAP |

Le modèle Random Forest obtient le meilleur F1-score parmi les résultats de référence.

Cependant, le choix d'un modèle destiné à la production doit également prendre en compte :

- La latence de prédiction.
- Le débit maximal.
- La consommation de mémoire.
- La taille du modèle.
- Le coût des erreurs.
- La disponibilité du service.
- La facilité de maintenance.
- Les dépendances techniques.
- La sécurité.
- L'explicabilité.
- La reproductibilité.

Pour un service bancaire nécessitant des prédictions en temps réel, je privilégierais FLAML avec LightGBM si ses performances respectent les exigences de détection des fraudes.

Le modèle est léger et ne nécessite pas de serveur H2O supplémentaire.

Toutefois, Random Forest reste un candidat important grâce à son meilleur F1-score.

Une comparaison des latences et des performances métier sur un protocole identique est nécessaire avant de sélectionner définitivement le modèle.

Les tailles mentionnées sont celles de référence de l'énoncé et correspondent à des formats d'export qui ne sont pas strictement identiques.

### Question 6

**Que faut-il conserver pour pouvoir reconstruire à l'identique le modèle H2O dans deux ans ?**

Pour reconstruire le modèle H2O dans les mêmes conditions, il est nécessaire de conserver l'ensemble des informations relatives à son entraînement.

| Élément | Information à conserver |
| --- | --- |
| Code source | Script src/h2o_automl.py et commit Git |
| Données | Version exacte du dataset suivie avec DVC |
| Configuration | Hyperparamètres et paramètres AutoML |
| Graine aléatoire | seed=42 |
| Découpage | test_size=0.25 et random_state=42 |
| Budget de recherche | max_models=10 |
| Algorithmes exclus | DeepLearning |
| Métrique de classement | AUC |
| Environnement | Versions exactes de Python, H2O et Java |
| Dépendances | requirements.txt et fichiers d'environnement |
| Modèle | Artefacts du modèle enregistré dans MLflow |
| Expérimentation | Run ID, métriques et métadonnées |

Il est également recommandé de conserver :

- La version du système d'exploitation.
- Les caractéristiques de l'environnement d'exécution.
- La configuration du serveur H2O.
- Les résultats du leaderboard AutoML.
- Les informations relatives aux modèles composant le Stacked Ensemble.

Une image Docker versionnée peut faciliter la reconstruction d'un environnement compatible.

Le format binaire du modèle H2O dépend de sa version logicielle. Il est donc particulièrement important de conserver les versions exactes d'H2O et de Java nécessaires à son chargement.

Pour retrouver exactement le modèle déjà entraîné, la solution la plus fiable consiste à conserver son artefact original et un environnement compatible.

Pour réentraîner un modèle identique, il faut également conserver les données, les graines, le code et tous les paramètres. Une identité parfaite n'est toutefois pas garantie si les conditions d'exécution changent.

## Conclusion

Ce TP permet de comparer deux approches AutoML, H2O et FLAML, depuis l'entraînement jusqu'au déploiement derrière un service d'inférence.

H2O propose une plateforme AutoML complète avec différents algorithmes et modèles d'ensemble.

FLAML propose une approche plus légère, particulièrement intéressante pour les applications nécessitant une faible latence.

MLflow assure le suivi des expérimentations, l'enregistrement des modèles et leur mise à disposition.

Le choix d'un modèle de production doit tenir compte à la fois des performances prédictives, des ressources, de l'architecture technique, de la reproductibilité et des exigences métier.
