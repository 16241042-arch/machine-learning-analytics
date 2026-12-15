"""Modul 06 - Modeling & Hyperparameter Tuning.

Membangun, melatih, melakukan cross-validation dan tuning model klasifikasi.
Input berasal dari hasil split Modul 05. X_test/y_test tidak digunakan di modul ini.

Catatan: logika modul tidak diubah. Perubahan hanya pada tampilan
(tabel, grafik, notifikasi, KPI) agar sama dengan tema Dark Gold Modul 05.
"""
from __future__ import annotations

from io import BytesIO
from datetime import datetime
import html
import importlib
import itertools
import json
import pickle
import warnings

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier, plot_tree, export_text
from sklearn.ensemble import (
    RandomForestClassifier, ExtraTreesClassifier,
    GradientBoostingClassifier, AdaBoostClassifier,
)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.model_selection import (
    StratifiedKFold, GridSearchCV, RandomizedSearchCV,
    cross_validate, learning_curve,
)
from sklearn.metrics import make_scorer, f1_score
import matplotlib.pyplot as plt

from .common import page_header, section, note, kpi_row, module_nav

# =========================================================
# IMBALANCED-LEARN
# =========================================================

ImbPipeline = None
RandomOverSampler = None
RandomUnderSampler = None
SMOTE = None
IMBLEARN_AVAILABLE = False

try:
    from imblearn.pipeline import Pipeline as ImbPipeline
    from imblearn.over_sampling import RandomOverSampler, SMOTE
    from imblearn.under_sampling import RandomUnderSampler
    IMBLEARN_AVAILABLE = True
except Exception:
    pass

# =========================================================
# ALGORITMA TAMBAHAN OPSIONAL
# =========================================================

XGBClassifier = None
LGBMClassifier = None
CatBoostClassifier = None

try:
    XGBClassifier = importlib.import_module("xgboost").XGBClassifier
except Exception:
    pass

try:
    LGBMClassifier = importlib.import_module("lightgbm").LGBMClassifier
except Exception:
    pass

try:
    CatBoostClassifier = importlib.import_module("catboost").CatBoostClassifier
except Exception:
    pass

XGBOOST_AVAILABLE = XGBClassifier is not None
LIGHTGBM_AVAILABLE = LGBMClassifier is not None
CATBOOST_AVAILABLE = CatBoostClassifier is not None

NAME = "Modeling & Hyperparameter Tuning"
RANDOM_STATE = 42

GOLD = "#D4AF37"
PALETTE = [
    "#D4AF37", "#8C8C8C", "#4ADE80", "#60A5FA",
    "#F472B6", "#FB923C", "#A78BFA", "#2DD4BF",
]

MAIN_ALGORITHMS = [
    "Decision Tree", "Random Forest", "K-Nearest Neighbors (KNN)",
    "Support Vector Machine (SVM)", "Logistic Regression", "Naive Bayes",
    "Gradient Boosting", "AdaBoost",
]

OPTIONAL_ALGORITHMS = [
    "Extra Trees", "XGBoost", "LightGBM", "CatBoost"
]


# =========================================================
# CSS TAMPILAN MODUL 06 (hanya visual, tidak mengubah logika)
# =========================================================

MODULE_CSS = """
<style>
/* ---------- TABEL HASIL (Dark Gold, sama dengan modul 1-5) ---------- */
.m6-table-wrap{
  width:100%; max-height:440px; overflow:auto;
  border:1px solid rgba(212,175,55,.25); border-radius:13px;
  background:#111113; margin:8px 0 14px;
  scrollbar-width:thin; scrollbar-color:#8C742C #171719;
}
.m6-table-wrap::-webkit-scrollbar{ height:8px; width:8px; }
.m6-table-wrap::-webkit-scrollbar-thumb{ background:rgba(212,175,55,.40); border-radius:8px; }
.m6-table-wrap table.m6-table{
  display:table !important; width:100% !important; min-width:max-content;
  margin:0 !important; border:0 !important;
  border-collapse:separate !important; border-spacing:0 !important; font-size:12px;
}
.m6-table-wrap table.m6-table tr{ border:0 !important; }
.m6-table-wrap table.m6-table th,
.m6-table-wrap table.m6-table td{
  border:0 !important; border-bottom:1px solid #292929 !important;
  max-width:none !important; text-overflow:clip !important;
}
.m6-table-wrap table.m6-table th{
  position:sticky; top:0; z-index:2; padding:13px 14px !important;
  text-align:left; white-space:nowrap; color:#E8D99A;
  font-weight:800; letter-spacing:.45px;
  background:#292316; border-bottom:1px solid #8C742C !important;
}
.m6-table-wrap table.m6-table td{
  padding:11px 14px !important; color:#E8E5DC; white-space:nowrap;
}
.m6-table-wrap table.m6-table.wrap td{
  white-space:normal; max-width:560px !important; line-height:1.55; vertical-align:top;
}
.m6-table-wrap table.m6-table th.num,
.m6-table-wrap table.m6-table td.num{ text-align:right; font-variant-numeric:tabular-nums; }
.m6-table-wrap table.m6-table td.idx{ color:#E8D99A; font-weight:700; }
.m6-table-wrap table.m6-table tbody tr:nth-child(even) td{ background:#171719; }
.m6-table-wrap table.m6-table tbody tr:nth-child(odd) td{ background:#101012; }
.m6-table-wrap table.m6-table tbody tr{ transition:background .15s; }
.m6-table-wrap table.m6-table tbody tr:hover td{ background:rgba(212,175,55,.09); }
.m6-table-wrap table.m6-table tbody tr:last-child td{ border-bottom:0 !important; }

/* ---------- LENCANA STATUS ---------- */
.m6-b{
  display:inline-block; padding:3px 11px; border-radius:30px;
  font-size:10.5px; font-weight:800; letter-spacing:.4px; white-space:nowrap;
  border:1px solid transparent;
}
.m6-b.ok  { color:#4ADE80; background:rgba(74,222,128,.10); border-color:rgba(74,222,128,.35); }
.m6-b.mute{ color:#A8A395; background:rgba(168,163,149,.08); border-color:rgba(168,163,149,.28); }

/* ---------- KOTAK PESAN ---------- */
[data-testid="stAlert"], [data-testid="stAlertContainer"]{ border-radius:14px !important; }
[data-testid="stAlert"] > div{ border-radius:14px !important; }
[data-testid="stAlert"]{ box-shadow:0 8px 22px rgba(0,0,0,.22); }

/* ---------- GRAFIK ---------- */
[data-testid="stPlotlyChart"]{
  padding:10px 8px 4px; border-radius:16px;
  border:1px solid var(--ln2);
  background:linear-gradient(160deg,#16161A,#111113);
  box-shadow:0 12px 28px rgba(0,0,0,.28);
  margin-bottom:12px;
}
[data-testid="stImage"] img, [data-testid="stImageContainer"] img{
  border-radius:16px; border:1px solid rgba(212,175,55,.25);
  box-shadow:0 12px 28px rgba(0,0,0,.28);
}

/* ---------- TAB ---------- */
[data-testid="stMainBlockContainer"] [data-baseweb="tab-list"]{
  overflow-x:auto; padding-bottom:2px; scrollbar-width:thin;
}
[data-testid="stMainBlockContainer"] button[role="tab"]{
  white-space:nowrap; border-radius:10px 10px 0 0; transition:background .18s;
}
[data-testid="stMainBlockContainer"] button[role="tab"]:hover{
  background:rgba(212,175,55,.07) !important;
}
[data-testid="stMainBlockContainer"] button[role="tab"][aria-selected="true"]{
  background:rgba(212,175,55,.10) !important;
}

/* ---------- KARTU, EXPANDER, KODE, JSON ---------- */
[data-testid="stExpander"]{
  border:1px solid rgba(212,175,55,.25) !important; border-radius:14px !important;
  background:#111113;
}
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"] .stMarkdown){
  border-radius:14px;
}
[data-testid="stCode"], [data-testid="stJson"]{
  border:1px solid rgba(212,175,55,.22); border-radius:13px;
}
[data-testid="stProgress"] > div > div > div{ background:#D4AF37 !important; }

/* ---------- TEKS, CAPTION, DIVIDER ---------- */
[data-testid="stMainBlockContainer"] [data-testid="stMarkdownContainer"] p strong{
  color:var(--gold2); letter-spacing:.3px;
}
[data-testid="stMainBlockContainer"] [data-testid="stCaptionContainer"]{
  font-size:12px; line-height:1.7;
}
[data-testid="stMainBlockContainer"] hr{
  border:0 !important; height:1px !important; margin:1.6rem 0 !important;
  background:linear-gradient(90deg,transparent,rgba(212,175,55,.35),transparent) !important;
}
[data-testid="stMainBlockContainer"] [data-testid="stWidgetLabel"]{ margin-bottom:6px; }

/* ---------- TOMBOL, INPUT, SELECT ---------- */
[data-testid="stMainBlockContainer"] [data-testid^="stBaseButton"]{ min-height:44px; }
[data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"]:hover{
  box-shadow:0 8px 20px rgba(212,175,55,.14);
}
.stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="input"]{ min-height:44px; }
</style>
"""


# =========================================================
# TAMPILAN: TABEL, GRAFIK (tidak mengubah data)
# =========================================================

def _cell_text(value, digits=4):
    """Format satu sel tabel (hanya tampilan)."""
    if isinstance(value, (list, tuple, np.ndarray)):
        parts = []
        for item in value:
            text, _ = _cell_text(item, digits)
            parts.append(text)
        return ", ".join(parts), False

    if value is None or (np.isscalar(value) and pd.isna(value)):
        return "—", False

    if isinstance(value, (bool, np.bool_)):
        return str(value), False

    if isinstance(value, (int, np.integer)):
        return str(value), True

    if isinstance(value, (float, np.floating)):
        text = f"{value:,.{digits}f}".rstrip("0").rstrip(".")
        return (text if text not in ("", "-0") else "0"), True

    return str(value), False


_BADGES = {"Ya": "ok", "Tidak": "mute"}


def _show_table(
    data,
    index=False,
    max_rows=None,
    wrap=False,
    digits=4,
    badge_cols=(),
    max_height=None,
):
    """Tabel Dark Gold, tampilannya sama dengan tabel di modul 1-5."""
    frame = (
        data.to_frame()
        if isinstance(data, pd.Series)
        else pd.DataFrame(data).copy()
    )

    if max_rows is not None:
        frame = frame.head(max_rows)

    if frame.empty:
        note("Belum ada data untuk ditampilkan.", "info")
        return

    def clean(value):
        # "$" di-escape agar tidak dibaca sebagai rumus LaTeX.
        return html.escape(str(value)).replace("$", "&#36;")

    numeric_cols = [
        pd.api.types.is_numeric_dtype(frame[col])
        and not pd.api.types.is_bool_dtype(frame[col])
        for col in frame.columns
    ]

    head = []

    if index:
        head.append(f"<th>{clean(frame.index.name or '')}</th>")

    for col, is_num in zip(frame.columns, numeric_cols):
        css = ' class="num"' if is_num else ""
        head.append(f"<th{css}>{clean(col)}</th>")

    rows = []

    for idx, values in zip(
        frame.index, frame.itertuples(index=False, name=None)
    ):
        cells = []

        if index:
            cells.append(f'<td class="idx">{clean(idx)}</td>')

        for col, value, is_num in zip(
            frame.columns, values, numeric_cols
        ):
            text, value_is_num = _cell_text(value, digits)
            badge = _BADGES.get(text) if col in badge_cols else None

            if badge:
                cells.append(
                    f'<td><span class="m6-b {badge}">{clean(text)}</span></td>'
                )
            else:
                css = ' class="num"' if (is_num or value_is_num) else ""
                cells.append(f"<td{css}>{clean(text)}</td>")

        rows.append("<tr>" + "".join(cells) + "</tr>")

    table_class = "m6-table wrap" if wrap else "m6-table"
    wrap_style = (
        f' style="max-height:{int(max_height)}px"' if max_height else ""
    )

    # Satu baris tanpa indentasi agar tidak dibaca sebagai code block.
    st.markdown(
        f'<div class="m6-table-wrap"{wrap_style}>'
        f'<table class="{table_class}">'
        f'<thead><tr>{"".join(head)}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody>'
        "</table></div>",
        unsafe_allow_html=True,
    )


def _style(fig, title, height=430):
    """Gaya grafik Plotly yang sama dengan modul 4 dan 5."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=18, color=GOLD)),
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#EAEAEA"),
        height=height,
        margin=dict(l=35, r=25, t=65, b=45),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#EAEAEA")
        ),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#333333")
    fig.update_yaxes(showgrid=True, gridcolor="#333333")
    return fig


def _plot(fig, title, key, height=430):
    """Tampilkan grafik Plotly dengan gaya Dark Gold."""
    st.plotly_chart(
        _style(fig, title, height=height),
        use_container_width=True,
        key=key,
    )


def _discrete_colorscale(n):
    """Skala warna diskrit untuk decision region."""
    n = max(int(n), 2)
    colors = [PALETTE[i % len(PALETTE)] for i in range(n)]
    scale = []
    for i, color in enumerate(colors):
        scale.append([i / n, color])
        scale.append([(i + 1) / n, color])
    return scale


def _slug(text):
    return (
        str(text).lower().replace(" ", "_").replace("-", "_")
        .replace("(", "").replace(")", "")
    )


def _metrics_row(name, metrics):
    """Satu baris ringkasan metrik untuk tabel (hanya tampilan)."""
    return {
        "Model": name,
        "CV Accuracy": metrics.get("cv_accuracy"),
        "CV Balanced Acc": metrics.get("cv_balanced_accuracy"),
        "CV F1 Weighted": metrics.get("cv_f1_weighted"),
        "CV Precision": metrics.get("cv_precision_weighted"),
        "CV Recall": metrics.get("cv_recall_weighted"),
        "CV F1 Std": metrics.get("cv_f1_std"),
        "Skor per Fold": metrics.get("fold_scores"),
    }


# =========================================================
# LOGIKA (tidak diubah)
# =========================================================

def _init_state():
    defaults = {
        "m6_experiment_history": [],
        "m6_model_results": {},
        "m6_best_params": {},
        "m6_tuning_results": {},
        "m6_selected_model": None,
        "m6_selected_model_name": None,
        "models": {},
        "results": {},
        "best_model": None,
        "best_model_name": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _active_split():
    split = st.session_state.get("split")
    if not isinstance(split, dict):
        return None, "Hasil pembagian data dari Modul 05 belum tersedia."
    required = ["X_train", "y_train"]
    if any(k not in split for k in required):
        return None, "Data split belum lengkap. Jalankan kembali proses di Modul 05."
    X_train = split["X_train"]
    y_train = split["y_train"]
    if not isinstance(X_train, pd.DataFrame):
        X_train = pd.DataFrame(X_train)
    if not isinstance(y_train, pd.Series):
        y_train = pd.Series(y_train, name=split.get("target", "target"))
    if len(X_train) != len(y_train):
        return None, "Jumlah baris X_train dan y_train tidak sama."
    if len(X_train) < 4 or y_train.nunique() < 2:
        return None, "Data training harus memiliki minimal dua kelas dan jumlah baris yang cukup."
    return (X_train.reset_index(drop=True), y_train.reset_index(drop=True), split), None


def _available_algorithms():
    items = list(MAIN_ALGORITHMS) + ["Extra Trees"]
    if XGBOOST_AVAILABLE:
        items.append("XGBoost")
    if LIGHTGBM_AVAILABLE:
        items.append("LightGBM")
    if CATBOOST_AVAILABLE:
        items.append("CatBoost")
    return items


def _encoder():
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=True)
    except TypeError:
        return OneHotEncoder(handle_unknown="ignore", sparse=True)


def _preprocessor(X):
    numeric = X.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]
    transformers = []
    if numeric:
        numeric_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ])
        transformers.append(("num", numeric_pipe, numeric))
    if categorical:
        categorical_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", _encoder()),
        ])
        transformers.append(("cat", categorical_pipe, categorical))
    if not transformers:
        raise ValueError("Tidak ditemukan kolom fitur yang dapat digunakan.")
    return ColumnTransformer(transformers, remainder="drop")


def _make_estimator(name, params):
    p = dict(params)
    if name == "Decision Tree":
        return DecisionTreeClassifier(random_state=RANDOM_STATE, **p)
    if name == "Random Forest":
        return RandomForestClassifier(random_state=RANDOM_STATE, n_jobs=-1, **p)
    if name == "K-Nearest Neighbors (KNN)":
        return KNeighborsClassifier(n_jobs=-1, **p)
    if name == "Support Vector Machine (SVM)":
        return SVC(probability=True, random_state=RANDOM_STATE, **p)
    if name == "Logistic Regression":
        return LogisticRegression(max_iter=3000, random_state=RANDOM_STATE, **p)
    if name == "Naive Bayes":
        return GaussianNB(**p)
    if name == "Gradient Boosting":
        return GradientBoostingClassifier(random_state=RANDOM_STATE, **p)
    if name == "AdaBoost":
        return AdaBoostClassifier(random_state=RANDOM_STATE, **p)
    if name == "Extra Trees":
        return ExtraTreesClassifier(random_state=RANDOM_STATE, n_jobs=-1, **p)
    if name == "XGBoost" and XGBOOST_AVAILABLE:
        return XGBClassifier(
            random_state=RANDOM_STATE, eval_metric="mlogloss",
            n_jobs=-1, verbosity=0, **p
        )
    if name == "LightGBM" and LIGHTGBM_AVAILABLE:
        return LGBMClassifier(random_state=RANDOM_STATE, verbosity=-1, n_jobs=-1, **p)
    if name == "CatBoost" and CATBOOST_AVAILABLE:
        return CatBoostClassifier(random_seed=RANDOM_STATE, verbose=False, **p)
    raise ValueError(f"Algoritma {name} tidak tersedia.")


def _parameter_ui(name, prefix="m6_cfg"):
    """Widget konfigurasi inti per algoritma."""
    params = {}
    key = name.lower().replace(" ", "_").replace("-", "_").replace("(", "").replace(")", "")
    if name == "Decision Tree":
        params["criterion"] = st.selectbox("Kriteria pemisahan", ["gini", "entropy", "log_loss"], key=f"{prefix}_{key}_criterion")
        params["max_depth"] = st.selectbox("Kedalaman maksimum", [None, 3, 5, 8, 10, 15, 20], format_func=lambda x: "Tidak dibatasi" if x is None else str(x), key=f"{prefix}_{key}_depth")
        params["min_samples_split"] = st.slider("Minimum sampel untuk split", 2, 20, 2, key=f"{prefix}_{key}_split")
        params["min_samples_leaf"] = st.slider("Minimum sampel per leaf", 1, 10, 1, key=f"{prefix}_{key}_leaf")
    elif name in ("Random Forest", "Extra Trees"):
        params["n_estimators"] = st.slider("Jumlah estimator/pohon", 50, 500, 150, 25, key=f"{prefix}_{key}_trees")
        params["criterion"] = st.selectbox("Kriteria", ["gini", "entropy", "log_loss"], key=f"{prefix}_{key}_criterion")
        params["max_depth"] = st.selectbox("Kedalaman maksimum", [None, 5, 10, 15, 20, 30], format_func=lambda x: "Tidak dibatasi" if x is None else str(x), key=f"{prefix}_{key}_depth")
        params["min_samples_split"] = st.slider("Minimum sampel split", 2, 20, 2, key=f"{prefix}_{key}_split")
        params["min_samples_leaf"] = st.slider("Minimum sampel leaf", 1, 10, 1, key=f"{prefix}_{key}_leaf")
    elif name == "K-Nearest Neighbors (KNN)":
        max_k = max(1, min(31, len(st.session_state["split"]["y_train"]) - 1))
        params["n_neighbors"] = st.slider("Jumlah tetangga (k)", 1, max_k, min(5, max_k), key=f"{prefix}_{key}_k")
        params["weights"] = st.selectbox("Pembobotan tetangga", ["uniform", "distance"], key=f"{prefix}_{key}_weights")
        params["metric"] = st.selectbox("Metrik jarak", ["minkowski", "euclidean", "manhattan"], key=f"{prefix}_{key}_metric")
    elif name == "Support Vector Machine (SVM)":
        params["C"] = st.select_slider("Regularisasi (C)", options=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0], value=1.0, key=f"{prefix}_{key}_c")
        params["kernel"] = st.selectbox("Kernel", ["rbf", "linear", "poly", "sigmoid"], key=f"{prefix}_{key}_kernel")
        params["gamma"] = st.selectbox("Gamma", ["scale", "auto"], key=f"{prefix}_{key}_gamma")
    elif name == "Logistic Regression":
        params["C"] = st.select_slider("Kekuatan regularisasi (C)", options=[0.01, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0], value=1.0, key=f"{prefix}_{key}_c")
        params["solver"] = st.selectbox("Solver", ["lbfgs", "liblinear", "newton-cg"], key=f"{prefix}_{key}_solver")
    elif name == "Naive Bayes":
        params["var_smoothing"] = st.select_slider("Variance smoothing", options=[1e-12, 1e-11, 1e-10, 1e-9, 1e-8, 1e-7], value=1e-9, key=f"{prefix}_{key}_smooth")
    elif name in ("Gradient Boosting", "AdaBoost"):
        params["n_estimators"] = st.slider("Jumlah estimator", 50, 400, 100, 25, key=f"{prefix}_{key}_estimators")
        params["learning_rate"] = st.select_slider("Learning rate", options=[0.01, 0.03, 0.05, 0.1, 0.2, 0.5, 1.0], value=0.1, key=f"{prefix}_{key}_lr")
        if name == "Gradient Boosting":
            params["max_depth"] = st.selectbox("Kedalaman pohon dasar", [1, 2, 3, 4, 5], index=2, key=f"{prefix}_{key}_depth")
    elif name == "XGBoost":
        params["n_estimators"] = st.slider("Jumlah estimator", 50, 400, 150, 25, key=f"{prefix}_{key}_estimators")
        params["max_depth"] = st.slider("Kedalaman pohon", 2, 10, 4, key=f"{prefix}_{key}_depth")
        params["learning_rate"] = st.select_slider("Learning rate", options=[0.01, 0.03, 0.05, 0.1, 0.2], value=0.1, key=f"{prefix}_{key}_lr")
    elif name == "LightGBM":
        params["n_estimators"] = st.slider("Jumlah estimator", 50, 400, 150, 25, key=f"{prefix}_{key}_estimators")
        params["max_depth"] = st.selectbox("Kedalaman maksimum", [-1, 3, 5, 8, 10], key=f"{prefix}_{key}_depth")
        params["learning_rate"] = st.select_slider("Learning rate", options=[0.01, 0.03, 0.05, 0.1, 0.2], value=0.1, key=f"{prefix}_{key}_lr")
    elif name == "CatBoost":
        params["iterations"] = st.slider("Jumlah iterasi", 50, 400, 150, 25, key=f"{prefix}_{key}_iterations")
        params["depth"] = st.slider("Kedalaman", 3, 10, 6, key=f"{prefix}_{key}_depth")
        params["learning_rate"] = st.select_slider("Learning rate", options=[0.01, 0.03, 0.05, 0.1, 0.2], value=0.1, key=f"{prefix}_{key}_lr")
    return params


def _class_weight_supported(estimator):
    return "class_weight" in estimator.get_params(deep=False)


def _build_pipeline(X, estimator, imbalance="Tidak ada", class_weight=False, seed=RANDOM_STATE):
    prep = _preprocessor(X)
    if class_weight and _class_weight_supported(estimator):
        estimator.set_params(class_weight="balanced")
    steps = [("preprocess", prep)]
    sampler = None
    if imbalance == "Random Over Sampling":
        if not IMBLEARN_AVAILABLE:
            raise RuntimeError("imbalanced-learn belum terpasang.")
        sampler = RandomOverSampler(random_state=seed)
    elif imbalance == "Random Under Sampling":
        if not IMBLEARN_AVAILABLE:
            raise RuntimeError("imbalanced-learn belum terpasang.")
        sampler = RandomUnderSampler(random_state=seed)
    elif imbalance == "SMOTE":
        if not IMBLEARN_AVAILABLE:
            raise RuntimeError("imbalanced-learn belum terpasang.")
        min_count = int(pd.Series(st.session_state["split"]["y_train"]).value_counts().min())
        k = max(1, min(5, min_count - 1))
        sampler = SMOTE(random_state=seed, k_neighbors=k)
    if sampler is not None:
        steps.append(("sampler", sampler))
    steps.append(("model", estimator))
    pipe_cls = ImbPipeline if sampler is not None else Pipeline
    return pipe_cls(steps)


def _cv_folds(y, requested):
    min_count = int(pd.Series(y).value_counts().min())
    folds = min(int(requested), min_count)
    if folds < 2:
        raise ValueError("Cross-validation membutuhkan minimal 2 sampel pada setiap kelas.")
    return folds


def _scoring_map():
    return {
        "accuracy": "accuracy",
        "balanced_accuracy": "balanced_accuracy",
        "f1_weighted": "f1_weighted",
        "precision_weighted": "precision_weighted",
        "recall_weighted": "recall_weighted",
    }


def _evaluate_cv(pipe, X, y, folds, scoring):
    cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=RANDOM_STATE)
    scores = cross_validate(
        pipe, X, y, cv=cv, scoring=_scoring_map(),
        n_jobs=1, return_train_score=False, error_score="raise",
    )
    return {
        "cv_accuracy": float(np.mean(scores["test_accuracy"])),
        "cv_balanced_accuracy": float(np.mean(scores["test_balanced_accuracy"])),
        "cv_f1_weighted": float(np.mean(scores["test_f1_weighted"])),
        "cv_precision_weighted": float(np.mean(scores["test_precision_weighted"])),
        "cv_recall_weighted": float(np.mean(scores["test_recall_weighted"])),
        "cv_f1_std": float(np.std(scores["test_f1_weighted"])),
        "fold_scores": [float(x) for x in scores["test_f1_weighted"]],
    }


def _record_experiment(name, metrics, params, imbalance, method):
    record = {
        "Waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Model": name,
        "Metode": method,
        "Imbalance": imbalance,
        "CV Accuracy": metrics.get("cv_accuracy"),
        "CV Balanced Accuracy": metrics.get("cv_balanced_accuracy"),
        "CV F1 Weighted": metrics.get("cv_f1_weighted"),
        "CV F1 Std": metrics.get("cv_f1_std"),
        "Parameter": json.dumps(params, default=str, ensure_ascii=False),
    }
    st.session_state["m6_experiment_history"].append(record)


def _fit_models(names, X, y, configs, imbalance, class_weight, folds, scoring):
    successful, failures = [], []
    progress = st.progress(0)
    status = st.empty()
    for idx, name in enumerate(names):
        status.write(f"Memproses **{name}** ({idx + 1}/{len(names)})...")
        try:
            estimator = _make_estimator(name, configs.get(name, {}))
            pipe = _build_pipeline(X, estimator, imbalance, class_weight)
            metrics = _evaluate_cv(pipe, X, y, folds, scoring)
            pipe.fit(X, y)
            result = {
                "name": name, "model": pipe, "metrics": metrics,
                "params": configs.get(name, {}).copy(),
                "imbalance": imbalance, "class_weight": class_weight,
                "method": "Baseline",
            }
            st.session_state["models"][name] = pipe
            st.session_state["results"][name] = result
            st.session_state["m6_model_results"][name] = result
            _record_experiment(name, metrics, configs.get(name, {}), imbalance, "Baseline")
            successful.append(result)
        except Exception as exc:
            failures.append(f"{name}: {exc}")
        progress.progress((idx + 1) / len(names))
    status.empty()
    progress.empty()
    if successful:
        best = max(successful, key=lambda x: x["metrics"].get(scoring, x["metrics"]["cv_f1_weighted"]))
        st.session_state["best_model"] = best["model"]
        st.session_state["best_model_name"] = best["name"]
        st.session_state["m6_selected_model"] = best["model"]
        st.session_state["m6_selected_model_name"] = best["name"]
    return successful, failures


def _param_grid(name):
    grids = {
        "Decision Tree": {
            "model__criterion": ["gini", "entropy"],
            "model__max_depth": [None, 3, 5, 10, 15],
            "model__min_samples_split": [2, 5, 10],
            "model__min_samples_leaf": [1, 2, 4],
        },
        "Random Forest": {
            "model__n_estimators": [100, 200, 300],
            "model__max_depth": [None, 5, 10, 20],
            "model__min_samples_split": [2, 5, 10],
            "model__min_samples_leaf": [1, 2, 4],
        },
        "K-Nearest Neighbors (KNN)": {
            "model__n_neighbors": [3, 5, 7, 9, 11],
            "model__weights": ["uniform", "distance"],
            "model__metric": ["euclidean", "manhattan"],
        },
        "Support Vector Machine (SVM)": {
            "model__C": [0.1, 1, 5, 10],
            "model__kernel": ["rbf", "linear"],
            "model__gamma": ["scale", "auto"],
        },
        "Logistic Regression": {
            "model__C": [0.01, 0.1, 1, 5, 10],
            "model__solver": ["lbfgs", "liblinear"],
        },
        "Naive Bayes": {"model__var_smoothing": [1e-12, 1e-10, 1e-9, 1e-8, 1e-7]},
        "Gradient Boosting": {
            "model__n_estimators": [75, 100, 150, 200],
            "model__learning_rate": [0.03, 0.05, 0.1, 0.2],
            "model__max_depth": [1, 2, 3, 4],
        },
        "AdaBoost": {
            "model__n_estimators": [50, 100, 150, 200],
            "model__learning_rate": [0.03, 0.1, 0.5, 1.0],
        },
        "Extra Trees": {
            "model__n_estimators": [100, 200, 300],
            "model__max_depth": [None, 5, 10, 20],
            "model__min_samples_split": [2, 5, 10],
        },
        "XGBoost": {
            "model__n_estimators": [100, 200, 300],
            "model__max_depth": [3, 5, 7],
            "model__learning_rate": [0.03, 0.1, 0.2],
        },
        "LightGBM": {
            "model__n_estimators": [100, 200, 300],
            "model__max_depth": [-1, 5, 10],
            "model__learning_rate": [0.03, 0.1, 0.2],
        },
        "CatBoost": {
            "model__iterations": [100, 200, 300],
            "model__depth": [4, 6, 8],
            "model__learning_rate": [0.03, 0.1, 0.2],
        },
    }
    return grids[name]


def _run_tuning(name, X, y, params, imbalance, class_weight, folds, scoring, method, n_iter):
    estimator = _make_estimator(name, params)
    pipe = _build_pipeline(X, estimator, imbalance, class_weight)
    cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=RANDOM_STATE)
    grid = _param_grid(name)
    if method == "Grid Search":
        search = GridSearchCV(
            pipe, grid, scoring=scoring, cv=cv, n_jobs=1,
            refit=True, return_train_score=True, error_score="raise",
        )
    else:
        search = RandomizedSearchCV(
            pipe, grid, n_iter=n_iter, scoring=scoring, cv=cv,
            n_jobs=1, random_state=RANDOM_STATE, refit=True,
            return_train_score=True, error_score="raise",
        )
    search.fit(X, y)
    cv_results = pd.DataFrame(search.cv_results_).sort_values("rank_test_score")
    best_metrics = {
        "cv_accuracy": np.nan, "cv_balanced_accuracy": np.nan,
        "cv_f1_weighted": float(search.best_score_) if scoring == "f1_weighted" else np.nan,
        "cv_precision_weighted": np.nan, "cv_recall_weighted": np.nan,
        "cv_f1_std": float(cv_results.iloc[0].get("std_test_score", 0)),
        "fold_scores": [],
    }
    st.session_state["models"][name] = search.best_estimator_
    result = {
        "name": name, "model": search.best_estimator_,
        "metrics": best_metrics, "params": search.best_params_,
        "imbalance": imbalance, "class_weight": class_weight,
        "method": method, "best_score": float(search.best_score_),
    }
    st.session_state["results"][name] = result
    st.session_state["m6_model_results"][name] = result
    st.session_state["m6_best_params"][name] = search.best_params_
    st.session_state["m6_tuning_results"][name] = {
        "best_params": search.best_params_,
        "best_score": float(search.best_score_),
        "cv_results": cv_results,
        "scoring": scoring,
        "method": method,
    }
    st.session_state["best_model"] = search.best_estimator_
    st.session_state["best_model_name"] = name
    st.session_state["m6_selected_model"] = search.best_estimator_
    st.session_state["m6_selected_model_name"] = name
    _record_experiment(name, best_metrics, search.best_params_, imbalance, method)
    return search, cv_results


def _feature_names(pipe):
    try:
        names = pipe.named_steps["preprocess"].get_feature_names_out()
        return [str(x) for x in names]
    except Exception:
        try:
            n = pipe.named_steps["model"].n_features_in_
            return [f"Fitur {i+1}" for i in range(n)]
        except Exception:
            return []


# =========================================================
# VISUALISASI MODEL
# =========================================================

def _dark_figure(figsize):
    """Figure matplotlib dengan latar gelap agar serasi dengan tema."""
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor("#111113")
    ax.set_facecolor("#111113")
    return fig, ax


def _show_feature_importance(pipe, title="Feature Importance", key="m6_fi"):
    model = pipe.named_steps.get("model")
    values = getattr(model, "feature_importances_", None)
    if values is None and hasattr(model, "coef_"):
        coef = np.asarray(model.coef_)
        values = np.mean(np.abs(coef), axis=0) if coef.ndim > 1 else np.abs(coef)
    if values is None:
        note("Algoritma ini tidak menyediakan feature importance/koefisien secara langsung.", "info")
        return
    names = _feature_names(pipe)
    if len(names) != len(values):
        names = [f"Fitur {i+1}" for i in range(len(values))]
    data = pd.DataFrame({"Fitur": names, "Nilai": np.asarray(values, dtype=float)})
    data = data.sort_values("Nilai", ascending=False).head(20)
    fig = px.bar(
        data.sort_values("Nilai"), x="Nilai", y="Fitur", orientation="h",
        color_discrete_sequence=[GOLD],
    )
    fig.update_traces(texttemplate="%{x:.3f}", textposition="outside", cliponaxis=False, text=data.sort_values("Nilai")["Nilai"])
    fig.update_layout(yaxis_title="")
    _plot(fig, title, key, height=max(380, 28 * len(data) + 120))


def _show_2d_boundary(name, pipe, X, y):
    """Decision boundary hanya jika hasil preprocessing tepat dua dimensi."""
    try:
        transformed = pipe.named_steps["preprocess"].transform(X)
        if hasattr(transformed, "toarray"):
            transformed = transformed.toarray()
        transformed = np.asarray(transformed)
        if transformed.ndim != 2 or transformed.shape[1] != 2:
            note("Decision boundary 2D hanya tersedia jika seluruh fitur setelah preprocessing tepat dua dimensi.", "info")
            return
        if transformed.shape[0] > 2500:
            rng = np.random.RandomState(RANDOM_STATE)
            keep = rng.choice(transformed.shape[0], 2500, replace=False)
            transformed = transformed[keep]
            labels = np.asarray(y)[keep]
        else:
            labels = np.asarray(y)
        x_min, x_max = transformed[:, 0].min() - 0.8, transformed[:, 0].max() + 0.8
        y_min, y_max = transformed[:, 1].min() - 0.8, transformed[:, 1].max() + 0.8
        xx, yy = np.meshgrid(
            np.linspace(x_min, x_max, 180),
            np.linspace(y_min, y_max, 180),
        )
        grid = np.c_[xx.ravel(), yy.ravel()]
        model = pipe.named_steps["model"]
        zz = model.predict(grid).reshape(xx.shape)
        class_to_num = {c: i for i, c in enumerate(model.classes_)}
        zz_num = np.vectorize(class_to_num.get)(zz)
        fig = go.Figure()
        fig.add_trace(go.Contour(
            x=np.linspace(x_min, x_max, 180),
            y=np.linspace(y_min, y_max, 180),
            z=zz_num,
            colorscale=_discrete_colorscale(len(model.classes_)),
            zmin=-0.5 + 0.0, zmax=len(model.classes_) - 0.5,
            contours={"coloring": "fill", "showlines": False},
            opacity=0.28,
            showscale=False,
            name="Decision regions",
            hoverinfo="skip",
        ))
        for i, cls in enumerate(model.classes_):
            mask = labels == cls
            fig.add_trace(go.Scatter(
                x=transformed[mask, 0], y=transformed[mask, 1],
                mode="markers", name=str(cls),
                marker={
                    "size": 7, "color": PALETTE[i % len(PALETTE)],
                    "line": {"width": 0.6, "color": "#111113"},
                },
            ))
        fig.update_layout(
            xaxis_title="Fitur hasil transformasi 1",
            yaxis_title="Fitur hasil transformasi 2",
        )
        _plot(fig, f"Decision Boundary 2D — {name}", f"m6_boundary_{_slug(name)}", height=550)
    except Exception as exc:
        note(f"Decision boundary 2D tidak dapat dibuat untuk model ini: {exc}", "info")


def _show_algorithm_visuals(name, pipe, X, y):
    model = pipe.named_steps.get("model")
    slug = _slug(name)
    section(f"VISUALISASI {name.upper()}", "Karakteristik model berdasarkan data training")
    if name == "Decision Tree":
        fig, ax = _dark_figure((18, 9))
        plot_tree(
            model, ax=ax, feature_names=_feature_names(pipe) or None,
            class_names=[str(c) for c in model.classes_],
            filled=True, rounded=True, max_depth=4, fontsize=7,
        )
        ax.set_title("Struktur Decision Tree (maksimal 4 level untuk keterbacaan)", color=GOLD)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        try:
            rules = export_text(model, feature_names=_feature_names(pipe))
            st.write("**Aturan keputusan (teks)**")
            st.code(rules[:12000], language="text")
        except Exception:
            pass
    elif name in ("Random Forest", "Extra Trees"):
        _show_feature_importance(pipe, "Feature Importance", f"m6_fi_{slug}")
        trees = getattr(model, "estimators_", [])
        if trees:
            st.caption(f"Model berisi {len(trees)} pohon. Contoh struktur pohon individual pertama:")
            fig, ax = _dark_figure((16, 7))
            plot_tree(trees[0], ax=ax, feature_names=_feature_names(pipe) or None,
                      class_names=[str(c) for c in model.classes_], filled=True,
                      rounded=True, max_depth=3, fontsize=6)
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        note("Prediksi Random Forest merupakan agregasi/voting dari prediksi seluruh pohon.", "info")
        try:
            transformed = pipe.named_steps["preprocess"].transform(X.iloc[[0]])
            votes = [tree.predict(transformed)[0] for tree in trees]
            vote_df = pd.Series(votes).astype(str).value_counts().rename_axis("Kelas").reset_index(name="Jumlah suara")
            st.caption("Contoh agregasi voting seluruh pohon untuk satu sampel training pertama.")
            fig = px.bar(vote_df, x="Kelas", y="Jumlah suara", text="Jumlah suara", color_discrete_sequence=[GOLD])
            fig.update_traces(textposition="outside", cliponaxis=False)
            _plot(fig, "Agregasi prediksi pohon", f"m6_votes_{slug}")
        except Exception:
            pass
    elif name == "Support Vector Machine (SVM)":
        if hasattr(model, "n_support_"):
            st.write("**Jumlah support vector per kelas**")
            sv = pd.DataFrame({"Kelas": [str(c) for c in model.classes_], "Jumlah Support Vector": model.n_support_})
            _show_table(sv)
        _show_2d_boundary(name, pipe, X, y)
    elif name == "K-Nearest Neighbors (KNN)":
        kpi_row([
            ("Tetangga (k)", str(getattr(model, "n_neighbors", "-")), "Jumlah tetangga", "target", ""),
            ("Pembobotan", str(getattr(model, "weights", "-")), "Metode bobot", "cols", ""),
            ("Metrik Jarak", str(getattr(model, "metric", "-")), "Ukuran kedekatan", "rows", ""),
        ])
        _show_2d_boundary(name, pipe, X, y)
        try:
            transformed = pipe.named_steps["preprocess"].transform(X)
            distances, indices = model.kneighbors(transformed[:1])
            st.caption("Tetangga terdekat untuk sampel training pertama.")
            nearest = pd.DataFrame({
                "Urutan tetangga": range(1, len(indices[0]) + 1),
                "Indeks sampel training": indices[0],
                "Jarak": distances[0],
                "Kelas": y.iloc[indices[0]].astype(str).values,
            })
            _show_table(nearest)
        except Exception:
            pass
    elif name == "Logistic Regression":
        _show_feature_importance(pipe, "Besaran Absolut Koefisien Logistic Regression", f"m6_fi_{slug}")
        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(pipe.named_steps["preprocess"].transform(X.iloc[:min(10, len(X))]))
            prob_df = pd.DataFrame(probabilities, columns=[str(c) for c in model.classes_])
            prob_df.insert(0, "Sampel training", range(1, len(prob_df) + 1))
            st.caption("Contoh probabilitas kelas dari sampel training (bukan data testing).")
            _show_table(prob_df)
    elif name == "Naive Bayes":
        if hasattr(model, "class_prior_"):
            prior = pd.DataFrame({"Kelas": [str(c) for c in model.classes_], "Prior Probability": model.class_prior_})
            fig = px.bar(prior, x="Kelas", y="Prior Probability", color_discrete_sequence=[GOLD])
            _plot(fig, "Prior Probability per Kelas", f"m6_prior_{slug}")
        if hasattr(model, "predict_proba"):
            try:
                transformed_sample = pipe.named_steps["preprocess"].transform(X.iloc[:min(10, len(X))])
                probabilities = model.predict_proba(transformed_sample)
                probability_df = pd.DataFrame(probabilities, columns=[str(c) for c in model.classes_])
                probability_df.insert(0, "Sampel training", range(1, len(probability_df) + 1))
                st.caption("Probabilitas prediksi kelas pada beberapa sampel training.")
                _show_table(probability_df)
            except Exception:
                pass
        if hasattr(model, "theta_"):
            names = _feature_names(pipe)
            theta = np.asarray(model.theta_)
            if len(names) == theta.shape[1]:
                rows = []
                for i, cls in enumerate(model.classes_):
                    for j, feat in enumerate(names):
                        rows.append({"Kelas": str(cls), "Fitur": feat, "Rata-rata": theta[i, j]})
                st.caption("Rata-rata fitur per kelas pada representasi hasil preprocessing (indikator karakteristik GaussianNB).")
                _show_table(pd.DataFrame(rows).head(100))
    elif name == "Gradient Boosting":
        _show_feature_importance(pipe, "Feature Importance Gradient Boosting", f"m6_fi_{slug}")
        if hasattr(model, "train_score_"):
            score_df = pd.DataFrame({"Tahap boosting": range(1, len(model.train_score_) + 1), "Loss training": model.train_score_})
            fig = px.line(score_df, x="Tahap boosting", y="Loss training", color_discrete_sequence=[GOLD])
            _plot(fig, "Performa per Tahap Boosting", f"m6_boost_{slug}")
    elif name == "AdaBoost":
        weights = getattr(model, "estimator_weights_", None)
        errors = getattr(model, "estimator_errors_", None)
        if weights is not None:
            data = pd.DataFrame({"Estimator": range(1, len(weights) + 1), "Bobot": weights, "Error": errors})
            fig = px.line(data, x="Estimator", y="Bobot", color_discrete_sequence=[GOLD])
            _plot(fig, "Bobot Setiap Estimator", f"m6_ada_w_{slug}")
            fig = px.line(data, x="Estimator", y="Error", color_discrete_sequence=["#8C8C8C"])
            _plot(fig, "Error Setiap Estimator", f"m6_ada_e_{slug}")
        _show_feature_importance(pipe, "Feature Importance AdaBoost", f"m6_fi_{slug}")
    else:
        _show_feature_importance(pipe, f"Feature Importance {name}", f"m6_fi_{slug}")


# =========================================================
# TAB-TAB MODUL
# =========================================================

def _overview(X, y, split):
    section(
        "RINGKASAN DATA TRAINING",
        "Data hasil pembagian Modul 05 yang digunakan untuk pemodelan",
    )
    kpi_row([
        ("Training", f"{len(X):,}", "Sampel pelatihan", "db", ""),
        ("Fitur Terpilih", f"{X.shape[1]:,}", "Variabel prediktor", "cols", ""),
        ("Jumlah Kelas", str(int(y.nunique())), "Kelas target", "target", ""),
        ("Fold Default", str(min(5, int(y.value_counts().min()))), "Cross-validation", "rows", ""),
    ])
    st.caption(f"Target: **{split.get('target', y.name)}** · Metode seleksi fitur: **{split.get('selection_method', 'Tidak diketahui')}**")
    counts = y.astype(str).value_counts().rename_axis("Kelas").reset_index(name="Jumlah")
    left, right = st.columns([1, 1])
    with left:
        fig = px.bar(counts, x="Kelas", y="Jumlah", text="Jumlah", color_discrete_sequence=[GOLD])
        fig.update_traces(textposition="outside", cliponaxis=False)
        _plot(fig, "Distribusi kelas pada data training", "m6_overview_class")
    with right:
        _show_table(counts)
    if y.value_counts().min() < 5:
        note("Ada kelas dengan jumlah sampel kurang dari 5. Jumlah fold CV akan dibatasi sesuai jumlah minimum kelas.", "warning")


def _training_tab(X, y):
    section("PELATIHAN MODEL", "Pilih algoritma, atur parameter, lalu latih dengan cross-validation")
    available = _available_algorithms()
    selected = st.multiselect(
        "Pilih satu atau beberapa algoritma",
        available, default=["Decision Tree", "Random Forest"],
        key="m6_train_algorithms",
    )
    if not selected:
        note("Pilih minimal satu algoritma untuk mengaktifkan konfigurasi.", "info")
        return
    configs = {}
    with st.expander("Konfigurasi parameter algoritma", expanded=True):
        for name in selected:
            with st.container(border=True):
                st.markdown(f"**{name}**")
                configs[name] = _parameter_ui(name)
    st.write("**Penanganan class imbalance**")
    imbalance = st.selectbox(
        "Strategi resampling",
        ["Tidak ada", "Random Over Sampling", "Random Under Sampling", "SMOTE"],
        key="m6_imbalance",
    )
    class_weight = st.checkbox("Gunakan class_weight='balanced' jika didukung algoritma", value=False, key="m6_class_weight")
    if imbalance != "Tidak ada" and not IMBLEARN_AVAILABLE:
        note("imbalanced-learn tidak tersedia. Instal dengan pip install imbalanced-learn.", "error")
    if imbalance != "Tidak ada" and IMBLEARN_AVAILABLE:
        st.caption("Resampling ditempatkan di dalam pipeline sehingga hanya diterapkan pada bagian training setiap fold.")
    col1, col2 = st.columns(2)
    with col1:
        requested_folds = st.slider("Jumlah fold cross-validation", 2, 10, 5, key="m6_train_folds")
    with col2:
        scoring = st.selectbox("Scoring utama", list(_scoring_map().keys()), index=2, key="m6_train_scoring")
    actual_folds = _cv_folds(y, requested_folds)
    if actual_folds != requested_folds:
        note(f"Fold otomatis dibatasi menjadi {actual_folds} karena mengikuti jumlah sampel pada kelas terkecil.", "warning")
    if st.button("Latih model terpilih", type="primary", use_container_width=True, key="m6_train_button"):
        if imbalance != "Tidak ada" and not IMBLEARN_AVAILABLE:
            note("Resampling tidak dapat dijalankan karena imbalanced-learn belum tersedia.", "error")
        else:
            with st.spinner("Melatih model dan menjalankan cross-validation pada data training..."):
                good, bad = _fit_models(selected, X, y, configs, imbalance, class_weight, actual_folds, scoring)
            if good:
                note(f"{len(good)} model berhasil dilatih.", "success")
                _show_table(pd.DataFrame([
                    _metrics_row(r["name"], r["metrics"]) for r in good
                ]))
            if bad:
                note("Sebagian model gagal diproses:", "warning")
                _show_table(pd.DataFrame({"Keterangan": bad}), wrap=True)


def _tuning_tab(X, y):
    section("HYPERPARAMETER TUNING", "Cari kombinasi parameter terbaik dengan Grid Search atau Randomized Search")
    names = _available_algorithms()
    name = st.selectbox("Algoritma yang akan dioptimalkan", names, key="m6_tune_algorithm")
    method = st.radio("Metode pencarian", ["Grid Search", "Randomized Search"], horizontal=True, key="m6_tune_method")
    scoring = st.selectbox("Scoring tuning", list(_scoring_map().keys()), index=2, key="m6_tune_scoring")
    c1, c2, c3 = st.columns(3)
    with c1:
        requested_folds = st.slider("Fold CV", 2, 10, 5, key="m6_tune_folds")
    with c2:
        n_iter = st.slider("Jumlah percobaan (Randomized)", 5, 50, 15, 5, key="m6_tune_iter")
    with c3:
        imbalance = st.selectbox("Strategi imbalance", ["Tidak ada", "Random Over Sampling", "Random Under Sampling", "SMOTE"], key="m6_tune_imbalance")
    class_weight = st.checkbox("Gunakan class weight jika didukung", key="m6_tune_weight")
    actual_folds = _cv_folds(y, requested_folds)
    grid = _param_grid(name)
    combinations = int(np.prod([len(v) for v in grid.values()]))
    st.caption(f"Ruang pencarian: {combinations} kombinasi parameter · {actual_folds} fold CV.")
    if method == "Grid Search" and combinations * actual_folds > 300:
        note("Grid Search ini cukup berat. Pertimbangkan Randomized Search atau jumlah kombinasi yang lebih kecil.", "warning")
    if st.button("Mulai hyperparameter tuning", type="primary", use_container_width=True, key="m6_tune_button"):
        if imbalance != "Tidak ada" and not IMBLEARN_AVAILABLE:
            note("imbalanced-learn belum tersedia untuk strategi resampling.", "error")
            return
        try:
            with st.spinner("Mencari kombinasi parameter terbaik. Proses dapat memerlukan waktu..."):
                search, cv_results = _run_tuning(
                    name, X, y, {}, imbalance, class_weight, actual_folds,
                    scoring, method, n_iter,
                )
            note("Hyperparameter tuning selesai.", "success")
            kpi_row([
                ("Skor CV Terbaik", f"{search.best_score_:.4f}", scoring, "target", ""),
                ("Kombinasi Diuji", f"{len(cv_results):,}", method, "rows", ""),
                ("Algoritma", name, "Model dioptimalkan", "cols", ""),
            ])
            st.write("**Parameter terbaik**")
            st.json(search.best_params_)
            st.write("**Peringkat konfigurasi**")
            display = cv_results[["rank_test_score", "mean_test_score", "std_test_score", "params"]].head(30).rename(columns={
                "rank_test_score": "Peringkat",
                "mean_test_score": "Skor Rata-rata",
                "std_test_score": "Std",
                "params": "Parameter",
            })
            _show_table(display, wrap=True, digits=5)
            top = cv_results.head(20).copy()
            top["Konfigurasi"] = [f"Konfigurasi {i+1}" for i in range(len(top))]
            fig = px.bar(top.sort_values("mean_test_score"), x="mean_test_score", y="Konfigurasi", orientation="h", error_x="std_test_score", color_discrete_sequence=[GOLD])
            fig.update_xaxes(title="Skor rata-rata CV")
            fig.update_layout(yaxis_title="")
            _plot(fig, "Perbandingan skor konfigurasi tuning", "m6_tune_compare", height=max(380, 28 * len(top) + 120))
            note("Model terbaik hasil tuning telah disimpan pada session state dan menggantikan model dengan nama algoritma yang sama.", "info")
        except Exception as exc:
            note(f"Tuning gagal: {exc}", "error")


def _visualization_tab(X, y):
    fitted = st.session_state.get("models", {})
    if not fitted:
        section("VISUALISASI MODEL", "Karakteristik model yang sudah dilatih")
        note("Belum ada model. Latih model terlebih dahulu pada tab Pelatihan Model.", "info")
        return
    names = [n for n, m in fitted.items() if hasattr(m, "named_steps") and "model" in m.named_steps]
    if not names:
        section("VISUALISASI MODEL", "Karakteristik model yang sudah dilatih")
        note("Belum ada model terlatih yang dapat divisualisasikan.", "info")
        return
    section("VISUALISASI MODEL", "Pilih model untuk melihat karakteristiknya")
    name = st.selectbox("Pilih model", names, key="m6_visual_model")
    _show_algorithm_visuals(name, fitted[name], X, y)


def _additional_visuals(X, y):
    section("VISUALISASI TAMBAHAN", "Perbandingan skor, hasil tuning, dan learning curve")
    results = st.session_state.get("m6_model_results", {})
    if results:
        rows = []
        for name, item in results.items():
            metrics = item.get("metrics", {})
            score = metrics.get("cv_f1_weighted")
            if score is None or not np.isfinite(score):
                score = item.get("best_score")
            if score is not None and np.isfinite(score):
                rows.append({"Model": name, "Skor CV": float(score)})
        if rows:
            data = pd.DataFrame(rows).sort_values("Skor CV", ascending=False)
            fig = px.bar(data, x="Model", y="Skor CV", text_auto=".3f", color_discrete_sequence=[GOLD])
            fig.update_traces(textposition="outside", cliponaxis=False)
            _plot(fig, "Perbandingan skor cross-validation", "m6_extra_scores")
    tuned = st.session_state.get("m6_tuning_results", {})
    if tuned:
        chosen = st.selectbox("Hasil tuning yang ditampilkan", list(tuned), key="m6_extra_tuning")
        cvres = tuned[chosen]["cv_results"].head(20).copy()
        cvres["Urutan"] = range(1, len(cvres) + 1)
        fig = px.line(cvres, x="Urutan", y="mean_test_score", markers=True, color_discrete_sequence=[GOLD])
        _plot(fig, f"Skor konfigurasi tuning — {chosen}", "m6_extra_tuning_line")
    st.write("**Learning curve**")
    fitted_names = list(st.session_state.get("models", {}).keys())
    if fitted_names:
        selected = st.selectbox("Model untuk learning curve", fitted_names, key="m6_learning_model")
        folds = _cv_folds(y, min(5, int(y.value_counts().min())))
        try:
            cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=RANDOM_STATE)
            sizes, train_scores, valid_scores = learning_curve(
                st.session_state["models"][selected], X, y,
                train_sizes=np.linspace(0.2, 1.0, 5), cv=cv,
                scoring="f1_weighted", n_jobs=1,
            )
            curve = pd.DataFrame({
                "Jumlah sampel training": sizes,
                "Skor training": train_scores.mean(axis=1),
                "Skor validasi CV": valid_scores.mean(axis=1),
            })
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=curve["Jumlah sampel training"], y=curve["Skor training"], mode="lines+markers", name="Training", line={"color": GOLD}))
            fig.add_trace(go.Scatter(x=curve["Jumlah sampel training"], y=curve["Skor validasi CV"], mode="lines+markers", name="Validasi CV", line={"color": "#8C8C8C"}))
            fig.update_layout(xaxis_title="Jumlah sampel training", yaxis_title="Skor")
            _plot(fig, "Learning Curve (F1 Weighted)", "m6_learning_curve")
        except Exception as exc:
            note(f"Learning curve tidak dapat dibuat: {exc}", "warning")
    else:
        note("Learning curve tersedia setelah model dilatih.", "info")


def _comparison_tab():
    section("PERBANDINGAN EKSPERIMEN", "Bandingkan seluruh model yang sudah dilatih atau dituning")
    results = st.session_state.get("m6_model_results", {})
    rows = []
    for name, item in results.items():
        m = item.get("metrics", {})
        rows.append({
            "Model": name,
            "CV Accuracy": m.get("cv_accuracy"),
            "CV Balanced Accuracy": m.get("cv_balanced_accuracy"),
            "CV F1 Weighted": m.get("cv_f1_weighted") if np.isfinite(m.get("cv_f1_weighted", np.nan)) else item.get("best_score"),
            "CV Precision Weighted": m.get("cv_precision_weighted"),
            "CV Recall Weighted": m.get("cv_recall_weighted"),
            "Metode": item.get("method", "Baseline"),
            "Imbalance": item.get("imbalance", "Tidak ada"),
        })
    if rows:
        df = pd.DataFrame(rows)
        _show_table(df)
        if df["CV F1 Weighted"].notna().any():
            chart = df.dropna(subset=["CV F1 Weighted"]).sort_values("CV F1 Weighted", ascending=False)
            fig = px.bar(chart, x="Model", y="CV F1 Weighted", text_auto=".3f", color_discrete_sequence=[GOLD])
            fig.update_traces(textposition="outside", cliponaxis=False)
            _plot(fig, "Perbandingan model berdasarkan F1 Weighted CV", "m6_compare_f1")
    else:
        note("Belum ada hasil eksperimen untuk dibandingkan.", "info")


def _saving_tab():
    section("MODEL TERBAIK & PENYIMPANAN", "Unduh model terbaik hasil pelatihan atau tuning")
    best = st.session_state.get("best_model")
    best_name = st.session_state.get("best_model_name")
    if best is None:
        note("Belum ada model terbaik. Jalankan pelatihan atau tuning terlebih dahulu.", "info")
        return
    note(f"Model terpilih: {best_name}", "success")
    st.caption("Model ini dipilih berdasarkan skor cross-validation pada data training, bukan berdasarkan data testing.")
    try:
        buffer = BytesIO()
        pickle.dump(best, buffer)
        st.download_button(
            "Unduh model terbaik (.pkl)", data=buffer.getvalue(),
            file_name=f"model_terbaik_{str(best_name).lower().replace(' ', '_')}.pkl",
            mime="application/octet-stream", use_container_width=True,
            key="m6_download_best_model",
        )
    except Exception as exc:
        note(f"Model belum dapat disiapkan untuk diunduh: {exc}", "warning")
    try:
        summary = st.session_state.get("results", {}).get(best_name, {})
        st.write("**Parameter model**")
        st.json(summary.get("params", {}))
    except Exception:
        pass


def _history_tab():
    section("RIWAYAT EKSPERIMEN", "Catatan seluruh pelatihan dan tuning pada sesi ini")
    history = st.session_state.get("m6_experiment_history", [])
    if not history:
        note("Riwayat akan tercatat setelah pelatihan atau tuning dijalankan.", "info")
        return
    df = pd.DataFrame(history)
    _show_table(df.iloc[::-1], wrap=True)
    csv = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("Unduh riwayat eksperimen (CSV)", csv, "riwayat_eksperimen_modul_06.csv", "text/csv", key="m6_history_csv")
    if st.button("Hapus riwayat eksperimen", key="m6_clear_history"):
        st.session_state["m6_experiment_history"] = []
        st.rerun()


def render():
    _init_state()

    # CSS tampilan khusus Modul 06 (hanya visual)
    st.markdown(MODULE_CSS, unsafe_allow_html=True)

    page_header(
        "MODUL 06",
        "Modeling & Hyperparameter Tuning",
        "Pembangunan, konfigurasi, pelatihan, optimasi, dan visualisasi "
        "model klasifikasi.",
        "cols",
    )

    data, error = _active_split()
    if error:
        note(error, "warning")
        note("Selesaikan Feature Selection & Data Splitting pada Modul 05 terlebih dahulu.", "info")
        module_nav(NAME)
        return
    X, y, split = data
    _overview(X, y, split)

    tabs = st.tabs([
        "Pelatihan Model", "Hyperparameter Tuning", "Visualisasi Model",
        "Visualisasi Tambahan", "Perbandingan Eksperimen",
        "Model Terbaik & Simpan", "Riwayat Eksperimen",
    ])
    with tabs[0]:
        _training_tab(X, y)
    with tabs[1]:
        _tuning_tab(X, y)
    with tabs[2]:
        _visualization_tab(X, y)
    with tabs[3]:
        _additional_visuals(X, y)
    with tabs[4]:
        _comparison_tab()
    with tabs[5]:
        _saving_tab()
    with tabs[6]:
        _history_tab()

    module_nav(NAME)


def render_page():
    """Alias untuk pola pemanggilan modul yang menggunakan render_page()."""
    render()
