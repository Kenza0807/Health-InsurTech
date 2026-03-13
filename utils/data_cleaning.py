"""
Nettoyage & Pseudonymisation des données — Health InsurTech
Conforme RGPD : suppression/masquage des données personnelles identifiantes.
"""
import pandas as pd
import numpy as np
import hashlib
from pathlib import Path
from utils.logger import log_event

RAW_PATH = Path(__file__).parent.parent / "data" / "raw" / "insurance.csv"
CLEAN_PATH = Path(__file__).parent.parent / "data" / "processed" / "insurance_clean.csv"

# Colonnes à supprimer (données personnelles directement identifiantes — RGPD Art. 17)
PII_COLUMNS = [
    "nom", "prenom", "date_naissance", "email", "telephone",
    "numero_secu_sociale", "adresse_ip", "date_inscription",
    "code_postal", "ville",          # géolocalisation fine
]

CATEGORICAL_COLS = ["sexe", "fumeur", "region", "mutuelle", "consentement_rgpd"]
NUMERIC_COLS     = ["age", "bmi", "enfants", "charges"]


def _pseudonymize_id(client_id: str) -> str:
    """Hachage SHA-256 tronqué pour pseudonymisation irréversible."""
    return hashlib.sha256(client_id.encode()).hexdigest()[:12]


def load_raw() -> pd.DataFrame:
    return pd.read_csv(RAW_PATH)


def clean_and_anonymize(df: pd.DataFrame) -> pd.DataFrame:
    """Pipeline complet de nettoyage et pseudonymisation."""
    log_event("Démarrage du pipeline de nettoyage")

    # 1. Pseudonymiser l'identifiant client
    df = df.copy()
    df["id_client"] = df["id_client"].apply(_pseudonymize_id)

    # 2. Supprimer toutes les colonnes PII
    df.drop(columns=[c for c in PII_COLUMNS if c in df.columns], inplace=True)

    # 3. Garder uniquement les clients ayant consenti (RGPD)
    before = len(df)
    df = df[df["consentement_rgpd"] == "oui"].copy()
    log_event(f"Filtrage consentement : {before - len(df)} lignes retirées")

    # 4. Supprimer les doublons
    df.drop_duplicates(inplace=True)

    # 5. Nettoyage des valeurs numériques aberrantes
    df = df[df["age"].between(18, 100)]
    df = df[df["bmi"].between(10, 70)]
    df = df[df["charges"] > 0]
    df = df[df["enfants"].between(0, 10)]

    # 6. Normaliser les colonnes catégorielles
    df["fumeur"]  = df["fumeur"].str.strip().str.lower()
    df["sexe"]    = df["sexe"].str.strip().str.lower()
    df["region"]  = df["region"].str.strip()
    df["mutuelle"]= df["mutuelle"].str.strip()

    # 7. Imputer les valeurs manquantes résiduelles
    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].median())
    for col in CATEGORICAL_COLS:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].mode()[0])

    # 8. Réinitialiser l'index
    df.reset_index(drop=True, inplace=True)

    log_event(f"Nettoyage terminé : {len(df)} lignes conservées")
    return df


def get_clean_data(force_reload: bool = False) -> pd.DataFrame:
    """Retourne les données nettoyées (cache disque)."""
    if CLEAN_PATH.exists() and not force_reload:
        return pd.read_csv(CLEAN_PATH)
    raw = load_raw()
    clean = clean_and_anonymize(raw)
    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(CLEAN_PATH, index=False)
    log_event(f"Données nettoyées sauvegardées : {CLEAN_PATH}")
    return clean


def get_bias_analysis(df: pd.DataFrame) -> dict:
    """Analyse de biais : charges moyennes par groupe sensible."""
    results = {}
    for col in ["fumeur", "sexe", "region"]:
        if col in df.columns:
            results[col] = (
                df.groupby(col)["charges"]
                .agg(["mean", "median", "std", "count"])
                .round(2)
                .reset_index()
            )
    return results
