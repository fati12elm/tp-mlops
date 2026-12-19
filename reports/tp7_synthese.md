
# TP7 — Synthèse comparative des outils MLOps

## 1. Objectif

Ce TP a permis d'automatiser un pipeline de Machine
Learning avec Prefect et Node-RED.

Prefect assure l'orchestration des tâches Python,
tandis que Node-RED permet de déclencher les
exécutions et de surveiller le modèle en service.

## 2. Comparaison des outils

| Critère | Prefect | Node-RED | CI/CD |
|---|---|---|---|
| Déclenchement | Planification ou exécution manuelle | Bouton, minuterie ou événement | Modification du code |
| Modification | Développeur Python | Utilisateur de l'interface graphique | Développeur |
| Gestion des échecs | États, logs et réessais | Nœud catch et alertes | Échec du pipeline CI |
| Versionnement | Scripts Python avec Git | Export JSON avec Git | Fichiers YAML avec Git |
| Utilisation | Orchestration de pipelines ML | Automatisation et surveillance | Tests et validation du code |

## 3. Résultats du TP

### Prefect

- Workflow : reentrainement-fraude
- Quatre tâches : rejouer_pipeline, lire_metriques,
  valider et notifier
- Score F1 du modèle accepté : 0.8636
- Seuil de validation : 0.82
- Modèle dégradé refusé : F1 = 0.2013
- Work Pool : pool-tp
- Déploiement : hebdomadaire
- Planification : chaque lundi à 6 h

### Node-RED

Flux 1 : Réentraîner d'un clic
- Déclenchement du workflow depuis Node-RED
- Communication avec l'API Prefect
- Affichage du nom et de l'état de l'exécution

Flux 2 : Surveiller le modèle
- Interrogation du modèle FLAML toutes les 10 secondes
- Détection des transactions suspectes
- Surveillance des pannes du service MLflow
- Enregistrement des incidents dans reports/alertes.log

## 4. Conclusion

Prefect permet d'orchestrer et de surveiller
des traitements récurrents écrits en Python.

Node-RED permet de relier ces traitements à des
événements et de créer des automatisations visuelles.

Les outils CI/CD permettent de tester et de valider
automatiquement le code lors des modifications.

Ces trois approches sont complémentaires dans
une architecture MLOps.
  
