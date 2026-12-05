"""D8 : effets individuels (CATE), effets par diplôme (GATE) et rentabilité (figures 12 et 13)."""
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf

from commun import BLEU, DIPLOMES, ORANGE, charger, double_difference, enregistrer, standardisation

COUT = 2400

df = charger()
modele, cate = standardisation(df)
print(f"CATE : de {cate.min():.0f} à {cate.max():.0f} €, moyenne {cate.mean():.0f} €")

# L'énoncé ne donne pas l'expérience des deux profils : on suppose 5 et 22 ans.
profils = pd.DataFrame([
    dict(age=25, diplome="CAP-BEP", experience_ans=5, duree_chomage_mois=14, zone="Urbaine"),
    dict(age=45, diplome="Bac+3 et plus", experience_ans=22, duree_chomage_mois=3, zone="Rurale"),
])
sans = modele.predict(profils.assign(formation=0))
gain = modele.predict(profils.assign(formation=1)) - sans
for i in range(2):
    print(f"Profil {i + 1} : {gain[i]:.0f} € ({gain[i] / sans[i]:.0%} de {sans[i]:.0f} €)")

lignes = {}
for diplome in DIPLOMES:
    groupe = df[df.diplome == diplome]
    ajuste = smf.ols("revenu_2025 ~ formation + age + experience_ans + duree_chomage_mois + zone", data=groupe).fit()
    did = double_difference(groupe)[0]
    lignes[diplome] = {"GATE": cate[df.diplome == diplome].mean(), "Effet ajusté": ajuste.params["formation"],
                       "Double différence": did, "Mois pour couvrir 2400 €": COUT / did}
tableau = pd.DataFrame(lignes).T
print(tableau.round(1).to_string())

print("\nDouble différence par zone et par durée de chômage")
for nom, masque in [("Urbaine", df.zone == "Urbaine"), ("Rurale", df.zone == "Rurale"),
                    ("Chômage > 12 mois", df.duree_chomage_mois > 12), ("Chômage <= 12 mois", df.duree_chomage_mois <= 12)]:
    print(f"{nom:20s} {double_difference(df[masque])[0]:.0f} €")

plt.figure(figsize=(7, 4))
plt.hist(cate, bins=30, color=BLEU)
plt.axvline(cate.mean(), color=ORANGE, linestyle="--", label=f"Moyenne = {cate.mean():.0f} €")
plt.legend()
enregistrer("figure_12", "Distribution des effets individuels (CATE)", "CATE (€/mois)", "Nombre de personnes")

plt.figure(figsize=(6, 3.5))
plt.bar_label(plt.bar(DIPLOMES, tableau.GATE, color=BLEU), fmt="%.0f €")
enregistrer("figure_13", "GATE par diplôme", "Diplôme", "GATE (€/mois)")
