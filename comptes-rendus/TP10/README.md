# TP 10 - Bilan des tests de performance et de securite

## 1. Objectif

Construire, tester, deployer et securiser une API REST de detection
de fraude utilisant un modele de Machine Learning.

Technologies : Python, FastAPI, Flask, Pydantic, scikit-learn,
Uvicorn, HTTPS et Docker.

## 2. Mesures de performance (etapes 6 et 7)

| Mesure | Debit (req/s) | Mediane (ms) | p95 (ms) |
|--------|---------------|--------------|----------|
| Modele charge une seule fois | Non releve | 2065.9 | 2093.8 |
| Modele recharge a chaque appel | Non releve | 2103.3 | 2130.0 |
| 1 processus, 20 clients | 9 | 2096.4 | 2407.1 |
| 2 processus, 20 clients | 9 | 2081.4 | 2492.7 |

Les tests de chargement ont utilise 200 requetes.

Les tests de concurrence ont utilise 400 requetes
avec 20 clients simultanes.

Observations :
- Le modele charge une seule fois presente une mediane plus faible.
- Avec 20 clients, les deux configurations atteignent environ 9 req/s.
- L'ajout d'un deuxieme processus n'a pas ameliore le debit mesure.
- Les temps dependent de l'environnement local et de la charge.

## 3. Securite (etapes 9 a 16)

| Pratique | Attaque ou verification | Brouillon | Version securisee |
|----------|-------------------------|-----------|-------------------|
| 1. HTTPS | Espion reseau | HTTP non chiffre, risque d'interception | HTTPS, donnees chiffrees |
| 2. Cle API | Dictionnaire de 14 cles | Cle admin trouvee, HTTP 200 | 14 tentatives refusees, HTTP 401 |
| 3. Secrets | Docker history et printenv | Cle integree dans l'image | Aucun secret integre dans l'image |
| 4. Validation | Six entrees piegees | Trois HTTP 200 et trois HTTP 500 | Six HTTP 422 |
| 5. Limite de debit | 100 requetes | 100 HTTP 200 | 60 HTTP 200 et 40 HTTP 429 |
| 6. Erreurs discretes | montant = abc | Trace de 4888 caracteres avant correction | HTTP 422, 151 caracteres |
| 7. Sans privileges | whoami et touch dans models | root, creation autorisee | app, Permission denied |
| 8. Journal | Lecture des logs | Cle et donnees client visibles | Identifiant, version, probabilite et duree |

## 4. Correction des erreurs du brouillon

Configuration initiale :
    debug=True

Configuration apres correction :
    debug=False

Avant correction :
    HTTP 500 - 4888 caracteres
    Chemins internes, bibliotheques et instruction fautive visibles.

Apres correction :
    HTTP 500 - 21 caracteres
    Internal Server Error

La trace reste disponible dans les journaux du serveur,
mais elle n'est plus renvoyee au client HTTP.

## 5. Resultats Docker

Image vulnerable :
    fraude-api:mauvais
    Utilisateur : root (UID 0)
    Ecriture dans models/ : autorisee

Image securisee :
    fraude-api:securisee
    Utilisateur : app (UID 1000)
    Ecriture dans models/ : Permission denied

La prediction depuis le conteneur securise a retourne :
    HTTP 200
    fraude : true
    probabilite : 0.8899
    version_modele : 1.0.0

## 6. Conclusion generale

Les experiences montrent que la securisation d'une API de
Machine Learning exige plusieurs protections complementaires :

- HTTPS pour proteger les communications.
- Une cle API forte fournie au moment du deploiement.
- Une validation stricte des donnees avec Pydantic.
- Une limitation du nombre de requetes.
- Des messages d'erreur sans divulgation de code interne.
- Un conteneur Docker execute sans privileges root.
- Des journaux utiles a la supervision, sans secrets.

Les essais effectues mettent en evidence les faiblesses
du brouillon et les protections de l'API securisee.

Limite connue : le compteur de requetes est en memoire et
n'est pas partage entre plusieurs processus. En production,
une passerelle ou Redis serait preferable.

Remarque : l'API brouillon utilise toujours une cle codee
en dur et journalise des donnees sensibles. Elle reste une
version de demonstration volontairement vulnerable.

## 7. Questions du compte rendu

### Question 1

**Pour montant=abc, Flask a répondu 500 et FastAPI 422 (étape 2). Lequel aide le développeur de l'application cliente, et pourquoi ?**

FastAPI aide davantage le développeur de l'application cliente grâce à la validation automatique des données avec Pydantic.

Dans notre expérimentation, la valeur abc a été envoyée à la place d'un montant numérique.

| Framework | Code HTTP | Signification |
| --- | ---: | --- |
| Flask | 500 | Erreur interne du serveur |
| FastAPI | 422 | Données incompatibles avec le schéma attendu |

Dans l'application Flask du TP, l'entrée invalide provoque une erreur non correctement interceptée pendant le traitement.

Dans FastAPI, Pydantic détecte automatiquement que la valeur fournie ne correspond pas au type numérique attendu.

Le code HTTP 422 permet d'indiquer au développeur que la requête doit être corrigée.

FastAPI fournit également des informations structurées permettant d'identifier le champ incorrect et la nature de l'erreur.

Cette validation facilite le développement des applications clientes et améliore la robustesse de l'API.

Flask peut aussi retourner une erreur adaptée si une validation et une gestion des exceptions sont correctement implémentées.

### Question 2

**Expliquez la différence entre les codes 404, 405 et 422 obtenus à l'étape 4.**

Ces trois codes représentent différentes catégories d'erreurs liées aux requêtes HTTP.

| Code HTTP | Signification | Exemple |
| --- | --- | --- |
| 404 | Not Found | Appel d'une route inexistante |
| 405 | Method Not Allowed | Utilisation d'une méthode HTTP non autorisée sur une route existante |
| 422 | Unprocessable Content | Données ne respectant pas le schéma attendu |

Le code 404 indique que la ressource demandée n'a pas été trouvée.

Le code 405 indique que la route existe, mais que la méthode HTTP utilisée n'est pas acceptée.

Par exemple, envoyer une requête GET vers un point de terminaison défini uniquement en POST peut provoquer une erreur 405.

Le code 422 indique que les données de la requête ne peuvent pas être traitées conformément aux règles de validation.

Par exemple, la valeur montant=abc ou l'absence d'un champ obligatoire peut provoquer une erreur 422 dans notre API FastAPI.

Ces codes permettent au développeur de distinguer une erreur de navigation, une erreur de méthode HTTP et une erreur de validation des données.

### Question 3

**Donnez vos deux médianes de l'étape 6 et leur rapport. Pourquoi les cinq tests de l'étape 5 passent-ils quand même avec main_lent.py ? Quel type de test aurait détecté le problème ?**

Les mesures réellement obtenues pendant notre expérimentation sont :

| Configuration | Médiane | p95 |
| --- | ---: | ---: |
| Modèle chargé une seule fois | 2065.9 ms | 2093.8 ms |
| Modèle rechargé à chaque appel | 2103.3 ms | 2130.0 ms |

Le rapport des médianes est :

    2103.3 / 2065.9 = 1.0181

Le modèle rechargé à chaque appel présente une latence médiane environ 1.018 fois plus élevée.

La différence absolue est :

    2103.3 - 2065.9 = 37.4 ms

Cette différence représente une augmentation d'environ 1.81 %.

Dans notre environnement, le rechargement systématique du modèle entraîne donc une dégradation mesurable, mais relativement faible par rapport à la latence totale.

Les cinq tests de l'étape 5 vérifient principalement le fonctionnement de l'API :

- La disponibilité du service.
- La validité des réponses.
- Le fonctionnement des points de terminaison.
- Le traitement des données.
- La gestion des erreurs.

La version main_lent.py peut produire des réponses correctes tout en ayant de mauvaises performances.

Les tests fonctionnels ne détectent pas nécessairement une augmentation du temps d'exécution s'ils ne vérifient aucun seuil de latence.

Pour détecter ce problème, il faudrait utiliser des tests de performance, des benchmarks ou des tests de charge.

Ces tests devraient mesurer notamment :

- La latence médiane.
- Les percentiles p95 et p99.
- Le débit.
- La consommation de mémoire.
- Le comportement sous charge concurrente.

Il est recommandé de charger le modèle une seule fois au démarrage de l'application.

### Question 4

**Donnez vos deux débits de l'étape 7. Avec --workers 2, la limite de 60 requêtes par minute de l'étape 13 est-elle encore respectée exactement ? Pourquoi ?**

Nos tests de concurrence ont utilisé 400 requêtes avec 20 clients simultanés.

Les résultats réellement obtenus sont :

| Configuration | Débit | Médiane | p95 |
| --- | ---: | ---: | ---: |
| 1 processus | 9 req/s | 2096.4 ms | 2407.1 ms |
| 2 processus | 9 req/s | 2081.4 ms | 2492.7 ms |

L'utilisation de deux processus n'a pas amélioré le débit mesuré dans notre environnement.

Cette absence d'amélioration peut notamment être liée aux ressources matérielles disponibles, à la concurrence entre les processus et aux coûts de traitement des prédictions.

Le nombre de workers doit être adapté à l'architecture du serveur et aux capacités de la machine.

Concernant la limitation du débit, le compteur utilisé dans notre API est conservé dans la mémoire du processus.

Avec deux workers, chaque processus possède son propre espace mémoire et donc son propre compteur.

La limite de 60 requêtes par minute ne constitue plus nécessairement une limite globale pour l'ensemble du service.

Une même clé API pourrait théoriquement cumuler jusqu'à 120 requêtes acceptées par minute si ses requêtes sont réparties entre deux compteurs indépendants sur une même fenêtre.

Pour garantir une limite globale, il faudrait utiliser :

- Un stockage partagé, par exemple Redis.
- Un mécanisme de limitation centralisé.
- Une passerelle API ou un reverse proxy configuré à cet effet.

Cette limite doit être appliquée de manière cohérente entre tous les workers et tous les replicas.

### Question 5

**L'espion de l'étape 9 a lu la clé admin. Une clé de 43 caractères aléatoires aurait-elle été protégée en HTTP ? Que faut-il donc toujours combiner ?**

Non, une clé API forte de 43 caractères aléatoires ne serait pas protégée contre l'interception si elle était transmise par HTTP non chiffré.

La longueur et le caractère aléatoire d'une clé renforcent sa résistance aux tentatives de devinette.

Cependant, HTTP ne garantit pas la confidentialité des informations échangées.

Dans notre expérimentation, le test d'interception montre que les informations de la requête HTTP, notamment la clé API, peuvent être exposées.

HTTPS utilise TLS afin de protéger les communications contre la lecture et la modification pendant leur transmission.

Il protège également l'identité du serveur lorsque son certificat est correctement vérifié par le client.

Il faut donc combiner :

- Une clé API longue et difficile à deviner.
- HTTPS avec une validation correcte du certificat.
- Une gestion sécurisée des secrets.
- La rotation et la révocation des clés lorsque nécessaire.
- Une limitation des tentatives d'authentification.

Une authentification forte ne remplace pas le chiffrement des communications.

Inversement, HTTPS ne remplace pas une authentification et une autorisation correctement configurées.

### Question 6

**À l'étape 10, les 14 essais reçoivent 401 avant d'être comptés par limiter_debit. Un attaquant peut donc essayer des millions de clés. Proposez une protection.**

Dans notre expérimentation, les 14 tentatives utilisant des clés incorrectes ont été refusées avec le code HTTP 401.

Cependant, la limitation du débit intervient après la vérification de la clé API.

Les tentatives d'authentification rejetées ne sont donc pas prises en compte par ce compteur.

Cette configuration présente une faiblesse, car elle ne limite pas les tentatives répétées d'authentification.

La solution consiste à mettre en place une protection supplémentaire avant ou au niveau de l'authentification.

Parmi les mesures recommandées :

- Limiter les tentatives d'authentification par adresse IP ou identité appropriée.
- Compter également les requêtes ayant échoué avec HTTP 401.
- Appliquer un délai progressif en cas d'échecs répétés.
- Configurer une limitation globale du trafic entrant.
- Détecter les comportements anormaux.
- Déclencher des alertes de sécurité.
- Utiliser des clés API fortes et leur appliquer une politique de rotation.

Une limitation centralisée avec Redis ou une passerelle API permettrait de partager les compteurs entre les différents workers.

Il faut également éviter les mécanismes de blocage excessifs qui pourraient empêcher les utilisateurs légitimes d'accéder au service.

Ces protections complètent la limitation de 60 requêtes par minute appliquée aux clients correctement authentifiés.

### Question 7

**Pourquoi .env figure-t-il à la fois dans .gitignore et dans .dockerignore ? Où placer la clé en production ?**

Le fichier `.env` est utilisé pour stocker localement des variables d'environnement, notamment des informations sensibles comme les clés API.

Les deux fichiers d'exclusion ont des objectifs distincts.

| Fichier | Rôle |
| --- | --- |
| .gitignore | Empêcher l'ajout accidentel du fichier .env dans le dépôt Git |
| .dockerignore | Exclure le fichier .env du contexte de construction Docker |

Sans `.gitignore`, le fichier .env pourrait être enregistré dans l'historique Git et publié sur un dépôt distant.

Sans `.dockerignore`, il pourrait être transmis au moteur de construction Docker et éventuellement être copié dans une couche de l'image.

Même si un fichier sensible est supprimé dans une instruction ultérieure du Dockerfile, son contenu peut rester présent dans une couche précédente.

En production, la clé doit être fournie au moment du déploiement et non intégrée directement au code source ou à l'image.

Les solutions possibles sont :

- Un gestionnaire de secrets.
- Docker Secrets.
- Un mécanisme de gestion des secrets Kubernetes correctement sécurisé.
- Les variables et secrets protégés de la plateforme de déploiement.
- Un fichier secret monté avec des permissions restrictives.

Il ne faut jamais publier la valeur réelle de la clé dans Git, dans les images Docker ou dans les journaux d'application.

Le fichier `.gitignore` ne retire pas automatiquement les secrets déjà présents dans l'historique. En cas d'exposition, il faut notamment révoquer ou remplacer les clés concernées.

### Question 8

**Le brouillon a renvoyé une probabilité pour nuit = 7 (étape 12). Pourquoi est-ce plus dangereux qu'une erreur 500 ?**

Dans notre problème de détection de fraude, la variable `nuit` est une variable binaire.

Ses seules valeurs autorisées sont :

- 0 : transaction effectuée pendant la journée.
- 1 : transaction effectuée pendant la nuit.

La valeur 7 est donc invalide du point de vue métier.

Toutefois, le modèle peut accepter cette valeur numérique et calculer une probabilité sans produire d'erreur technique.

Cette situation est dangereuse, car une application cliente peut considérer la prédiction comme valide alors qu'elle repose sur une donnée incohérente.

Une erreur HTTP 500 est visible et signale que le traitement a échoué.

Une prédiction obtenue à partir d'une entrée invalide peut au contraire passer inaperçue et être utilisée dans une décision métier.

Les résultats réels de notre expérimentation sont :

| Version | Résultats des six entrées piégées |
| --- | --- |
| Brouillon | 3 réponses HTTP 200 et 3 réponses HTTP 500 |
| Version sécurisée | 6 réponses HTTP 422 |

La version sécurisée utilise Pydantic pour contrôler les types et les contraintes métier des variables.

Il faut notamment vérifier que :

- Le montant respecte les contraintes définies.
- L'ancienneté possède une valeur valide.
- La fréquence des transactions est cohérente.
- La variable nuit vaut uniquement 0 ou 1.

La validation syntaxique des types ne suffit donc pas.

Il faut également appliquer une validation sémantique permettant de garantir que les valeurs sont pertinentes pour le problème métier.

### Question 9

**Parmi les huit pratiques, lesquelles sont assurées par le code de l'API, et lesquelles par la façon de la déployer (serveur, conteneur, réseau) ?**

Les huit pratiques de sécurité étudiées dans ce TP peuvent être réparties entre la sécurité applicative et la sécurité de l'infrastructure.

| Pratique | Couche principale | Moyens utilisés |
| --- | --- | --- |
| HTTPS | Serveur et réseau | TLS et certificat |
| Authentification par clé API | Code de l'API | Vérification de X-API-Key |
| Gestion des secrets | Code et déploiement | Variables d'environnement et exclusions Git/Docker |
| Validation des entrées | Code de l'API | Pydantic et contraintes métier |
| Limitation du débit | Code ou infrastructure | Rate limiting, Redis ou passerelle API |
| Messages d'erreur discrets | Code et serveur | Gestion des exceptions et debug désactivé |
| Exécution sans privilèges | Conteneur | Utilisateur non-root dans le Dockerfile |
| Journalisation sécurisée | Code et infrastructure | Journaux structurés et protection des informations sensibles |

Les résultats réellement observés pendant nos tests sont :

| Pratique | Brouillon | Version sécurisée |
| --- | --- | --- |
| HTTPS | Communications non chiffrées | Communications chiffrées |
| Authentification | Clé admin acceptée | 14 tentatives invalides refusées |
| Secrets | Clé intégrée dans l'image | Aucun secret intégré dans l'image |
| Validation | 3 HTTP 200 et 3 HTTP 500 | 6 HTTP 422 |
| Limitation de débit | 100 HTTP 200 | 60 HTTP 200 et 40 HTTP 429 |
| Gestion des erreurs | Trace détaillée de 4888 caractères | Messages limités et validation HTTP 422 |
| Privilèges Docker | root, UID 0 | app, UID 1000 |
| Journalisation | Clé et données client visibles | Identifiant, version, probabilité et durée |

Après désactivation du mode debug, une erreur interne renvoyait seulement :

    Internal Server Error

La taille du message est passée de 4888 à 21 caractères dans ce test.

Les informations techniques restent disponibles dans les journaux du serveur sans être directement exposées au client.

Concernant les conteneurs Docker, le conteneur vulnérable utilisait l'utilisateur root et autorisait l'écriture dans le dossier models.

Le conteneur sécurisé utilise l'utilisateur app avec l'UID 1000 et refuse cette écriture.

Le principe du moindre privilège permet de réduire l'impact d'une éventuelle compromission.

Enfin, les journaux doivent être protégés, car les résultats de prédiction et les identifiants peuvent également constituer des informations sensibles.

La sécurité de l'API repose donc sur plusieurs couches complémentaires.

Aucune protection isolée ne permet de garantir la sécurité complète de l'application.

## 8. Conclusion du compte rendu

Ce TP a permis de développer, tester, optimiser, conteneuriser et sécuriser une API REST destinée à la détection de fraude bancaire.

Les tests ont permis de comparer Flask et FastAPI, de mesurer les temps de réponse et d'étudier le comportement de plusieurs processus.

Les expérimentations ont également présenté les risques associés aux communications non chiffrées, aux clés faibles, aux entrées invalides, aux erreurs détaillées et aux conteneurs exécutés avec des privilèges excessifs.

Les protections mises en place améliorent la robustesse de l'API grâce à HTTPS, Pydantic, l'authentification, la limitation du débit et l'exécution sans privilèges root.

La version sécurisée a produit une prédiction valide avec le modèle déployé :

- Code HTTP : 200.
- Fraude : true.
- Probabilité : 0.8899.
- Version du modèle : 1.0.0.

Certaines améliorations restent nécessaires avant une utilisation réelle en production, notamment le partage des compteurs de débit, la limitation des tentatives d'authentification et la gestion centralisée des secrets.

Ce TP montre que le déploiement d'un modèle de Machine Learning exige non seulement des performances prédictives satisfaisantes, mais aussi une API fiable, sécurisée, reproductible et correctement supervisée.
