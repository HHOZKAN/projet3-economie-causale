"""D4 : ajustement par régression linéaire (a) et logistique (b)."""
import numpy as np
import statsmodels.formula.api as smf

from commun import X, charger


def regressions(df):
    """Retourne les résultats sans puis avec revenu_2023."""
    resultats = []
    for nom, formule in [("sans revenu 2023", X), ("avec revenu 2023", X + " + revenu_2023")]:
        lineaire = smf.ols(f"revenu_2025 ~ formation + {formule}", data=df).fit(cov_type="HC1")
        logit = smf.logit(f"emploi_2025 ~ formation + {formule}", data=df).fit(disp=0)
        marge = logit.get_margeff(dummy=True)
        i = logit.model.exog_names[1:].index("formation")
        resultats.append({
            "nom": nom,
            "coef": lineaire.params["formation"], "se": lineaire.bse["formation"],
            "or": np.exp(logit.params["formation"]),
            "ame": 100 * marge.margeff[i], "se_ame": 100 * marge.margeff_se[i],
        })
    return resultats


if __name__ == "__main__":
    for r in regressions(charger()):
        print(f"--- {r['nom']}")
        print(f"(a) Effet sur le revenu 2025 : {r['coef']:.0f} € (erreur standard {r['se']:.1f})")
        print(f"(b) Odds ratio emploi : {r['or']:.2f}, effet marginal moyen : +{r['ame']:.1f} points (erreur standard {r['se_ame']:.1f})")
