import streamlit as st

from analysis import charts
from compute import get_data, get_propensity_score, get_gcomputation, get_effects_table, get_bootstrap_se
from ui import reading_note, result_block, section_header

st.set_page_config(page_title="D6 · Effets causaux", page_icon="🎯", layout="wide")
df = get_data()

st.title("Partie D · Inférence causale")
st.caption("D6. La famille des effets moyens (2,5 pts)")

ehat = get_propensity_score()
cate, y1_hat, y0_hat = get_gcomputation()
table13 = get_effects_table()

st.markdown(
    "Trois façons d'estimer la **même famille d'effets** (ATE, ATT, ATU, ATO, ATM) à partir du "
    "score de propension ê estimé en D5 : (a) standardisation sans pondération, (b) pondération "
    "de Hájek, (c) appariement au plus proche voisin sur ê."
)

st.subheader("(a)+(b)+(c) Tableau des 13 estimations ponctuelles")
st.dataframe(table13, use_container_width=True)

col1, col2, col3 = st.columns(3)
with col1:
    st.plotly_chart(charts.effects_bar(table13, "Sans pondération (standardisation)", "Standardisation (G-computation)"), use_container_width=True)
with col2:
    st.plotly_chart(charts.effects_bar(table13, "Avec pondération (Hájek)", "Pondération de Hájek"), use_container_width=True)
with col3:
    st.plotly_chart(charts.effects_bar(table13.dropna(), "Appariement sur ê", "Appariement au plus proche voisin"), use_container_width=True)
reading_note("les trois méthodes estiment la même grandeur par des chemins différents : leur accord (ou désaccord) est lui-même une information sur la robustesse de l'estimation.")

st.divider()
st.subheader("(d) Erreur standard par bootstrap")
n_boot = st.slider("Nombre de réplications bootstrap", min_value=50, max_value=500, value=200, step=50,
                    help="Plus de réplications = estimation plus stable de l'erreur standard, mais plus long à calculer.")
boot_se = get_bootstrap_se(n_boot)

ate_se = boot_se.get(("Hájek", "ATE"), float("nan"))
att_se = boot_se.get(("Hájek", "ATT"), float("nan"))
ate_pt = table13.loc["ATE", "Avec pondération (Hájek)"]
att_pt = table13.loc["ATT", "Avec pondération (Hájek)"]

col1, col2 = st.columns(2)
col1.metric("ATE (Hájek)", f"{ate_pt:.0f} €/mois", f"± {1.96*ate_se:.0f} € (IC95%)")
col2.metric("ATT (Hájek)", f"{att_pt:.0f} €/mois", f"± {1.96*att_se:.0f} € (IC95%)")

with st.expander("Voir l'erreur standard bootstrap pour les 13 estimateurs"):
    st.dataframe(boot_se.rename("Erreur standard (bootstrap)").to_frame(), use_container_width=True)

st.divider()
st.subheader("Interprétation (Résultat / En clair / Population / Limite)")

att_hajek = table13.loc["ATT", "Avec pondération (Hájek)"]
atu_hajek = table13.loc["ATU", "Avec pondération (Hájek)"]
ate_hajek = table13.loc["ATE", "Avec pondération (Hájek)"]
ato_hajek = table13.loc["ATO", "Avec pondération (Hájek)"]
atm_hajek = table13.loc["ATM", "Avec pondération (Hájek)"]

result_block(
    resultat=f"ATT ≈ {att_hajek:.0f} €/mois, ATU ≈ {atu_hajek:.0f} €/mois, ATE ≈ {ate_hajek:.0f} €/mois (estimations Hájek).",
    en_clair=(
        f"Pour les personnes qui ont suivi la formation, elle leur rapporte environ {att_hajek:.0f} €/mois de plus. "
        f"Si on avait obligé les non-participants à la suivre, ils en auraient tiré environ {atu_hajek:.0f} €/mois — "
        "un effet différent, car ce ne sont pas les mêmes profils."
    ),
    population="ATT : les 912 formés. ATU : les 1 588 non-formés. ATE : les 2 500 personnes.",
    limite="Toutes ces estimations supposent l'absence de confusion non mesurée (pas de motivation résiduelle) — hypothèse qui sera recroisée avec la double différence (D7).",
)

st.markdown(
    f"""
**Pourquoi l'ATT, l'ATU et l'ATE diffèrent.** Les personnes qui se sont inscrites (traitées) ne
sont pas un échantillon aléatoire : ce sont plutôt les moins diplômées, au chômage depuis plus
longtemps, en ville. Leur **CATE** (effet individuel) n'a aucune raison d'être le même que celui
des non-inscrits. Ici ATT ({att_hajek:.0f} €) {'>' if att_hajek>atu_hajek else '<'} ATU ({atu_hajek:.0f} €) :
{"la formation profite davantage à ceux qui se sont inscrits qu'à ceux qui s'en seraient abstenus" if att_hajek>atu_hajek else "la formation profiterait davantage à ceux qui ne s'y sont pas inscrits"}.
L'ATE n'est qu'une moyenne pondérée des deux ({ate_hajek:.0f} €), sans signification directe pour une décision ciblée.

**Ce qu'apportent l'ATO et l'ATM.** Quand ê est proche de 0 ou de 1, un traité (ou un témoin) n'a
presque aucun homologue comparable dans l'autre groupe : son poids explose en pondération IPW et
l'estimation devient instable. L'**ATO** (zone de recouvrement, poids ê(1−ê)) et l'**ATM**
(population « appariable », poids min(ê,1−ê)) sous-pondèrent ces cas extrêmes : ici ATO ≈ {ato_hajek:.0f} €
et ATM ≈ {atm_hajek:.0f} €, des estimations plus **robustes** mais qui répondent à une question
légèrement différente (l'effet sur la population la mieux représentée des deux côtés, pas sur tout
le monde).

**SATE vs PATE.** La SATE est la moyenne de l'effet *dans cet échantillon précis* de 2 500
personnes. Le **PATE** (population ATE) est l'effet moyen dans toute la population des
demandeurs d'emploi de la région, dont cet échantillon n'est qu'un tirage. La SATE est connue à
l'erreur bootstrap près **à l'intérieur de l'échantillon** ; passer de la SATE au PATE ajoute une
incertitude supplémentaire liée à l'échantillonnage (et suppose que l'échantillon est représentatif).
"""
)

st.info(
    "**Pour la décision de doubler les places, c'est l'ATU qui compte** : les nouvelles places "
    "seront occupées par des profils proches des *actuels non-participants*, pas par une copie des "
    "participants historiques. L'ATT mesure la réussite du programme passé ; l'ATU mesure la "
    "rentabilité de son extension.",
    icon="🎯",
)
