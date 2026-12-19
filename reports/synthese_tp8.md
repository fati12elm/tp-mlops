# TP 8 - Synthese comparative XAI

## Resultats des modeles

| Outil | P(fraude) | Facteurs principaux |
|---|---:|---|
| Random Forest + SHAP | 0.6738 | nuit +0.2977, montant +0.1666 |
| Random Forest + LIME | 0.6738* | montant +0.457, nuit +0.241 |
| EBM InterpretML | 0.928 | nuit +4.36, montant +4.13 |
| Orange Explain | 0.78 | nuit +0.29, montant +0.25 |
| H2O GBM + SHAP | 0.824 | nuit +3.471, montant +2.846 |

* Contributions LIME issues de l'execution precedente.
A reconfirmer sur le modele actuel.

## Comparaison des performances

Random Forest : F1 = 0.8636
EBM : F1 = 0.8538
Logistique avec log(montant) : F1 = 0.8593
Boosting sans contrainte : F1 = 0.8390
Boosting avec contrainte : F1 = 0.8527

## Controle Prefect

Modele normal : Completed
Variable dominante : montant, 44 % des importances.

Modele avec fuite : Failed (refus attendu).
Variable interdite : statut_enquete.
Importance par permutation : 0.754.

## Conclusion

Les techniques XAI permettent d'expliquer les predictions,
de mesurer la stabilite des explications et de detecter
des problemes de fuite de donnees ou d'equite.

Les explications locales identifient principalement le
montant et le paiement nocturne pour Mme Benali.

Les predictions different entre les modeles.
Les contributions doivent etre interpretees selon leur
echelle : probabilite, log-cote ou approximation locale.

Les explications SHAP, la fiche modele et les controles
Prefect contribuent a la tracabilite des decisions.

Limitation : H2O GBM a ete utilise a la place de XGBoost,
indisponible dans l'environnement Windows.
