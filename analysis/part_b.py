"""Partie B — Statistique décisionnelle (test t, test du khi-deux)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def t_test_revenu(df: pd.DataFrame) -> dict:
    g1 = df.loc[df["formation"] == 1, "revenu_2025"]
    g0 = df.loc[df["formation"] == 0, "revenu_2025"]
    t_stat, p_value = stats.ttest_ind(g1, g0, equal_var=False)  # Welch
    diff = g1.mean() - g0.mean()
    # IC95% de la différence (Welch)
    se = np.sqrt(g1.var(ddof=1) / len(g1) + g0.var(ddof=1) / len(g0))
    dof = (g1.var(ddof=1) / len(g1) + g0.var(ddof=1) / len(g0)) ** 2 / (
        (g1.var(ddof=1) / len(g1)) ** 2 / (len(g1) - 1) + (g0.var(ddof=1) / len(g0)) ** 2 / (len(g0) - 1)
    )
    tcrit = stats.t.ppf(0.975, dof)
    ci = (diff - tcrit * se, diff + tcrit * se)
    return {
        "n1": len(g1), "n0": len(g0),
        "mean1": g1.mean(), "mean0": g0.mean(),
        "diff": diff, "t_stat": t_stat, "p_value": p_value, "dof": dof,
        "ci95": ci, "significatif_5pct": p_value < 0.05,
    }


def chi2_test_emploi(df: pd.DataFrame) -> dict:
    table = pd.crosstab(df["formation"], df["emploi_2025"])
    chi2, p_value, dof, expected = stats.chi2_contingency(table, correction=False)
    rate1 = df.loc[df["formation"] == 1, "emploi_2025"].mean()
    rate0 = df.loc[df["formation"] == 0, "emploi_2025"].mean()
    return {
        "table": table, "chi2": chi2, "p_value": p_value, "dof": dof,
        "taux_emploi_formes": rate1, "taux_emploi_non_formes": rate0,
        "significatif_5pct": p_value < 0.05,
    }
