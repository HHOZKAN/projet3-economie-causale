import streamlit as st

from analysis import part_a, charts
from analysis.data import data_quality_report
from compute import get_data
from ui import reading_note, result_block, section_header

st.set_page_config(page_title="A · Analyse descriptive", page_icon="📋", layout="wide")
df = get_data()

st.title("Partie A · Analyse descriptive")
st.caption("Barème : 2 points")

section_header("A1. Qualité des données et population")
report = data_quality_report(df)["checks"]
st.dataframe(report, use_container_width=True, hide_index=True)

col1, col2 = st.columns([1, 1])
with col1:
    st.markdown("**Variables numériques**")
    st.dataframe(part_a.population_summary(df), use_container_width=True, hide_index=True)
with col2:
    st.markdown("**Diplôme**")
    st.dataframe(part_a.categorical_distribution(df, "diplome"), use_container_width=True)
    st.markdown("**Zone**")
    st.dataframe(part_a.categorical_distribution(df, "zone"), use_container_width=True)

result_block(
    resultat="2 500 personnes, aucune valeur manquante, âge 20–60 ans, 1 à 48 mois de chômage.",
    en_clair="La base est propre : pas de doublon ni de valeur aberrante détectée sur les bornes attendues.",
    population="Tous les 2 500 demandeurs d'emploi inscrits fin 2023.",
    limite="La propreté des données ne garantit pas l'absence de biais de sélection dans qui s'inscrit à la formation.",
)

st.divider()
section_header("A2. Distribution des revenus (2022, 2023, 2025)")

long_df = part_a.revenue_long(df)
fig_box = charts.box_revenue_by_year(long_df, "Distribution du revenu mensuel par année et par groupe")
st.plotly_chart(fig_box, use_container_width=True)
reading_note("les boîtes des formés (bleu) sont systématiquement plus hautes que celles des non-formés (orange), et l'écart se creuse en 2025.")

fig_evol = charts.evolution_mean_income(df)
st.plotly_chart(fig_evol, use_container_width=True)
reading_note("les deux groupes progressent entre 2022 et 2023, mais seul le groupe formé accélère nettement après la formation (2024).")

st.dataframe(part_a.revenue_distribution_table(df), use_container_width=True, hide_index=True)

result_block(
    resultat=f"Revenu moyen : {df['revenu_2022'].mean():.0f} € (2022) → {df['revenu_2023'].mean():.0f} € (2023) → {df['revenu_2025'].mean():.0f} € (2025).",
    en_clair="Le revenu moyen de l'ensemble de la population progresse sur la période, avec une accélération après 2023.",
    population="Tous les demandeurs d'emploi inscrits fin 2023 (formés et non-formés confondus).",
    limite="Une moyenne globale masque la composition différente des deux groupes (cf. A3 et D3).",
)

st.divider()
section_header("A3. Revenu 2023 selon le diplôme et la zone, taux de participation")

col1, col2 = st.columns(2)
with col1:
    tab_dip = part_a.revenue_by_group(df, "diplome")
    st.dataframe(tab_dip, use_container_width=True)
    st.plotly_chart(charts.bar_by_category(tab_dip, "Moyenne (€)", "Revenu 2023 moyen par diplôme", "Revenu 2023 (€/mois)"), use_container_width=True)
with col2:
    tab_zone = part_a.revenue_by_group(df, "zone")
    st.dataframe(tab_zone, use_container_width=True)
    st.plotly_chart(charts.bar_by_category(tab_zone, "Moyenne (€)", "Revenu 2023 moyen par zone", "Revenu 2023 (€/mois)"), use_container_width=True)

part_rate = part_a.participation_rate(df)
st.markdown(f"**Taux de participation global à la formation : {part_rate['global']*100:.1f} %** ({part_rate['n_formes']} personnes sur {len(df)})")

col1, col2 = st.columns(2)
with col1:
    st.dataframe((part_rate["by_diplome"] * 100).round(1).rename("Taux de participation (%)"), use_container_width=True)
with col2:
    st.dataframe((part_rate["by_zone"] * 100).round(1).rename("Taux de participation (%)"), use_container_width=True)

result_block(
    resultat=(
        f"Revenu 2023 : {tab_dip.loc['CAP-BEP','Moyenne (€)']:.0f} € (CAP-BEP) à "
        f"{tab_dip.loc['Bac+3 et plus','Moyenne (€)']:.0f} € (Bac+3 et plus). "
        f"Participation : {part_rate['by_zone'].get('Urbaine',0)*100:.0f} % en zone urbaine vs "
        f"{part_rate['by_zone'].get('Rurale',0)*100:.0f} % en zone rurale."
    ),
    en_clair="Le revenu croît avec le diplôme, et on s'inscrit nettement plus à la formation en ville — cohérent avec le fait que les sessions s'y tenaient.",
    population="Tous les demandeurs d'emploi, ventilés par diplôme et par zone.",
    limite="Ces écarts entre diplôme/zone sont descriptifs : ils ne mesurent pas l'effet causal de la formation, qui fait l'objet de la partie D.",
)
