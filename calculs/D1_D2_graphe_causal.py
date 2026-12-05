"""D1 et D2 : graphe causal avec toutes les colonnes et la motivation (figure A)."""
import graphviz

from commun import BLEU, FIGURES

confondants = ["age", "diplome", "experience_ans", "duree_chomage_mois", "zone"]

g = graphviz.Digraph()
g.attr(rankdir="LR", dpi="110", label="Graphe causal : toutes les colonnes et la motivation", labelloc="t")
g.attr("node", shape="box", fontname="Helvetica", fontsize="11")
g.node("motivation", "motivation (non mesurée)", shape="ellipse", style="dashed")
g.node("id_personne", "id_personne (sans lien)")
g.node("formation", "formation (traitement)", style="bold")

for cause in confondants + ["motivation"]:
    for effet in ["formation", "revenu_2022", "revenu_2023", "revenu_2025", "emploi_2025"]:
        g.edge(cause, effet, color="gray50", style="dashed" if cause == "motivation" else "solid")
g.edge("revenu_2022", "revenu_2023")
for effet in ["revenu_2025", "emploi_2025"]:
    g.edge("revenu_2023", effet)
    g.edge("formation", effet, color=BLEU, penwidth="2.5")

FIGURES.mkdir(exist_ok=True)
try:
    g.render(FIGURES / "figure_A", format="png", cleanup=True)
    print("Figure A enregistrée.")
except graphviz.ExecutableNotFound:
    (FIGURES / "figure_A").unlink(missing_ok=True)  # fichier source laissé par render
    print("Logiciel Graphviz absent (voir requirements.txt) : la figure A existante est conservée.")
