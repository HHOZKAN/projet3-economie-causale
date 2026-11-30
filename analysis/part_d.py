"""Partie D : inférence causale (D1 à D9).

Convention : le traitement est `formation` (0/1), le résultat principal `revenu_2025`,
le résultat secondaire `emploi_2025`. Les "facteurs de confusion observés" sont
age, diplome, experience_ans, duree_chomage_mois, zone (D2). revenu_2022 et
revenu_2023 sont des "résultats passés" : ils ne sont jamais des facteurs de
confusion à proprement parler, mais on les mobilise explicitement en D4/D5 car ils
captent en partie la motivation non observée.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from sklearn.neighbors import NearestNeighbors

from .data import CONFOUNDERS

CONFOUNDERS_FORMULA = "age + diplome + experience_ans + duree_chomage_mois + zone"


# ---------------------------------------------------------------------------
# D3. Comparaison naïve et équilibre
# ---------------------------------------------------------------------------

def naive_gap(df: pd.DataFrame, outcome: str = "revenu_2025") -> dict:
    g1 = df.loc[df["formation"] == 1, outcome]
    g0 = df.loc[df["formation"] == 0, outcome]
    return {"mean1": g1.mean(), "mean0": g0.mean(), "gap": g1.mean() - g0.mean()}


def standardized_mean_diff(df: pd.DataFrame, col: str) -> float:
    g1 = df.loc[df["formation"] == 1, col]
    g0 = df.loc[df["formation"] == 0, col]
    if pd.api.types.is_numeric_dtype(df[col]):
        pooled_sd = np.sqrt((g1.var(ddof=1) + g0.var(ddof=1)) / 2)
        return (g1.mean() - g0.mean()) / pooled_sd if pooled_sd > 0 else np.nan
    return np.nan


def balance_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    numeric_cols = ["age", "experience_ans", "duree_chomage_mois", "revenu_2022", "revenu_2023"]
    for col in numeric_cols:
        g1 = df.loc[df["formation"] == 1, col]
        g0 = df.loc[df["formation"] == 0, col]
        rows.append({
            "Variable": col, "Moyenne formés": g1.mean(), "Moyenne non-formés": g0.mean(),
            "Différence standardisée": standardized_mean_diff(df, col),
        })
    out = pd.DataFrame(rows).round(3)
    return out


def balance_categorical(df: pd.DataFrame, col: str) -> pd.DataFrame:
    tab = pd.crosstab(df[col], df["formation"], normalize="columns") * 100
    tab.columns = ["Non-formés (%)", "Formés (%)"]
    return tab.round(1)


# ---------------------------------------------------------------------------
# D4. Ajustement par régression linéaire et logistique
# ---------------------------------------------------------------------------

def adjusted_linear_models(df: pd.DataFrame) -> dict:
    f1 = f"revenu_2025 ~ formation + {CONFOUNDERS_FORMULA}"
    f2 = f"revenu_2025 ~ formation + {CONFOUNDERS_FORMULA} + revenu_2023"
    m1 = smf.ols(f1, data=df).fit(cov_type="HC1")
    m2 = smf.ols(f2, data=df).fit(cov_type="HC1")
    return {
        "model_sans_revenu2023": m1, "model_avec_revenu2023": m2,
        "coef_sans": m1.params["formation"], "se_sans": m1.bse["formation"],
        "coef_avec": m2.params["formation"], "se_avec": m2.bse["formation"],
    }


def _margeff_binary(model, var: str, data: pd.DataFrame) -> tuple[float, float]:
    """Effet marginal moyen discret pour une variable binaire (0->1), par différence de prédictions."""
    d1 = data.copy(); d1[var] = 1
    d0 = data.copy(); d0[var] = 0
    p1 = model.predict(d1)
    p0 = model.predict(d0)
    diffs = p1 - p0
    return diffs.mean(), diffs.std(ddof=1) / np.sqrt(len(diffs))


def adjusted_logit_models(df: pd.DataFrame) -> dict:
    f1 = f"emploi_2025 ~ formation + {CONFOUNDERS_FORMULA}"
    f2 = f"emploi_2025 ~ formation + {CONFOUNDERS_FORMULA} + revenu_2023"
    m1 = smf.logit(f1, data=df).fit(disp=0)
    m2 = smf.logit(f2, data=df).fit(disp=0)
    or1 = np.exp(m1.params["formation"])
    or2 = np.exp(m2.params["formation"])
    ame1, se_ame1 = _margeff_binary(m1, "formation", df)
    ame2, se_ame2 = _margeff_binary(m2, "formation", df)
    return {
        "model_sans_revenu2023": m1, "model_avec_revenu2023": m2,
        "or_sans": or1, "or_avec": or2,
        "ame_sans": ame1, "se_ame_sans": se_ame1,
        "ame_avec": ame2, "se_ame_avec": se_ame2,
    }


# ---------------------------------------------------------------------------
# D5. Score de propension
# ---------------------------------------------------------------------------

PS_FORMULA = f"formation ~ {CONFOUNDERS_FORMULA} + revenu_2022 + revenu_2023"


def propensity_score(df: pd.DataFrame) -> dict:
    model = smf.logit(PS_FORMULA, data=df).fit(disp=0)
    ehat = model.predict(df)
    coef = model.params["duree_chomage_mois"]
    or_1mois = np.exp(coef)
    or_6mois = np.exp(coef * 6)
    return {"model": model, "ehat": ehat, "or_1mois_chomage": or_1mois, "or_6mois_chomage": or_6mois}


def common_support(df: pd.DataFrame, ehat: pd.Series) -> dict:
    e1 = ehat[df["formation"] == 1]
    e0 = ehat[df["formation"] == 0]
    lo = max(e1.min(), e0.min())
    hi = min(e1.max(), e0.max())
    hors_support = ((ehat < lo) | (ehat > hi)).sum()
    return {"e1": e1, "e0": e0, "lo": lo, "hi": hi, "n_hors_support": int(hors_support)}


def balance_after_weighting(df: pd.DataFrame, ehat: pd.Series) -> pd.DataFrame:
    """Différences standardisées avant / après pondération IPW (poids ATE)."""
    w = np.where(df["formation"] == 1, 1 / ehat, 1 / (1 - ehat))
    numeric_cols = ["age", "experience_ans", "duree_chomage_mois", "revenu_2022", "revenu_2023"]
    rows = []
    for col in numeric_cols:
        smd_before = standardized_mean_diff(df, col)
        g1 = df.loc[df["formation"] == 1, col]; w1 = w[df["formation"] == 1]
        g0 = df.loc[df["formation"] == 0, col]; w0 = w[df["formation"] == 0]
        m1 = np.average(g1, weights=w1); m0 = np.average(g0, weights=w0)
        v1 = np.average((g1 - m1) ** 2, weights=w1); v0 = np.average((g0 - m0) ** 2, weights=w0)
        pooled_sd = np.sqrt((v1 + v0) / 2)
        smd_after = (m1 - m0) / pooled_sd if pooled_sd > 0 else np.nan
        rows.append({"Variable": col, "Diff. standardisée avant": smd_before, "Diff. standardisée après IPW": smd_after})
    return pd.DataFrame(rows).round(3)


# ---------------------------------------------------------------------------
# D6. Famille des effets moyens
# ---------------------------------------------------------------------------

GCOMP_FORMULA = f"revenu_2025 ~ formation * ({CONFOUNDERS_FORMULA})"


def gcomputation_cate(df: pd.DataFrame) -> dict:
    model = smf.ols(GCOMP_FORMULA, data=df).fit(cov_type="HC1")
    d1 = df.copy(); d1["formation"] = 1
    d0 = df.copy(); d0["formation"] = 0
    y1 = model.predict(d1)
    y0 = model.predict(d0)
    cate = y1 - y0
    return {"model": model, "y1_hat": y1, "y0_hat": y0, "cate": cate}


def effects_no_weighting(cate: pd.Series, formation: pd.Series, ehat: pd.Series) -> dict:
    t = formation == 1
    c = formation == 0
    ate = cate.mean()
    att = cate[t].mean()
    atu = cate[c].mean()
    w_ato = ehat * (1 - ehat)
    w_atm = np.minimum(ehat, 1 - ehat)
    ato = np.average(cate, weights=w_ato)
    atm = np.average(cate, weights=w_atm)
    return {"ATE": ate, "ATT": att, "ATU": atu, "ATO": ato, "ATM": atm}


def _weighted_contrast(y: pd.Series, formation: pd.Series, w_treated: pd.Series, w_control: pd.Series) -> float:
    t = formation == 1
    c = formation == 0
    m1 = np.average(y[t], weights=w_treated[t])
    m0 = np.average(y[c], weights=w_control[c])
    return m1 - m0


def effects_hajek(df: pd.DataFrame, ehat: pd.Series, outcome: str = "revenu_2025") -> dict:
    y = df[outcome]
    f = df["formation"]
    e = ehat
    out = {}
    out["ATE"] = _weighted_contrast(y, f, 1 / e, 1 / (1 - e))
    out["ATT"] = _weighted_contrast(y, f, pd.Series(1.0, index=e.index), e / (1 - e))
    out["ATU"] = _weighted_contrast(y, f, (1 - e) / e, pd.Series(1.0, index=e.index))
    out["ATO"] = _weighted_contrast(y, f, 1 - e, e)
    m = np.minimum(e, 1 - e)
    out["ATM"] = _weighted_contrast(y, f, m / e, m / (1 - e))
    return out


def effects_matching(df: pd.DataFrame, ehat: pd.Series, outcome: str = "revenu_2025") -> dict:
    y = df[outcome].to_numpy()
    f = df["formation"].to_numpy()
    e = ehat.to_numpy()
    idx_t = np.where(f == 1)[0]
    idx_c = np.where(f == 0)[0]

    nn_c = NearestNeighbors(n_neighbors=1).fit(e[idx_c].reshape(-1, 1))
    _, match_for_t = nn_c.kneighbors(e[idx_t].reshape(-1, 1))
    att_diffs = y[idx_t] - y[idx_c][match_for_t.ravel()]
    att = att_diffs.mean()

    nn_t = NearestNeighbors(n_neighbors=1).fit(e[idx_t].reshape(-1, 1))
    _, match_for_c = nn_t.kneighbors(e[idx_c].reshape(-1, 1))
    atu_diffs = y[idx_t][match_for_c.ravel()] - y[idx_c]
    atu = atu_diffs.mean()

    p = f.mean()
    ate = p * att + (1 - p) * atu
    return {"ATE": ate, "ATT": att, "ATU": atu}


def build_effects_table(df: pd.DataFrame, cate: pd.Series, ehat: pd.Series, outcome: str = "revenu_2025") -> pd.DataFrame:
    no_w = effects_no_weighting(cate, df["formation"], ehat)
    hajek = effects_hajek(df, ehat, outcome)
    matching = effects_matching(df, ehat, outcome)
    rows = []
    for effect in ["ATE", "ATT", "ATU", "ATO", "ATM"]:
        rows.append({
            "Effet": effect,
            "Sans pondération (standardisation)": no_w.get(effect, np.nan),
            "Avec pondération (Hájek)": hajek.get(effect, np.nan),
            "Appariement sur ê": matching.get(effect, np.nan),
        })
    return pd.DataFrame(rows).set_index("Effet").round(1)


def bootstrap_effects(df: pd.DataFrame, n_boot: int = 200, seed: int = 42, outcome: str = "revenu_2025") -> pd.DataFrame:
    """Rééchantillonnage complet (score de propension + G-computation + appariement) pour les 13 estimateurs."""
    rng = np.random.default_rng(seed)
    n = len(df)
    records = []
    for b in range(n_boot):
        sample_idx = rng.integers(0, n, n)
        boot = df.iloc[sample_idx].reset_index(drop=True)
        try:
            ps = smf.logit(PS_FORMULA, data=boot).fit(disp=0)
            ehat_b = ps.predict(boot).clip(0.01, 0.99)
            gc = gcomputation_cate(boot)
            no_w = effects_no_weighting(gc["cate"], boot["formation"], ehat_b)
            hajek = effects_hajek(boot, ehat_b, outcome)
            matching = effects_matching(boot, ehat_b, outcome)
        except Exception:
            continue
        for effect in ["ATE", "ATT", "ATU", "ATO", "ATM"]:
            records.append({"rep": b, "Méthode": "Sans pondération", "Effet": effect, "Valeur": no_w.get(effect, np.nan)})
            records.append({"rep": b, "Méthode": "Hájek", "Effet": effect, "Valeur": hajek.get(effect, np.nan)})
        for effect in ["ATE", "ATT", "ATU"]:
            records.append({"rep": b, "Méthode": "Appariement", "Effet": effect, "Valeur": matching.get(effect, np.nan)})
    boot_df = pd.DataFrame(records)
    summary = boot_df.groupby(["Méthode", "Effet"])["Valeur"].std(ddof=1).rename("Erreur standard (bootstrap)")
    return summary.round(1)


# ---------------------------------------------------------------------------
# D7. Double différence
# ---------------------------------------------------------------------------

def did_table_2x2(df: pd.DataFrame, before_col: str = "revenu_2023", after_col: str = "revenu_2025") -> dict:
    m1_before = df.loc[df["formation"] == 1, before_col].mean()
    m1_after = df.loc[df["formation"] == 1, after_col].mean()
    m0_before = df.loc[df["formation"] == 0, before_col].mean()
    m0_after = df.loc[df["formation"] == 0, after_col].mean()
    delta1 = m1_after - m1_before
    delta0 = m0_after - m0_before
    did = delta1 - delta0
    table = pd.DataFrame(
        {"Avant": [m1_before, m0_before], "Après": [m1_after, m0_after], "Évolution": [delta1, delta0]},
        index=["Formés", "Non-formés"],
    ).round(1)
    return {"table": table, "did": did, "delta_formes": delta1, "delta_non_formes": delta0}


# ---------------------------------------------------------------------------
# D8. Hétérogénéité : CATE et GATE
# ---------------------------------------------------------------------------

def predict_cate_profile(gcomp_model, profile: dict) -> dict:
    row0 = {**profile, "formation": 0}
    row1 = {**profile, "formation": 1}
    d = pd.DataFrame([row0, row1])
    preds = gcomp_model.predict(d)
    y0_hat, y1_hat = preds.iloc[0], preds.iloc[1]
    return {"y0_hat": y0_hat, "y1_hat": y1_hat, "cate": y1_hat - y0_hat}


def gate_by_group(cate: pd.Series, group: pd.Series) -> pd.Series:
    return cate.groupby(group, observed=True).mean()


def adjusted_effect_by_subgroup(df: pd.DataFrame, group_col: str, outcome: str = "revenu_2025") -> pd.DataFrame:
    """Effet ajusté de `formation` (régression linéaire), estimé séparément dans chaque sous-groupe."""
    other_confounders = [c for c in ["age", "experience_ans", "duree_chomage_mois", "zone"] if c != group_col]
    formula = f"{outcome} ~ formation + " + " + ".join(other_confounders)
    rows = []
    for grp, sub in df.groupby(group_col, observed=True):
        try:
            m = smf.ols(formula, data=sub).fit(cov_type="HC1")
            rows.append({group_col: grp, "Effet ajusté (€/mois)": m.params["formation"], "Erreur standard": m.bse["formation"], "n": len(sub)})
        except Exception:
            rows.append({group_col: grp, "Effet ajusté (€/mois)": np.nan, "Erreur standard": np.nan, "n": len(sub)})
    return pd.DataFrame(rows).set_index(group_col)


def did_by_group(df: pd.DataFrame, group_col: str) -> pd.Series:
    out = {}
    for grp, sub in df.groupby(group_col, observed=True):
        out[grp] = did_table_2x2(sub)["did"]
    return pd.Series(out, name="DiD (€/mois)")


def months_to_cover_cost(monthly_gain: pd.Series, cost: float = 2400.0) -> pd.Series:
    return (cost / monthly_gain).replace([np.inf, -np.inf], np.nan)


def did_regression(df: pd.DataFrame, with_controls: bool = False) -> dict:
    long = pd.concat([
        df.assign(periode=0, revenu=df["revenu_2023"]),
        df.assign(periode=1, revenu=df["revenu_2025"]),
    ], ignore_index=True)
    if with_controls:
        formula = f"revenu ~ formation * periode + {CONFOUNDERS_FORMULA}"
    else:
        formula = "revenu ~ formation * periode"
    model = smf.ols(formula, data=long).fit(cov_type="cluster", cov_kwds={"groups": long["id_personne"]})
    key = "formation:periode"
    return {"model": model, "did": model.params[key], "se": model.bse[key], "p_value": model.pvalues[key]}
