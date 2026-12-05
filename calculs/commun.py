"""Ce qui sert à plusieurs parties : données, score de propension, standardisation."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RACINE = Path(__file__).resolve().parent.parent
FIGURES = RACINE / "figures"

BLEU, ORANGE = "#2a78d6", "#eb6834"
DIPLOMES = ["CAP-BEP", "Bac", "Bac+2", "Bac+3 et plus"]
ZONES = ["Rurale", "Urbaine"]
# Facteurs de confusion observés
X = "age + diplome + experience_ans + duree_chomage_mois + zone"
NUMERIQUES = ["age", "experience_ans", "duree_chomage_mois", "revenu_2022", "revenu_2023"]


def charger():
    df = pd.read_csv(RACINE / "data" / "projet3_economie_formation.csv")
    df["diplome"] = pd.Categorical(df["diplome"], categories=DIPLOMES, ordered=True)
    df["zone"] = pd.Categorical(df["zone"], categories=ZONES)
    return df


def enregistrer(nom, titre, axe_x, axe_y):
    """Ajoute titre et noms d'axes à la figure en cours, puis l'enregistre."""
    plt.title(titre)
    plt.xlabel(axe_x)
    plt.ylabel(axe_y)
    plt.tight_layout()
    FIGURES.mkdir(exist_ok=True)
    plt.savefig(FIGURES / f"{nom}.png", dpi=110)
    plt.close()


def modele_score(df):
    return smf.logit(f"formation ~ {X} + revenu_2022 + revenu_2023", data=df).fit(disp=0)


def standardisation(df):
    """Régression avec interactions, puis effet individuel (CATE) = Ŷ(1) - Ŷ(0)."""
    modele = smf.ols(f"revenu_2025 ~ formation * ({X})", data=df).fit()
    cate = modele.predict(df.assign(formation=1)) - modele.predict(df.assign(formation=0))
    return modele, cate


def double_difference(df, avant="revenu_2023", apres="revenu_2025"):
    """Double différence : valeur et erreur standard groupée par personne."""
    long = pd.concat([df.assign(periode=0, revenu=df[avant]), df.assign(periode=1, revenu=df[apres])], ignore_index=True)
    modele = smf.ols("revenu ~ formation * periode", data=long).fit(cov_type="cluster", cov_kwds={"groups": long["id_personne"]})
    cle = "formation:periode"
    return modele.params[cle], modele.bse[cle], modele.pvalues[cle]


def ecart_standardise(df, colonne, poids=None):
    poids = np.ones(len(df)) if poids is None else np.asarray(poids)
    moyennes, variances = [], []
    for groupe in (1, 0):
        masque = (df["formation"] == groupe).to_numpy()
        valeurs, w = df.loc[masque, colonne].to_numpy(), poids[masque]
        m = np.average(valeurs, weights=w)
        moyennes.append(m)
        variances.append(np.average((valeurs - m) ** 2, weights=w))
    return (moyennes[0] - moyennes[1]) / np.sqrt(sum(variances) / 2)
