import streamlit as st

from analysis import part_d, charts
from compute import get_data, get_did_regression
from ui import reading_note, result_block, section_header

st.set_page_config(page_title="D7 · Double différence", page_icon="⏱️", layout="wide")
df = get_data()

st.title("Partie D · Inférence causale")
st.caption("D7. Double différence (3 pts)")

section_header("(a) Évolution du revenu moyen par groupe")
st.plotly_chart(charts.evolution_mean_income(df), use_container_width=True)
reading_note("la double différence compare la pente 2023→2025 des deux groupes, pas leur niveau.")

st.divider()
section_header("(b) Tableau 2×2 et estimateur de double différence")

res = part_d.did_table_2x2(df)
st.dataframe(res["table"], use_container_width=True)
st.plotly_chart(charts.did_evolution(res), use_container_width=True)

st.markdown(
    f"""
- Évolution des formés (2023→2025) : **{res['delta_formes']:+.0f} €**
- Évolution des non-formés (2023→2025) : **{res['delta_non_formes']:+.0f} €**
- **Double différence = {res['did']:.0f} €/mois**
"""
)

result_block(
    resultat=f"DiD = {res['did']:.0f} €/mois.",
    en_clair="Le revenu des formés a augmenté d'environ {0:.0f} € de plus que celui des non-formés entre 2023 et 2025 — c'est l'effet attribué à la formation sous l'hypothèse de tendances parallèles.".format(res["did"]),
    population="Les formés (l'estimateur de double différence standard identifie l'ATT).",
    limite="Valide seulement si, en l'absence de formation, les deux groupes auraient évolué au même rythme (tendances parallèles) — testé au (c).",
)
st.caption("La double différence standard (sans pondération) estime l'**ATT** : elle compare l'évolution des traités à celle, contrefactuelle, qu'ils auraient eue — approximée par l'évolution des témoins.")

st.divider()
section_header("(c) Hypothèse de tendances parallèles et test placebo")

st.markdown(
    "**Hypothèse en une phrase** : en l'absence de formation, le revenu moyen des futurs formés "
    "et des futurs non-formés aurait évolué au même rythme entre 2023 et 2025."
)

placebo = part_d.did_table_2x2(df, before_col="revenu_2022", after_col="revenu_2023")
st.dataframe(placebo["table"], use_container_width=True)
st.markdown(f"**Double différence placebo (2022 → 2023, avant toute formation) = {placebo['did']:.1f} €/mois**")

if abs(placebo["did"]) < 0.05 * abs(res["did"]):
    st.success("Le placebo est proche de 0 : les tendances pré-traitement étaient parallèles, ce qui soutient l'hypothèse.")
else:
    st.warning("Le placebo n'est pas négligeable : les tendances pré-traitement divergeaient déjà, ce qui fragilise l'hypothèse de tendances parallèles.")

result_block(
    resultat=f"DiD placebo (2022→2023) = {placebo['did']:.1f} €/mois, à comparer au DiD principal de {res['did']:.0f} €/mois.",
    en_clair="Avant même l'existence de la formation, les deux groupes évoluaient déjà quasiment au même rythme : rien n'indique une divergence de tendance préexistante.",
    population="Les mêmes deux groupes (formés vs non-formés), sur la période pré-traitement.",
    limite="Un placebo sur une seule période pré-traitement ne prouve pas que les tendances seraient restées parallèles après 2023 ; ce n'est qu'un indice favorable, pas une preuve.",
)

st.divider()
section_header("(d) Double différence en régression, avec caractéristiques observées")

did_no_ctrl, se_no_ctrl, p_no_ctrl = get_did_regression(with_controls=False)
did_ctrl, se_ctrl, p_ctrl = get_did_regression(with_controls=True)

col1, col2 = st.columns(2)
col1.metric("DiD (sans contrôles)", f"{did_no_ctrl:.0f} €/mois", f"ET = {se_no_ctrl:.1f}")
col2.metric("DiD (avec contrôles)", f"{did_ctrl:.0f} €/mois", f"ET = {se_ctrl:.1f}")
st.caption(f"Erreurs standard groupées par personne (panel 2023/2025). p-value (avec contrôles) = {p_ctrl:.2e}.")

result_block(
    resultat=f"DiD en régression = {did_ctrl:.0f} €/mois (ET = {se_ctrl:.1f}), proche de l'estimateur simple ({did_no_ctrl:.0f} €).",
    en_clair="Ajouter l'âge, le diplôme, l'expérience, la durée de chômage et la zone ne change presque pas l'estimation : ces caractéristiques, étant fixes dans le temps, sont déjà en grande partie neutralisées par la double différence elle-même.",
    population="Les 2 500 personnes, comparaison de pente 2023→2025.",
    limite="La régression suppose une forme fonctionnelle linéaire additive ; elle ne corrige pas une éventuelle rupture de tendance parallèle.",
)

st.divider()
section_header("(e) Pourquoi la double différence élimine la motivation")

st.markdown(
    """
La motivation est non mesurée, mais si on la suppose **stable dans le temps** pour chaque
personne (un trait de caractère, pas un état ponctuel), alors elle entre de façon identique dans
le revenu 2023 et dans le revenu 2025 de cette personne. En soustrayant le revenu 2023 au revenu
2025 (la « différence » dans le temps), cette composante **constante** s'annule pour chaque
individu, puis la **deuxième différence** (formés − non-formés) élimine tout écart de niveau
restant. Ne reste que ce qui a changé *entre les deux groupes* au moment précis où l'un d'eux a
suivi la formation — à condition que rien d'autre n'ait changé différemment entre les deux
groupes à cette même période (tendances parallèles).
"""
)
