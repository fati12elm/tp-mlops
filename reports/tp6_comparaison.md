
# TP6 - Comparaison des modeles AutoML

## 1. Comparaison des performances

| Critere | Manuel (TP3) | H2O AutoML | FLAML |
|---|---|---|---|
| F1-score | 0.8669 (reference TP) | 0.8623 | 0.8359 |
| Modele retenu | Random Forest | Stacked Ensemble | LightGBM |
| Latence mediane | Non mesuree | 263.2 ms | 13.5 ms |
| Latence p95 | Non mesuree | 295.5 ms | 23.3 ms |
| Taille du modele | 4.92 Mo | 5.11 Mo | 43.08 Ko |
| Dependances | Python | Python + Java + serveur H2O | Python |
| Explicabilite | Moyenne | Complexe | Relativement simple |

## 2. Analyse des resultats

H2O AutoML obtient le meilleur F1-score parmi les deux solutions
AutoML testees, avec une valeur de 0.8623 contre 0.8359 pour FLAML.

FLAML est cependant plus rapide, avec une latence mediane de
13.5 ms contre 263.2 ms pour H2O lors des derniers tests.

Le modele FLAML est aussi beaucoup plus leger : 43.08 Ko
contre 5.11 Mo pour H2O.

## 3. Simulation de panne

Lors du redemarrage du serveur H2O, l'API a retourne
une erreur HTTP 400 : H2OKeyNotFoundArgumentException.

Cette erreur montre que le modele H2O depend de l'etat
du serveur Java. Apres redemarrage de l'API MLflow,
le modele a ete recharge et les predictions ont fonctionne.

FLAML fonctionne independamment du serveur H2O.

## 4. Conclusion

H2O offre une meilleure performance predictive en F1,
mais necessite davantage de ressources et de dependances.

FLAML constitue une solution interessante pour une
application de detection de fraude en temps reel,
grace a sa faible latence, sa petite taille et sa
simplicite de deploiement.

Le choix final depend du compromis entre la qualite
predictive, le temps de reponse, les ressources
et la maintenabilite.

