"""Lance toutes les parties dans l'ordre."""
import runpy
from pathlib import Path

PARTIES = ["A_analyse_descriptive", "B_statistique_decisionnelle", "C_regression_simple", "D1_D2_graphe_causal",
           "D3_comparaison_naive", "D4_regressions", "D5_score_propension", "D6_effets_moyens",
           "D7_double_difference", "D8_heterogeneite", "D9_synthese"]

for partie in PARTIES:
    print(f"\n========== {partie} ==========", flush=True)
    runpy.run_path(str(Path(__file__).parent / f"{partie}.py"), run_name="__main__")
