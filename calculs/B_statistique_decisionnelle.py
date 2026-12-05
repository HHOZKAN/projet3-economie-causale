"""Partie B : test t (revenu 2025) et test du khi-deux (emploi 2025)."""
import pandas as pd
from scipy import stats

from commun import charger

df = charger()
formes = df.loc[df.formation == 1]
autres = df.loc[df.formation == 0]

print("--- B4 (a). Test t de Welch sur le revenu 2025")
test = stats.ttest_ind(formes.revenu_2025, autres.revenu_2025, equal_var=False)
ic = test.confidence_interval()
print(f"Écart = {formes.revenu_2025.mean() - autres.revenu_2025.mean():.0f} €, IC 95 % [{ic.low:.0f} ; {ic.high:.0f}]")
print(f"t = {test.statistic:.1f}, p = {test.pvalue:.1e}")

print("--- B4 (b). Test du khi-deux sur l'emploi 2025")
chi2, p, ddl, _ = stats.chi2_contingency(pd.crosstab(df.formation, df.emploi_2025), correction=False)
print(f"En emploi : {formes.emploi_2025.mean():.1%} contre {autres.emploi_2025.mean():.1%}")
print(f"khi-deux = {chi2:.1f}, ddl = {ddl}, p = {p:.1e}")
