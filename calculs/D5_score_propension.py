"""D5 : score de propension, support commun et équilibre (figures 6 et 7)."""
import matplotlib.pyplot as plt
import numpy as np

from commun import BLEU, NUMERIQUES, ORANGE, charger, ecart_standardise, enregistrer, modele_score

df = charger()
modele = modele_score(df)
e = modele.predict(df)
formes = df.formation == 1

print(f"Odds ratio pour 6 mois de chômage en plus : {np.exp(6 * modele.params['duree_chomage_mois']):.2f}")
bas = max(e[formes].min(), e[~formes].min())
haut = min(e[formes].max(), e[~formes].max())
print(f"Support commun : [{bas:.2f} ; {haut:.2f}], personnes en dehors : {((e < bas) | (e > haut)).sum()}")

# Figure 6 : distribution du score
plt.figure(figsize=(7, 4))
classes = np.linspace(0, 1, 31)
plt.hist(e[~formes], bins=classes, density=True, alpha=0.6, color=ORANGE, label="Non-formés")
plt.hist(e[formes], bins=classes, density=True, alpha=0.6, color=BLEU, label="Formés")
plt.legend()
enregistrer("figure_06", "Distribution du score de propension", "Score de propension ê", "Densité")

# Figure 7 : équilibre avant / après pondération par l'inverse du score
poids = np.where(formes, 1 / e, 1 / (1 - e))
avant = [ecart_standardise(df, c) for c in NUMERIQUES]
apres = [ecart_standardise(df, c, poids) for c in NUMERIQUES]
for c, x, y in zip(NUMERIQUES, avant, apres):
    print(f"{c:20s} avant {x:.3f}   après {y:.3f}")
plt.figure(figsize=(7, 4))
plt.scatter(avant, NUMERIQUES, color=ORANGE, label="Avant")
plt.scatter(apres, NUMERIQUES, color=BLEU, label="Après pondération")
for repere, style in [(-0.1, ":"), (0, "-"), (0.1, ":")]:
    plt.axvline(repere, color="gray", linestyle=style)
plt.legend()
enregistrer("figure_07", "Équilibre avant et après pondération", "Différence standardisée", "Variable")
