import numpy as np
import plotly.express as px
import streamlit as st

from analysis import part_c, charts
from compute import get_data
from ui import reading_note, result_block, section_header

st.set_page_config(page_title="C · Régression simple", page_icon="📈", layout="wide")
df = get_data()

st.title("Partie C · Régression simple")
st.caption("Barème : 2 points")

section_header("C5. revenu_2023 = a + b × experience_ans")

ols = part_c.ols_revenu_experience(df)
fig = px.scatter(df, x="experience_ans", y="revenu_2023", opacity=0.3, color_discrete_sequence=[charts.BLUE],
                  title="Revenu 2023 selon l'expérience professionnelle")
x_range = np.array([df["experience_ans"].min(), df["experience_ans"].max()])
fig.add_scatter(x=x_range, y=ols["a"] + ols["b"] * x_range, mode="lines", line=dict(color=charts.ORANGE, width=3), name="Droite ajustée")
fig.update_layout(**charts.LAYOUT_DEFAULTS, xaxis_title="Expérience (années)", yaxis_title="Revenu 2023 (€/mois)")
st.plotly_chart(fig, use_container_width=True)
reading_note("chaque point est une personne ; la droite orange est la régression linéaire estimée.")

st.markdown(f"**Équation estimée :** revenu_2023 = {ols['a']:.0f} + {ols['b']:.2f} × experience_ans  (R² = {ols['r2']:.3f}, n = {ols['n']})")

result_block(
    resultat=f"b = {ols['b']:.1f} €/an d'expérience (p = {ols['p_b']:.2e}), R² = {ols['r2']:.1%}.",
    en_clair=f"Chaque année d'expérience supplémentaire est associée à environ {ols['b']:.0f} € de revenu mensuel en plus en 2023.",
    population="Tous les demandeurs d'emploi inscrits fin 2023.",
    limite=f"L'expérience n'explique que {ols['r2']:.0%} de la variance du revenu : d'autres facteurs (diplôme, zone...) jouent, et ce n'est qu'une corrélation, pas un effet causal isolé.",
)

st.divider()
section_header("C6. Logit : emploi_2025 ~ duree_chomage_mois")

logit = part_c.logit_emploi_chomage(df)
st.markdown(
    f"""
- Coefficient (log-odds) pour 1 mois de chômage en plus : **{logit['coef']:.4f}** (p = {logit['p_value']:.2e})
- Odds ratio pour **+1 mois** : **{logit['or_1mois']:.3f}**
- Odds ratio pour **+6 mois** : **{logit['or_6mois']:.3f}** (IC95% [{logit['or_6mois_ci'][0]:.3f} ; {logit['or_6mois_ci'][1]:.3f}])
"""
)

result_block(
    resultat=f"OR(+6 mois de chômage) = {logit['or_6mois']:.2f}.",
    en_clair=(
        f"Six mois de chômage supplémentaires multiplient par environ {logit['or_6mois']:.2f} la cote (odds) d'être en emploi en 2025 "
        f"— ici {'une baisse' if logit['or_6mois']<1 else 'une hausse'} de la probabilité d'emploi avec une durée de chômage plus longue."
    ),
    population="Tous les demandeurs d'emploi inscrits fin 2023.",
    limite="Régression univariée : elle ne contrôle ni le diplôme, ni l'âge, ni la formation — un biais de confusion est probable (cf. D4b pour la version ajustée).",
)
