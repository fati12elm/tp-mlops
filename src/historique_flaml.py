
import pandas as pd
from flaml import AutoML
from sklearn.model_selection import train_test_split

# Chargement des données
df = pd.read_csv("data/transactions.csv")

X = df.drop(columns="fraude")
y = df["fraude"]

# Séparation apprentissage / test
Xtr, Xte, ytr, yte = train_test_split(
    X, y, test_size=0.25, random_state=42
)

# Recherche AutoML avec historique
a = AutoML()

a.fit(
    Xtr,
    ytr,
    task="classification",
    metric="f1",
    time_budget=60,
    verbose=0,
    log_file_name="reports/flaml.log"
)

# Résultats
print("modeles essayes :", a.estimator_list)
print("meilleure config :", a.best_config)
print(
    "temps du meilleur essai :",
    round(a.best_config_train_time, 2),
    "s"
)
