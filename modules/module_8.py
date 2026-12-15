"""Modul 08 - Prediction & Insights.

Menggunakan model terlatih dari Modul 06 dan hasil evaluasi Modul 07
untuk memprediksi data baru, melakukan What-If Analysis,
menghasilkan interpretasi, dan mengekspor laporan.

Catatan: logika modul tidak diubah. Perubahan hanya pada tampilan
(tabel, grafik, notifikasi, KPI) agar sama dengan tema Dark Gold Modul 06 dan 07.
"""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
import html
import importlib
import json

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt

from .common import page_header, section, note, kpi_row, module_nav


NAME = "Prediction & Insights"

GOLD = "#D4AF37"
PALETTE = [
    "#D4AF37", "#8C8C8C", "#4ADE80", "#60A5FA",
    "#F472B6", "#FB923C", "#A78BFA", "#2DD4BF",
]


# =========================================================
# CSS TAMPILAN MODUL 08 (hanya visual, tidak mengubah logika)
# =========================================================

MODULE_CSS = """
<style>
/* ---------- TABEL HASIL (Dark Gold, sama dengan modul 1-7) ---------- */
.m8-table-wrap{
  width:100%; max-height:440px; overflow:auto;
  border:1px solid rgba(212,175,55,.25); border-radius:13px;
  background:#111113; margin:8px 0 14px;
  scrollbar-width:thin; scrollbar-color:#8C742C #171719;
}
.m8-table-wrap::-webkit-scrollbar{ height:8px; width:8px; }
.m8-table-wrap::-webkit-scrollbar-thumb{ background:rgba(212,175,55,.40); border-radius:8px; }
.m8-table-wrap table.m8-table{
  display:table !important; width:100% !important; min-width:max-content;
  margin:0 !important; border:0 !important;
  border-collapse:separate !important; border-spacing:0 !important; font-size:12px;
}
.m8-table-wrap table.m8-table tr{ border:0 !important; }
.m8-table-wrap table.m8-table th,
.m8-table-wrap table.m8-table td{
  border:0 !important; border-bottom:1px solid #292929 !important;
  max-width:none !important; text-overflow:clip !important;
}
.m8-table-wrap table.m8-table th{
  position:sticky; top:0; z-index:2; padding:13px 14px !important;
  text-align:left; white-space:nowrap; color:#E8D99A;
  font-weight:800; letter-spacing:.45px;
  background:#292316; border-bottom:1px solid #8C742C !important;
}
.m8-table-wrap table.m8-table td{
  padding:11px 14px !important; color:#E8E5DC; white-space:nowrap;
}
.m8-table-wrap table.m8-table.wrap td{
  white-space:normal; max-width:560px !important; line-height:1.55; vertical-align:top;
}
.m8-table-wrap table.m8-table th.num,
.m8-table-wrap table.m8-table td.num{ text-align:right; font-variant-numeric:tabular-nums; }
.m8-table-wrap table.m8-table td.idx{ color:#E8D99A; font-weight:700; }
.m8-table-wrap table.m8-table tbody tr:nth-child(even) td{ background:#171719; }
.m8-table-wrap table.m8-table tbody tr:nth-child(odd) td{ background:#101012; }
.m8-table-wrap table.m8-table tbody tr{ transition:background .15s; }
.m8-table-wrap table.m8-table tbody tr:hover td{ background:rgba(212,175,55,.09); }
.m8-table-wrap table.m8-table tbody tr:last-child td{ border-bottom:0 !important; }

/* ---------- LENCANA STATUS ---------- */
.m8-b{
  display:inline-block; padding:3px 11px; border-radius:30px;
  font-size:10.5px; font-weight:800; letter-spacing:.4px; white-space:nowrap;
  border:1px solid transparent;
}
.m8-b.ok  { color:#4ADE80; background:rgba(74,222,128,.10); border-color:rgba(74,222,128,.35); }
.m8-b.warn{ color:#FB923C; background:rgba(251,146,60,.10); border-color:rgba(251,146,60,.35); }
.m8-b.bad { color:#F87171; background:rgba(248,113,113,.10); border-color:rgba(248,113,113,.35); }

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

/* ---------- FORM, KARTU, EXPANDER, KODE, JSON ---------- */
[data-testid="stForm"]{
  border:1px solid rgba(212,175,55,.25) !important; border-radius:14px !important;
  background:linear-gradient(160deg,#16161A,#111113);
  padding:18px 18px 8px !important;
}
[data-testid="stExpander"]{
  border:1px solid rgba(212,175,55,.25) !important; border-radius:14px !important;
  background:#111113;
}
[data-testid="stCode"], [data-testid="stJson"]{
  border:1px solid rgba(212,175,55,.22); border-radius:13px;
}
[data-testid="stProgress"] > div > div > div{ background:#D4AF37 !important; }
[data-testid="stFileUploader"] section{
  border:1px dashed rgba(212,175,55,.40) !important; border-radius:14px !important;
  background:#111113 !important;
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
.stApp [data-baseweb="input"],
.stApp [data-testid="stNumberInput"] [data-baseweb="input"]{ min-height:44px; }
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


def _show_table(
    data,
    index=False,
    max_rows=None,
    wrap=False,
    digits=4,
    badge_cols=(),
    max_height=None,
):
    """Tabel Dark Gold, tampilannya sama dengan tabel di modul 1-7."""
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
            badge = text if col in badge_cols else None

            if badge in ("ok", "warn", "bad"):
                label = {
                    "ok": "Relatif tinggi",
                    "warn": "Cukup baik",
                    "bad": "Perlu ditingkatkan",
                }[badge]
                cells.append(
                    f'<td><span class="m8-b {badge}">{label}</span></td>'
                )
            else:
                css = ' class="num"' if (is_num or value_is_num) else ""
                cells.append(f"<td{css}>{clean(text)}</td>")

        rows.append("<tr>" + "".join(cells) + "</tr>")

    table_class = "m8-table wrap" if wrap else "m8-table"
    wrap_style = (
        f' style="max-height:{int(max_height)}px"' if max_height else ""
    )

    # Satu baris tanpa indentasi agar tidak dibaca sebagai code block.
    st.markdown(
        f'<div class="m8-table-wrap"{wrap_style}>'
        f'<table class="{table_class}">'
        f'<thead><tr>{"".join(head)}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody>'
        "</table></div>",
        unsafe_allow_html=True,
    )


def _style(fig, title, height=430):
    """Gaya grafik Plotly yang sama dengan modul 4, 5, 6 dan 7."""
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


def _slug(text):
    return (
        str(text).lower().replace(" ", "_").replace("-", "_")
        .replace("(", "").replace(")", "")
    )


def _fmt_metric(value):
    """Format nilai metrik untuk kartu KPI (hanya tampilan)."""
    if value is None:
        return "-"

    try:
        if not np.isfinite(value):
            return "-"
        return f"{value:.4f}"
    except Exception:
        return "-"


def _dark_axes(fig):
    """Menyamakan warna figure matplotlib (SHAP) dengan tema gelap."""
    fig.patch.set_facecolor("#111113")

    for ax in fig.axes:
        ax.set_facecolor("#111113")
        ax.tick_params(colors="#EAEAEA")
        ax.xaxis.label.set_color("#EAEAEA")
        ax.yaxis.label.set_color("#EAEAEA")
        ax.title.set_color(GOLD)

        for spine in ax.spines.values():
            spine.set_color("#333333")

        for text in ax.texts:
            text.set_color("#EAEAEA")


# =========================================================
# 1. DATA DAN MODEL
# =========================================================

def _get_split():
    split = st.session_state.get("m5_split_result")

    if not isinstance(split, dict):
        split = st.session_state.get("split")

    if not isinstance(split, dict):
        return None

    required = ["X_train", "X_test", "y_train", "y_test"]

    if not all(key in split for key in required):
        return None

    return split


def _get_evaluations():
    results = st.session_state.get("m7_evaluation", {})

    return results if isinstance(results, dict) else {}


def _get_models():
    """Mengambil model dari hasil evaluasi Modul 07."""
    evaluations = _get_evaluations()

    models = {}

    for name, result in evaluations.items():
        if isinstance(result, dict):
            model = result.get("model")

            if model is not None and hasattr(model, "predict"):
                models[name] = model

    return models


def _get_selected_model():
    """Mengutamakan model terbaik dari Modul 07."""
    models = _get_models()

    if not models:
        return None, None

    best_name = st.session_state.get("m7_best_model_name")

    if best_name in models:
        return best_name, models[best_name]

    return None, None


def _get_feature_columns():
    split = _get_split()

    if split is None:
        return []

    X_train = pd.DataFrame(split["X_train"])

    return list(X_train.columns)


def _get_target_name():
    split = _get_split()

    if split is None:
        return "Target"

    target = st.session_state.get("target")

    if target:
        return str(target)

    return "Target"


def _get_classes(model):
    """Mengambil urutan kelas dari model."""
    try:
        estimator = model

        if hasattr(model, "named_steps"):
            estimator = model.named_steps.get(
                "model",
                model,
            )

        classes = getattr(estimator, "classes_", None)

        if classes is not None:
            return list(classes)

    except Exception:
        pass

    return []


def _predict(model, data):
    """Prediksi kelas dan probabilitas jika tersedia."""
    data = pd.DataFrame(data)

    predictions = np.asarray(model.predict(data))

    probabilities = None
    classes = _get_classes(model)

    if hasattr(model, "predict_proba"):
        try:
            probabilities = np.asarray(
                model.predict_proba(data)
            )
        except Exception:
            probabilities = None

    return predictions, probabilities, classes


def _prepare_input(data, features):
    """Menyamakan struktur data baru dengan fitur training."""
    data = pd.DataFrame(data).copy()

    missing = [
        column for column in features
        if column not in data.columns
    ]

    extra = [
        column for column in data.columns
        if column not in features
    ]

    if missing:
        raise ValueError(
            "Kolom berikut belum tersedia: "
            + ", ".join(map(str, missing))
        )

    data = data[features].copy()

    return data, extra


# =========================================================
# 2. PEMILIHAN MODEL
# =========================================================

def _model_selection():
    section(
        "PEMILIHAN MODEL",
        "Pilih model hasil evaluasi Modul 07 yang akan digunakan",
    )

    models = _get_models()

    if not models:
        note(
            "Belum ada hasil evaluasi model. "
            "Selesaikan pelatihan di Modul 06 dan evaluasi di Modul 07.",
            "warning",
        )
        return None, None

    best_name, best_model = _get_selected_model()

    options = list(models.keys())

    default_index = (
        options.index(best_name)
        if best_name in options
        else 0
    )

    selected = st.selectbox(
        "Pilih model yang akan digunakan",
        options,
        index=default_index,
        key="m8_selected_model",
    )

    model = models[selected]

    if selected == best_name:
        note(
            f"{selected} merupakan model terbaik berdasarkan "
            "metrik yang dipilih di Modul 07.",
            "success",
        )
    else:
        note(
            "Kamu sedang menggunakan model alternatif, "
            "bukan model terbaik berdasarkan pilihan Modul 07.",
            "info",
        )

    evaluations = _get_evaluations()
    result = evaluations.get(selected, {})

    st.write("**Informasi performa model**")

    kpi_row([
        ("Accuracy", _fmt_metric(result.get("accuracy")), "Data pengujian", "target", ""),
        ("Precision", _fmt_metric(result.get("precision")), "Rata-rata macro", "rows", ""),
        ("Recall", _fmt_metric(result.get("recall")), "Rata-rata macro", "cols", ""),
        ("F1-Score", _fmt_metric(result.get("f1")), "Rata-rata macro", "db", ""),
    ])

    st.caption(
        "Model yang dipilih sudah mencakup pipeline preprocessing "
        "yang digunakan saat pelatihan."
    )

    return selected, model


# =========================================================
# 3. PREDIKSI MANUAL
# =========================================================

def _manual_prediction(model, features, X_train):
    section(
        "PREDIKSI DATA BARU SECARA MANUAL",
        "Masukkan nilai setiap fitur untuk menghasilkan prediksi",
    )

    X_train = pd.DataFrame(X_train)

    with st.form("m8_manual_prediction_form"):
        values = {}

        columns = st.columns(2)

        for i, feature in enumerate(features):
            series = X_train[feature]
            col = columns[i % 2]

            with col:
                if (
                    pd.api.types.is_numeric_dtype(series)
                    and not pd.api.types.is_bool_dtype(series)
                ):
                    numeric = pd.to_numeric(
                        series,
                        errors="coerce",
                    ).dropna()

                    default = (
                        float(numeric.median())
                        if not numeric.empty
                        else 0.0
                    )

                    values[feature] = st.number_input(
                        str(feature),
                        value=default,
                        key=f"m8_manual_{i}",
                    )

                else:
                    categories = [
                        str(x)
                        for x in series.dropna().unique()
                    ]

                    if not categories:
                        categories = ["Tidak diketahui"]

                    values[feature] = st.selectbox(
                        str(feature),
                        categories,
                        key=f"m8_manual_{i}",
                    )

        submitted = st.form_submit_button(
            "Prediksi Data",
            use_container_width=True,
        )

    if submitted:
        try:
            input_df = pd.DataFrame([values], columns=features)

            predictions, probabilities, classes = _predict(
                model,
                input_df,
            )

            st.session_state["m8_manual_result"] = {
                "input": input_df,
                "prediction": predictions,
                "probabilities": probabilities,
                "classes": classes,
            }

        except Exception as exc:
            note(f"Prediksi gagal: {exc}", "error")

    result = st.session_state.get("m8_manual_result")

    if result is None:
        return

    st.write("**Hasil prediksi**")

    prediction = result["prediction"][0]

    note(
        f"Hasil klasifikasi: {prediction}",
        "success",
    )

    if result["probabilities"] is not None:
        probabilities = result["probabilities"][0]
        classes = result["classes"]

        if len(classes) == len(probabilities):
            probability_df = pd.DataFrame({
                "Kelas": classes,
                "Probabilitas": probabilities,
            })

            probability_df["Persentase"] = (
                probability_df["Probabilitas"] * 100
            )

            display = probability_df.copy()
            display["Persentase"] = display["Persentase"].map(
                lambda v: f"{v:.2f}%"
            )

            _show_table(display, digits=4)

            fig = px.bar(
                probability_df.assign(
                    Kelas=probability_df["Kelas"].astype(str)
                ),
                x="Kelas",
                y="Persentase",
                text=probability_df["Persentase"].round(2),
                color_discrete_sequence=[GOLD],
            )
            fig.update_traces(
                texttemplate="%{text}%",
                textposition="outside",
                cliponaxis=False,
            )
            fig.update_yaxes(range=[0, 110], title="Probabilitas (%)")
            _plot(
                fig,
                "Probabilitas Prediksi",
                "m8_manual_prob_plot",
            )

    st.write("**Data input**")

    _show_table(result["input"])


# =========================================================
# 4. PREDIKSI MASSAL
# =========================================================

def _read_uploaded_file(uploaded):
    filename = uploaded.name.lower()

    if filename.endswith(".csv"):
        try:
            return pd.read_csv(uploaded)
        except UnicodeDecodeError:
            uploaded.seek(0)
            return pd.read_csv(
                uploaded,
                encoding="latin-1",
            )

    if filename.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded)

    raise ValueError(
        "Format file harus CSV, XLSX, atau XLS."
    )


def _batch_prediction(model, features):
    section(
        "PREDIKSI MASSAL",
        "Unggah dataset baru untuk memprediksi banyak data sekaligus",
    )

    uploaded = st.file_uploader(
        "Upload dataset prediksi",
        type=["csv", "xlsx", "xls"],
        key="m8_batch_upload",
    )

    if uploaded is None:
        return

    try:
        input_df = _read_uploaded_file(uploaded)

        st.write("**Preview dataset**")

        _show_table(input_df, max_rows=10)

        prepared, extra = _prepare_input(
            input_df,
            features,
        )

        if extra:
            note(
                "Kolom tambahan yang tidak digunakan model: "
                + ", ".join(map(str, extra)),
                "info",
            )

        st.caption(
            f"Jumlah data: **{len(prepared):,}** baris"
        )

        if st.button(
            "Jalankan Prediksi Massal",
            type="primary",
            use_container_width=True,
            key="m8_run_batch",
        ):
            predictions, probabilities, classes = _predict(
                model,
                prepared,
            )

            output = input_df.copy()

            target_name = _get_target_name()

            output[f"Prediksi_{target_name}"] = predictions

            if probabilities is not None:
                for i, class_name in enumerate(classes):
                    if i < probabilities.shape[1]:
                        output[
                            f"Probabilitas_{class_name}"
                        ] = probabilities[:, i]

            st.session_state["m8_batch_result"] = output
            st.session_state["m8_batch_model"] = (
                st.session_state.get("m8_selected_model")
            )

            note(
                f"Prediksi berhasil untuk {len(output):,} data.",
                "success",
            )

    except Exception as exc:
        note(f"Dataset tidak dapat diproses: {exc}", "error")

    output = st.session_state.get("m8_batch_result")

    if isinstance(output, pd.DataFrame):
        st.write("**Hasil prediksi massal**")

        _show_table(output, max_rows=500)

        st.download_button(
            "Download hasil prediksi CSV",
            output.to_csv(index=False).encode("utf-8-sig"),
            file_name="hasil_prediksi_massal.csv",
            mime="text/csv",
            key="m8_download_batch",
            use_container_width=True,
        )


# =========================================================
# 5. ANALISIS DISTRIBUSI PREDIKSI
# =========================================================

def _prediction_analysis():
    section(
        "ANALISIS DISTRIBUSI HASIL PREDIKSI",
        "Sebaran kelas hasil prediksi massal",
    )

    output = st.session_state.get("m8_batch_result")

    if not isinstance(output, pd.DataFrame):
        note(
            "Jalankan prediksi massal terlebih dahulu "
            "untuk melihat distribusi hasil klasifikasi.",
            "info",
        )
        return

    target_name = _get_target_name()
    column = f"Prediksi_{target_name}"

    if column not in output.columns:
        note("Kolom hasil prediksi tidak ditemukan.", "warning")
        return

    distribution = (
        output[column]
        .value_counts()
        .rename_axis("Kelas")
        .reset_index(name="Jumlah")
    )

    distribution["Persentase"] = (
        distribution["Jumlah"] / len(output) * 100
    )

    left, right = st.columns([1, 1])

    with left:
        display = distribution.copy()
        display["Persentase"] = display["Persentase"].map(
            lambda v: f"{v:.2f}%"
        )
        _show_table(display)

    with right:
        fig = px.bar(
            distribution.assign(
                Kelas=distribution["Kelas"].astype(str)
            ),
            x="Kelas",
            y="Jumlah",
            text="Jumlah",
            color_discrete_sequence=[GOLD],
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_xaxes(type="category")
        _plot(
            fig,
            "Distribusi Hasil Klasifikasi",
            "m8_distribution_plot",
        )

    st.write("**Pemeriksaan label aktual (opsional)**")

    actual_column = st.selectbox(
        "Pilih kolom label aktual jika tersedia",
        ["Tidak tersedia"] + list(output.columns),
        key="m8_actual_column",
    )

    if actual_column != "Tidak tersedia" and actual_column != column:
        comparison = output[
            [actual_column, column]
        ].dropna()

        if len(comparison):
            correct = (
                comparison[actual_column].astype(str)
                == comparison[column].astype(str)
            ).sum()

            accuracy = correct / len(comparison)

            kpi_row([
                (
                    "Kesesuaian Prediksi",
                    f"{accuracy:.2%}",
                    "Dibanding label aktual",
                    "target",
                    "",
                ),
            ])

            st.caption(
                "Angka ini merupakan perbandingan pada data yang "
                "memiliki label aktual, bukan pengganti evaluasi "
                "resmi pada Modul 07."
            )


# =========================================================
# 6. FEATURE IMPORTANCE
# =========================================================

def _get_estimator(model):
    if hasattr(model, "named_steps"):
        return model.named_steps.get("model", model)

    return model


def _feature_importance(model, features):
    section(
        "FEATURE IMPORTANCE",
        "Fitur yang paling berpengaruh terhadap hasil prediksi",
    )

    estimator = _get_estimator(model)

    importance = None
    importance_name = None

    if hasattr(estimator, "feature_importances_"):
        importance = np.asarray(
            estimator.feature_importances_
        )
        importance_name = "Feature Importance"

    elif hasattr(estimator, "coef_"):
        coefficients = np.asarray(estimator.coef_)

        if coefficients.ndim == 1:
            importance = np.abs(coefficients)
        else:
            importance = np.mean(
                np.abs(coefficients),
                axis=0,
            )

        importance_name = "Absolute Coefficient"

    if importance is None:
        note(
            "Model ini tidak menyediakan feature importance "
            "atau koefisien yang dapat divisualisasikan secara langsung.",
            "info",
        )
        return

    if len(importance) != len(features):
        note(
            "Jumlah fitur hasil model berbeda dari jumlah fitur awal. "
            "Visualisasi langsung belum dapat dipastikan sesuai.",
            "warning",
        )
        return

    frame = pd.DataFrame({
        "Fitur": features,
        "Nilai": importance,
    }).sort_values(
        "Nilai",
        ascending=False,
    )

    st.caption(
        f"Jenis interpretasi: **{importance_name}**. "
        "Nilai absolut digunakan untuk koefisien model."
    )

    _show_table(frame, digits=6)

    display = frame.head(20).sort_values(
        "Nilai",
        ascending=True,
    )

    fig = px.bar(
        display.assign(Fitur=display["Fitur"].astype(str)),
        x="Nilai",
        y="Fitur",
        orientation="h",
        text=display["Nilai"].round(4),
        color_discrete_sequence=[GOLD],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(title="Nilai kepentingan")
    fig.update_layout(yaxis_title="")
    _plot(
        fig,
        importance_name,
        "m8_importance_plot",
        height=max(380, 28 * len(display) + 120),
    )

    st.download_button(
        "Download Feature Importance CSV",
        frame.to_csv(index=False).encode("utf-8-sig"),
        file_name="feature_importance.csv",
        mime="text/csv",
        key="m8_download_importance",
    )


# =========================================================
# 7. SHAP OPSIONAL
# =========================================================

def _shap_analysis(model, X_train, input_data=None):
    section(
        "SHAP INTERPRETATION",
        "Kontribusi setiap fitur terhadap prediksi (opsional)",
    )

    try:
        shap = importlib.import_module("shap")
    except Exception:
        note(
            "Library SHAP belum tersedia. "
            "Feature Importance tetap dapat digunakan jika model mendukungnya.",
            "info",
        )
        return

    st.caption(
        "SHAP bersifat opsional dan dapat memerlukan waktu komputasi "
        "lebih lama, terutama pada dataset besar."
    )

    X_train = pd.DataFrame(X_train)

    background = X_train.head(50).copy()

    if input_data is None:
        explanation_data = X_train.head(20).copy()
    else:
        explanation_data = pd.DataFrame(input_data).copy()

    if st.button(
        "Jalankan SHAP Explanation",
        key="m8_run_shap",
        use_container_width=True,
    ):
        try:
            with st.spinner("Menghitung SHAP values..."):
                explainer = shap.Explainer(
                    model.predict,
                    background,
                )

                shap_values = explainer(
                    explanation_data,
                )

            st.session_state["m8_shap_values"] = shap_values
            st.session_state["m8_shap_features"] = (
                explanation_data
            )

            note("SHAP berhasil dihitung.", "success")

        except Exception as exc:
            note(
                "SHAP tidak kompatibel dengan model atau data ini: "
                + str(exc),
                "warning",
            )

    shap_values = st.session_state.get(
        "m8_shap_values"
    )

    shap_features = st.session_state.get(
        "m8_shap_features"
    )

    if shap_values is not None:
        try:
            fig = plt.figure(figsize=(9, 5))

            shap.plots.bar(
                shap_values,
                show=False,
            )

            fig = plt.gcf()
            _dark_axes(fig)

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

            if shap_features is not None:
                st.write("**Data yang dijelaskan**")

                _show_table(shap_features)

        except Exception as exc:
            note(
                f"Visualisasi SHAP tidak dapat ditampilkan: {exc}",
                "warning",
            )


# =========================================================
# 8. WHAT-IF ANALYSIS
# =========================================================

def _what_if_analysis(model, features, X_train):
    section(
        "WHAT-IF ANALYSIS",
        "Ubah nilai fitur untuk melihat perubahan hasil prediksi",
    )

    st.caption(
        "Ubah nilai fitur untuk melihat perubahan hasil prediksi "
        "dibandingkan kondisi awal."
    )

    X_train = pd.DataFrame(X_train)

    with st.form("m8_what_if_form"):
        values = {}

        columns = st.columns(2)

        for i, feature in enumerate(features):
            series = X_train[feature]
            col = columns[i % 2]

            with col:
                if (
                    pd.api.types.is_numeric_dtype(series)
                    and not pd.api.types.is_bool_dtype(series)
                ):
                    numeric = pd.to_numeric(
                        series,
                        errors="coerce",
                    ).dropna()

                    default = (
                        float(numeric.median())
                        if not numeric.empty
                        else 0.0
                    )

                    values[feature] = st.number_input(
                        str(feature),
                        value=default,
                        key=f"m8_whatif_{i}",
                    )

                else:
                    categories = [
                        str(x)
                        for x in series.dropna().unique()
                    ]

                    if not categories:
                        categories = ["Tidak diketahui"]

                    values[feature] = st.selectbox(
                        str(feature),
                        categories,
                        key=f"m8_whatif_cat_{i}",
                    )

        submitted = st.form_submit_button(
            "Bandingkan Prediksi",
            use_container_width=True,
        )

    if submitted:
        try:
            input_df = pd.DataFrame(
                [values],
                columns=features,
            )

            prediction, probability, classes = _predict(
                model,
                input_df,
            )

            st.session_state["m8_whatif_result"] = {
                "input": input_df,
                "prediction": prediction,
                "probabilities": probability,
                "classes": classes,
            }

        except Exception as exc:
            note(f"What-If Analysis gagal: {exc}", "error")

    result = st.session_state.get(
        "m8_whatif_result"
    )

    if result is None:
        return

    prediction = result["prediction"][0]

    st.write("**Hasil simulasi**")

    note(
        f"Prediksi setelah perubahan: {prediction}",
        "success",
    )

    manual = st.session_state.get("m8_manual_result")

    if manual is not None:
        before = manual["prediction"][0]

        kpi_row([
            ("Prediksi Sebelum", str(before), "Hasil prediksi manual", "rows", ""),
            ("Prediksi Sesudah", str(prediction), "Hasil simulasi", "target", ""),
        ])

        if before == prediction:
            note(
                "Perubahan nilai fitur belum mengubah kelas prediksi.",
                "info",
            )
        else:
            note(
                "Perubahan nilai fitur menghasilkan kelas prediksi berbeda.",
                "success",
            )

    if result["probabilities"] is not None:
        probabilities = result["probabilities"][0]
        classes = result["classes"]

        probability_df = pd.DataFrame({
            "Kelas": classes,
            "Probabilitas (%)": probabilities * 100,
        })

        display = probability_df.copy()
        display["Probabilitas (%)"] = display["Probabilitas (%)"].map(
            lambda v: f"{v:.2f}%"
        )

        _show_table(display)

        fig = px.bar(
            probability_df.assign(
                Kelas=probability_df["Kelas"].astype(str)
            ),
            x="Kelas",
            y="Probabilitas (%)",
            text=probability_df["Probabilitas (%)"].round(2),
            color_discrete_sequence=[GOLD],
        )
        fig.update_traces(
            texttemplate="%{text}%",
            textposition="outside",
            cliponaxis=False,
        )
        fig.update_yaxes(range=[0, 110])
        _plot(
            fig,
            "Probabilitas Hasil Simulasi",
            "m8_whatif_prob_plot",
        )

    st.write("**Nilai fitur simulasi**")

    _show_table(result["input"])


# =========================================================
# 9. INSIGHT DAN LAPORAN
# =========================================================

def _insights_and_report(model_name):
    section(
        "INSIGHT DAN LAPORAN",
        "Ringkasan performa, kesimpulan otomatis, dan laporan akhir",
    )

    evaluations = _get_evaluations()
    result = evaluations.get(model_name, {})

    if not result:
        note("Informasi evaluasi model belum tersedia.", "info")
        return

    accuracy = result.get("accuracy", np.nan)
    precision = result.get("precision", np.nan)
    recall = result.get("recall", np.nan)
    f1 = result.get("f1", np.nan)
    auc = result.get("roc_auc", np.nan)

    st.write("**Ringkasan performa model**")

    metrics = {
        "Accuracy": accuracy,
        "Precision Macro": precision,
        "Recall Macro": recall,
        "F1-Score Macro": f1,
        "ROC-AUC": auc,
    }

    summary_rows = []

    for name, value in metrics.items():
        if value is None or not np.isfinite(value):
            continue

        if value >= 0.85:
            description = "Relatif tinggi."
            level = "ok"
        elif value >= 0.70:
            description = "Cukup baik."
            level = "warn"
        else:
            description = "Perlu diperhatikan dan ditingkatkan."
            level = "bad"

        summary_rows.append({
            "Metrik": name,
            "Nilai": float(value),
            "Status": level,
            "Keterangan": description,
        })

    if summary_rows:
        _show_table(
            pd.DataFrame(summary_rows),
            badge_cols=("Status",),
            digits=4,
        )

    st.write("**Kesimpulan otomatis**")

    if np.isfinite(f1):
        if f1 >= 0.85:
            conclusion = (
                "Model menunjukkan performa F1-Score yang relatif tinggi "
                "pada data pengujian."
            )
        elif f1 >= 0.70:
            conclusion = (
                "Model memiliki performa yang cukup baik, "
                "tetapi masih memiliki ruang untuk perbaikan."
            )
        else:
            conclusion = (
                "Model masih perlu ditingkatkan. "
                "Periksa distribusi kelas, fitur, dan konfigurasi model."
            )
    else:
        conclusion = (
            "F1-Score belum tersedia sehingga kesimpulan performa "
            "belum dapat dibuat."
        )

    note(conclusion, "info")

    st.write("**Rekomendasi**")

    _show_table(
        pd.DataFrame({
            "Rekomendasi": [
                "Periksa kelas yang memiliki nilai Recall rendah.",
                "Periksa False Positive dan False Negative pada Modul 07.",
                "Pertimbangkan evaluasi ulang fitur dan strategi "
                "penanganan class imbalance jika diperlukan.",
                "Gunakan data baru yang relevan dan tervalidasi "
                "sebelum menerapkan model pada penggunaan nyata.",
            ]
        }),
        wrap=True,
    )

    batch = st.session_state.get("m8_batch_result")

    report = {
        "nama_modul": NAME,
        "waktu_laporan": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "model": model_name,
        "metrik_evaluasi": {
            key: (
                float(value)
                if value is not None and np.isfinite(value)
                else None
            )
            for key, value in metrics.items()
        },
        "kesimpulan": conclusion,
        "rekomendasi": [
            "Periksa kelas dengan Recall rendah.",
            "Periksa kesalahan prediksi.",
            "Evaluasi kembali fitur dan class imbalance.",
            "Validasi data baru sebelum penerapan model.",
        ],
        "jumlah_prediksi_massal": (
            len(batch)
            if isinstance(batch, pd.DataFrame)
            else 0
        ),
    }

    st.download_button(
        "Download Laporan Akhir JSON",
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
        ).encode("utf-8"),
        file_name="laporan_akhir_klasifikasi.json",
        mime="application/json",
        key="m8_download_report",
        use_container_width=True,
    )


# =========================================================
# 10. HALAMAN UTAMA
# =========================================================

def render():
    # CSS tampilan khusus Modul 08 (hanya visual)
    st.markdown(MODULE_CSS, unsafe_allow_html=True)

    page_header(
        "MODUL 08",
        "Prediction & Insights",
        "Menggunakan model terbaik untuk memprediksi data baru, "
        "melakukan simulasi, dan menghasilkan insight.",
        "cols",
    )

    split = _get_split()

    if split is None:
        note(
            "Data train-test belum tersedia. "
            "Selesaikan Modul 05 terlebih dahulu.",
            "warning",
        )
        module_nav(NAME)
        return

    model_name, model = _model_selection()

    if model is None:
        module_nav(NAME)
        return

    X_train = pd.DataFrame(split["X_train"])
    features = list(X_train.columns)

    if not features:
        note("Daftar fitur training tidak ditemukan.", "error")
        module_nav(NAME)
        return

    st.divider()

    tabs = st.tabs([
        "Prediksi Manual",
        "Prediksi Massal",
        "Analisis Hasil",
        "Interpretasi Model",
        "What-If Analysis",
        "Insight & Laporan",
    ])

    with tabs[0]:
        _manual_prediction(
            model,
            features,
            X_train,
        )

    with tabs[1]:
        _batch_prediction(
            model,
            features,
        )

    with tabs[2]:
        _prediction_analysis()

    with tabs[3]:
        _feature_importance(
            model,
            features,
        )

        st.divider()

        manual = st.session_state.get(
            "m8_manual_result"
        )

        input_data = (
            manual["input"]
            if manual is not None
            else None
        )

        _shap_analysis(
            model,
            X_train,
            input_data,
        )

    with tabs[4]:
        _what_if_analysis(
            model,
            features,
            X_train,
        )

    with tabs[5]:
        _insights_and_report(model_name)

    module_nav(NAME)


def render_page():
    """Alias untuk pola pemanggilan modul yang menggunakan render_page()."""
    render()
