# TP 9 - Conteneurisation Docker et deploiement Kubernetes

## 1. Presentation

Ce TP porte sur la conteneurisation et le deploiement d'un modele de Machine Learning pour la detection de fraude bancaire.

Le projet reutilise le modele entraine lors des TP MLOps precedents.

L'objectif est de deployer une API FastAPI avec Docker, puis de gerer son execution et sa disponibilite avec Kubernetes.

## 2. Objectifs

- Comprendre les images et les conteneurs Docker.
- Conteneuriser une API de prediction avec FastAPI.
- Optimiser la construction des images avec le cache Docker.
- Exporter et importer une image Docker.
- Creer un cluster Kubernetes local avec kind.
- Deployer une application avec Deployment et Service.
- Tester la repartition des requetes entre plusieurs pods.
- Demonstrer le scaling et l'auto-reparation.
- Realiser un Rolling Update sans interruption.
- Simuler une panne et effectuer un rollback.

## 3. Technologies utilisees

| Technologie | Role |
|---|---|
| Python 3.12 | Environnement du conteneur |
| FastAPI | API REST de prediction |
| scikit-learn 1.9.1 | Modele de Machine Learning |
| Docker Desktop | Conteneurisation |
| Kubernetes | Orchestration |
| kind 0.33.0 | Cluster Kubernetes local |
| kubectl 1.36.1 | Administration Kubernetes |
| VS Code | Developpement |
| Git | Versionnement |

## 4. Structure du projet

```text
fraude-api/
|
|-- api/
|   |-- main.py
|   |-- client.py
|
|-- models/
|   |-- model.pkl
|
|-- k8s/
|   |-- deployment.yaml
|   |-- service.yaml
|
|-- requirements.txt
|-- Dockerfile
|-- .dockerignore
|-- README.md
```

## 5. Architecture

Le modele de detection de fraude est expose par une API FastAPI.

Architecture de deploiement :

```text
Client HTTP
    |
    v
Kubernetes Service
    |
    v
Kubernetes Deployment
    |
    +---- Pod 1 : FastAPI + modele ML
    |
    +---- Pod 2 : FastAPI + modele ML
```

Le Service Kubernetes fournit une adresse unique et repartit les requetes entre les pods disponibles.

## 6. API de prediction

### GET /health

Verifie la disponibilite du service.

### POST /predict

Recoit une transaction contenant quatre variables :

- montant
- anciennete
- freq_24h
- nuit

Exemple de transaction :

```json
{
  "montant": 1800,
  "anciennete": 30,
  "freq_24h": 4,
  "nuit": 1
}
```

Resultat reel avec le modele utilise :

```json
{
  "fraude": true,
  "probabilite": 0.6738,
  "version": "1.0"
}
```

La reponse complete comprend aussi le champ `hote`.

Remarque : l'enonce attend 0.8899. Le modele disponible dans ce projet produit 0.6738. Cette valeur a ete confirmee en local, dans Docker et dans Kubernetes.

## 7. Partie A - Docker

### Construction de l'image

```powershell
docker build -t fraude-api:1.0 .
```

### Execution du conteneur

```powershell
docker run -d --name fraude -p 8000:8000 fraude-api:1.0
```

### Verification

```powershell
docker ps
Invoke-RestMethod http://localhost:8000/health
```

Documentation interactive :

http://localhost:8000/docs

### Observation et nettoyage

```powershell
docker logs fraude
docker stats --no-stream fraude
docker stop fraude
docker rm fraude
```

## 8. Optimisation du cache Docker

Deux organisations du Dockerfile ont ete comparees.

| Construction | Duree mesuree |
|---|---:|
| Construction initiale | 84.4 s |
| Reconstruction optimisee | 1.6 s |
| Reconstruction non optimisee | 102.9 s |

Le Dockerfile optimise installe les dependances avant de copier le code de l'application.

Les couches contenant les bibliotheques peuvent ainsi etre reutilisees lorsque seul le code change.

La reconstruction non optimisee est environ 64.3 fois plus lente.

## 9. Portabilite Docker

L'image a ete exportee dans un fichier TAR puis rechargee.

```powershell
docker save -o fraude-api-1.0.tar fraude-api:1.0
docker load -i fraude-api-1.0.tar
```

Resultats :

- Taille de l'archive : 150.90 Mio
- Image avant export : 330ad290a183
- Image apres import : 330ad290a183

L'identifiant est reste identique, ce qui confirme la portabilite de l'image.

## 10. Partie B - Kubernetes

### Creation du cluster

```powershell
kind create cluster --name tp-mlops
kubectl get nodes
```

### Chargement de l'image

```powershell
kind load docker-image fraude-api:1.0 --name tp-mlops
```

### Deploiement

```powershell
kubectl apply -f k8s/
kubectl get deployments,services,pods
```

Le Deployment maintient initialement deux pods.

Le Service expose l'application dans le cluster sur le port 80.

### Acces depuis Windows

```powershell
kubectl port-forward service/fraude-api 8080:80
```

L'API est alors accessible sur :

http://localhost:8080/docs

## 11. Repartition des requetes

### Test avec 2 pods

Commande :

```powershell
kubectl run client --rm -i --restart=Never --image=fraude-api:1.0 -- python api/client.py 10
```

Resultats :

- Pod 1 : 59 requetes
- Pod 2 : 55 requetes
- Total : 114 requetes
- Erreurs : 0

Le Service Kubernetes repartit les requetes entre les deux pods.

## 12. Scaling horizontal

Commande :

```powershell
kubectl scale deployment fraude-api --replicas=4
```

Resultats :

| Pod | Requetes |
|---|---:|
| s224d | 18 |
| rs5t4 | 23 |
| 25jlw | 17 |
| tj8gh | 16 |
| Total | 74 |

Les quatre pods sont devenus operationnels.

Aucune erreur n'a ete detectee pendant le test.

## 13. Auto-reparation

Un pod a ete supprime volontairement.

Pod supprime :

fraude-api-7b597b698c-rs5t4

Nouveau pod cree automatiquement :

fraude-api-7b597b698c-cn2kb

Le nouveau pod est devenu `1/1 Running`.

Kubernetes a restaure automatiquement les quatre replicas attendus.

Le Deployment a ensuite ete ramene a deux replicas.

## 14. Rolling Update

Une version 2.0 a ete construite et deployee progressivement.

Commandes :

```powershell
docker build -t fraude-api:2.0 .
kind load docker-image fraude-api:2.0 --name tp-mlops
kubectl set image deployment/fraude-api api=fraude-api:2.0
kubectl rollout status deployment/fraude-api
```

Resultats mesures :

- Requetes traitees : 391
- Erreurs : 0
- Coexistence temporaire des versions 1.0 et 2.0
- Remplacement progressif des anciens pods

La mise a jour s'est effectuee sans interruption observee du service.

## 15. Simulation de panne et rollback

Une version 2.1 volontairement defectueuse a ete creee.

Erreur introduite :

```python
modele = joblib.load("models/modele.pkl")
```

Le fichier `modele.pkl` n'existant pas, le nouveau conteneur echoue au demarrage.

Erreur observee :

```text
FileNotFoundError:
No such file or directory: 'models/modele.pkl'
```

Resultats :

- Pod defectueux : 0/1 Error
- Trois redemarrages observes
- Mise a jour non terminee
- Deux pods de version 2.0 toujours disponibles

Retour arriere :

```powershell
kubectl rollout undo deployment/fraude-api
kubectl rollout status deployment/fraude-api
```

Le rollback a restaure la version 2.0 avec deux pods fonctionnels.

## 16. Nettoyage

Commandes executees :

```powershell
kubectl delete -f k8s/
kind delete cluster --name tp-mlops
docker rmi fraude-api:2.0 fraude-api:2.1
Remove-Item fraude-api-1.0.tar
```

L'image `fraude-api:1.0` et les fichiers du projet ont ete conserves.

## 17. Conclusion

Ce TP a permis de mettre en pratique les principales techniques de conteneurisation et d'orchestration des applications intelligentes.

Docker a permis de construire un environnement reproductible et portable.

Kubernetes a permis de demontrer :

- La haute disponibilite avec plusieurs replicas.
- La repartition des requetes.
- Le scaling horizontal.
- L'auto-reparation des pods.
- La mise a jour progressive sans erreur observee.
- Le rollback apres une version defectueuse.

La prediction obtenue est identique dans les trois environnements testes : 0.6738.

Cette valeur differe de la reference 0.8899 de l'enonce, ce qui indique qu'une verification du modele de reference reste necessaire.

Le projet constitue une mise en pratique des principes MLOps de deploiement, de reproductibilite et de disponibilite des services de Machine Learning.

## 18. Questions du compte rendu

### Question 1

**Expliquez la différence entre une image et un conteneur à partir de l'étape 1. Après une modification de api/main.py, que faut-il faire pour que le conteneur utilise le nouveau code ?**

Une image Docker est un ensemble de couches contenant le code source, les bibliothèques, les dépendances et la configuration nécessaires à l'exécution d'une application.

Dans notre projet, l'image `fraude-api:1.0` contient notamment :

- Python 3.12.
- FastAPI.
- Scikit-learn.
- Le code de l'API.
- Le modèle de détection de fraude.

Un conteneur Docker est une instance créée à partir d'une image et pouvant être exécutée.

Plusieurs conteneurs peuvent être créés à partir de la même image.

Lorsque le fichier `api/main.py` est modifié, l'image existante ne contient pas automatiquement le nouveau code.

Il faut reconstruire une image :

    docker build -t fraude-api:1.1 .

Puis arrêter et supprimer l'ancien conteneur :

    docker stop fraude
    docker rm fraude

Enfin, il faut créer un nouveau conteneur à partir de la nouvelle image :

    docker run -d --name fraude -p 8000:8000 fraude-api:1.1

Le nouveau conteneur utilise alors le code mis à jour.

### Question 2

**Pourquoi requirements.txt utilise-t-il == ? Que risquerait-on avec scikit-learn sans version, sachant que le modèle a été entraîné avec la 1.9.1 ?**

L'opérateur `==` permet de fixer précisément la version d'une bibliothèque Python.

Dans notre projet, le modèle a été entraîné avec scikit-learn 1.9.1.

La configuration des dépendances doit donc conserver une version compatible :

    scikit-learn==1.9.1

Sans version fixée, pip pourrait installer une version plus récente lors d'une nouvelle construction de l'image.

Cela pourrait provoquer :

- Une incompatibilité avec le modèle sérialisé.
- Une erreur lors du chargement du fichier model.pkl.
- Une modification du comportement de certaines fonctions.
- Des prédictions différentes.
- Une impossibilité de reproduire exactement l'environnement initial.

Le versionnement des dépendances améliore donc la reproductibilité du modèle et la stabilité du déploiement.

Pour une reproductibilité plus complète, il faut également conserver les versions des dépendances indirectes et de l'image de base Docker.

### Question 3

**Donnez vos deux durées de reconstruction de l'étape 9 et expliquez l'écart avec les notions de couche et de cache.**

Les durées réellement mesurées pendant notre TP sont :

| Type de construction | Durée |
| --- | ---: |
| Construction initiale | 84.4 secondes |
| Reconstruction optimisée | 1.6 seconde |
| Reconstruction non optimisée | 102.9 secondes |

Le rapport entre les deux durées de reconstruction est :

    102.9 / 1.6 = 64.3125

La reconstruction non optimisée est donc environ 64.3 fois plus lente.

Docker construit une image en plusieurs couches.

Lorsqu'une instruction et ses dépendances restent inchangées, Docker peut réutiliser la couche correspondante depuis son cache.

Dans le Dockerfile optimisé, le fichier requirements.txt est copié avant le code de l'application :

    COPY requirements.txt .
    RUN pip install --no-cache-dir -r requirements.txt
    COPY api/ ./api/

Lorsque seul le code change, les couches contenant les dépendances restent valides et peuvent être réutilisées.

Dans le Dockerfile non optimisé, la copie du projet intervient avant l'installation des dépendances :

    COPY . .
    RUN pip install --no-cache-dir -r requirements.txt

Chaque modification du code peut invalider la couche de copie ainsi que les couches suivantes.

Les bibliothèques doivent alors être réinstallées.

L'ordre des instructions du Dockerfile a donc un impact important sur le temps de reconstruction.

### Question 4

**Quelle est la différence entre RUN et CMD ? Pourquoi --host 0.0.0.0 ? EXPOSE 8000 suffit-il à rendre le service joignable depuis votre machine ?**

L'instruction RUN exécute une commande pendant la construction de l'image Docker.

Elle est utilisée notamment pour installer les dépendances :

    RUN pip install --no-cache-dir -r requirements.txt

L'instruction CMD définit la commande exécutée par défaut lors du démarrage d'un conteneur.

Dans notre projet, elle permet de démarrer le serveur Uvicorn :

    CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]

L'adresse 0.0.0.0 permet au serveur d'écouter sur toutes les interfaces réseau IPv4 du conteneur.

Si le serveur écoutait uniquement sur 127.0.0.1, il ne serait accessible que depuis l'environnement local du conteneur.

L'instruction EXPOSE 8000 documente le port utilisé par l'application, mais ne publie pas automatiquement ce port sur la machine hôte.

Pour rendre le service accessible depuis Windows, il faut publier le port :

    docker run -d --name fraude -p 8000:8000 fraude-api:1.0

L'API devient alors accessible sur :

    http://localhost:8000

### Question 5

**Quel est le rôle du Deployment, du Service et de l'étiquette app: fraude-api ? Que se passerait-il si le selector du Service indiquait app: fraude ?**

Le Deployment Kubernetes est chargé de maintenir l'état désiré de l'application.

Dans notre projet, il maintient initialement deux replicas de l'API de détection de fraude.

Il assure notamment :

- La création des pods.
- Le maintien du nombre de replicas.
- Le remplacement des pods défaillants.
- Les mises à jour progressives.
- Le retour à une version précédente.

Le Service Kubernetes fournit une adresse réseau stable permettant d'accéder à l'application et de répartir les requêtes entre les pods disponibles.

L'étiquette `app: fraude-api` permet d'identifier les pods appartenant à notre application.

Le Service utilise un selector correspondant à cette étiquette :

    selector:
      app: fraude-api

Si le selector indiquait `app: fraude`, il ne correspondrait plus aux étiquettes des pods de notre application.

En l'absence d'autres pods portant cette étiquette, le Service ne disposerait d'aucune destination valide.

Les pods pourraient être opérationnels, mais les clients ne pourraient pas accéder correctement à l'API par l'intermédiaire du Service.

La cohérence entre les labels et les selectors est donc indispensable.

### Question 6

**Pourquoi les pods passent-ils par 0/1 avant 1/1 ? Sans readinessProbe, que se serait-il passé pour les clients lors du déploiement de la version 2.1 ?**

L'état 0/1 signifie que le conteneur du pod n'est pas encore considéré comme prêt.

Pendant le démarrage, l'application doit notamment :

- Initialiser Python.
- Importer les bibliothèques.
- Charger le modèle de Machine Learning.
- Démarrer Uvicorn.
- Rendre l'API opérationnelle.

La readinessProbe interroge le point de terminaison `/health` afin de vérifier si le service peut recevoir des requêtes.

Une fois cette vérification réussie, le pod passe à l'état 1/1 et peut recevoir du trafic.

Lors du déploiement de la version 2.1, nous avons volontairement introduit une erreur dans le chemin du modèle :

    modele = joblib.load("models/modele.pkl")

Le fichier modele.pkl n'existait pas.

Les résultats réellement observés sont :

- Pod défectueux dans l'état 0/1 Error.
- Trois redémarrages observés.
- Déploiement non terminé.
- Deux pods de version 2.0 toujours disponibles.

La readinessProbe constitue une protection contre l'envoi de requêtes vers un pod qui n'est pas prêt.

Sans cette vérification, Kubernetes pourrait considérer un conteneur comme disponible avant que son application soit réellement opérationnelle.

Cela pourrait provoquer des échecs de requêtes ou une interruption pendant une mise à jour.

Dans notre cas précis, le conteneur de version 2.1 échouait également au démarrage. Kubernetes pouvait donc détecter sa panne indépendamment de la readinessProbe.

Nous avons ensuite effectué un rollback :

    kubectl rollout undo deployment/fraude-api

La version 2.0 a été restaurée avec deux pods fonctionnels.

### Question 7

**Combien d'erreurs le client a-t-il comptées pendant la mise à jour de l'étape 18 ? À quoi sert la ligne preStop ?**

Pendant le Rolling Update de la version 1.0 vers la version 2.0, nous avons obtenu les résultats suivants :

| Indicateur | Résultat réel |
| --- | ---: |
| Requêtes traitées | 391 |
| Nombre d'erreurs | 0 |
| Taux d'erreur observé | 0 % |

Les deux versions de l'application ont coexisté temporairement pendant le remplacement progressif des pods.

Aucune interruption n'a été observée pendant ce test.

La configuration preStop permet de définir une action à effectuer avant l'arrêt d'un conteneur.

Dans le Deployment de ce TP :

    lifecycle:
      preStop:
        exec:
          command: ["sleep", "5"]

Cette temporisation laisse un délai de cinq secondes avant l'arrêt effectif de l'application.

Elle contribue à laisser le temps au retrait du pod des destinations du Service de se propager et aux requêtes en cours de se terminer.

Cela réduit le risque d'interruption lors du remplacement des pods.

Le hook preStop doit être associé à une stratégie d'arrêt correcte, à un délai de terminaison suffisant et à la readinessProbe.

Il ne garantit pas à lui seul l'absence d'erreurs dans toutes les situations.

### Question 8

**Remplissez le tableau avantage / mesure obtenue pour la cohérence, la portabilité et l'évolutivité.**

Les résultats réellement obtenus pendant notre TP sont les suivants.

| Avantage | Mesure obtenue |
| --- | --- |
| Cohérence | Score de fraude de 0.6738 dans les trois environnements : local, Docker et Kubernetes. |
| Portabilité | Image exportée dans une archive TAR de 150.90 Mio puis importée avec succès. Identifiant conservé : 330ad290a183. |
| Optimisation | Reconstruction Docker optimisée en 1.6 s contre 102.9 s pour la version non optimisée. |
| Répartition des requêtes | 114 requêtes réparties entre deux pods, avec 59 et 55 requêtes et aucune erreur. |
| Évolutivité | Passage de deux à quatre replicas. Les quatre pods ont traité respectivement 18, 23, 17 et 16 requêtes, soit 74 requêtes sans erreur. |
| Auto-réparation | Après suppression d'un pod, Kubernetes a créé automatiquement un nouveau pod pour restaurer les quatre replicas attendus. |
| Haute disponibilité | Rolling Update avec 391 requêtes traitées et aucune erreur observée. |
| Tolérance aux défaillances | Version 2.1 défectueuse détectée, maintien de deux pods opérationnels de version 2.0. |
| Rollback | Retour réussi vers la version 2.0 avec deux pods fonctionnels. |

Concernant l'auto-réparation, les pods observés sont :

- Pod supprimé : fraude-api-7b597b698c-rs5t4.
- Nouveau pod : fraude-api-7b597b698c-cn2kb.
- État final : 1/1 Running.

Il faut noter que le nombre total de requêtes avec deux et quatre pods provient de tests de durées différentes.

Ces valeurs démontrent que les requêtes ont été réparties entre les replicas, mais elles ne suffisent pas à mesurer une accélération proportionnelle du débit.

Concernant la cohérence des prédictions, l'énoncé du professeur indique une valeur de référence de 0.8899.

Le modèle effectivement disponible dans notre projet a produit une valeur de 0.6738.

Cette valeur a été confirmée dans les trois environnements.

Le test de cohérence est donc réussi pour le modèle utilisé, même si son score diffère de celui de référence. L'identification exacte de l'origine de cette différence nécessiterait une vérification des versions des modèles.

## 19. Conclusion du compte rendu

Les résultats obtenus démontrent les avantages de Docker et de Kubernetes dans une démarche MLOps.

Docker garantit un environnement de déploiement portable et permet d'optimiser la construction des images grâce au cache.

Kubernetes permet de maintenir les replicas attendus, de répartir les requêtes, de remplacer les pods défaillants et d'effectuer des mises à jour progressives.

Notre expérimentation a notamment permis de traiter 391 requêtes sans erreur pendant le Rolling Update et de restaurer une version fonctionnelle après le déploiement d'une version défectueuse.

Ces résultats illustrent l'importance de la conteneurisation, de l'orchestration et de la supervision pour le déploiement fiable des modèles de Machine Learning.
