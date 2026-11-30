import streamlit as st

from compute import get_data

st.set_page_config(page_title="Formation & revenus — Inférence causale", page_icon="📊", layout="wide")

df = get_data()

st.title("La formation « Compétences numériques » augmente-t-elle les revenus ?")
st.caption("Projet Inférence causale · Économie — note d'étude interactive pour le conseil régional")

st.markdown(
    """
En 2024, l'Agence régionale pour l'emploi a ouvert une formation de trois mois aux demandeurs
d'emploi volontaires. Avant de **doubler le nombre de places** (2 400 € la place), le conseil
régional veut une évaluation chiffrée et crédible de l'effet sur les revenus.

**Question causale.** Quel est l'effet de la formation sur le revenu mensuel des personnes qui
l'ont suivie (**ATT**) ? Pour quels profils est-elle la plus rentable ?

Ce site reproduit, étape par étape, l'analyse demandée dans le sujet : analyse descriptive,
statistique décisionnelle, régressions, puis inférence causale complète (DAG, score de
propension, standardisation, pondération de Hájek, appariement, double différence,
hétérogénéité des effets).
"""
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Personnes suivies", f"{len(df):,}".replace(",", " "))
c2.metric("Taux de participation", f"{df['formation'].mean()*100:.1f} %")
c3.metric("Revenu moyen 2023", f"{df['revenu_2023'].mean():.0f} €/mois")
c4.metric("Revenu moyen 2025", f"{df['revenu_2025'].mean():.0f} €/mois")

st.divider()
st.subheader("Plan du site")
st.markdown(
    """
| Page | Contenu | Barème |
|---|---|---|
| 📋 Analyse descriptive | Qualité des données, population, revenus, participation | 2 pts |
| 🧪 Statistique décisionnelle | Test t, test du khi-deux | 1 pt |
| 📈 Régression simple | OLS revenu ~ expérience, logit emploi ~ chômage | 2 pts |
| 🧬 Poser le problème & DAG | D1–D2 : unité, traitement, graphe causal | 2,5 pts |
| ⚖️ Comparaison & ajustement | D3–D5 : écart naïf, équilibre, régressions ajustées, score de propension | 4,5 pts |
| 🎯 Effets causaux (ATE…ATM) | D6 : standardisation, Hájek, appariement, bootstrap | 2,5 pts |
| ⏱️ Double différence | D7 : évolution, placebo, régression DiD | 3 pts |
| 🔍 Hétérogénéité & ciblage | D8 : CATE, GATE, profils, règle de ciblage | 1,5 pt |
| 📝 Synthèse & recommandation | D9 : tableau récapitulatif, recommandation | 2 pts |
"""
)

st.info(
    "Les données ne mesurent pas la **motivation** des personnes, qui influence à la fois "
    "l'inscription à la formation et le revenu. C'est le fil rouge de tout le projet : "
    "chaque méthode est une façon différente d'essayer de s'en approcher.",
    icon="⚠️",
)
