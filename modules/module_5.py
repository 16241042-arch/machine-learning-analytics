"""Modul 05 - Feature Selection & Data Splitting."""

from __future__ import annotations

import html
import warnings

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, MinMaxScaler
from sklearn.feature_selection import (
    SelectKBest,
    chi2,
    f_classif,
    mutual_info_classif,
    RFE,
)
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from .common import page_header, section, note, kpi_row, module_nav


NAME = "Feature Selection & Data Splitting"

GOLD = "#D4AF37"

METHODS = [
    "SelectKBest - Chi-Square",
    "SelectKBest - ANOVA F",
    "SelectKBest - Mutual Information",
    "Recursive Feature Elimination (RFE)",
    "Feature Importance",
    "Manual Selection",
]


# =========================================================
# CSS TAMPILAN MODUL 05 (hanya visual, tidak mengubah logika)
# =========================================================

MODULE_CSS = """
<style>
/* ---------- TABEL HASIL (Dark Gold, sama dengan modul 1-4) ---------- */
.m5-table-wrap{
  width:100%; max-height:440px; overflow:auto;
  border:1px solid rgba(212,175,55,.25); border-radius:13px;
  background:#111113; margin:8px 0 14px;
  scrollbar-width:thin; scrollbar-color:#8C742C #171719;
}
.m5-table-wrap::-webkit-scrollbar{ height:8px; width:8px; }
.m5-table-wrap::-webkit-scrollbar-thumb{ background:rgba(212,175,55,.40); border-radius:8px; }
.m5-table-wrap table.m5-table{
  display:table !important; width:100% !important; min-width:max-content;
  margin:0 !important; border:0 !important;
  border-collapse:separate !important; border-spacing:0 !important; font-size:12px;
}
.m5-table-wrap table.m5-table tr{ border:0 !important; }
.m5-table-wrap table.m5-table th,
.m5-table-wrap table.m5-table td{
  border:0 !important; border-bottom:1px solid #292929 !important;
  max-width:none !important; text-overflow:clip !important;
}
.m5-table-wrap table.m5-table th{
  position:sticky; top:0; z-index:2; padding:13px 14px !important;
  text-align:left; white-space:nowrap; color:#E8D99A;
  font-weight:800; letter-spacing:.45px;
  background:#292316; border-bottom:1px solid #8C742C !important;
}
.m5-table-wrap table.m5-table td{
  padding:11px 14px !important; color:#E8E5DC; white-space:nowrap;
}
.m5-table-wrap table.m5-table.wrap td{
  white-space:normal; max-width:560px !important; line-height:1.55; vertical-align:top;
}
.m5-table-wrap table.m5-table th.num,
.m5-table-wrap table.m5-table td.num{ text-align:right; font-variant-numeric:tabular-nums; }
.m5-table-wrap table.m5-table td.idx{ color:#E8D99A; font-weight:700; }
.m5-table-wrap table.m5-table tbody tr:nth-child(even) td{ background:#171719; }
.m5-table-wrap table.m5-table tbody tr:nth-child(odd) td{ background:#101012; }
.m5-table-wrap table.m5-table tbody tr{ transition:background .15s; }
.m5-table-wrap table.m5-table tbody tr:hover td{ background:rgba(212,175,55,.09); }
.m5-table-wrap table.m5-table tbody tr:last-child td{ border-bottom:0 !important; }

/* ---------- LENCANA STATUS ---------- */
.m5-b{
  display:inline-block; padding:3px 11px; border-radius:30px;
  font-size:10.5px; font-weight:800; letter-spacing:.4px; white-space:nowrap;
  border:1px solid transparent;
}
.m5-b.ok  { color:#4ADE80; background:rgba(74,222,128,.10); border-color:rgba(74,222,128,.35); }
.m5-b.mute{ color:#A8A395; background:rgba(168,163,149,.08); border-color:rgba(168,163,149,.28); }

/* ---------- DAFTAR FITUR (chip) ---------- */
.m5-chips{ display:flex; flex-wrap:wrap; gap:8px; margin:6px 0 14px; }
.m5-chip{
  display:inline-block; padding:6px 13px; border-radius:30px;
  font-size:12px; font-weight:700; color:#E8D99A;
  background:linear-gradient(145deg,rgba(212,175,55,.14),rgba(212,175,55,.05));
  border:1px solid rgba(212,175,55,.32);
}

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
# TAMPILAN: TABEL, DAFTAR FITUR, GRAFIK (tidak mengubah data)
# =========================================================

def _cell_text(value, digits=4):
    """Format satu sel tabel (hanya tampilan)."""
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
    """Tabel Dark Gold, tampilannya sama dengan tabel di modul 1-4."""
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
                    f'<td><span class="m5-b {badge}">{clean(text)}</span></td>'
                )
            else:
                css = ' class="num"' if (is_num or value_is_num) else ""
                cells.append(f"<td{css}>{clean(text)}</td>")

        rows.append("<tr>" + "".join(cells) + "</tr>")

    table_class = "m5-table wrap" if wrap else "m5-table"
    wrap_style = (
        f' style="max-height:{int(max_height)}px"' if max_height else ""
    )

    # Satu baris tanpa indentasi agar tidak dibaca sebagai code block.
    st.markdown(
        f'<div class="m5-table-wrap"{wrap_style}>'
        f'<table class="{table_class}">'
        f'<thead><tr>{"".join(head)}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody>'
        "</table></div>",
        unsafe_allow_html=True,
    )


def _show_chips(items):
    """Menampilkan daftar fitur sebagai chip emas."""
    chips = "".join(
        f'<span class="m5-chip">'
        f'{html.escape(str(item)).replace("$", "&#36;")}</span>'
        for item in items
    )
    st.markdown(
        f'<div class="m5-chips">{chips}</div>',
        unsafe_allow_html=True,
    )


def _style(fig, title, height=430):
    """Gaya grafik Plotly yang sama dengan modul 4."""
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


# =========================================================
# LOGIKA (tidak diubah)
# =========================================================

def _active_df():
    df = st.session_state.get("df_work")
    if isinstance(df, pd.DataFrame) and not df.empty:
        return df.copy()
    return None


def _problem_type():
    return str(st.session_state.get("problem_type", "classification")).lower()


def _target_default(columns):
    current = st.session_state.get("target")
    if current in columns:
        return current
    return columns[-1] if columns else None


def _leakage_review(df, target, features):
    findings = []

    target_text = str(target).strip().casefold()

    for col in features:
        col_text = str(col).strip().casefold()
        reasons = []

        if col_text == target_text:
            reasons.append("Nama fitur sama dengan target")

        target_words = [
            "target", "label", "kelas", "class", "kategori",
            "status_akhir", "hasil_akhir", "prediksi",
        ]

        if any(word in col_text for word in target_words):
            reasons.append("Nama kolom mengandung istilah target/hasil")

        id_words = [
            "id", "kode", "nomor", "no.", "index", "indeks",
        ]

        if any(
            col_text == word or col_text.startswith(word + "_")
            or col_text.endswith("_" + word)
            for word in id_words
        ):
            reasons.append("Kemungkinan kolom identitas")

        try:
            left = df[col].astype(str).str.strip()
            right = df[target].astype(str).str.strip()

            if left.equals(right):
                reasons.append("Nilai identik dengan target")
        except Exception:
            pass

        if reasons:
            findings.append({
                "Fitur": str(col),
                "Potensi Risiko": "; ".join(reasons),
            })

    return pd.DataFrame(findings)


def _feature_source(transformed_name, columns):
    text = str(transformed_name)

    for col in sorted(columns, key=lambda x: len(str(x)), reverse=True):
        col_text = str(col)

        if text.startswith("num__" + col_text):
            return col

        if text.startswith("cat__" + col_text + "_"):
            return col

    return None


def _prepare_training_matrix(X_train, X_test, chi_square=False):
    """
    Preprocessor hanya di-fit pada training data.
    Data testing hanya ditransformasi menggunakan parameter training.
    """
    numeric = X_train.select_dtypes(include=np.number).columns.tolist()
    categorical = [c for c in X_train.columns if c not in numeric]

    transformers = []

    if numeric:
        numeric_steps = [
            ("imputer", SimpleImputer(strategy="median")),
        ]

        if chi_square:
            numeric_steps.append(("scaler", MinMaxScaler()))

        numeric_pipe = Pipeline(numeric_steps)

        transformers.append(
            ("num", numeric_pipe, numeric)
        )

    if categorical:
        categorical_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ])

        transformers.append(
            ("cat", categorical_pipe, categorical)
        )

    if not transformers:
        raise ValueError("Tidak ada fitur yang dapat diproses.")

    preprocessor = ColumnTransformer(
        transformers,
        remainder="drop",
    )

    train_matrix = preprocessor.fit_transform(X_train)
    test_matrix = preprocessor.transform(X_test)

    names = preprocessor.get_feature_names_out()

    sources = [
        _feature_source(name, X_train.columns)
        for name in names
    ]

    return train_matrix, test_matrix, list(names), sources


def _aggregate_scores(values, sources):
    totals = {}
    counts = {}

    for value, source in zip(values, sources):
        if source is None:
            continue

        score = float(value)

        if not np.isfinite(score):
            continue

        totals[source] = totals.get(source, 0.0) + score
        counts[source] = counts.get(source, 0) + 1

    return {
        source: totals[source] / counts[source]
        for source in totals
        if counts[source] > 0
    }

def _run_feature_selection(
    X_train,
    X_test,
    y_train,
    method,
    k,
):
    chi_square = method == "SelectKBest - Chi-Square"

    Xtr, Xte, names, sources = _prepare_training_matrix(
        X_train,
        X_test,
        chi_square=chi_square,
    )

    if Xtr.shape[1] == 0:
        raise ValueError("Tidak ada fitur hasil preprocessing.")

    total_features = Xtr.shape[1]
    k = max(1, min(int(k), total_features))

    if method == "SelectKBest - Chi-Square":
        selector = SelectKBest(score_func=chi2, k=k)

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            selector.fit(Xtr, y_train)

        scores = selector.scores_
        selected_mask = selector.get_support()

    elif method == "SelectKBest - ANOVA F":
        selector = SelectKBest(score_func=f_classif, k=k)

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            selector.fit(Xtr, y_train)

        scores = selector.scores_
        selected_mask = selector.get_support()

    elif method == "SelectKBest - Mutual Information":
        selector = SelectKBest(
            score_func=mutual_info_classif,
            k=k,
        )
        selector.fit(Xtr, y_train)

        scores = selector.scores_
        selected_mask = selector.get_support()

    elif method == "Recursive Feature Elimination (RFE)":
        estimator = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            class_weight="balanced",
            n_jobs=-1,
        )

        selector = RFE(
            estimator=estimator,
            n_features_to_select=k,
            step=1,
        )
        selector.fit(Xtr, y_train)

        scores = 1.0 / np.maximum(selector.ranking_, 1)
        selected_mask = selector.get_support()

    elif method == "Feature Importance":
        estimator = RandomForestClassifier(
            n_estimators=150,
            random_state=42,
            class_weight="balanced",
            n_jobs=-1,
        )
        estimator.fit(Xtr, y_train)

        scores = estimator.feature_importances_

        order = np.argsort(scores)[::-1]
        selected_mask = np.zeros(len(scores), dtype=bool)
        selected_mask[order[:k]] = True

    else:
        raise ValueError("Metode seleksi fitur tidak dikenal.")

    aggregated = _aggregate_scores(scores, sources)

    selected_sources = set()

    for is_selected, source in zip(selected_mask, sources):
        if is_selected and source is not None:
            selected_sources.add(source)

    ranking = pd.DataFrame([
    {
        "Metode": method,
        "Fitur": str(feature),
        "Skor": score,
        "Terpilih": feature in selected_sources,
    }
    for feature, score in aggregated.items()
    ])

    if not ranking.empty:
        ranking = ranking.sort_values(
            "Skor",
            ascending=False,
        ).reset_index(drop=True)

        ranking.insert(
            0,
            "Peringkat",
            np.arange(1, len(ranking) + 1),
        )

    selected = [
        col for col in X_train.columns
        if col in selected_sources
    ]

    return selected, ranking


def _make_split(
    df,
    target,
    candidate_features,
    method,
    k,
    test_size,
    random_state,
    stratify,
    shuffle,
    manual_features=None,
):
    work = df[[target] + candidate_features].copy()

    # Target kosong tidak dapat digunakan untuk supervised learning.
    work = work.dropna(subset=[target])

    if work.empty:
        raise ValueError("Tidak ada baris dengan target yang valid.")

    y = work[target]
    X = work[candidate_features]

    if y.nunique(dropna=True) < 2:
        raise ValueError("Target hanya memiliki satu kelas.")

    if len(X) < 4:
        raise ValueError("Jumlah data terlalu sedikit untuk train-test split.")

    stratify_values = None

    if stratify:
        counts = y.value_counts()

        if counts.min() < 2:
            raise ValueError(
                "Stratified splitting membutuhkan minimal dua sampel "
                "pada setiap kelas. Nonaktifkan stratifikasi atau periksa data."
            )

        n_test = int(np.ceil(len(y) * test_size))
        n_train = len(y) - n_test

        if n_test < y.nunique() or n_train < y.nunique():
            raise ValueError(
                "Ukuran training/testing terlalu kecil untuk mewakili "
                "seluruh kelas. Perbesar proporsi data atau nonaktifkan stratifikasi."
            )

        stratify_values = y

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=int(random_state),
        stratify=stratify_values,
        shuffle=shuffle,
    )

    ranking = pd.DataFrame()

    if method == "Manual Selection":
        selected = list(manual_features or [])

        if not selected:
            raise ValueError("Pilih minimal satu fitur secara manual.")

    else:
        selected, ranking = _run_feature_selection(
            X_train,
            X_test,
            y_train,
            method,
            k,
        )

        if not selected:
            raise ValueError(
                "Metode seleksi tidak menghasilkan fitur terpilih."
            )

    X_train_selected = X_train[selected].copy()
    X_test_selected = X_test[selected].copy()

    return {
        "X_train": X_train_selected,
        "X_test": X_test_selected,
        "y_train": y_train.copy(),
        "y_test": y_test.copy(),
        "features": selected,
        "target": target,
        "problem_type": _problem_type(),
        "random_state": int(random_state),
        "test_size": float(test_size),
        "shuffle": bool(shuffle),
        "stratify": bool(stratify),
        "selection_method": method,
        "selection_k": int(k),
        "ranking": ranking,
        "original_features": list(candidate_features),
    }


def _class_distribution(y_train, y_test):
    train_counts = y_train.value_counts()
    test_counts = y_test.value_counts()

    labels = sorted(
        set(train_counts.index).union(set(test_counts.index)),
        key=str,
    )

    rows = []

    for label in labels:
        rows.append({
            "Kelas": str(label),
            "Training": int(train_counts.get(label, 0)),
            "Testing": int(test_counts.get(label, 0)),
        })

    return pd.DataFrame(rows)


def _render_distribution(split):
    section(
        "VALIDASI DISTRIBUSI KELAS",
        "Perbandingan jumlah kelas pada data training dan testing",
    )

    distribution = _class_distribution(
        split["y_train"],
        split["y_test"],
    )

    _show_table(distribution)

    chart_df = distribution.melt(
        id_vars="Kelas",
        value_vars=["Training", "Testing"],
        var_name="Bagian Data",
        value_name="Jumlah",
    )

    fig = px.bar(
        chart_df,
        x="Kelas",
        y="Jumlah",
        color="Bagian Data",
        barmode="group",
        text="Jumlah",
        color_discrete_sequence=["#D4AF37", "#8C8C8C"],
    )

    fig.update_traces(textposition="outside", cliponaxis=False)

    st.plotly_chart(
        _style(fig, "Distribusi Kelas Training dan Testing"),
        use_container_width=True,
        key="m5_class_distribution",
    )

    missing_train = distribution[
        distribution["Training"] == 0
    ]["Kelas"].tolist()

    missing_test = distribution[
        distribution["Testing"] == 0
    ]["Kelas"].tolist()

    if missing_train or missing_test:
        note(
            "Ada kelas yang tidak terwakili pada salah satu bagian data. "
            f"Training kosong: {missing_train or 'Tidak ada'}. "
            f"Testing kosong: {missing_test or 'Tidak ada'}.",
            "warning",
        )
    else:
        note(
            "Seluruh kelas terwakili pada data training dan testing.",
            "success",
        )


def _render_ranking(ranking):
    section(
        "HASIL FEATURE SELECTION",
        "Ranking fitur berdasarkan metode yang dipilih",
    )

    if not isinstance(ranking, pd.DataFrame) or ranking.empty:
        note(
            "Ranking skor tidak tersedia karena fitur dipilih secara manual.",
            "info",
        )
        return

    display = ranking.round(5).copy()
    display["Terpilih"] = display["Terpilih"].map(
        {True: "Ya", False: "Tidak"}
    )

    _show_table(display, digits=5, badge_cols=("Terpilih",))

    fig = px.bar(
        ranking.sort_values("Skor", ascending=True),
        x="Skor",
        y="Fitur",
        orientation="h",
        color="Terpilih",
        text="Skor",
        color_discrete_map={
            True: "#D4AF37",
            False: "#777777",
        },
    )

    fig.update_traces(
        texttemplate="%{x:.3f}",
        textposition="outside",
        cliponaxis=False,
    )

    st.plotly_chart(
        _style(
            fig,
            "Ranking Skor Seleksi Fitur",
            height=max(350, len(ranking) * 35),
        ),
        use_container_width=True,
        key="m5_feature_ranking",
    )


def render():
    # CSS tampilan khusus Modul 05 (hanya visual)
    st.markdown(MODULE_CSS, unsafe_allow_html=True)

    page_header(
        "MODUL 05",
        "Feature Selection & Data Splitting",
        "Pilih variabel prediktor, lakukan seleksi fitur, "
        "dan bagi dataset untuk pelatihan serta pengujian model.",
        "cols",
    )

    df = _active_df()

    if df is None:
        note(
            "Dataset kerja belum tersedia. Silakan muat dataset dan "
            "selesaikan pengolahan data terlebih dahulu.",
            "warning",
        )
        module_nav(NAME)
        return

    if len(df.columns) < 2:
        note(
            "Dataset membutuhkan minimal dua kolom: satu target dan satu fitur.",
            "warning",
        )
        module_nav(NAME)
        return

    section(
        "A. PENENTUAN VARIABEL",
        "Tentukan variabel target dan fitur prediktor yang akan digunakan.",
    )

    columns = df.columns.tolist()
    default_target = _target_default(columns)

    target = st.selectbox(
        "Pilih variabel target (Y)",
        columns,
        index=columns.index(default_target),
        key="m5_target_select",
    )

    available_features = [
        col for col in columns if col != target
    ]

    default_features = st.session_state.get("features", [])

    if not isinstance(default_features, list):
        default_features = []

    default_features = [
        col for col in default_features
        if col in available_features
    ]

    if not default_features:
        default_features = available_features.copy()

    selected_candidates = st.multiselect(
        "Pilih variabel prediktor (X)",
        available_features,
        default=default_features,
        key="m5_candidate_features",
    )

    if not selected_candidates:
        note("Pilih minimal satu variabel prediktor.", "warning")
        module_nav(NAME)
        return

    st.write("**Preview fitur yang dipilih**")

    _show_table(df[selected_candidates].head(10))

    st.caption(
        f"{len(selected_candidates)} fitur dipilih dari "
        f"{len(available_features)} fitur yang tersedia."
    )

    section(
        "B. DETEKSI DATA LEAKAGE",
        "Periksa fitur yang berpotensi membocorkan informasi target.",
    )

    leakage = _leakage_review(
        df,
        target,
        selected_candidates,
    )

    if leakage.empty:
        note(
            "Tidak ditemukan indikasi langsung dari nama kolom atau "
            "kesamaan nilai. Pemeriksaan ini bukan jaminan bebas leakage.",
            "success",
        )
    else:
        _show_table(leakage, wrap=True)

        note(
            "Periksa fitur yang ditandai sebelum digunakan. "
            "Kolom ID, hasil akhir, atau informasi yang baru diketahui "
            "setelah target terjadi sebaiknya tidak digunakan sebagai prediktor.",
            "warning",
        )

    section(
        "C. FEATURE SELECTION",
        "Pilih metode seleksi fitur atau tentukan fitur secara manual.",
    )

    method = st.selectbox(
        "Metode seleksi fitur",
        METHODS,
        key="m5_selection_method",
    )

    manual_features = None
    k = len(selected_candidates)

    if method == "Manual Selection":
        manual_features = st.multiselect(
            "Pilih fitur yang ingin dipertahankan",
            selected_candidates,
            default=selected_candidates,
            key="m5_manual_features",
        )
    else:
        k = st.slider(
            "Jumlah fitur hasil seleksi (k)",
            min_value=1,
            max_value=len(selected_candidates),
            value=min(5, len(selected_candidates)),
            key="m5_k_features",
        )

    method_description = {
        "SelectKBest - Chi-Square":
            "Mengukur hubungan fitur non-negatif dengan kelas target.",
        "SelectKBest - ANOVA F":
            "Mengukur perbedaan rata-rata fitur numerik antar kelas.",
        "SelectKBest - Mutual Information":
            "Mengukur ketergantungan informasi antara fitur dan target.",
        "Recursive Feature Elimination (RFE)":
            "Menghapus fitur bertahap berdasarkan kontribusi model.",
        "Feature Importance":
            "Mengurutkan fitur berdasarkan kontribusi Random Forest.",
        "Manual Selection":
            "Mempertahankan fitur berdasarkan pilihan pengguna.",
    }

    note(method_description[method], "info")

    section(
        "D. DATA SPLITTING",
        "Atur proporsi data training dan testing.",
    )

    ratio = st.selectbox(
        "Rasio train-test",
        ["80:20", "75:25", "70:30", "Custom"],
        index=0,
        key="m5_split_ratio",
    )

    if ratio == "80:20":
        test_size = 0.20
    elif ratio == "75:25":
        test_size = 0.25
    elif ratio == "70:30":
        test_size = 0.30
    else:
        test_percent = st.slider(
            "Persentase data testing",
            min_value=10,
            max_value=40,
            value=20,
            step=5,
            key="m5_custom_test_percent",
        )
        test_size = test_percent / 100

    c1, c2, c3 = st.columns(3)

    with c1:
        random_state = st.number_input(
            "Random state",
            min_value=0,
            max_value=999999,
            value=42,
            step=1,
            key="m5_random_state",
        )

    with c2:
        stratify = st.checkbox(
            "Gunakan stratified splitting",
            value=True,
            key="m5_stratify",
        )

    with c3:
        shuffle = st.checkbox(
            "Acak data (shuffle)",
            value=True,
            key="m5_shuffle",
        )

    if not shuffle and stratify:
        note(
            "Stratifikasi memerlukan pengacakan data pada train-test split. "
            "Aktifkan shuffle atau nonaktifkan stratifikasi.",
            "warning",
        )

    if not shuffle and stratify:
        can_run = False
    else:
        can_run = True

    st.caption(
        f"Proporsi yang dipilih: {100 * (1 - test_size):.0f}% training "
        f"dan {100 * test_size:.0f}% testing."
    )

    section(
        "E. PROSES SELEKSI DAN PEMBAGIAN DATA",
        "Seleksi fitur di-fit hanya pada data training untuk mencegah leakage.",
    )

    if st.button(
        "Jalankan Feature Selection & Data Splitting",
        type="primary",
        use_container_width=True,
        key="m5_run_selection_split",
        disabled=not can_run,
    ):
        try:
            with st.spinner(
                "Memproses seleksi fitur dan pembagian data..."
            ):
                split = _make_split(
                    df=df,
                    target=target,
                    candidate_features=selected_candidates,
                    method=method,
                    k=k,
                    test_size=test_size,
                    random_state=random_state,
                    stratify=stratify,
                    shuffle=shuffle,
                    manual_features=manual_features,
                )

                st.session_state["split"] = split
                st.session_state["target"] = target
                st.session_state["features"] = list(split["features"])

                st.session_state["m5_split_info"] = {
                    "ratio": (
                        f"{100 * (1 - test_size):.0f}:"
                        f"{100 * test_size:.0f}"
                    ),
                    "train_rows": len(split["X_train"]),
                    "test_rows": len(split["X_test"]),
                    "method": method,
                    "target": target,
                    "features": list(split["features"]),
                }

            # Hasil model lama tidak berlaku untuk split yang baru.
            st.session_state["models"] = {}
            st.session_state["results"] = {}

            st.session_state.pop("m5_model_results", None)

            st.success(
                "Feature selection dan data splitting berhasil."
            )

        except Exception as exc:
            note(
                f"Proses gagal: {exc}",
                "error",
            )

    split = st.session_state.get("split")

    valid_split = (
        isinstance(split, dict)
        and split.get("target") == target
        and split.get("selection_method") == method
        and split.get("selection_k") == int(k)
        and split.get("original_features") == list(selected_candidates)
        and split.get("random_state") == int(random_state)
        and split.get("test_size") == float(test_size)
        and split.get("shuffle") == bool(shuffle)
        and split.get("stratify") == bool(stratify)
        and isinstance(split.get("X_train"), pd.DataFrame)
        and isinstance(split.get("X_test"), pd.DataFrame)
    )

    if valid_split:
        section(
            "HASIL PEMBAGIAN DATA",
            "Ringkasan dataset yang akan digunakan untuk pemodelan.",
        )

        kpi_row([
            (
                "Training",
                f"{len(split['X_train']):,}",
                "Sampel pelatihan",
                "db",
                "",
            ),
            (
                "Testing",
                f"{len(split['X_test']):,}",
                "Sampel pengujian",
                "rows",
                "",
            ),
            (
                "Fitur Terpilih",
                str(len(split["features"])),
                "Variabel prediktor",
                "cols",
                "",
            ),
            (
                "Target",
                str(split["target"]),
                "Variabel Y",
                "target",
                "",
            ),
        ])

        st.write("**Fitur akhir yang digunakan:**")
        _show_chips(split["features"])

        _render_ranking(split.get("ranking"))
        _render_distribution(split)

        section(
            "PREVIEW DATA TRAINING DAN TESTING",
            "Periksa hasil pembagian sebelum melanjutkan ke pemodelan.",
        )

        tab_train, tab_test = st.tabs([
            "Data Training",
            "Data Testing",
        ])

        with tab_train:
            _show_table(split["X_train"].head(10))

        with tab_test:
            _show_table(split["X_test"].head(10))

        st.success(
            "Data siap digunakan oleh Modul 06 – Modeling & Hyperparameter Tuning."
        )

    else:
        note(
            "Hasil split belum tersedia atau konfigurasi target berubah. "
            "Jalankan proses seleksi dan splitting untuk membuat hasil terbaru.",
            "info",
        )

    module_nav(NAME)


main = render
