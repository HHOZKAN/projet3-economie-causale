"""D9 : tableau final de toutes les estimations et estimation retenue."""
import numpy as np
import pandas as pd

from commun import charger, double_difference
from D4_regressions import regressions
from D6_effets_moyens import METHODES, erreurs_bootstrap, treize_effets
from D7_double_difference import avec_caracteristiques

df = charger()
lignes = []


def ajouter(effet, methode, valeur, se, hypothese):
    valeur, se = round(valeur, 1), round(se, 1)
    lignes.append([effet, methode, valeur, se,
                   f"[{valeur - 1.96 * se:.0f} ; {valeur + 1.96 * se:.0f}]", hypothese])


g = df.groupby("formation").revenu_2025
ajouter("Écart brut", "Comparaison naïve", g.mean()[1] - g.mean()[0], np.sqrt((g.var() / g.count()).sum()),
        "Groupes comparables (faux ici)")
for r in regressions(df):
    ajouter("Effet ajusté (€)", f"Régression {r['nom']}", r["coef"], r["se"], "Pas de facteur caché")
    ajouter("Effet marginal (points d'emploi)", f"Logit {r['nom']}", r["ame"], r["se_ame"], "Pas de facteur caché")

table, erreurs = treize_effets(df), erreurs_bootstrap(df)
for methode in METHODES:
    for effet, valeur in table[methode].dropna().items():
        ajouter(effet, methode, valeur, erreurs.loc[effet, methode], "Pas de facteur caché")

did, se, _ = double_difference(df)
ajouter("ATT (retenu)", "Double différence 2023-2025", did, se, "Tendances parallèles")
ajouter("ATT", "Double différence avec caractéristiques", *avec_caracteristiques(df), "Tendances parallèles")

print(pd.DataFrame(lignes, columns=["Effet", "Méthode", "Valeur", "Erreur std", "IC 95 %", "Hypothèse clé"]).to_string(index=False))
print(f"\nEstimation retenue : {did:.0f} €/mois ; 2 400 € couverts en {2400 / did:.1f} mois")
