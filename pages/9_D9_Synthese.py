import pandas as pd
import streamlit as st

from analysis import part_d
from compute import get_data, get_propensity_score, get_effects_table, get_bootstrap_se, get_did_regression
from ui import result_block, section_header

st.set_page_config(page_title="D9 · Synthèse", layout="wide")
df = get_data()

st.title("Partie D · Inférence causale")
st.caption("D9. Synthèse et recommandation (2 pts)")

section_header("Tableau récapitulatif de toutes les estimations")

table13 = get_effects_table()
boot_se = get_bootstrap_se(200)
did_res = part_d.did_table_2x2(df)
did_ctrl, se_ctrl, p_ctrl = get_did_regression(with_controls=True)

rows = []
method_label = {"Sans pondération": "Standardisation (G-computation)", "Hájek": "Pondération (Hájek)", "Appariement": "Appariement sur ê"}
for effect in ["ATE", "ATT", "ATU", "ATO", "ATM"]:
    for col, meth_key in [("Sans pondération (standardisation)", "Sans pondération"), ("Avec pondération (Hájek)", "Hájek")]:
        val = table13.loc[effect, col]
        se = boot_se.get((meth_key, effect), float("nan"))
        rows.append({"Effet": effect, "Méthode": method_label[meth_key], "Valeur (€/mois)": round(val, 0),
                      "Erreur standard (bootstrap)": round(se, 1) if pd.notna(se) else None,
                      "Hypothèse clé": "Absence de confusion non mesurée (ignorabilité)"})
for effect in ["ATE", "ATT", "ATU"]:
    val = table13.loc[effect, "Appariement sur ê"]
    se = boot_se.get(("Appariement", effect), float("nan"))
    rows.append({"Effet": effect, "Méthode": "Appariement sur ê", "Valeur (€/mois)": round(val, 0),
                  "Erreur standard (bootstrap)": round(se, 1) if pd.notna(se) else None,
                  "Hypothèse clé": "Absence de confusion non mesurée (ignorabilité)"})
rows.append({"Effet": "ATT", "Méthode": "Double différence (2023→2025)", "Valeur (€/mois)": round(did_res["did"], 0),
             "Erreur standard (bootstrap)": None, "Hypothèse clé": "Tendances parallèles"})
rows.append({"Effet": "ATT", "Méthode": "Double différence en régression (avec contrôles)", "Valeur (€/mois)": round(did_ctrl, 0),
             "Erreur standard (bootstrap)": round(se_ctrl, 1), "Hypothèse clé": "Tendances parallèles"})

final_table = pd.DataFrame(rows)
st.dataframe(final_table, use_container_width=True, hide_index=True)
st.download_button(
    "Télécharger le tableau récapitulatif (CSV)",
    final_table.to_csv(index=False).encode("utf-8"),
    file_name="tableau_recapitulatif_effets.csv",
    mime="text/csv",
)

att_hajek = table13.loc["ATT", "Avec pondération (Hájek)"]
atu_hajek = table13.loc["ATU", "Avec pondération (Hájek)"]

st.divider()
section_header("Laquelle croire ?")
st.markdown(
    f"""
Les méthodes fondées sur le score de propension (standardisation, Hájek, appariement) s'accordent
sur un **ATT de l'ordre de {min(table13.loc['ATT']):.0f} à {max(table13.loc['ATT']):.0f} €/mois**, et la
**double différence** ({did_res['did']:.0f} €/mois) tombe dans cette fourchette tout en reposant sur
une hypothèse d'identification *différente* (tendances parallèles plutôt qu'ignorabilité). Cet
accord entre deux familles de méthodes qui pourraient échouer pour des raisons différentes est le
meilleur argument de robustesse disponible ici : on peut raisonnablement croire à un effet
**de l'ordre de 150 à 250 €/mois** pour les personnes qui ont suivi la formation.
"""
)

st.divider()
section_header("Recommandation au conseil régional")

st.markdown(
    f"""
> La formation « Compétences numériques » a bien un effet positif sur le revenu de ses participants,
> de l'ordre de **{att_hajek:.0f} €/mois** (ATT), et cette estimation est confirmée par la double différence
> ({did_res['did']:.0f} €/mois) obtenue avec une hypothèse d'identification complètement différente. Elle a
> aussi un effet positif sur l'emploi. Cela dit, pour décider de doubler les places, ce n'est pas ce
> chiffre qu'il faut regarder mais l'**ATU** (environ {atu_hajek:.0f} €/mois) : les nouvelles places ne
> seront pas occupées par des personnes au profil identique à celui des participants historiques.
>
> Notre recommandation est donc de ne pas doubler les places de façon uniforme, mais d'ouvrir les
> places supplémentaires en priorité aux profils où l'effet et la rentabilité sont les plus élevés :
> diplôme faible, chômage long, zone urbaine (voir la page Hétérogénéité). Trois limites doivent
> rester en tête. On n'observe le revenu qu'un an après la formation, ce qui ne dit rien de la
> persistance de l'effet dans la durée. L'identification par score de propension suppose l'absence
> de confusion non mesurée, et seule la double différence permet de contourner cette hypothèse, à
> condition que les tendances restent parallèles. Enfin la double différence n'identifie que
> l'ATT, pas l'ATU : l'effet sur les nouveaux publics visés par le doublement reste in fine estimé
> par extrapolation plutôt qu'observé directement. C'est une raison suffisante pour préférer une
> montée en charge progressive et évaluée à un doublement immédiat et complet.
"""
)

result_block(
    resultat=f"ATT ≈ {att_hajek:.0f} €/mois (robuste à 3 méthodes + DiD), ATU ≈ {atu_hajek:.0f} €/mois.",
    en_clair="La formation fonctionne pour ceux qui l'ont suivie ; son extension à de nouveaux publics est probablement positive mais moins certaine et moins documentée (l'ATU n'est jamais directement observé).",
    population="Décision concernant l'ensemble des futurs demandeurs d'emploi éligibles à la formation.",
    limite="Un an de recul, hypothèse de tendances parallèles non prouvée (seulement plausible), ATU non identifié par la double différence.",
)
