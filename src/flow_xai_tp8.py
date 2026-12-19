import json
import joblib
import pandas as pd
import shap

from pathlib import Path
from prefect import flow, task, get_run_logger
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split


@task
def verifier_additivite_shap():
    model = joblib.load("models/model.pkl")

    cas = pd.DataFrame([{
        "montant": 1800.0,
        "anciennete": 30,
        "freq_24h": 4,
        "nuit": 1
    }])

    e = shap.TreeExplainer(model)(cas)[0, :, 1]

    prediction = float(model.predict_proba(cas)[0, 1])
    reconstruction = float(e.base_values + e.values.sum())
    ecart = abs(prediction - reconstruction)

    return {
        "prediction": round(prediction, 4),
        "reconstruction": round(reconstruction, 4),
        "ecart": round(ecart, 10),
        "ok": ecart < 1e-6
    }


@task
def detecter_fuite():
    chemin_df = Path("data/transactions_fuite.csv")
    chemin_model = Path("models/model_fuite.pkl")

    if not chemin_df.exists() or not chemin_model.exists():
        return {
            "disponible": False,
            "message": "Modele ou donnees avec fuite introuvables."
        }

    df = pd.read_csv(chemin_df)
    model = joblib.load(chemin_model)

    X = df.drop(columns="fraude")
    y = df["fraude"]

    Xtr, Xte, ytr, yte = train_test_split(
        X, y, test_size=0.25, random_state=42
    )

    pred = model.predict(Xte)
    f1 = f1_score(yte, pred)

    r = permutation_importance(
        model, Xte, yte,
        scoring="f1",
        n_repeats=5,
        random_state=0
    )

    imp = pd.Series(r.importances_mean, index=X.columns).sort_values(ascending=False)

    top_feature = imp.index[0]
    top_value = float(imp.iloc[0])

    fuite_detectee = (
        top_feature == "statut_enquete"
        and top_value > 0.5
    )

    return {
        "disponible": True,
        "f1": round(float(f1), 4),
        "top_feature": top_feature,
        "top_value": round(top_value, 4),
        "importances": {k: round(float(v), 4) for k, v in imp.items()},
        "fuite_detectee": fuite_detectee
    }


@task
def verifier_artifacts():
    fichiers = [
        "reports/shap_global.png",
        "reports/shap_benali.png",
        "reports/shap_montant.png",
        "reports/pdp_ice.png",
        "reports/monotonie.png",
        "reports/h2o_shap.png",
        "MODEL_CARD.md"
    ]

    etat = {f: Path(f).exists() for f in fichiers}

    return {
        "tous_presents": all(etat.values()),
        "etat": etat
    }


@task
def ecrire_rapport(resultat_shap, resultat_fuite, resultat_artifacts):
    Path("reports").mkdir(exist_ok=True)

    rapport = {
        "verification_shap": resultat_shap,
        "verification_fuite": resultat_fuite,
        "verification_artifacts": resultat_artifacts
    }

    with open("reports/prefect_xai_resume.json", "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=2, ensure_ascii=False)

    lignes = []
    lignes.append("=== CONTROLE XAI TP8 ===")
    lignes.append("")

    lignes.append("[1] Verification additivite SHAP")
    lignes.append(str(resultat_shap))
    lignes.append("")

    lignes.append("[2] Detection fuite")
    lignes.append(str(resultat_fuite))
    lignes.append("")

    lignes.append("[3] Verification artifacts")
    lignes.append(str(resultat_artifacts))
    lignes.append("")

    if not resultat_shap["ok"]:
        lignes.append("ALERTE: incoherence SHAP detectee.")

    if resultat_fuite.get("fuite_detectee", False):
        lignes.append("ALERTE: fuite de donnees detectee via 'statut_enquete'.")

    if not resultat_artifacts["tous_presents"]:
        lignes.append("ALERTE: certains livrables sont manquants.")

    with open("reports/alertes_xai_tp8.log", "w", encoding="utf-8") as f:
        f.write("\n".join(lignes))

    return {
        "json": "reports/prefect_xai_resume.json",
        "log": "reports/alertes_xai_tp8.log"
    }


@flow(name="controle-xai-tp8")
def controle_xai_tp8():
    logger = get_run_logger()

    resultat_shap = verifier_additivite_shap()
    resultat_fuite = detecter_fuite()
    resultat_artifacts = verifier_artifacts()

    sorties = ecrire_rapport(
        resultat_shap,
        resultat_fuite,
        resultat_artifacts
    )

    logger.info(f"Verification SHAP : {resultat_shap}")
    logger.info(f"Verification fuite : {resultat_fuite}")
    logger.info(f"Verification artifacts : {resultat_artifacts}")
    logger.info(f"Rapports ecrits : {sorties}")

    return {
        "shap": resultat_shap,
        "fuite": resultat_fuite,
        "artifacts": resultat_artifacts,
        "sorties": sorties
    }


if __name__ == "__main__":
    controle_xai_tp8()
