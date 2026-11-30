import pandas as pd
import streamlit as st

from analysis import part_d, charts
from analysis.data import DIPLOME_ORDER, ZONE_ORDER
from compute import get_data, get_gcomputation, get_gcomputation_model
from ui import reading_note, result_block, section_header

st.set_page_config(page_title="D8 · Hétérogénéité", page_icon="🔍", layout="wide")
df = get_data()

st.title("Partie D · Inférence causale")
st.caption("D8. Hétérogénéité : CATE et GATE (1,5 pt)")

cate, y1_hat, y0_hat = get_gcomputation()
g_model = get_gcomputation_model()

section_header("Distribution des effets individuels (CATE)")
st.plotly_chart(charts.cate_histogram(cate), use_container_width=True)
reading_note("chaque personne a un effet individuel estimé différent : certains profils bénéficient beaucoup plus de la formation que d'autres.")

st.divider()
section_header("Explorateur de profil — recalcule le CATE en direct")

col1, col2, col3 = st.columns(3)
with col1:
    age = st.slider("Âge", 20, 60, 25)
    diplome = st.selectbox("Diplôme", DIPLOME_ORDER, index=0)
with col2:
    experience = st.slider("Expérience (ans)", 0, 40, max(0, age - 20))
    duree_chomage = st.slider("Durée de chômage (mois)", 1, 48, 14)
with col3:
    zone = st.selectbox("Zone", ZONE_ORDER, index=1)

profile = {"age": age, "diplome": diplome, "experience_ans": experience, "duree_chomage_mois": duree_chomage, "zone": zone}
pred = part_d.predict_cate_profile(g_model, profile)

c1, c2, c3 = st.columns(3)
c1.metric("Revenu prédit sans formation Ŷ(0)", f"{pred['y0_hat']:.0f} €/mois")
c2.metric("Revenu prédit avec formation Ŷ(1)", f"{pred['y1_hat']:.0f} €/mois")
c3.metric("CATE de ce profil", f"{pred['cate']:+.0f} €/mois")

st.caption("Ajustez les curseurs pour explorer n'importe quel profil (y compris les deux profils du sujet, ci-dessous).")

st.markdown("**Les deux profils du sujet :**")
profils_sujet = {
    "Profil 1 — 25 ans, CAP-BEP, 14 mois de chômage, ville": {"age": 25, "diplome": "CAP-BEP", "experience_ans": max(0, 25 - 20), "duree_chomage_mois": 14, "zone": "Urbaine"},
    "Profil 2 — 45 ans, Bac+3 et plus, 3 mois de chômage, zone rurale": {"age": 45, "diplome": "Bac+3 et plus", "experience_ans": max(0, 45 - 23), "duree_chomage_mois": 3, "zone": "Rurale"},
}
rows = []
for label, prof in profils_sujet.items():
    p = part_d.predict_cate_profile(g_model, prof)
    rows.append({"Profil": label, "Expérience supposée (ans)": prof["experience_ans"], "CATE estimé (€/mois)": round(p["cate"], 0)})
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
st.caption("L'expérience n'étant pas précisée dans l'énoncé pour ces deux profils, elle est approximée par *(âge − 20)* bornée à 0 ; ajustez-la dans l'explorateur ci-dessus si une autre hypothèse est préférée.")

st.divider()
section_header("GATE par diplôme, comparé à l'effet ajusté par sous-groupe et à la double différence")

gate_dip = part_d.gate_by_group(cate, df["diplome"])
adj_dip = part_d.adjusted_effect_by_subgroup(df, "diplome")
did_dip = part_d.did_by_group(df, "diplome")

compare = pd.DataFrame({
    "GATE (standardisation, €/mois)": gate_dip,
    "Effet ajusté par sous-groupe (€/mois)": adj_dip["Effet ajusté (€/mois)"],
    "Double différence (€/mois)": did_dip,
}).reindex(DIPLOME_ORDER).round(0)
st.dataframe(compare, use_container_width=True)
st.plotly_chart(charts.gate_bar(gate_dip.reindex(DIPLOME_ORDER), "GATE par diplôme (standardisation)"), use_container_width=True)
reading_note("le classement des diplômes est globalement cohérent entre les trois méthodes, ce qui renforce la confiance dans le signal — même si les niveaux diffèrent.")

st.markdown(
    """
**Lesquels croire ?** La **double différence par diplôme** est la plus crédible *si* les tendances
parallèles tiennent dans chaque sous-groupe (à re-tester séparément, les effectifs étant plus
petits) : elle élimine la motivation sans en avoir besoin dans le modèle. Le **GATE** et l'**effet
ajusté par sous-groupe** reposent eux sur l'hypothèse, plus forte, d'absence de confusion non
mesurée *au sein de chaque diplôme* — une hypothèse qu'on sait déjà fragile (motivation). Leur
accord (ou désaccord) avec la double différence est le meilleur test de robustesse disponible ici.
"""
)

st.divider()
section_header("Rentabilité par diplôme et règle de ciblage")

cost = 2400.0
months = part_d.months_to_cover_cost(did_dip, cost=cost).reindex(DIPLOME_ORDER)
payback = pd.DataFrame({"Double différence (€/mois)": did_dip.reindex(DIPLOME_ORDER).round(0),
                         "Mois pour rembourser 2 400 €": months.round(1)})
st.dataframe(payback, use_container_width=True)

best = payback["Mois pour rembourser 2 400 €"].idxmin()
best_months = payback.loc[best, "Mois pour rembourser 2 400 €"]

result_block(
    resultat=f"Diplôme le plus rentable : {best} (coût remboursé en {best_months:.1f} mois de gain salarial).",
    en_clair=f"Pour une place à 2 400 €, le groupe « {best} » rapporte le gain salarial le plus rapide — c'est le profil qu'il est le plus rentable de cibler en priorité.",
    population=f"Les personnes de niveau {best}.",
    limite="Le calcul suppose un gain mensuel constant dans le temps (pas de décroissance de l'effet au-delà de l'année observée) et ignore les coûts/gains non monétaires (emploi, stabilité).",
)

st.info(
    f"**Règle de ciblage simple proposée** : prioriser les candidats peu diplômés (CAP-BEP/Bac) "
    f"en ville avec une durée de chômage longue (> 12 mois) — le profil où la double différence "
    f"et le GATE s'accordent sur l'effet le plus élevé et le remboursement le plus rapide du coût "
    f"de {cost:.0f} €.",
    icon="🎯",
)
