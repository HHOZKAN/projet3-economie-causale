"""Partie A — Analyse descriptive."""
from __future__ import annotations

import pandas as pd

from .data import CONFOUNDERS


def population_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    rows.append({"Variable": "Âge (ans)", "Moyenne": df["age"].mean(), "Médiane": df["age"].median(),
                 "Écart-type": df["age"].std(), "Min": df["age"].min(), "Max": df["age"].max()})
    rows.append({"Variable": "Expérience (ans)", "Moyenne": df["experience_ans"].mean(), "Médiane": df["experience_ans"].median(),
                 "Écart-type": df["experience_ans"].std(), "Min": df["experience_ans"].min(), "Max": df["experience_ans"].max()})
    rows.append({"Variable": "Durée de chômage (mois)", "Moyenne": df["duree_chomage_mois"].mean(), "Médiane": df["duree_chomage_mois"].median(),
                 "Écart-type": df["duree_chomage_mois"].std(), "Min": df["duree_chomage_mois"].min(), "Max": df["duree_chomage_mois"].max()})
    out = pd.DataFrame(rows).round(1)
    return out


def categorical_distribution(df: pd.DataFrame, col: str) -> pd.DataFrame:
    counts = df[col].value_counts().reindex(df[col].cat.categories if hasattr(df[col], "cat") else None)
    counts = df[col].value_counts()
    share = (counts / len(df) * 100).round(1)
    out = pd.DataFrame({"Effectif": counts, "Part (%)": share})
    return out.sort_index()


def revenue_distribution_table(df: pd.DataFrame) -> pd.DataFrame:
    years = {"2022": "revenu_2022", "2023": "revenu_2023", "2025": "revenu_2025"}
    rows = []
    for label, col in years.items():
        s = df[col]
        rows.append({
            "Année": label, "Moyenne (€)": s.mean(), "Médiane (€)": s.median(),
            "Écart-type (€)": s.std(), "Q1 (€)": s.quantile(0.25), "Q3 (€)": s.quantile(0.75),
        })
    return pd.DataFrame(rows).round(0)


def revenue_long(df: pd.DataFrame) -> pd.DataFrame:
    """Format long pour les boîtes à moustaches / évolution."""
    parts = []
    for year, col in [("2022", "revenu_2022"), ("2023", "revenu_2023"), ("2025", "revenu_2025")]:
        tmp = df[["id_personne", "formation"]].copy()
        tmp["Année"] = year
        tmp["Revenu"] = df[col].values
        parts.append(tmp)
    return pd.concat(parts, ignore_index=True)


def revenue_by_group(df: pd.DataFrame, group_col: str, year_col: str = "revenu_2023") -> pd.DataFrame:
    g = df.groupby(group_col, observed=True)[year_col].agg(["mean", "median", "std", "count"])
    g.columns = ["Moyenne (€)", "Médiane (€)", "Écart-type (€)", "Effectif"]
    return g.round(0)


def participation_rate(df: pd.DataFrame) -> dict:
    rate = df["formation"].mean()
    by_diplome = df.groupby("diplome", observed=True)["formation"].mean()
    by_zone = df.groupby("zone", observed=True)["formation"].mean()
    return {"global": rate, "by_diplome": by_diplome, "by_zone": by_zone, "n_formes": int(df["formation"].sum())}
