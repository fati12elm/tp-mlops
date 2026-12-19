# TP08 — Appliquer des techniques XAI

## Questions du compte rendu

### Question 1

**Rédigez la phrase destinée à Mme Benali, puis le contrefactuel que vous lui proposeriez. Pourquoi pas « ayez 92 mois d'ancienneté » ?**

Dans le cas fictif de Mme Benali, les caractéristiques de la transaction sont :

| Variable | Valeur |
| --- | --- |
| Montant | 1800 MAD |
| Ancienneté | 30 mois |
| Transactions sur 24 heures | 4 |
| Nuit | 1 |

Le modèle Random Forest attribue à cette transaction un score de fraude de référence de 0.8899.

L'explication locale SHAP permet de décomposer cette prédiction :

| Élément | Contribution |
| --- | ---: |
| Valeur de base | 0.1153 |
| Nuit | +0.3677 |
| Montant | +0.3555 |
| Ancienneté | +0.0798 |
| Fréquence sur 24 heures | -0.0284 |
| Score final | 0.8899 |

La phrase destinée à Mme Benali pourrait être :

« Votre transaction a été signalée pour vérification, principalement en raison de son montant élevé et de son caractère nocturne. Ce signalement ne signifie pas que vous avez commis une fraude. »

Un contrefactuel est une modification hypothétique des caractéristiques d'une observation qui pourrait changer la décision du modèle.

Les résultats de référence sont :

| Situation hypothétique | Score de fraude |
| --- | ---: |
| Situation initiale | 0.890 |
| Même transaction pendant la journée | 0.098 |
| Montant ramené à 530 MAD | 0.415 |
| Ancienneté portée à 92 mois | 0.397 |

Le contrefactuel le plus actionnable dans cet exercice serait d'effectuer le même paiement pendant la journée, si cela est possible.

Il faut toutefois préciser que ce résultat représente une simulation du modèle et non une garantie d'autorisation bancaire.

Demander à Mme Benali d'avoir 92 mois d'ancienneté est peu pertinent, car elle ne peut pas modifier immédiatement cette caractéristique.

Une explication destinée à un client doit être compréhensible, fidèle au modèle, réaliste et actionnable.

### Question 2

**MDI, permutation et SHAP global donnent-ils le même classement ? Expliquez la différence sur nuit entre MDI (0,093) et permutation (0,193).**

Ces trois méthodes permettent d'évaluer l'importance des variables, mais elles ne mesurent pas exactement le même phénomène.

Les résultats de référence de l'énoncé sont :

| Variable | MDI | Permutation | SHAP global |
| --- | ---: | ---: | ---: |
| montant | 0.480 | 0.591 | 0.1155 |
| anciennete | 0.236 | 0.263 | 0.0578 |
| freq_24h | 0.191 | 0.265 | 0.0555 |
| nuit | 0.093 | 0.193 | 0.0572 |

Les classements sont :

- MDI : montant, anciennete, freq_24h, nuit.
- Permutation : montant, freq_24h, anciennete, nuit.
- SHAP global : montant, anciennete, nuit, freq_24h.

Toutes les méthodes identifient le montant comme la variable la plus importante, mais le classement des autres variables diffère.

MDI mesure la diminution moyenne de l'impureté produite par les divisions des arbres utilisant une variable.

La permutation mesure la diminution de la performance du modèle lorsqu'une variable est mélangée aléatoirement.

SHAP global mesure ici la moyenne des valeurs absolues des contributions SHAP individuelles.

La variable `nuit` possède seulement deux valeurs possibles, contrairement au montant qui possède de nombreuses valeurs distinctes.

MDI peut favoriser les variables continues proposant davantage de points de séparation.

La permutation révèle que la suppression de l'information liée à `nuit` entraîne une diminution notable du F1-score.

Les valeurs 0.093 et 0.193 ne sont toutefois pas directement comparables, car elles correspondent à des unités et à des méthodes différentes.

Il est donc préférable de combiner plusieurs méthodes d'explicabilité plutôt que de se fier à un seul classement.

### Question 3

**LIME : quelles contributions sont stables, lesquelles changent de signe ? Quelle règle adopter avant de communiquer une explication à un client ?**

LIME construit un modèle interprétable local en générant des observations artificielles autour de la transaction étudiée.

Comme cette génération contient une composante aléatoire, les contributions peuvent varier selon la graine et le nombre de voisins utilisés.

Les résultats de référence du TP montrent :

| Variable | Stabilité observée |
| --- | --- |
| montant | Contribution positive stable |
| nuit | Contribution positive stable |
| anciennete | Peut changer de signe avec 500 voisins |
| freq_24h | Peut changer de signe avec 2000 voisins |

Par exemple, pour l'ancienneté avec 500 voisins, les contributions peuvent passer de -0.007 à +0.060.

Pour la fréquence avec 2000 voisins, elles peuvent passer de -0.037 à +0.012.

Cela signifie que certaines explications locales dépendent de la configuration de LIME et ne doivent pas être présentées comme des certitudes.

Avant de communiquer une explication à un client, il faut :

- Répéter LIME avec plusieurs graines.
- Comparer différentes tailles de voisinage.
- Vérifier la stabilité des signes et des contributions.
- Contrôler la fidélité de l'explication au modèle.
- Comparer les résultats avec une autre méthode, par exemple SHAP.
- Communiquer uniquement les facteurs suffisamment robustes.

Dans le cas de Mme Benali, le montant et le caractère nocturne constituent les facteurs les plus stables dans les résultats de référence.

### Question 4

**À l'étape 7, quelle information a révélé la fuite, et pourquoi un F1 de 0,93 aurait-il dû alerter ?**

La fuite de données est révélée par l'importance anormalement élevée de la variable `statut_enquete`.

Les résultats de référence sont :

| Modèle | F1-score |
| --- | ---: |
| Modèle initial | 0.8636 |
| Modèle avec fuite | 0.9323 |

La variable `statut_enquete` obtient une importance par permutation de 0.754.

Cette variable représente une information obtenue après l'enquête bancaire et n'est donc pas disponible au moment où la transaction doit être évaluée.

Elle est fortement liée à la variable cible `fraude`.

Le modèle utilise ainsi une information provenant indirectement du résultat qu'il doit prédire.

Ce phénomène est appelé une fuite de données ou Data Leakage.

Le F1-score élevé aurait dû alerter, car l'amélioration brutale des performances après l'ajout d'une variable nécessite une justification.

Un score élevé n'est pas une preuve suffisante de fuite, mais constitue un signal à examiner lorsque sa progression est inattendue.

Pour éviter cette situation, il faut :

- Vérifier la provenance de chaque variable.
- Vérifier sa disponibilité au moment de la prédiction.
- Exclure les informations postérieures à la décision.
- Examiner les importances des variables.
- Contrôler les performances obtenues.
- Utiliser un protocole d'évaluation adapté.

### Question 5

**La logistique avec log(montant) atteint 0,8593 contre 0,8636 pour la forêt. Quel modèle mettriez-vous en production pour bloquer des paiements, et pourquoi ?**

Les deux modèles possèdent des performances de référence très proches.

| Modèle | F1-score |
| --- | ---: |
| Random Forest | 0.8636 |
| Régression logistique avec log(montant) | 0.8593 |

L'écart est :

    0.8636 - 0.8593 = 0.0043

Cela représente seulement 0.43 point de pourcentage.

La régression logistique possède plusieurs avantages :

- Une structure plus simple.
- Des coefficients interprétables.
- Une facilité de maintenance.
- Une faible complexité de prédiction.
- Une meilleure transparence lors des audits.

La transformation logarithmique du montant permet de mieux représenter sa distribution et sa relation avec le risque de fraude.

Pour un système bancaire sensible, je privilégierais la régression logistique si elle respecte les exigences de rappel, de précision, de calibration et d'équité.

Le faible écart de F1-score ne justifie pas nécessairement l'utilisation d'un modèle plus complexe.

Cependant, une décision définitive exige une comparaison des coûts des erreurs et des autres critères de performance sur les mêmes données.

Le modèle devrait servir à signaler les transactions nécessitant une vérification, plutôt qu'à justifier automatiquement un blocage définitif sans contrôle approprié.

### Question 6

**Le modèle ne voit pas le groupe. Pourquoi les clients honnêtes du groupe B ont-ils deux fois plus de fausses alertes ? Quelle métrique d'équité choisiriez-vous, et pourquoi ?**

Dans ce TP, les groupes A et B sont des groupes fictifs créés pour étudier l'équité algorithmique.

Même si la variable `groupe` n'est pas utilisée pendant l'entraînement, certaines caractéristiques peuvent être corrélées avec l'appartenance à un groupe.

Dans notre exemple, l'ancienneté constitue une variable proxy.

Le groupe B contient une proportion plus importante de clients récents.

Comme le modèle utilise l'ancienneté pour estimer le risque de fraude, les prédictions peuvent affecter différemment les deux groupes.

Les résultats de référence sont :

| Groupe | Taux de fausses alertes | Rappel |
| --- | ---: | ---: |
| A | 1.08 % | 84.62 % |
| B | 2.13 % | 85.51 % |

Le rapport des taux de fausses alertes est :

    2.13 / 1.08 = 1.97

Les clients honnêtes du groupe B subissent donc environ deux fois plus de fausses alertes.

Je choisirais principalement le False Positive Rate (FPR), correspondant à :

    FPR = FP / (FP + TN)

Cette métrique mesure la proportion de transactions légitimes incorrectement signalées.

Elle est particulièrement pertinente lorsque les fausses alertes peuvent pénaliser les clients honnêtes.

On peut également examiner l'Equalized Odds, qui compare les taux de faux positifs et les taux de vrais positifs entre les groupes.

L'objectif est d'analyser les différences de traitement tout en maintenant des performances satisfaisantes de détection.

L'absence d'une variable sensible dans les données d'entraînement ne garantit donc pas automatiquement l'équité d'un modèle.

### Question 7

**Orange partage la contribution de nuit entre deux colonnes et H2O donne des log-cotes : comment comparer honnêtement des explications venant d'outils différents ?**

Les outils d'explicabilité ne représentent pas toujours les contributions dans le même format.

Dans Orange, la variable catégorielle `nuit` peut être transformée en deux colonnes :

- nuit=0.
- nuit=1.

Pour retrouver la contribution de la variable d'origine, il faut regrouper ses contributions encodées.

Les contributions de référence sont approximativement +0.18 et +0.17, soit un total proche de +0.35 à +0.36 selon l'arrondi.

Dans H2O XGBoost, les contributions sont exprimées sous forme de log-cotes.

Les valeurs de référence sont :

| Élément | Contribution en log-cotes |
| --- | ---: |
| Valeur de base | -2.463 |
| montant | +3.023 |
| anciennete | +0.456 |
| freq_24h | -0.723 |
| nuit | +3.384 |

La somme des contributions est :

    -2.463 + 3.023 + 0.456 - 0.723 + 3.384 = 3.677

La fonction sigmoïde permet de transformer cette somme en probabilité :

    P = 1 / (1 + exp(-3.677))

On obtient une probabilité d'environ 0.975.

Pour comparer honnêtement différentes explications, il faut :

- Sélectionner la même observation.
- Identifier la même classe cible.
- Vérifier les unités de contribution.
- Regrouper les variables issues d'un encodage.
- Tenir compte des valeurs de base.
- Distinguer les explications additives et les approximations locales.
- Examiner les directions et les classements des contributions.
- Tenir compte des différences entre les modèles.

Il ne faut pas comparer directement une contribution de +0.36 exprimée en probabilité à une contribution de +3.384 exprimée en log-cotes.

La transformation sigmoïde s'applique à la somme des log-cotes, et non indépendamment à chaque contribution pour obtenir des contributions additives en probabilité.

### Question 8

**Le garde-fou 1 de l'étape 14 repère statut_enquete par son nom. Si la colonne fautive s'appelait montant_verifie, quel garde-fou la détecterait encore ? Calculez la part de la variable en tête.**

Le deuxième garde-fou vérifie si une seule variable concentre une proportion excessive de l'importance totale.

Il utilise la formule suivante :

    Part = importance maximale / somme des importances positives

Les importances de référence du modèle avec fuite sont :

| Variable | Importance |
| --- | ---: |
| statut_enquete | 0.754 |
| montant | 0.285 |
| nuit | 0.056 |
| anciennete | 0.046 |
| freq_24h | 0.045 |

La somme des importances positives est :

    0.754 + 0.285 + 0.056 + 0.046 + 0.045 = 1.186

La part de la variable dominante est :

    0.754 / 1.186 = 0.63575

Cela représente environ 63.6 % de l'importance totale.

Le seuil maximal autorisé par le deuxième garde-fou est fixé à 60 %.

Comme 63.6 % est supérieur à 60 %, le contrôle détecterait cette concentration anormale même si le nom de la variable était modifié.

Il faut également préciser que le premier garde-fou utilise une liste de variables autorisées :

    montant
    anciennete
    freq_24h
    nuit

Dans le code réel du TP, une variable appelée `montant_verifie` serait donc également rejetée par le premier garde-fou, puisqu'elle ne figure pas dans cette liste.

Si elle était naïvement ajoutée à la liste, le deuxième garde-fou resterait capable de signaler son importance excessive.

Ces deux contrôles sont complémentaires et ne suffisent pas à garantir l'absence de toute fuite de données.

### Question 9

**Quels éléments de ce TP permettraient de reconstituer la décision de Mme Benali dans six mois ?**

Pour reconstituer et expliquer une décision ancienne, il faut conserver les informations relatives à la transaction, au modèle et à son environnement d'exécution.

| Élément | Utilité |
| --- | --- |
| Données d'entrée | Retrouver les caractéristiques de la transaction |
| Version du modèle | Identifier le modèle réellement utilisé |
| Run ID MLflow | Retrouver l'expérimentation correspondante |
| Commit Git | Retrouver la version du code |
| Empreinte DVC | Retrouver la version des données |
| Hyperparamètres | Connaître la configuration du modèle |
| Dépendances Python | Recréer un environnement compatible |
| Score de fraude | Retrouver le résultat de la prédiction |
| Seuil de décision | Expliquer la classification obtenue |
| Contributions SHAP | Identifier les facteurs ayant influencé la décision |
| Explications LIME | Fournir une explication locale complémentaire |
| Fiche modèle | Connaître les performances, limites et usages prévus |
| Journaux Prefect | Retrouver les résultats des contrôles d'explicabilité |

Les artefacts graphiques produits dans ce TP comprennent notamment :

- reports/shap_global.png
- reports/shap_benali.png
- reports/shap_montant.png
- reports/pdp_ice.png
- reports/monotonie.png
- reports/h2o_shap.png

La fiche `MODEL_CARD.md` permet de documenter le modèle, ses performances, ses usages prévus et ses limites.

Pour reproduire précisément une explication, il faut également conserver les paramètres et les versions des outils XAI, les données de référence utilisées et les graines aléatoires.

Les données relatives aux décisions individuelles doivent être conservées dans un système sécurisé avec des règles de confidentialité appropriées.

MLflow permet de journaliser les artefacts du modèle, mais le service d'inférence doit également enregistrer les informations nécessaires à la traçabilité des décisions individuelles.

## Tableau de synthèse — Même dossier, cinq outils

Les valeurs ci-dessous correspondent aux résultats de référence de l'énoncé.

| Outil | Score de fraude | Deux facteurs principaux | Forme de l'explication | Nature | Code |
| --- | ---: | --- | --- | --- | --- |
| Random Forest + SHAP | 0.890 | Nuit, montant | Contributions en probabilité | Additive exacte pour la sortie expliquée | Python |
| Random Forest + LIME | 0.890 | Montant, nuit | Règles locales | Approximative | Python |
| EBM / InterpretML | 0.984 | Montant, nuit | Log-cotes | Additive exacte | Python |
| Orange Explain | 0.910 | Montant, nuit | Contributions en probabilité | Dépend de l'explainer utilisé | Low-code |
| H2O XGBoost | 0.975 | Nuit, montant | Log-cotes | Additive exacte pour la sortie brute | Python et H2O |

Malgré les différences entre les modèles, les outils identifient principalement le montant et le caractère nocturne comme facteurs importants.

Cette convergence renforce l'intérêt d'une analyse comparative, sans rendre les valeurs numériques directement interchangeables.

## Conclusion

Ce TP montre que la performance d'un modèle de Machine Learning ne suffit pas à garantir sa fiabilité.

Les techniques XAI permettent de comprendre les prédictions, de détecter certaines fuites de données, d'analyser l'équité et de faciliter la communication des décisions.

SHAP, LIME, Orange, H2O et InterpretML proposent des méthodes complémentaires.

L'intégration de ces techniques avec MLflow et Prefect permet de conserver les explications et d'automatiser certains contrôles avant la mise en production.

Les résultats numériques présentés comme références proviennent de l'énoncé du professeur et ne doivent pas être confondus avec de nouvelles mesures réalisées localement.
