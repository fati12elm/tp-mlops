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
