# Fiche modele - detection-fraude (foret du TP 3)

## Usage prevu
Signaler une transaction pour verification humaine.
Le client recoit une raison et un contrefactuel.

## Usages exclus
Blocage definitif sans revue humaine.
Octroi de credit.

## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes.
Version DVC du TP 4.

## Performances
F1 : 0.8636
Precision : 0.8769
Rappel : 0.8507
Transactions de test : 1 250

## Explicabilite
SHAP TreeExplainer pour expliquer chaque decision.
Graphiques globaux journalises dans MLflow.

Variables les plus influentes :
montant, anciennete, nuit, freq_24h.

## Equite
Groupes fictifs A et B.
Fausses alertes :
A : 1,08 %
B : 2,13 %

Variable proxy potentielle : anciennete.

## Alternatives interpretables
Logistique + log(montant) : F1 0.8593.
EBM : F1 0.8538.

## Limites connues
- Donnees synthetiques non representatives de toutes les situations reelles.
- Risque de fausses alertes.
- Ecart de traitement entre les groupes fictifs A et B.
- Explications SHAP et LIME non causales.
- Variabilite des explications LIME.
- Modele sensible aux changements de distribution des donnees.
- Necessite d'une validation humaine.
- Desaccord possible entre l'arbre simple et la foret.

## Revue
Auteurs : a completer.
Revue prevue dans 6 mois.
