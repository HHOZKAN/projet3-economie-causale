import streamlit as st

from analysis import part_d, charts
from compute import get_data, get_propensity_score, get_propensity_model
from ui import reading_note, result_block, section_header

st.set_page_config(page_title="D3-D5 · Ajustement & score", layout="wide")
df = get_data()

st.title("Partie D · Inférence causale")
st.caption("D3 (1 pt), D4 (2 pts), D5 (1,5 pt)")

section_header("D3. Comparaison naïve et équilibre")

naive = part_d.naive_gap(df)
st.markdown(f"**Écart naïf de revenu 2025** : {naive['mean1']:.0f} € (formés) − {naive['mean0']:.0f} € (non-formés) = **{naive['gap']:.0f} €/mois**")

bal = part_d.balance_table(df)
st.dataframe(bal, use_container_width=True, hide_index=True)
reading_note("une différence standardisée au-delà de ±0,1 (repère usuel) signale un déséquilibre notable entre les deux groupes avant traitement.")

col1, col2 = st.columns(2)
with col1:
    st.dataframe(part_d.balance_categorical(df, "diplome"), use_container_width=True)
with col2:
    st.dataframe(part_d.balance_categorical(df, "zone"), use_container_width=True)

result_block(
    resultat=f"Écart naïf = {naive['gap']:.0f} €/mois ; durée de chômage standardisée à {bal.loc[bal['Variable']=='duree_chomage_mois','Différence standardisée'].values[0]:.2f}, revenus 2022/2023 à ~{bal.loc[bal['Variable']=='revenu_2023','Différence standardisée'].values[0]:.2f}.",
    en_clair="Les groupes sont déséquilibrés avant même la formation : les formés étaient déjà un peu plus souvent au chômage depuis longtemps et avaient un revenu passé légèrement différent. L'écart naïf mélange donc effet causal et différences préexistantes.",
    population="Tous les demandeurs d'emploi, comparés formés vs non-formés.",
    limite="Le déséquilibre observé ne dit rien du déséquilibre sur la motivation, non mesurée.",
)

st.divider()
section_header("D4. Ajustement par régression linéaire et logistique")

adj_lin = part_d.adjusted_linear_models(df)
st.subheader("(a) Régression linéaire sur le revenu_2025")
st.markdown(
    f"""
| Modèle | Coefficient `formation` | Erreur standard |
|---|---|---|
| Sans `revenu_2023` | {adj_lin['coef_sans']:.0f} € | {adj_lin['se_sans']:.1f} |
| Avec `revenu_2023` | {adj_lin['coef_avec']:.0f} € | {adj_lin['se_avec']:.1f} |
"""
)
result_block(
    resultat=f"Le coefficient de `formation` passe de {adj_lin['coef_sans']:.0f} € à {adj_lin['coef_avec']:.0f} € quand on ajoute `revenu_2023`.",
    en_clair="Une partie de l'écart attribué à la formation disparaît dès qu'on tient compte du revenu d'avant la formation : les formés avaient déjà, en partie, un profil plus favorable (que capte `revenu_2023`, lui-même lié à la motivation non observée).",
    population="Tous les demandeurs d'emploi, à caractéristiques observées comparables.",
    limite="`revenu_2023` ne capte la motivation qu'imparfaitement : l'écart restant peut encore être partiellement dû à la motivation.",
)

adj_logit = part_d.adjusted_logit_models(df)
st.subheader("(b) Régression logistique sur l'emploi_2025")
st.markdown(
    f"""
| Modèle | Odds ratio `formation` | Effet marginal moyen (AME) |
|---|---|---|
| Sans `revenu_2023` | {adj_logit['or_sans']:.2f} | +{adj_logit['ame_sans']*100:.1f} points (ET {adj_logit['se_ame_sans']*100:.1f}) |
| Avec `revenu_2023` | {adj_logit['or_avec']:.2f} | +{adj_logit['ame_avec']*100:.1f} points (ET {adj_logit['se_ame_avec']*100:.1f}) |
"""
)
result_block(
    resultat=f"OR = {adj_logit['or_sans']:.2f} sans `revenu_2023`, {adj_logit['or_avec']:.2f} avec ; effet marginal moyen = +{adj_logit['ame_sans']*100:.1f} pts puis +{adj_logit['ame_avec']*100:.1f} pts.",
    en_clair=f"Toutes choses égales par ailleurs, suivre la formation est associé à une probabilité d'être en emploi en 2025 plus élevée d'environ {adj_logit['ame_avec']*100:.0f} points de pourcentage, même après prise en compte du revenu passé.",
    population="Tous les demandeurs d'emploi, à caractéristiques observées comparables.",
    limite="Même limite que ci-dessus : association ajustée, pas une preuve d'absence de confusion résiduelle par la motivation.",
)

st.divider()
section_header("D5. Score de propension par régression logistique")

ps_model = get_propensity_model()
ehat = get_propensity_score()
ps = {"model": ps_model, "ehat": ehat}
or_chomage = __import__("numpy").exp(ps_model.params["duree_chomage_mois"] * 6)

st.markdown(f"**Odds ratio de `duree_chomage_mois`** (+6 mois) sur la probabilité de suivre la formation : **{or_chomage:.2f}**")

cs = part_d.common_support(df, ehat)
st.plotly_chart(charts.histogram_ps_overlap(cs["e1"], cs["e0"]), use_container_width=True)
reading_note(f"le chevauchement des deux distributions définit le support commun ; {cs['n_hors_support']} personnes ({cs['n_hors_support']/len(df)*100:.1f} %) sont hors du support [{cs['lo']:.2f} ; {cs['hi']:.2f}].")

bal_w = part_d.balance_after_weighting(df, ehat)
st.plotly_chart(charts.love_plot(bal_w, "Diff. standardisée avant", "Diff. standardisée après IPW"), use_container_width=True)
reading_note("après pondération par l'inverse du score de propension, les points bleus (après) sont beaucoup plus proches de 0 que les points orange (avant) : les covariables observées sont rééquilibrées.")

result_block(
    resultat=f"OR(+6 mois de chômage) = {or_chomage:.2f} sur la probabilité de formation ; {cs['n_hors_support']} personnes hors support commun ; déséquilibres observés résorbés après pondération.",
    en_clair="Le score de propension résume bien la probabilité de s'inscrire à la formation compte tenu des caractéristiques observées, et la repondération élimine les déséquilibres observés entre groupes.",
    population="Tous les demandeurs d'emploi, dans ou hors support commun.",
    limite="Le score de propension n'est construit qu'à partir des variables observées : il ne peut, par construction, équilibrer une variable qui n'y figure pas. La motivation reste donc un déséquilibre potentiel non corrigé.",
)
