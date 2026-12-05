"""Partie A : analyse descriptive (A1 à A3), figures 1 à 4."""
import matplotlib.pyplot as plt

from commun import BLEU, DIPLOMES, ORANGE, ZONES, charger, enregistrer

df = charger()
annees = [2022, 2023, 2025]
revenus = [f"revenu_{a}" for a in annees]

print("--- A1. Qualité des données et population")
print("Personnes :", len(df))
print("Valeurs manquantes :", df.isna().sum().sum())
print("Doublons :", df["id_personne"].duplicated().sum())
print(df[["age", "experience_ans", "duree_chomage_mois"]].describe().round(1))
for colonne in ["diplome", "zone"]:
    print(df[colonne].value_counts(sort=False))
    print((df[colonne].value_counts(sort=False, normalize=True) * 100).round(1))

print("--- A2. Distribution des revenus")
print(df[revenus].describe().round(0))

# Figure 1 : boîtes à moustaches
plt.figure(figsize=(7, 4))
for groupe, couleur, decalage, nom in [(0, ORANGE, -0.18, "Non-formés"), (1, BLEU, 0.18, "Formés")]:
    boites = plt.boxplot([df.loc[df.formation == groupe, r] for r in revenus],
                         positions=[i + decalage for i in range(3)], widths=0.3, patch_artist=True)
    for boite in boites["boxes"]:
        boite.set(facecolor=couleur, alpha=0.6)
    plt.plot([], [], color=couleur, linewidth=6, label=nom)
plt.xticks(range(3), annees)
plt.legend()
enregistrer("figure_01", "Revenu mensuel par année et par groupe", "Année", "Revenu mensuel (€)")

# Figure 2 : évolution du revenu moyen
plt.figure(figsize=(7, 4))
for groupe, couleur, nom in [(1, BLEU, "Formés"), (0, ORANGE, "Non-formés")]:
    plt.plot(annees, df.loc[df.formation == groupe, revenus].mean(), marker="o", color=couleur, label=nom)
plt.axvline(2024, color="gray", linestyle=":", label="Formation (2024)")
plt.xticks(annees)
plt.legend()
enregistrer("figure_02", "Évolution du revenu mensuel moyen", "Année", "Revenu moyen (€)")

print("--- A3. Diplôme, zone et participation")
for numero, colonne, ordre, nom in [(3, "diplome", DIPLOMES, "Diplôme"), (4, "zone", ZONES, "Zone")]:
    moyennes = df.groupby(colonne, observed=True)["revenu_2023"].mean().reindex(ordre)
    print(moyennes.round(0))
    print((df.groupby(colonne, observed=True)["formation"].mean() * 100).round(1))
    plt.figure(figsize=(6, 3.5))
    plt.bar_label(plt.bar(ordre, moyennes, color=BLEU), fmt="%.0f €")
    enregistrer(f"figure_0{numero}", f"Revenu 2023 moyen par {nom.lower()}", nom, "Revenu 2023 (€/mois)")
print("Participation globale :", round(df.formation.mean() * 100, 1), "%", f"({df.formation.sum()} personnes)")
