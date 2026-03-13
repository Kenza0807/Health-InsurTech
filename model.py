"""
Entraînement & sérialisation du modèle — Health InsurTech
Modèle : Régression Linéaire (interprétable, coefficients explicites).
"""
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error

from utils.data_cleaning import get_clean_data
from utils.logger import log_event

MODEL_PATH = Path(__file__).parent / "models" / "linear_regression.pkl"
MODEL_PATH.parent.mkdir(exist_ok=True)

FEATURES     = ["age", "bmi", "enfants", "fumeur", "sexe", "region"]
TARGET       = "charges"
NUMERIC_FEAT = ["age", "bmi", "enfants"]
CAT_FEAT     = ["fumeur", "sexe", "region"]


def build_pipeline(model_type: str = "linear") -> Pipeline:
    preprocessor = ColumnTransformer([
        ("num", "passthrough", NUMERIC_FEAT),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT_FEAT),
    ])
    estimator = (
        LinearRegression() if model_type == "linear"
        else DecisionTreeRegressor(max_depth=5, random_state=42)
    )
    return Pipeline([("prep", preprocessor), ("model", estimator)])


def train_and_save(model_type: str = "linear") -> dict:
    """Entraîne le modèle et retourne les métriques."""
    df = get_clean_data()
    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    pipe = build_pipeline(model_type)
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)

    mae   = mean_absolute_error(y_test, y_pred)
    rmse  = np.sqrt(mean_squared_error(y_test, y_pred))
    r2    = r2_score(y_test, y_pred)
    cv_r2 = cross_val_score(pipe, X, y, cv=5, scoring="r2").mean()

    # Sauvegarde
    with open(MODEL_PATH, "wb") as f:
        pickle.dump({"pipeline": pipe, "features": FEATURES, "metrics": {
            "mae": mae, "rmse": rmse, "r2": r2, "cv_r2": cv_r2,
            "model_type": model_type, "n_train": len(X_train), "n_test": len(X_test)
        }}, f)

    log_event(f"Modèle '{model_type}' entraîné — R²={r2:.3f} MAE={mae:.0f}€")
    return {"mae": mae, "rmse": rmse, "r2": r2, "cv_r2": cv_r2}


def load_model() -> dict:
    """Charge le modèle sérialisé. L'entraîne si absent."""
    if not MODEL_PATH.exists():
        log_event("Modèle absent — entraînement automatique")
        train_and_save()
    with open(MODEL_PATH, "rb") as f:
        return pickle.load(f)


def predict(inputs: dict) -> float:
    """Prédit les frais médicaux pour un profil donné."""
    bundle = load_model()
    pipe   = bundle["pipeline"]
    row    = pd.DataFrame([{k: inputs[k] for k in FEATURES}])
    return float(pipe.predict(row)[0])


def get_feature_importance() -> pd.DataFrame:
    """Retourne les coefficients / importances du modèle entraîné."""
    bundle = load_model()
    pipe   = bundle["pipeline"]
    prep   = pipe.named_steps["prep"]
    model  = pipe.named_steps["model"]

    num_names = NUMERIC_FEAT
    cat_names = list(prep.named_transformers_["cat"].get_feature_names_out(CAT_FEAT))
    all_names = num_names + cat_names

    if hasattr(model, "coef_"):
        importance = model.coef_
    else:
        importance = model.feature_importances_

    df = pd.DataFrame({"feature": all_names, "importance": importance})
    df["abs_importance"] = df["importance"].abs()
    return df.sort_values("abs_importance", ascending=False).reset_index(drop=True)


if __name__ == "__main__":
    metrics = train_and_save("linear")
    print("=== Métriques du modèle ===")
    for k, v in metrics.items():
        print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")
