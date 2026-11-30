import graphviz
import streamlit as st

from compute import get_data
from ui import result_block, section_header

st.set_page_config(page_title="D1-D2 · Problème & DAG", layout="wide")
df = get_data()

st.title("Partie D · Inférence causale")
st.caption("D1 (1 pt) et D2 (1,5 pt)")

section_header("D1. Poser le problème")

st.markdown(
    """
- **Unité** : une personne inscrite comme demandeur d'emploi fin 2023 (2 500 unités).
- **Traitement** `formation` ∈ {0, 1} : avoir suivi la formation « Compétences numériques » en 2024.
- **Résultats** : `revenu_2025` (résultat principal, €/mois) et `emploi_2025` (résultat secondaire, 0/1).
- **Résultats potentiels** : pour chaque personne *i*, Y_i(1) est le revenu 2025 *si elle avait suivi*
  la formation, Y_i(0) *si elle ne l'avait pas suivie*. On n'observe jamais les deux : Y_i(1) si
  `formation_i = 1`, Y_i(0) sinon. C'est le problème fondamental de l'inférence causale.

**Pourquoi l'ATT est la cible naturelle.** Le programme est **volontaire** : on ne va pas forcer
les non-participants à suivre la formation. La question de gestion porte sur le programme *tel
qu'il a recruté*. A-t-il été rentable **pour les personnes qui s'y sont effectivement inscrites** ?
C'est exactement la définition de l'**ATT** (effet moyen sur les traités).

**Pourquoi l'ATU compte aussi.** Doubler les places signifie ouvrir la formation à des personnes
qui, *dans le régime actuel*, ne s'y seraient pas inscrites (ou n'auraient pas pu, faute de place).
Leur réaction au traitement, c'est l'**ATU**, l'effet moyen sur les non-traités, et c'est donc elle qui
détermine la rentabilité des **places supplémentaires**, pas l'ATT des inscrits historiques.
"""
)

st.divider()
section_header("D2. Le graphe causal (DAG)")

st.markdown(
    "Toutes les colonnes de la base, plus la **motivation** (non mesurée, en pointillés) qui "
    "joue à la fois sur l'inscription et sur le revenu."
)

dag = graphviz.Digraph()
dag.attr(rankdir="LR", bgcolor="transparent", fontname="Helvetica")
dag.attr("node", fontname="Helvetica", fontsize="11")

confounders = ["age", "diplome", "experience_ans", "duree_chomage_mois", "zone"]
for c in confounders:
    dag.node(c, shape="box", style="filled", fillcolor="#cde2fb", color="#2a78d6")

dag.node("motivation", shape="ellipse", style="dashed", color="#898781", fontcolor="#52514e", label="motivation\n(non observée)")

for y in ["revenu_2022", "revenu_2023"]:
    dag.node(y, shape="box", style="filled", fillcolor="#eef0ea", color="#898781")

dag.node("formation", shape="box", style="filled", fillcolor="#2a78d6", fontcolor="white", label="formation\n(traitement)")

for y in ["revenu_2025", "emploi_2025"]:
    dag.node(y, shape="box", style="filled", fillcolor="#eb6834", fontcolor="white")

for c in confounders:
    dag.edge(c, "formation")
    dag.edge(c, "revenu_2022")
    dag.edge(c, "revenu_2023")
    dag.edge(c, "revenu_2025")
    dag.edge(c, "emploi_2025")

dag.edge("motivation", "formation", style="dashed")
dag.edge("motivation", "revenu_2022", style="dashed")
dag.edge("motivation", "revenu_2023", style="dashed")
dag.edge("motivation", "revenu_2025", style="dashed")
dag.edge("motivation", "emploi_2025", style="dashed")

dag.edge("revenu_2022", "revenu_2023")
dag.edge("revenu_2023", "revenu_2025")
dag.edge("revenu_2023", "emploi_2025")

dag.edge("formation", "revenu_2025", color="#2a78d6", penwidth="2")
dag.edge("formation", "emploi_2025", color="#2a78d6", penwidth="2")

st.graphviz_chart(dag, use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown(
        """
**Facteurs de confusion observés** (bleu) : âge, diplôme, expérience, durée de chômage, zone.
Ils influencent à la fois l'inscription à la formation et le revenu.

**Confusion non observée** (gris, pointillés) : la motivation. Elle influence l'inscription *et*
le revenu, sans être mesurée nulle part dans la base.
"""
    )
with col2:
    st.markdown(
        """
**Résultats passés** (gris clair) : revenu_2022, revenu_2023. Ils sont déjà déterminés par les
confondants et la motivation avant même la formation, et servent de *proxy* à la motivation.

**Résultats** (orange) : revenu_2025, emploi_2025. On ne les utilise jamais comme variables de contrôle.
"""
    )

result_block(
    resultat="Le DAG comporte 5 facteurs de confusion observés, 1 facteur non observé (motivation), 2 résultats passés et 2 résultats, tous connectés au traitement et/ou aux résultats.",
    en_clair="Même en contrôlant toutes les variables observées, un chemin non bloqué subsiste via la motivation. Les méthodes de la partie D ne peuvent, au mieux, que l'atténuer (via revenu_2023) et non l'éliminer, sauf la double différence (D7) qui l'élimine si elle est stable dans le temps.",
    population="L'ensemble des 2 500 personnes de l'étude.",
    limite="Le DAG est une hypothèse de modélisation, pas un fait vérifié : d'autres variables non mesurées (santé, réseau...) pourraient exister.",
)
