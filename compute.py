"""Couche de cache Streamlit autour des fonctions d'analyse (analysis/*).

Toutes les pages importent depuis ce module pour ne calculer qu'une seule fois
par session de serveur (le cache est partagé entre les utilisateurs tant que les
données ne changent pas).
"""
from __future__ import annotations

import streamlit as st

from analysis.data import load_data as _load_data
from analysis import part_a, part_b, part_c, part_d


@st.cache_data
def get_data():
    return _load_data()


@st.cache_data
def get_propensity_score():
    df = get_data()
    ps = part_d.propensity_score(df)
    # ehat n'est pas picklable proprement par cache_data si on renvoie le modèle -> on sépare
    return ps["ehat"]


@st.cache_resource
def get_propensity_model():
    df = get_data()
    return part_d.propensity_score(df)["model"]


@st.cache_data
def get_gcomputation():
    df = get_data()
    gc = part_d.gcomputation_cate(df)
    return gc["cate"], gc["y1_hat"], gc["y0_hat"]


@st.cache_resource
def get_gcomputation_model():
    df = get_data()
    return part_d.gcomputation_cate(df)["model"]


@st.cache_data
def get_effects_table():
    df = get_data()
    ehat = get_propensity_score()
    cate, _, _ = get_gcomputation()
    return part_d.build_effects_table(df, cate, ehat)


@st.cache_data(show_spinner="Calcul des erreurs standard par bootstrap (cela peut prendre une minute)...")
def get_bootstrap_se(n_boot: int = 200):
    df = get_data()
    return part_d.bootstrap_effects(df, n_boot=n_boot)


@st.cache_data
def get_did_regression(with_controls: bool = True):
    df = get_data()
    res = part_d.did_regression(df, with_controls=with_controls)
    return res["did"], res["se"], res["p_value"]
