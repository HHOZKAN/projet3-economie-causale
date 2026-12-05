"""D6 : ATE, ATT, ATU, ATO, ATM par trois méthodes, erreurs standard par bootstrap (figures 8 à 10)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors

from commun import BLEU, charger, enregistrer, modele_score, standardisation

EFFETS = ["ATE", "ATT", "ATU", "ATO", "ATM"]
METHODES = ["Standardisation", "Hájek", "Appariement"]


def par_standardisation(cate, t, e):
    return {
        "ATE": cate.mean(), "ATT": cate[t == 1].mean(), "ATU": cate[t == 0].mean(),
        "ATO": np.average(cate, weights=e * (1 - e)), "ATM": np.average(cate, weights=np.minimum(e, 1 - e)),
    }


def par_hajek(y, t, e):
    un = np.ones_like(e)
    m = np.minimum(e, 1 - e)
    poids = {  # (poids des traités, poids des témoins)
        "ATE": (1 / e, 1 / (1 - e)), "ATT": (un, e / (1 - e)), "ATU": ((1 - e) / e, un),
        "ATO": (1 - e, e), "ATM": (m / e, m / (1 - e)),
    }
    return {k: np.average(y[t == 1], weights=w1[t == 1]) - np.average(y[t == 0], weights=w0[t == 0])
            for k, (w1, w0) in poids.items()}


def par_appariement(y, t, e):
    """Chaque personne est comparée à la personne de l'autre groupe au score le plus proche."""
    traites, temoins = np.where(t == 1)[0], np.where(t == 0)[0]

    def voisins(cibles, reserve):
        _, i = NearestNeighbors(n_neighbors=1).fit(e[reserve, None]).kneighbors(e[cibles, None])
        return reserve[i.ravel()]

    att = (y[traites] - y[voisins(traites, temoins)]).mean()
    atu = (y[voisins(temoins, traites)] - y[temoins]).mean()
    return {"ATE": t.mean() * att + (1 - t.mean()) * atu, "ATT": att, "ATU": atu}


def treize_effets(df, borner=False):
    e = modele_score(df).predict(df)
    if borner:
        e = e.clip(0.01, 0.99)
    e = e.to_numpy()
    cate = standardisation(df)[1].to_numpy()
    y, t = df.revenu_2025.to_numpy(), df.formation.to_numpy()
    resultats = [par_standardisation(cate, t, e), par_hajek(y, t, e), par_appariement(y, t, e)]
    return pd.DataFrame(dict(zip(METHODES, resultats))).reindex(EFFETS)


def erreurs_bootstrap(df, tirages=200, graine=42):
    """On retire des personnes au hasard avec remise et on refait tout le calcul."""
    hasard = np.random.default_rng(graine)
    essais = [treize_effets(df.iloc[hasard.integers(0, len(df), len(df))].reset_index(drop=True), borner=True)
              for _ in range(tirages)]
    return pd.concat(essais).groupby(level=0).std().reindex(EFFETS)


if __name__ == "__main__":
    df = charger()
    table = treize_effets(df)
    print("Effets (€/mois)")
    print(table.round(1))
    print("\nErreurs standard (bootstrap, 200 tirages), environ une minute...")
    print(erreurs_bootstrap(df).round(1))

    for numero, methode in zip(["08", "09", "10"], METHODES):
        valeurs = table[methode].dropna()
        plt.figure(figsize=(6, 3.5))
        plt.bar_label(plt.bar(valeurs.index, valeurs, color=BLEU), fmt="%.0f €")
        enregistrer(f"figure_{numero}", f"Effets estimés : {methode}", "Type d'effet", "Effet (€/mois)")
