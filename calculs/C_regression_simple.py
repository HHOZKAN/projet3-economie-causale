"""Partie C : régression linéaire (C5) et logistique (C6), figure 5."""
import matplotlib.pyplot as plt
import numpy as np
import statsmodels.formula.api as smf

from commun import BLEU, ORANGE, charger, enregistrer

df = charger()

print("--- C5. revenu_2023 = a + b x experience_ans")
ols = smf.ols("revenu_2023 ~ experience_ans", data=df).fit()
a, b = ols.params
print(f"a = {a:.0f}, b = {b:.2f} (erreur standard {ols.bse.iloc[1]:.2f}), R² = {ols.rsquared:.3f}")

plt.figure(figsize=(7, 4))
plt.scatter(df.experience_ans, df.revenu_2023, s=8, alpha=0.25, color=BLEU)
x = np.array([df.experience_ans.min(), df.experience_ans.max()])
plt.plot(x, a + b * x, color=ORANGE, linewidth=2.5, label="Droite ajustée")
plt.legend()
enregistrer("figure_05", "Revenu 2023 selon l'expérience", "Expérience (années)", "Revenu 2023 (€/mois)")

print("--- C6. Logit : emploi_2025 selon la durée de chômage")
logit = smf.logit("emploi_2025 ~ duree_chomage_mois", data=df).fit(disp=0)
coef = logit.params["duree_chomage_mois"]
bas, haut = logit.conf_int().loc["duree_chomage_mois"]
print(f"Odds ratio pour 6 mois de plus = {np.exp(6 * coef):.2f}, IC 95 % [{np.exp(6 * bas):.2f} ; {np.exp(6 * haut):.2f}]")
