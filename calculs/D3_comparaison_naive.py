"""D3 : écart naïf et équilibre des deux groupes avant la formation."""
import pandas as pd

from commun import NUMERIQUES, charger, ecart_standardise

df = charger()

moyennes = df.groupby("formation")["revenu_2025"].mean()
print(f"Écart naïf = {moyennes[1] - moyennes[0]:.0f} € ({moyennes[1]:.0f} contre {moyennes[0]:.0f})")

print("\nMoyennes avant la formation (0 = non-formés, 1 = formés)")
print(df.groupby("formation")[NUMERIQUES].mean().T.round(2))

print("\nDifférences standardisées")
for colonne in NUMERIQUES:
    print(f"{colonne:20s} {ecart_standardise(df, colonne):.2f}")

for colonne in ["diplome", "zone"]:
    print()
    print((pd.crosstab(df[colonne], df.formation, normalize="columns") * 100).round(1))
