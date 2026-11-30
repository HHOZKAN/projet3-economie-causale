"""Composants d'affichage partagés."""
from __future__ import annotations

import streamlit as st


def result_block(resultat: str, en_clair: str, population: str, limite: str) -> None:
    """Bloc normalisé Résultat / En clair / Population concernée / Limite (cf. livrable demandé)."""
    st.markdown(
        f"""
<div style="border-left:4px solid #2a78d6;padding:0.6rem 1rem;background:#f9f9f7;border-radius:4px;margin:0.4rem 0 1rem 0;">
<b>Résultat</b> — {resultat}<br>
<b>En clair</b> — {en_clair}<br>
<b>Population concernée</b> — {population}<br>
<b>Limite</b> — {limite}
</div>
""",
        unsafe_allow_html=True,
    )


def reading_note(text: str) -> None:
    st.caption(f"📖 Lecture : {text}")


def section_header(title: str, points: str | None = None) -> None:
    if points:
        st.header(f"{title}   ·  *{points}*")
    else:
        st.header(title)
