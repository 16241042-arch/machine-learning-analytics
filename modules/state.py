"""Penyimpanan state bersama antar modul (dataset, target, split, model, hasil)."""
import streamlit as st

_DEFAULTS = {
    "ds_name": None, "df_raw": None, "df_work": None,
    "target": None, "problem_type": "classification",
    "features": [], "split": None,
    "models": {}, "results": {}, "activity": [],
}


def _fresh(v):
    return v.copy() if isinstance(v, (dict, list)) else v


def init_state():
    for k, v in _DEFAULTS.items():
        if k not in st.session_state:
            st.session_state[k] = _fresh(v)


def has_data():
    return st.session_state.get("df_work") is not None


def log(msg):
    st.session_state.activity.insert(0, msg)
    del st.session_state.activity[8:]


def set_dataset(df, name):
    st.session_state.ds_name = name
    st.session_state.df_raw = df
    st.session_state.df_work = df.copy()
    st.session_state.target = None
    st.session_state.problem_type = "classification"
    st.session_state.features = []
    st.session_state.split = None
    st.session_state.models = {}
    st.session_state.results = {}
    log(f"Dataset dimuat: {name}")


def clear_dataset():
    for k, v in _DEFAULTS.items():
        st.session_state[k] = _fresh(v)


def require_data():
    """Dipanggil di awal modul 2-8. Return False bila belum ada dataset."""
    if has_data():
        return True
    from .common import note
    note("Belum ada dataset aktif. Unggah dataset terlebih dahulu di "
         "<b>Modul 1 · Dataset Management</b>.", "warn")
    return False