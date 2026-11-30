"""Chargement et nettoyage des données du projet (demandeurs d'emploi / formation)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "projet3_economie_formation.csv"

DIPLOME_ORDER = ["CAP-BEP", "Bac", "Bac+2", "Bac+3 et plus"]
ZONE_ORDER = ["Rurale", "Urbaine"]

# Facteurs de confusion observés (pré-traitement, hors revenus passés)
CONFOUNDERS = ["age", "diplome", "experience_ans", "duree_chomage_mois", "zone"]
# Résultats passés (pré-traitement mais corrélés au revenu / à la motivation)
PAST_OUTCOMES = ["revenu_2022", "revenu_2023"]
OUTCOMES = ["revenu_2025", "emploi_2025"]


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["diplome"] = pd.Categorical(df["diplome"], categories=DIPLOME_ORDER, ordered=True)
    df["zone"] = pd.Categorical(df["zone"], categories=ZONE_ORDER, ordered=False)
    df["formation"] = df["formation"].astype(int)
    df["emploi_2025"] = df["emploi_2025"].astype(int)
    return df


def data_quality_report(df: pd.DataFrame) -> dict:
    """Vérifications de cohérence demandées en A1."""
    checks = []

    def add(label, ok, detail):
        checks.append({"Vérification": label, "Résultat": "OK" if ok else "À VÉRIFIER", "Détail": detail})

    add("Lignes attendues (2500)", len(df) == 2500, f"{len(df)} lignes")
    add("Valeurs manquantes", df.isna().sum().sum() == 0, f"{int(df.isna().sum().sum())} cellules manquantes")
    add("Doublons id_personne", df["id_personne"].duplicated().sum() == 0, f"{int(df['id_personne'].duplicated().sum())} doublons")
    add("Âge dans [20, 60]", df["age"].between(20, 60).all(), f"min={df['age'].min()}, max={df['age'].max()}")
    add("Expérience ≥ 0 et cohérente avec l'âge", (df["experience_ans"] >= 0).all() and (df["experience_ans"] <= df["age"] - 15).all(),
        f"expérience max observée = {df['experience_ans'].max()} ans")
    add("Durée de chômage ≥ 0", (df["duree_chomage_mois"] >= 0).all(), f"min={df['duree_chomage_mois'].min()} mois")
    add("formation binaire (0/1)", set(df["formation"].unique()) <= {0, 1}, f"valeurs = {sorted(df['formation'].unique())}")
    add("emploi_2025 binaire (0/1)", set(df["emploi_2025"].unique()) <= {0, 1}, f"valeurs = {sorted(df['emploi_2025'].unique())}")
    add("Revenus strictement positifs", (df[["revenu_2022", "revenu_2023", "revenu_2025"]] > 0).all().all(), "min > 0 sur les trois années")

    return {"checks": pd.DataFrame(checks)}
