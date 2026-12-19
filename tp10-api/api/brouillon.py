# BROUILLON VOLONTAIREMENT VULNERABLE : NE JAMAIS DEPLOYER
import logging

import joblib
import pandas as pd
from fastapi import FastAPI, Header, HTTPException

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

journal = logging.getLogger("brouillon")
modele = joblib.load("models/model.pkl")

# FAILLE 6 : erreurs detaillees
app = FastAPI(title="Brouillon vulnerable", debug=False)

# FAILLES 2 ET 3 : cle faible dans le code
CLE_API = "admin"

@app.post("/v1/predict")
def predict(donnees: dict, x_api_key: str = Header(None)):
    # FAILLE 4 : absence de schema de validation
    if x_api_key != CLE_API:
        raise HTTPException(status_code=401, detail="cle invalide")

    # FAILLE 8 : journalisation des donnees et du secret
    journal.info("cle=%s donnees=%s", x_api_key, donnees)

    X = pd.DataFrame([donnees])[
        ["montant", "anciennete", "freq_24h", "nuit"]
    ]

    p = float(modele.predict_proba(X)[0, 1])

    return {
        "fraude": p > 0.5,
        "probabilite": round(p, 4)
    }

# FAILLE 1 : HTTP sans chiffrement
# FAILLE 5 : aucune limite de debit
# FAILLE 7 : conteneur root dans Dockerfile.mauvais
