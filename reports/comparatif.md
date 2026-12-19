
# TP5 — Comparaison AutoML et Low-code

| Approche | F1 classe 1 | Temps humain | Temps machine | Coût | Explicabilité | Export |
|---|---:|---|---|---|---|---|
| Manuel (TP3) | 0.8669* | ~2 h | 5 min | 0 MAD | Totale | MLflow |
| FLAML — 10 s | 0.8514 | ~5 min | 10 s | 0 MAD | Bonne | MLflow |
| FLAML — 60 s | 0.8359 | ~5 min | 60 s | 0 MAD | Bonne | MLflow |
| FLAML — 120 s | 0.8359 | ~5 min | 120 s | 0 MAD | Bonne | MLflow |
| Orange — Gradient Boosting | 0.823 | À mesurer | À mesurer | 0 MAD | Bonne | .pkcls |
| KNIME — Logistic Regression | 0.519 | À mesurer | À mesurer | 0 MAD | Bonne | .knwf |
| KNIME — Random Forest | 0.068 | À mesurer | À mesurer | 0 MAD | Bonne | .knwf |
| KNIME — Gradient Boosted Trees | 0.475 | À mesurer | À mesurer | 0 MAD | Bonne | .knwf |
| KNIME — AutoML (XGBoost) | 0.8426 | À mesurer | À mesurer | 0 MAD | Bonne | Workflow de déploiement |

*Valeur de référence du TP3 fournie dans l'énoncé.

## Analyse comparative

Le réglage manuel permet de contrôler précisément les modèles et leurs hyperparamètres.

FLAML automatise la recherche de modèles et réduit le travail humain. Cependant, augmenter le budget de calcul n'améliore pas systématiquement le F1-score.

Orange facilite la construction de modèles sans programmation et permet de visualiser les résultats.

KNIME permet de construire des workflows graphiques, d'entraîner plusieurs modèles et de comparer leurs performances.

Le composant AutoML de KNIME a sélectionné XGBoost Trees avec un F-measure de 0.8426.

Les résultats dépendent des algorithmes, des paramètres et des protocoles d'évaluation. Les scores ne sont donc pas tous directement comparables.
