"""D7 : double différence, test placebo et régression avec caractéristiques (figure 11)."""
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf

from commun import BLEU, ORANGE, X, charger, double_difference, enregistrer


def avec_caracteristiques(df):
    long = pd.concat([df.assign(periode=0, revenu=df.revenu_2023), df.assign(periode=1, revenu=df.revenu_2025)],
                     ignore_index=True)
    m = smf.ols(f"revenu ~ formation * periode + {X}", data=long).fit(cov_type="cluster", cov_kwds={"groups": long.id_personne})
    return m.params["formation:periode"], m.bse["formation:periode"]


if __name__ == "__main__":
    df = charger()
    tableau = df.groupby("formation")[["revenu_2023", "revenu_2025"]].mean()
    tableau["evolution"] = tableau.revenu_2025 - tableau.revenu_2023
    print("(b) Tableau 2 x 2 (0 = non-formés, 1 = formés)")
    print(tableau.round(0))

    did, se, _ = double_difference(df)
    print(f"Double différence = {did:.1f} € (erreur standard {se:.1f})")
    placebo, se_p, p = double_difference(df, "revenu_2022", "revenu_2023")
    print(f"(c) Placebo 2022-2023 = {placebo:.1f} € (erreur standard {se_p:.1f}, p = {p:.2f})")
    did_x, se_x = avec_caracteristiques(df)
    print(f"(d) Avec caractéristiques = {did_x:.1f} € (erreur standard {se_x:.1f})")

    plt.figure(figsize=(7, 4))
    for groupe, couleur, nom in [(1, BLEU, "Formés"), (0, ORANGE, "Non-formés")]:
        plt.plot(["Avant (2023)", "Après (2025)"], tableau.loc[groupe, ["revenu_2023", "revenu_2025"]],
                 marker="o", linewidth=2.5, color=couleur, label=nom)
    plt.legend()
    enregistrer("figure_11", "Double différence", "Période", "Revenu moyen (€)")
