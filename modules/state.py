
"""Penyimpanan state bersama antar modul (dataset, target, split, model, hasil)."""
import streamlit as st


_DEFAULTS = {
    # Dataset aktif
    "ds_name": None,
    "df_raw": None,
    "df_work": None,

    # Informasi file Modul 1
    "m1_metadata": None,
    "m1_original_bytes": None,
    "m1_loaded_hash": None,
    "m1_file_size": 0,

    # Konfigurasi machine learning
    "target": None,
    "problem_type": "classification",
    "features": [],
    "split": None,
    "models": {},
    "results": {},
    "activity": [],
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
    """Mengaktifkan dataset baru dan membersihkan hasil dataset sebelumnya."""
    st.session_state.ds_name = name
    st.session_state.df_raw = df.copy(deep=True)
    st.session_state.df_work = df.copy(deep=True)

    # Bersihkan informasi file sebelumnya.
    st.session_state.m1_metadata = None
    st.session_state.m1_original_bytes = None
    st.session_state.m1_loaded_hash = None
    st.session_state.m1_file_size = 0

    # Reset konfigurasi dan hasil machine learning.
    st.session_state.target = None
    st.session_state.problem_type = "classification"
    st.session_state.features = []
    st.session_state.split = None
    st.session_state.models = {}
    st.session_state.results = {}

    log(f"Dataset dimuat: {name}")


def clear_dataset():
    """Menghapus dataset aktif tanpa menghapus riwayat pemuatan."""
    for k, v in _DEFAULTS.items():
        st.session_state[k] = _fresh(v)


def require_data():
    """Dipanggil di awal Modul 2–8. Return False bila belum ada dataset."""
    if has_data():
        return True

    from .common import note

    note(
        "Belum ada dataset aktif. Unggah dataset terlebih dahulu di "
        "<b>Modul 1 · Dataset Management</b>.",
        "warn",
    )
    return False
