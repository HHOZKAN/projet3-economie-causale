import streamlit as st

from analysis import part_b
from compute import get_data
from ui import reading_note, result_block, section_header

st.set_page_config(page_title="B · Statistique décisionnelle", page_icon="🧪", layout="wide")
df = get_data()

st.title("Partie B · Statistique décisionnelle")
st.caption("Barème : 1 point")

section_header("B4. Test t sur le revenu 2025, test du khi-deux sur l'emploi 2025")

t = part_b.t_test_revenu(df)
chi2 = part_b.chi2_test_emploi(df)

col1, col2 = st.columns(2)
with col1:
    st.subheader("Test t de Welch — revenu 2025")
    st.markdown(
        f"""
- Revenu moyen formés (n={t['n1']}) : **{t['mean1']:.0f} €**
- Revenu moyen non-formés (n={t['n0']}) : **{t['mean0']:.0f} €**
- Écart : **{t['diff']:.0f} €** (IC95% [{t['ci95'][0]:.0f} ; {t['ci95'][1]:.0f}])
- Statistique t = {t['t_stat']:.2f}, ddl ≈ {t['dof']:.0f}
- p-value = {t['p_value']:.2e}
"""
    )
    st.success("Différence significative au seuil de 5 %." if t["significatif_5pct"] else "Différence non significative au seuil de 5 %.")

with col2:
    st.subheader("Test du khi-deux — emploi 2025")
    st.dataframe(chi2["table"], use_container_width=True)
    st.markdown(
        f"""
- Taux d'emploi formés : **{chi2['taux_emploi_formes']*100:.1f} %**
- Taux d'emploi non-formés : **{chi2['taux_emploi_non_formes']*100:.1f} %**
- χ² = {chi2['chi2']:.2f}, ddl = {chi2['dof']}
- p-value = {chi2['p_value']:.2e}
"""
    )
    st.success("Différence significative au seuil de 5 %." if chi2["significatif_5pct"] else "Différence non significative au seuil de 5 %.")

result_block(
    resultat=(
        f"Écart de revenu formés − non-formés = {t['diff']:.0f} €/mois (p < 0,001) ; "
        f"écart de taux d'emploi = {(chi2['taux_emploi_formes']-chi2['taux_emploi_non_formes'])*100:.1f} points (p < 0,001)."
    ),
    en_clair="Les personnes formées gagnent plus et sont plus souvent en emploi en 2025 que les non-formées, et ces deux écarts ne sont pas dus au hasard d'échantillonnage.",
    population="Tous les demandeurs d'emploi inscrits fin 2023, comparés simplement formés vs non-formés.",
    limite=(
        "Un test t ou du khi-deux compare des moyennes, il ne contrôle **aucune** autre caractéristique : "
        "il ne dit pas que la formation *cause* cet écart, seulement qu'il existe et qu'il est statistiquement établi. "
        "Les deux groupes diffèrent déjà avant la formation (diplôme, zone, chômage, motivation non observée) : "
        "c'est tout l'objet de la partie D."
    ),
)
