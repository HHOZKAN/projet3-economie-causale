"""Partie C : régression simple (OLS et logit univariés)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm


def ols_revenu_experience(df: pd.DataFrame) -> dict:
    X = sm.add_constant(df["experience_ans"])
    model = sm.OLS(df["revenu_2023"], X).fit()
    return {
        "model": model,
        "a": model.params["const"],
        "b": model.params["experience_ans"],
        "se_b": model.bse["experience_ans"],
        "p_b": model.pvalues["experience_ans"],
        "r2": model.rsquared,
        "n": int(model.nobs),
    }


def logit_emploi_chomage(df: pd.DataFrame) -> dict:
    X = sm.add_constant(df["duree_chomage_mois"])
    model = sm.Logit(df["emploi_2025"], X).fit(disp=0)
    coef = model.params["duree_chomage_mois"]
    or_1mois = np.exp(coef)
    or_6mois = np.exp(coef * 6)
    ci = model.conf_int().loc["duree_chomage_mois"]
    or_6_ci = (np.exp(ci[0] * 6), np.exp(ci[1] * 6))
    return {
        "model": model,
        "coef": coef,
        "se": model.bse["duree_chomage_mois"],
        "p_value": model.pvalues["duree_chomage_mois"],
        "or_1mois": or_1mois,
        "or_6mois": or_6mois,
        "or_6mois_ci": or_6_ci,
        "n": int(model.nobs),
    }
