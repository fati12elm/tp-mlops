# TP07 — Automatiser les workflows MLOps

## Questions du compte rendu

### Question 1

**Quelle différence de rôle entre un orchestrateur (Prefect), un outil d'automatisation Low-code (Node-RED) et une chaîne d'intégration continue ?**

Ces trois approches permettent d'automatiser certaines opérations, mais elles répondent à des besoins différents.

| Outil | Rôle principal | Exemple d'utilisation |
| --- | --- | --- |
| Prefect | Orchestration des workflows | Planifier et surveiller un pipeline de réentraînement |
| Node-RED | Automatisation graphique et événementielle | Surveiller une API et déclencher une alerte |
| Intégration continue (CI) | Vérification automatique du code | Exécuter des tests après un commit Git |

Prefect permet d'organiser un workflow composé de plusieurs tâches dépendantes.

Il gère notamment :

- L'ordre d'exécution des tâches.
- La planification.
- Les réessais automatiques.
- Les états des exécutions.
- Les journaux et les erreurs.

Node-RED permet de créer des flux d'automatisation à partir de noeuds graphiques.

Il est particulièrement adapté à la surveillance, aux communications HTTP, aux notifications et aux déclenchements par événements.

Une chaîne d'intégration continue, par exemple GitHub Actions, permet de vérifier automatiquement les modifications apportées au code source.

Elle peut exécuter les tests, analyser la qualité du code et vérifier la construction d'une image Docker.

Ces trois approches sont complémentaires : Prefect orchestre le pipeline, Node-RED réagit aux événements et la CI vérifie la qualité du code.

### Question 2

**Le workflow échoue à 6 h du matin un lundi. Comment l'équipe l'apprend-elle, et que doit-elle trouver ? Comment Node-RED pourrait-il aider ?**

Lorsqu'un workflow Prefect échoue, son exécution apparaît dans un état d'échec dans l'interface de supervision.

Cependant, l'équipe ne peut pas être informée immédiatement si aucune notification automatique n'a été configurée.

Il est donc nécessaire de mettre en place un système d'alertes capable de prévenir les responsables en cas d'échec.

L'équipe doit pouvoir retrouver :

- La date et l'heure de l'échec.
- Le nom du workflow.
- L'identifiant de l'exécution.
- La tâche responsable de l'erreur.
- Le message d'erreur.
- Les journaux d'exécution.
- Le nombre de tentatives effectuées.
- La configuration et les versions utilisées.

Ces informations permettent d'identifier rapidement l'origine du problème et de déterminer les actions nécessaires.

Node-RED peut surveiller périodiquement l'état des services ou interroger l'API de Prefect.

Lorsqu'un état d'échec est détecté, il peut déclencher une notification par e-mail, Microsoft Teams, Slack ou un autre canal configuré.

Il peut également enregistrer l'incident dans un fichier de journalisation, par exemple `reports/alertes.log`.

Cette surveillance réduit le temps nécessaire pour détecter et résoudre les incidents.

Un système d'alertes doit également éviter les notifications répétitives et signaler le retour à un état normal.

### Question 3

**Pourquoi avoir mis deux réessais sur la tâche de pipeline, mais aucun sur la tâche de validation ?**

La tâche d'exécution du pipeline peut échouer à cause d'un problème temporaire, par exemple :

- Une indisponibilité momentanée de MLflow.
- Une erreur de connexion.
- Une ressource temporairement inaccessible.
- Une surcharge du système.

Deux réessais permettent de relancer automatiquement cette tâche sans intervention humaine.

Avec deux réessais, la tâche peut être exécutée jusqu'à trois fois en comptant la tentative initiale.

En revanche, la tâche de validation vérifie si les résultats du modèle respectent les exigences définies, notamment le seuil minimal de F1-score.

Si le modèle obtient un score inférieur au seuil, il s'agit d'un échec de validation et non nécessairement d'une panne temporaire.

Relancer la même validation sur les mêmes résultats ne modifierait pas la performance du modèle.

Il faut donc identifier la cause de cette insuffisance, modifier éventuellement les données ou la configuration, puis effectuer un nouvel entraînement contrôlé.

| Tâche | Réessais | Justification |
| --- | ---: | --- |
| Exécution du pipeline | 2 | Tolérer certaines erreurs temporaires |
| Validation du modèle | 0 | Ne pas répéter une décision de validation déterministe |

Cette distinction permet d'éviter les réexécutions inutiles et de garantir la fiabilité du processus de validation.

### Question 4

**Le bouton du flux 1 permet à n'importe qui de relancer le réentraînement. Quels risques voyez-vous, et quelles protections ajouteriez-vous ?**

Un bouton de réentraînement accessible sans authentification peut présenter plusieurs risques.

Parmi ces risques :

- Des réentraînements non autorisés.
- Une consommation excessive des ressources informatiques.
- Le lancement simultané de plusieurs workflows.
- Une augmentation des coûts de calcul.
- La perturbation des autres services.
- L'utilisation de données ou de paramètres non validés.
- L'enregistrement de modèles inutiles.
- Une éventuelle mise en production non autorisée.

Pour sécuriser ce mécanisme, il est nécessaire d'ajouter plusieurs protections.

| Protection | Objectif |
| --- | --- |
| Authentification | Identifier la personne qui déclenche le workflow |
| Autorisation par rôle | Réserver le réentraînement aux utilisateurs autorisés |
| Limitation de fréquence | Éviter les déclenchements excessifs |
| Contrôle de concurrence | Empêcher plusieurs entraînements incompatibles simultanés |
| Validation des paramètres | Refuser les configurations invalides |
| Journalisation | Identifier qui a déclenché une action et quand |
| Validation du modèle | Vérifier les performances avant la promotion |
| Approbation de production | Empêcher un déploiement automatique non autorisé |

Il est également recommandé de séparer les droits permettant de lancer un entraînement de ceux permettant de promouvoir un modèle en production.

Le bouton de réentraînement doit déclencher une procédure contrôlée et non donner un accès illimité au pipeline.

### Question 5

**Expliquez l'incident de la règle otherwise (étape 8). Quelle leçon en tirer pour toute surveillance automatique ?**

Dans le flux Node-RED, un noeud Switch permet de distinguer les résultats du modèle.

La première règle identifie les transactions frauduleuses, représentées par la valeur 1.

Initialement, la seconde règle utilisait `otherwise`, ce qui signifie que toutes les autres valeurs étaient considérées comme des transactions normales.

Lorsque le service de prédiction est devenu indisponible, le noeud HTTP a transmis un message contenant le texte de l'erreur.

Ce message ne correspondait pas à la valeur 1.

Il a donc été envoyé vers la branche `otherwise` et affiché à tort comme une transaction normale.

Cette situation est dangereuse, car une panne technique ne doit jamais être interprétée comme une absence de fraude.

La correction consiste à utiliser des conditions explicites :

| Condition | Traitement |
| --- | --- |
| Prédiction égale à 1 | Transaction frauduleuse |
| Prédiction égale à 0 | Transaction normale |
| Autre valeur ou erreur HTTP | Erreur technique à traiter |

Un noeud Catch et des contrôles du code HTTP et du contenu de la réponse permettent de traiter les erreurs séparément.

La leçon principale est qu'une surveillance automatique doit distinguer trois situations :

1. Un résultat normal.
2. Un résultat métier anormal.
3. Une défaillance technique.

Il faut toujours tester les scénarios d'échec, et pas uniquement les cas où le service fonctionne correctement.

Une erreur technique ne doit jamais être transformée implicitement en résultat métier positif ou normal.

### Question 6

**Quels avantages et quels risques voyez-vous à configurer un flux dans une interface graphique plutôt que dans un fichier versionné ? L'export JSON règle-t-il tous les problèmes ?**

L'utilisation d'une interface graphique comme Node-RED permet de construire rapidement des workflows grâce au glisser-déposer et à la connexion de noeuds.

Les principaux avantages sont :

- La simplicité d'utilisation.
- La rapidité de prototypage.
- La visualisation des connexions entre les tâches.
- L'accessibilité pour les utilisateurs non programmeurs.
- La facilité de démonstration.
- L'intégration de nombreux services.

Cependant, une configuration graphique présente certains risques :

- Les modifications peuvent être réalisées sans historique Git.
- Les changements peuvent être difficiles à identifier.
- Plusieurs utilisateurs peuvent modifier le même flux.
- Des paramètres peuvent dépendre de l'environnement local.
- Une mauvaise configuration peut affecter immédiatement un service.
- Les tests automatisés peuvent être plus difficiles à organiser.

Node-RED permet d'exporter les workflows sous forme de fichiers JSON.

Dans notre projet, le fichier `nodered/flows.json` peut être enregistré dans Git.

Cela permet de :

- Conserver l'historique des modifications.
- Comparer plusieurs versions du flux.
- Restaurer une configuration précédente.
- Partager le workflow.
- Faciliter sa réinstallation.

Cependant, l'export JSON ne règle pas tous les problèmes.

Il est également nécessaire de conserver :

- Les versions de Node-RED.
- Les extensions et les noeuds installés.
- Les paramètres de configuration.
- Les variables d'environnement.
- Les tests.
- Les procédures de déploiement.

Les secrets et les identifiants doivent être gérés séparément et ne doivent pas être publiés dans Git.

Des règles de revue, de versionnement et de déploiement restent indispensables pour industrialiser un workflow Low-code.

### Question 7

**Quel événement, autre qu'une date ou un clic, pourrait déclencher le réentraînement ? Comment le détecteriez-vous ?**

Un événement pertinent pouvant déclencher le réentraînement est la dégradation des performances du modèle en production.

Cette dégradation peut être liée à plusieurs phénomènes :

- Une modification de la distribution des données (Data Drift).
- Une évolution des relations entre les variables et la cible (Concept Drift).
- Une augmentation du nombre de fraudes non détectées.
- Une baisse du F1-score ou du rappel.
- L'arrivée de nouvelles données étiquetées.

Pour détecter un Data Drift, il est possible de comparer régulièrement la distribution des données reçues en production avec celle des données de référence utilisées lors de l'entraînement.

Des indicateurs statistiques comme le Population Stability Index (PSI) ou des tests de comparaison de distributions peuvent être utilisés.

Lorsque les véritables étiquettes deviennent disponibles, il est également possible de recalculer les métriques du modèle.

Le workflow automatisé pourrait suivre les étapes suivantes :

    Collecter les données de production
                    |
    Calculer les indicateurs de surveillance
                    |
    Détecter une dérive ou une baisse de performance
                    |
             Déclencher une alerte
                    |
    Vérifier la disponibilité des données étiquetées
                    |
        Lancer le workflow Prefect
                    |
        Entraîner un nouveau modèle
                    |
          Valider les performances
                    |
       Enregistrer le modèle dans MLflow
                    |
        Approbation avant déploiement

Node-RED pourrait détecter l'événement ou recevoir une notification provenant du système de surveillance.

Prefect pourrait ensuite orchestrer le réentraînement.

Toutefois, une dérive des données ne signifie pas automatiquement que le modèle est devenu mauvais. Il faut analyser la situation et vérifier la qualité des nouvelles données avant de lancer un entraînement.

Le nouveau modèle ne doit être promu en production que s'il respecte les critères de validation définis.

## Conclusion

Ce TP montre l'importance de l'automatisation et de l'orchestration dans une démarche MLOps.

Prefect permet de planifier, exécuter et superviser les pipelines de Machine Learning.

Node-RED facilite les automatisations événementielles, la surveillance des services et le déclenchement d'alertes.

Git assure le versionnement des workflows, tandis que MLflow conserve la traçabilité des expérimentations et des modèles.

L'intégration de ces outils permet de construire une chaîne MLOps plus fiable, reproductible, sécurisée et capable de réagir aux incidents.
