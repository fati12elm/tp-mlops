# TP 11 - Bilan final

## Identification

Parcours mobiles : Flutter et React Native
Appareils : navigateur Chrome et iPhone avec Expo Go
Systeme : Windows
Classe : C5 IA 2

## 1. Contrat API (etape 3)

### Donnees envoyees

| Champ | Type | Bornes |
|---|---|---|
| montant | float | Strictement positif, maximum 1000000 |
| anciennete | int | 0 a 600 mois |
| freq_24h | int | 0 a 500 operations |
| nuit | int | 0 ou 1 |

### Donnees renvoyees

| Champ | Type | Description |
|---|---|---|
| fraude | bool | Verdict du modele |
| probabilite | float | Probabilite entre 0 et 1 |
| version_modele | string | Version 1.0.0 |
| id_requete | string | Identifiant unique de prediction |

## 2. Flask et Django (etapes 4 a 9)

| Test | Flask V1 | Flask V2 | Django |
|---|---|---|---|
| Mme Benali | Fraude probable : 0.8899 | Fraude probable : 0.8899 | Fraude probable : 0.8899 |
| Montant -5 | Accepte : 0.0011 | Valeur hors bornes | Refuse par le formulaire |
| API arretee | Sans objet | Sans objet | Service de prediction indisponible |

Flask charge directement le modele.
Django utilise FastAPI et conserve un historique dans SQLite.

## 3. Applications mobiles

### Flutter

- Configuration centralisee dans lib/config.dart.
- Couche service dans lib/service_fraude.dart.
- Interface dans lib/main.dart.
- Execution dans Chrome sur le port 8082.
- Prediction Benali : 0.8899.
- Reference : d2c4a5b2.
- Duree cote API : 54.4 ms.

### React Native

- Configuration centralisee dans src/config.js.
- Couche service dans src/service.js.
- Interface dans App.js.
- Execution sur un iPhone avec Expo Go.
- Prediction Benali : 0.8899.
- Reference : 4d6eb230.
- Duree cote API : 29.0 ms.

## 4. Plan de tests (etape 17)

| Test | Message attendu | Resultat obtenu | Capture |
|---|---|---|---|
| 1. Mme Benali | Fraude probable : 0.8899 | Conforme | 42 et 43 |
| 2. Montant -5 | Donnees saisies invalides | Conforme avant et apres conteneurisation | 34 et 37 |
| 3. Mauvaise cle | Application non autorisee | Conforme : Application non autorisee | 50 |
| 4. Conteneur arrete | Pas de connexion au service | Conforme dans Flutter et Django | 51 et 52 |
| 5. API muette | Le service ne repond pas, reessayez | Conforme : timeout et chargement | 53 et 54 |
| 6. Sans CORS | Pas de connexion au service | Conforme : requete bloquee par CORS | 55, 56 et 57 |
| 7. Django montant -5 | Refus sans requete API | Validation confirmee avant et apres conteneurisation | 18 et 19 |
| 8. Mode avion | Pas de connexion au service | Conforme, retour normal apres reconnexion Wi-Fi | 58 a confirmer |

## 5. Conteneurisation Docker

Image : fraude-api:tp11
Conteneur : fraude-tp11
Port : 8000
Image ID : 7865843ede1b
Taille disque : 691 MB
Taille du contenu : 157 MB
Temps de construction : 3.2 secondes

Le fichier .env est exclu de l'image.
Le conteneur fonctionne avec un utilisateur sans privileges.

## 6. Tracabilite (etape 16)

| Application | Reference | Probabilite | Duree cote API |
|---|---|---|---|
| Flutter avant Docker | d2c4a5b2 | 0.8899 | 54.4 ms |
| React Native avant Docker | 4d6eb230 | 0.8899 | 29.0 ms |
| Django avec Docker | 0d2a725c | 0.8899 | 27.8 ms |

Les references mobiles apres conteneurisation figurent dans les captures 42 et 43.
Les journaux Docker sont presentes dans la capture 45.

## 7. Mesures Docker

| Reference | Probabilite | Duree |
|---|---|---|
| bb6aebcc | 0.8899 | 72.1 ms |
| d6b82926 | 0.8899 | 60.2 ms |
| 0240c427 | 0.8899 | 48.1 ms |
| 5cee36f0 | 0.8899 | 25.1 ms |
| 0d2a725c | 0.8899 | 27.8 ms |

Moyenne : 46.66 ms
Minimum : 25.1 ms
Maximum : 72.1 ms

Ces mesures correspondent a cinq predictions individuelles.
Elles ne constituent pas un benchmark de charge.

## 8. Conclusion

Ce TP a permis de construire une architecture MLOps reliant un modele
de detection de fraude a plusieurs applications web et mobiles.

Les applications Flask, Django, Flutter et React Native ont ete realisees.
FastAPI centralise les predictions pour Django et les applications mobiles.
Docker facilite le deploiement de cette API sans modification de son contrat.

La validation des donnees, la gestion des erreurs, la configuration CORS,
la securisation par cle API et la tracabilite ont ete mises en oeuvre.

Les huit scenarios de robustesse ont ete testes avec succes. Les applications restent utilisables apres les erreurs et les interruptions de service.


