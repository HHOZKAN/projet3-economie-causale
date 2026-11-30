"""Fonctions graphiques partagées (Plotly), palette validée CVD-safe.

Palette catégorielle (2 séries, Delta-E CVD 9.1, cf. skill dataviz) :
  - Formés      -> bleu  #2a78d6
  - Non-formés  -> orange #eb6834
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

BLUE = "#2a78d6"
ORANGE = "#eb6834"
AQUA = "#1baf7a"
VIOLET = "#6250d6"
GRAY = "#898781"
GROUP_COLORS = {"Formés": BLUE, "Non-formés": ORANGE, 1: BLUE, 0: ORANGE}

LAYOUT_DEFAULTS = dict(
    font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif", size=13),
    plot_bgcolor="#fcfcfb",
    paper_bgcolor="#fcfcfb",
    margin=dict(l=60, r=30, t=60, b=50),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)


def _label(formation_series: pd.Series) -> pd.Series:
    return formation_series.map({1: "Formés", 0: "Non-formés"})


def box_revenue_by_year(long_df: pd.DataFrame, title: str) -> go.Figure:
    d = long_df.copy()
    d["Groupe"] = _label(d["formation"])
    fig = px.box(
        d, x="Année", y="Revenu", color="Groupe", color_discrete_map=GROUP_COLORS,
        points=False, title=title,
    )
    fig.update_layout(**LAYOUT_DEFAULTS, yaxis_title="Revenu mensuel (€)", xaxis_title="Année")
    fig.update_xaxes(type="category")
    return fig


def evolution_mean_income(df: pd.DataFrame) -> go.Figure:
    rows = []
    for year, col in [(2022, "revenu_2022"), (2023, "revenu_2023"), (2025, "revenu_2025")]:
        for grp, label in [(1, "Formés"), (0, "Non-formés")]:
            rows.append({"Année": year, "Groupe": label, "Revenu moyen": df.loc[df["formation"] == grp, col].mean()})
    d = pd.DataFrame(rows)
    fig = px.line(
        d, x="Année", y="Revenu moyen", color="Groupe", color_discrete_map=GROUP_COLORS, markers=True,
        title="Évolution du revenu mensuel moyen, par groupe",
    )
    # Axe temporel numérique (pas catégoriel) : 2023-2025 doit occuper deux fois la largeur de 2022-2023.
    fig.update_xaxes(tickmode="array", tickvals=[2022, 2023, 2025], range=[2021.7, 2025.3])
    fig.update_layout(**LAYOUT_DEFAULTS, yaxis_title="Revenu mensuel moyen (€)", xaxis_title="Année")
    fig.add_annotation(x=2024, y=1, xref="x", yref="paper", text="Formation (2024)", showarrow=False,
                        yshift=10, font=dict(color=GRAY, size=11))
    fig.add_shape(type="line", x0=2024, x1=2024, y0=0, y1=1, xref="x", yref="paper", line=dict(color=GRAY, dash="dot"))
    return fig


def bar_by_category(table: pd.DataFrame, value_col: str, title: str, y_title: str) -> go.Figure:
    d = table.reset_index()
    cat_col = d.columns[0]
    fig = px.bar(d, x=cat_col, y=value_col, title=title, color_discrete_sequence=[BLUE])
    fig.update_layout(**LAYOUT_DEFAULTS, yaxis_title=y_title, xaxis_title=str(cat_col))
    return fig


def histogram_ps_overlap(e1: pd.Series, e0: pd.Series) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=e0, name="Non-formés", marker_color=ORANGE, opacity=0.65, nbinsx=30, histnorm="probability density"))
    fig.add_trace(go.Histogram(x=e1, name="Formés", marker_color=BLUE, opacity=0.65, nbinsx=30, histnorm="probability density"))
    fig.update_layout(
        **LAYOUT_DEFAULTS, barmode="overlay", title="Distribution du score de propension ê, par groupe",
        xaxis_title="Score de propension ê", yaxis_title="Densité",
    )
    return fig


def love_plot(balance_df: pd.DataFrame, before_col: str, after_col: str) -> go.Figure:
    d = balance_df.sort_values(before_col)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=d[before_col], y=d["Variable"], mode="markers", name="Avant", marker=dict(color=ORANGE, size=10)))
    fig.add_trace(go.Scatter(x=d[after_col], y=d["Variable"], mode="markers", name="Après pondération", marker=dict(color=BLUE, size=10)))
    fig.add_vline(x=0.1, line_dash="dot", line_color=GRAY)
    fig.add_vline(x=-0.1, line_dash="dot", line_color=GRAY)
    fig.add_vline(x=0, line_color=GRAY)
    fig.update_layout(
        **LAYOUT_DEFAULTS, title="Équilibre des covariables avant / après pondération (différence standardisée)",
        xaxis_title="Différence standardisée (formés − non-formés)", yaxis_title="",
    )
    return fig


def effects_bar(effects_table: pd.DataFrame, method_col: str, title: str) -> go.Figure:
    d = effects_table.reset_index()
    fig = px.bar(d, x="Effet", y=method_col, title=title, color_discrete_sequence=[BLUE], text_auto=".0f")
    fig.update_layout(**LAYOUT_DEFAULTS, yaxis_title="Effet estimé (€/mois)", xaxis_title="")
    return fig


def cate_histogram(cate: pd.Series) -> go.Figure:
    fig = px.histogram(cate, nbins=40, color_discrete_sequence=[BLUE], title="Distribution des effets individuels estimés (CATE)")
    fig.add_vline(x=cate.mean(), line_dash="dash", line_color=ORANGE, annotation_text=f"Moyenne = {cate.mean():.0f} €")
    fig.update_layout(**LAYOUT_DEFAULTS, xaxis_title="CATE (€/mois)", yaxis_title="Nombre de personnes", showlegend=False)
    return fig


def gate_bar(gate_series: pd.Series, title: str, y_title: str = "GATE (€/mois)") -> go.Figure:
    d = gate_series.reset_index()
    d.columns = ["Groupe", "Valeur"]
    fig = px.bar(d, x="Groupe", y="Valeur", title=title, color_discrete_sequence=[BLUE], text_auto=".0f")
    fig.update_layout(**LAYOUT_DEFAULTS, yaxis_title=y_title, xaxis_title="")
    return fig


def did_evolution(did_table_result: dict) -> go.Figure:
    table = did_table_result["table"]
    fig = go.Figure()
    for grp, color in [("Formés", BLUE), ("Non-formés", ORANGE)]:
        fig.add_trace(go.Scatter(
            x=["Avant", "Après"], y=[table.loc[grp, "Avant"], table.loc[grp, "Après"]],
            mode="lines+markers", name=grp, line=dict(color=color, width=3), marker=dict(size=10),
        ))
    fig.update_layout(**LAYOUT_DEFAULTS, title="Double différence : évolution du revenu moyen", yaxis_title="Revenu mensuel moyen (€)", xaxis_title="")
    return fig
