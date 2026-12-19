# TP 11 - Projet fraude : modele + API REST + applications web et mobile

## API (dossier api/, port 8000)

    cd api
    pip install -r requirements.txt
    uvicorn api.main:app --host 0.0.0.0 --port 8000 --env-file .env

Ou dans un conteneur, depuis tp11-projet :

    docker build -t fraude-api:tp11 api
    docker run -d --name fraude-tp11 -p 8000:8000 --env-file api/.env fraude-api:tp11

Creer api/.env avec API_KEY et ORIGINES_WEB.
La cle de demonstration est cle-app-mobile-tp11.
Les origines web autorisees sont http://localhost:8081,http://localhost:8082.

Ne pas commiter le fichier .env.
Apres toute modification de .env, redemarrer l'API.

Verification CORS depuis api/ :

    python verifier_cors.py

## Applications web

Installer les dependances Flask et Django :

    pip install flask "django>=5.2,<5.3" requests python-dotenv

### Flask

    flask --app web_flask/app run --port 5000

### Django

    cd web_django
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver 8080

Historique Django : http://localhost:8080/admin/

## Applications mobiles

Parcours realises : Flutter et React Native.

### Flutter

    cd app_fraude
    flutter pub get
    flutter run -d web-server --web-hostname localhost --web-port 8082

Configuration : lib/config.dart

### React Native

    cd app_mobile
    npm ci
    npx expo start --clear --lan --port 8081

Configuration : src/config.js

Pour Chrome, utiliser http://localhost:8000.
Pour un telephone reel, utiliser l'adresse IPv4 du PC.
Connecter les deux appareils au meme reseau Wi-Fi.
Scanner le QR code avec Expo Go.

## Contrat API

POST /v1/predict
En-tete : X-API-Key

Envoi :
{montant, anciennete, freq_24h, nuit}

Reponse :
{fraude, probabilite, version_modele, id_requete}

Test : Mme Benali (1800, 30, 4, 1)
Probabilite : 0.8899
Verdict : Fraude probable
Version du modele : 1.0.0

## Ports

- 8000 : FastAPI
- 5000 : Flask
- 8080 : Django
- 8081 : React Native / Expo
- 8082 : Flutter Web
- 8998 : Serveur muet

## Serveur muet

    python muet.py

## Tracabilite Docker

    docker logs fraude-tp11

## Environnement utilise

- Windows
- Python 3.11 (local)
- Python 3.12 (Docker)
- Docker 29.9.3
- Django 5.2.20
- Flutter 3.50.1
- Dart 3.14.0
- Node.js 26.13.0
- npm 11.20.0
- Expo SDK 58
- iPhone avec Expo Go

---

# Questions du compte rendu - TP11

## Question 1

**Avec la version 1 du site Flask, un montant de -5 donne un verdict. Pourquoi le modèle ne proteste-t-il pas ? À quels endroits du projet vérifie-t-on maintenant les données ?**

### Réponse

Le modèle de Machine Learning Random Forest traite les valeurs numériques qui lui sont transmises. Il ne connaît pas automatiquement les règles métier du domaine bancaire.

Un montant négatif est une valeur numérique valide pour le modèle, même s'il est incohérent dans le contexte de notre application.

Dans la première version de Flask, le montant -5 était transmis directement au modèle sans vérification des bornes. Le modèle produisait donc une prédiction malgré la valeur incorrecte.

Dans notre projet, les données sont désormais contrôlées à plusieurs niveaux :

- Flask V2 : vérification explicite des types et des bornes avant la prédiction.
- Django : validation des champs du formulaire dans forms.py.
- FastAPI : validation automatique avec Pydantic.
- Flutter et React Native : gestion des saisies incorrectes et des erreurs retournées par l'API.

Cette validation à plusieurs niveaux permet de garantir la cohérence des données et d'éviter les prédictions fondées sur des entrées invalides.

## Question 2

**Le site Flask charge model.pkl, le site Django appelle l'API. Comparez les deux approches quand une nouvelle version du modèle est livrée.**

### Réponse

Dans Flask, le modèle model.pkl est chargé directement par l'application. Le site web et le modèle sont donc fortement liés.

Lorsqu'une nouvelle version du modèle est disponible, il faut remplacer le fichier model.pkl utilisé par Flask, puis redémarrer ou redéployer l'application afin de charger cette nouvelle version.

Dans Django, le modèle est hébergé dans une API FastAPI indépendante. Django transmet les caractéristiques de la transaction à l'API et récupère le résultat sous forme de JSON.

Lorsqu'une nouvelle version du modèle est livrée, il suffit de mettre à jour et de redéployer l'API. Le site Django ne nécessite aucune modification tant que le contrat de communication reste compatible.

Les avantages de l'approche par API sont :

- Séparation entre le modèle et les interfaces.
- Centralisation des prédictions.
- Maintenance simplifiée.
- Mise à jour indépendante du modèle.
- Utilisation du même modèle par plusieurs applications.
- Meilleure traçabilité des versions.

L'approche utilisée par Django est donc particulièrement adaptée à une architecture MLOps.

## Question 3

**Dans Django, à quoi servent models.py, forms.py, views.py, urls.py et admin.py ? Que garde la base du site que le journal de l'API ne garde pas, et pourquoi ?**

### Réponse

Les différents fichiers Django possèdent des responsabilités distinctes :

| Fichier | Rôle |
|---|---|
| models.py | Définit la structure des données enregistrées dans la base SQLite. |
| forms.py | Définit les formulaires et valide les données saisies. |
| views.py | Traite les requêtes, appelle FastAPI, enregistre les résultats et affiche la réponse. |
| urls.py | Associe les adresses URL aux vues Django. |
| admin.py | Configure l'interface d'administration et la consultation de l'historique. |

Dans notre projet, la base SQLite conserve notamment :

- La date de vérification.
- Le montant de la transaction.
- L'ancienneté du compte.
- Le nombre d'opérations sur 24 heures.
- L'indication d'une opération nocturne.
- Le verdict de fraude.
- La probabilité de fraude.
- La référence de la requête.

Le journal de l'API conserve principalement les informations techniques nécessaires à la surveillance du service :

- L'identifiant de la requête.
- La version du modèle.
- La probabilité calculée.
- La durée du traitement.

La base Django permet donc de conserver un historique métier détaillé, tandis que les journaux de FastAPI servent principalement à la supervision technique et à la traçabilité.

## Question 4

**Pourquoi l'application dans le navigateur (ports 8081 et 8082) a-t-elle besoin de CORS, alors que le site Django ou l'application sur un téléphone n'en ont pas besoin ? Que faire si une nouvelle page web tourne sur le port 8090 ?**

### Réponse

CORS signifie Cross-Origin Resource Sharing.

Les navigateurs appliquent une politique de sécurité appelée Same-Origin Policy, qui limite les communications entre des origines différentes.

Une origine est définie par le protocole, le nom d'hôte et le port.

Dans notre projet :

- React Native Web utilise le port 8081.
- Flutter Web utilise le port 8082.
- FastAPI utilise le port 8000.

Ces ports différents constituent des origines différentes. FastAPI doit donc autoriser explicitement les origines des applications web.

Django appelle FastAPI depuis son serveur Python avec la bibliothèque requests. Cette communication serveur à serveur n'est pas soumise aux restrictions CORS du navigateur.

De même, une application mobile native utilisant son client HTTP n'est généralement pas soumise à cette politique de sécurité des navigateurs.

Si une nouvelle application web fonctionne sur le port 8090, il faut ajouter son origine dans la variable ORIGINES_WEB du fichier api/.env :

    ORIGINES_WEB=http://localhost:8081,http://localhost:8082,http://localhost:8090

Il faut ensuite relancer l'API avec cette configuration. Dans le cas de Docker, il faut recréer le conteneur avec le fichier .env actualisé.

CORS ne remplace cependant pas l'authentification ni les autres mécanismes de sécurité de l'API.

## Question 5

**Que désigne localhost dans l'émulateur Android ? Pourquoi 10.0.2.2 échoue-t-il dans Chrome, et comment kIsWeb règle-t-il le problème ? Quelle adresse met-on pour un vrai téléphone ?**

### Réponse

Dans un émulateur Android, localhost désigne l'émulateur lui-même et non l'ordinateur sur lequel FastAPI est exécutée.

L'adresse spéciale 10.0.2.2 permet à l'émulateur Android standard d'accéder à l'ordinateur hôte.

Dans Chrome sur l'ordinateur, cette adresse spéciale n'est généralement pas accessible, car elle appartient au mécanisme réseau de l'émulateur Android.

Pour résoudre ce problème, Flutter utilise la constante kIsWeb :

    const urlApi = kIsWeb
        ? 'http://localhost:8000'
        : 'http://10.0.2.2:8000';

Lorsque Flutter est exécuté dans un navigateur, kIsWeb vaut true et l'application utilise localhost.

Lorsque Flutter est exécuté dans un émulateur Android, kIsWeb vaut false et l'application utilise 10.0.2.2.

Pour un véritable téléphone, il faut utiliser l'adresse IP locale de l'ordinateur qui héberge FastAPI.

Dans notre réalisation, React Native a été testé sur un iPhone réel avec Expo Go en utilisant l'adresse :

    http://192.168.1.109:8000

Le téléphone et l'ordinateur étaient connectés au même réseau Wi-Fi.

L'adresse IP doit être adaptée si elle change. Pour un appareil physique utilisant Flutter, il faut également adapter la configuration à l'adresse IP réelle de l'ordinateur.

## Question 6

**Pourquoi teste-t-on la couche service (étape 12) avant d'écrire l'écran ? Que se passerait-il au cas 5 sans délai d'attente ?**

### Réponse

La couche service est responsable de la communication entre l'application mobile et FastAPI.

Elle assure notamment :

- La construction des requêtes HTTP.
- L'envoi de la clé API.
- La transmission des données JSON.
- La récupération et l'interprétation des réponses.
- La gestion des codes d'erreur HTTP.
- La gestion des problèmes réseau.
- La gestion du délai d'attente.

Tester cette couche indépendamment de l'interface graphique permet d'identifier plus facilement les erreurs de communication et de vérifier que le contrat de l'API est respecté.

Dans le cas 5, le serveur muet accepte la connexion mais ne renvoie aucune réponse.

Sans délai d'attente, l'application pourrait rester dans l'état de chargement pendant une durée indéterminée, jusqu'à une éventuelle interruption réseau.

Dans notre projet, un délai maximal de huit secondes est configuré dans les services Flutter et React Native.

Lorsque ce délai est dépassé, l'application affiche :

    Le service ne repond pas, reessayez.

L'utilisateur peut ensuite effectuer une nouvelle tentative.

## Question 7

**Citez les quatre états de l'écran et expliquez pourquoi le bouton est désactivé pendant l'appel.**

### Réponse

Les quatre états de l'interface mobile sont :

| État | Description |
|---|---|
| Initial | Le formulaire est disponible et aucune prédiction n'est affichée. |
| Chargement | Une requête est en cours et un indicateur de chargement est affiché. |
| Succès | Le verdict, la probabilité, la version du modèle et la référence sont affichés. |
| Erreur | Un message explicite informe l'utilisateur du problème rencontré. |

Pendant l'appel à FastAPI, le bouton Verifier est temporairement désactivé.

Cette désactivation permet :

- D'éviter les clics multiples.
- D'empêcher les requêtes simultanées inutiles.
- De limiter la surcharge du serveur.
- De réduire le risque de résultats incohérents.
- D'améliorer l'expérience utilisateur.

Le bouton redevient disponible lorsque la requête se termine, qu'elle réussisse ou qu'elle échoue.

Ces quatre états ont été implémentés dans Flutter et React Native.

## Question 8

**À l'étape 15, l'API est passée d'uvicorn à un conteneur sans modification des applications. Qu'est-ce qui l'a rendu possible ?**

### Réponse

Cette migration a été rendue possible grâce à la stabilité du contrat de l'API et à la séparation entre les applications clientes et le service de prédiction.

Avant la conteneurisation, FastAPI était exécutée directement avec Uvicorn.

Après la conteneurisation, Uvicorn continue à exécuter FastAPI, mais à l'intérieur d'un conteneur Docker.

Les éléments suivants restent identiques :

- Le port 8000.
- L'adresse utilisée par les applications.
- L'endpoint POST /v1/predict.
- L'en-tête X-API-Key.
- Le format JSON des données envoyées.
- Le format JSON des réponses.
- Les règles de validation.
- Le modèle de prédiction.

Docker expose le port du conteneur sur le port 8000 de l'ordinateur grâce à l'option -p 8000:8000.

Les applications continuent donc à communiquer avec la même interface réseau, indépendamment de l'environnement interne d'exécution.

Cette compatibilité a été vérifiée avec Flutter, React Native et Django.

## Question 9

**La clé cle-app-mobile-tp11 est lue par Django dans .env, mais écrite dans la configuration de l'application mobile. Dans quel cas reste-t-elle secrète ? Que mettre en place pour une application grand public ?**

### Réponse

Dans Django, la clé API est conservée côté serveur. Elle n'est pas directement transmise au navigateur de l'utilisateur.

Elle peut donc rester secrète si le fichier .env est correctement protégé, si les journaux ne l'exposent pas et si elle n'est pas déposée dans Git.

Dans Flutter et React Native, la clé est intégrée au code ou aux fichiers de configuration de l'application.

Une personne possédant l'application peut potentiellement analyser son contenu et récupérer cette clé. Elle ne doit donc pas être considérée comme un véritable secret.

Dans notre projet, cle-app-mobile-tp11 est uniquement une clé de démonstration pédagogique.

Pour une application destinée au grand public, il faudrait mettre en place :

- Une authentification individuelle des utilisateurs.
- Un système OAuth 2.0 ou OpenID Connect adapté aux applications mobiles.
- Des jetons d'accès à durée de vie limitée.
- Un contrôle des autorisations côté serveur.
- Une communication HTTPS sécurisée.
- Une limitation du nombre de requêtes.
- Une gestion sécurisée des secrets côté serveur.
- Une surveillance des accès et des tentatives abusives.

Les clés privées et les secrets permanents ne doivent pas être intégrés dans une application distribuée au public.

## Question 10

**Android refuse le HTTP en clair par défaut. Que faut-il changer avant de publier l'application, côté API et côté application ?**

### Réponse

Le protocole HTTP transmet les données sans chiffrement. Les informations échangées peuvent donc être interceptées sur le réseau.

Dans notre environnement pédagogique local, HTTP a été utilisé pour faciliter les tests de communication avec FastAPI.

Pour une publication en production, il faut sécuriser les communications avec HTTPS.

Côté API :

- Déployer FastAPI sur un serveur accessible.
- Configurer un nom de domaine.
- Installer un certificat TLS valide et reconnu.
- Configurer HTTPS directement ou derrière un reverse proxy.
- Protéger les secrets et les accès à l'API.
- Rediriger ou désactiver les accès HTTP non sécurisés.

Côté application :

- Remplacer les adresses HTTP par des adresses HTTPS.
- Supprimer les autorisations temporaires permettant le HTTP en clair.
- Vérifier la validité des certificats TLS.
- Conserver les mécanismes de validation des certificats.
- Utiliser une authentification adaptée à la production.

Exemple d'adresse de production :

    https://api.exemple.com

HTTPS permet de protéger la confidentialité et l'intégrité des échanges, notamment les données bancaires et les informations d'authentification.

---

## Conclusion générale

Ce TP11 nous a permis de construire une architecture complète de détection de fraude bancaire associant un modèle de Machine Learning, une API REST et plusieurs interfaces web et mobiles.

Nous avons réalisé les applications Flask et Django, ainsi que les deux parcours mobiles Flutter et React Native.

L'application React Native a également été testée sur un véritable iPhone avec Expo Go.

La conteneurisation de FastAPI avec Docker a permis de démontrer l'indépendance entre le service de prédiction et les applications clientes.

Le scénario de référence de Mme Benali retourne une probabilité de fraude de 0.8899 avec la version 1.0.0 du modèle.

Les huit scénarios de robustesse ont été réalisés, notamment les données invalides, la mauvaise clé API, l'indisponibilité du conteneur, le serveur muet, l'absence de CORS et la perte de connexion sur téléphone.

Le projet est documenté, versionné avec Git et accompagné de 60 captures d'écran.

Ce travail illustre les principes du MLOps : déploiement, reproductibilité, séparation des composants, validation, sécurité, supervision et traçabilité.

