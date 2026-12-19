import h2o
import numpy as np
import pandas as pd
import shap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from h2o.automl import H2OAutoML
from sklearn.model_selection import train_test_split

# 1. Connexion au serveur H2O
h2o.init(url='http://127.0.0.1:54321')

# 2. Chargement des donnees
df = pd.read_csv('data/transactions.csv')

tr, te = train_test_split(
    df, test_size=0.25, random_state=42
)

htr = h2o.H2OFrame(tr)
hte = h2o.H2OFrame(te)

for f in (htr, hte):
    f['fraude'] = f['fraude'].asfactor()

# 3. AutoML avec GBM (compatible Windows)
aml = H2OAutoML(
    max_models=10,
    seed=42,
    include_algos=['GBM'],
    sort_metric='AUC'
)

aml.train(y='fraude', training_frame=htr)

gbm = aml.get_best_model(algorithm='gbm')

if gbm is None:
    raise RuntimeError('Aucun modele GBM disponible')

print('Modele explique :', gbm.model_id)

print(
    gbm.varimp(use_pandas=True)[
        ['variable', 'scaled_importance']
    ].round(3).to_string(index=False)
)

# 4. Cas de Mme Benali
cas = h2o.H2OFrame(pd.DataFrame([{
    'montant': 1800.0,
    'anciennete': 30,
    'freq_24h': 4,
    'nuit': 1
}]))

contrib = gbm.predict_contributions(
    cas
).as_data_frame()

print(
    'Mme Benali (log-cote) :',
    contrib.iloc[0].round(3).to_dict()
)

proba = gbm.predict(cas).as_data_frame()['p1'][0]

print('P(fraude) =', round(proba, 3))

# 5. Verification SHAP
log_cote = contrib.iloc[0].sum()
proba_shap = 1 / (1 + np.exp(-log_cote))

print('P reconstruite avec SHAP =',
      round(proba_shap, 3))

# 6. Graphique SHAP global
X = te.drop(columns='fraude')

c = gbm.predict_contributions(
    hte.drop('fraude')
).as_data_frame()

e = shap.Explanation(
    values=c[X.columns].values,
    base_values=c['BiasTerm'].values,
    data=X.values,
    feature_names=list(X.columns)
)

shap.plots.beeswarm(e, show=False)

plt.savefig(
    'reports/h2o_shap.png',
    dpi=110,
    bbox_inches='tight'
)

plt.close()

print('Graphique ecrit : reports/h2o_shap.png')
