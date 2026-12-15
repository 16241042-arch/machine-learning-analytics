"""Modul 07 - Model Evaluation & Comparison.

Mengevaluasi dan membandingkan model klasifikasi dari Modul 06.
Evaluasi akhir menggunakan X_test/y_test.
Cross-validation dan learning curve hanya menggunakan X_train/y_train.

Catatan: logika modul tidak diubah. Perubahan hanya pada tampilan
(tabel, grafik, notifikasi, KPI) agar sama dengan tema Dark Gold Modul 06.
"""

from __future__ import annotations

from io import BytesIO
from datetime import datetime
import html
import json
import hashlib
import warnings

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from sklearn.base import clone
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_auc_score,
    roc_curve,
    precision_recall_curve,
    average_precision_score,
)
from sklearn.preprocessing import label_binarize, LabelEncoder
from sklearn.model_selection import cross_val_score, learning_curve

from .common import page_header, section, note, kpi_row, module_nav


NAME = "Model Evaluation & Comparison"

GOLD = "#D4AF37"
PALETTE = [
    "#D4AF37", "#8C8C8C", "#4ADE80", "#60A5FA",
    "#F472B6", "#FB923C", "#A78BFA", "#2DD4BF",
]


# =========================================================
# CSS TAMPILAN MODUL 07 (hanya visual, tidak mengubah logika)
# =========================================================

MODULE_CSS = """
<style>
/* ---------- TABEL HASIL (Dark Gold, sama dengan modul 1-6) ---------- */
.m7-table-wrap{
  width:100%; max-height:440px; overflow:auto;
  border:1px solid rgba(212,175,55,.25); border-radius:13px;
  background:#111113; margin:8px 0 14px;
  scrollbar-width:thin; scrollbar-color:#8C742C #171719;
}
.m7-table-wrap::-webkit-scrollbar{ height:8px; width:8px; }
.m7-table-wrap::-webkit-scrollbar-thumb{ background:rgba(212,175,55,.40); border-radius:8px; }
.m7-table-wrap table.m7-table{
  display:table !important; width:100% !important; min-width:max-content;
  margin:0 !important; border:0 !important;
  border-collapse:separate !important; border-spacing:0 !important; font-size:12px;
}
.m7-table-wrap table.m7-table tr{ border:0 !important; }
.m7-table-wrap table.m7-table th,
.m7-table-wrap table.m7-table td{
  border:0 !important; border-bottom:1px solid #292929 !important;
  max-width:none !important; text-overflow:clip !important;
}
.m7-table-wrap table.m7-table th{
  position:sticky; top:0; z-index:2; padding:13px 14px !important;
  text-align:left; white-space:nowrap; color:#E8D99A;
  font-weight:800; letter-spacing:.45px;
  background:#292316; border-bottom:1px solid #8C742C !important;
}
.m7-table-wrap table.m7-table td{
  padding:11px 14px !important; color:#E8E5DC; white-space:nowrap;
}
.m7-table-wrap table.m7-table.wrap td{
  white-space:normal; max-width:560px !important; line-height:1.55; vertical-align:top;
}
.m7-table-wrap table.m7-table th.num,
.m7-table-wrap table.m7-table td.num{ text-align:right; font-variant-numeric:tabular-nums; }
.m7-table-wrap table.m7-table td.idx{ color:#E8D99A; font-weight:700; }
.m7-table-wrap table.m7-table tbody tr:nth-child(even) td{ background:#171719; }
.m7-table-wrap table.m7-table tbody tr:nth-child(odd) td{ background:#101012; }
.m7-table-wrap table.m7-table tbody tr{ transition:background .15s; }
.m7-table-wrap table.m7-table tbody tr:hover td{ background:rgba(212,175,55,.09); }
.m7-table-wrap table.m7-table tbody tr:last-child td{ border-bottom:0 !important; }

/* ---------- LENCANA STATUS ---------- */
.m7-b{
  display:inline-block; padding:3px 11px; border-radius:30px;
  font-size:10.5px; font-weight:800; letter-spacing:.4px; white-space:nowrap;
  border:1px solid transparent;
}
.m7-b.ok  { color:#4ADE80; background:rgba(74,222,128,.10); border-color:rgba(74,222,128,.35); }
.m7-b.bad { color:#F87171; background:rgba(248,113,113,.10); border-color:rgba(248,113,113,.35); }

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

/* ---------- KARTU, EXPANDER, KODE, JSON ---------- */
[data-testid="stExpander"]{
  border:1px solid rgba(212,175,55,.25) !important; border-radius:14px !important;
  background:#111113;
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


_BADGES = {"Benar": "ok", "Salah": "bad"}


def _show_table(
    data,
    index=False,
    max_rows=None,
    wrap=False,
    digits=4,
    badge_cols=(),
    max_height=None,
):
    """Tabel Dark Gold, tampilannya sama dengan tabel di modul 1-6."""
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
                    f'<td><span class="m7-b {badge}">{clean(text)}</span></td>'
                )
            else:
                css = ' class="num"' if (is_num or value_is_num) else ""
                cells.append(f"<td{css}>{clean(text)}</td>")

        rows.append("<tr>" + "".join(cells) + "</tr>")

    table_class = "m7-table wrap" if wrap else "m7-table"
    wrap_style = (
        f' style="max-height:{int(max_height)}px"' if max_height else ""
    )

    # Satu baris tanpa indentasi agar tidak dibaca sebagai code block.
    st.markdown(
        f'<div class="m7-table-wrap"{wrap_style}>'
        f'<table class="{table_class}">'
        f'<thead><tr>{"".join(head)}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody>'
        "</table></div>",
        unsafe_allow_html=True,
    )


def _style(fig, title, height=430):
    """Gaya grafik Plotly yang sama dengan modul 4, 5 dan 6."""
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


# =========================================================
# 1. DATA DAN VALIDASI
# =========================================================

def _get_split():
    """Mengambil data hasil pembagian dari Modul 05."""
    split = st.session_state.get("m5_split_result")

    if not isinstance(split, dict):
        split = st.session_state.get("split")

    if not isinstance(split, dict):
        return None

    required = ["X_train", "X_test", "y_train", "y_test"]

    if not all(key in split for key in required):
        return None

    return split


def _get_models():
    """Mengambil seluruh model hasil pelatihan Modul 06."""
    models = st.session_state.get("m6_model_results", {})

    if isinstance(models, dict):
        output = {}

        for name, item in models.items():
            if isinstance(item, dict):
                estimator = item.get("model")
                if estimator is None:
                    estimator = item.get("estimator")
            else:
                estimator = item

            if estimator is not None and hasattr(estimator, "predict"):
                output[str(name)] = {
                    "model": estimator,
                    "stage": (
                        item.get("stage", "Trained")
                        if isinstance(item, dict)
                        else "Trained"
                    ),
                }

        return output

    return {}


def _dataset_signature(split, models):
    """Mendeteksi perubahan dataset atau model."""
    try:
        x = split["X_test"]
        y = pd.Series(split["y_test"])

        payload = {
            "rows": len(x),
            "columns": list(x.columns) if hasattr(x, "columns") else [],
            "target_count": len(y),
            "target_values": sorted(
                [str(v) for v in y.dropna().unique()]
            ),
            "models": sorted(models.keys()),
        }

        raw = json.dumps(payload, sort_keys=True, default=str)
        return hashlib.md5(raw.encode()).hexdigest()

    except Exception:
        return str(datetime.now().timestamp())


def _clean_data(X, y):
    """Menyamakan indeks dan menghapus target kosong."""
    X = pd.DataFrame(X).copy()
    y = pd.Series(y).copy()

    if len(X) != len(y):
        raise ValueError(
            "Jumlah baris fitur dan target tidak sama."
        )

    valid = y.notna()

    X = X.loc[valid].copy()
    y = y.loc[valid].copy()

    return X, y


def _predict_scores(model, X):
    """Mengambil probabilitas atau decision score."""
    if hasattr(model, "predict_proba"):
        try:
            scores = np.asarray(model.predict_proba(X))
            if scores.ndim == 2:
                return scores, "probability"
        except Exception:
            pass

    if hasattr(model, "decision_function"):
        try:
            scores = np.asarray(model.decision_function(X))

            if scores.ndim == 1:
                scores = np.column_stack([-scores, scores])

            if scores.ndim == 2:
                return scores, "decision"
        except Exception:
            pass

    return None, None


def _specificity(y_true, y_pred, labels):
    """Specificity binary atau rata-rata multiclass."""
    cm = confusion_matrix(y_true, y_pred, labels=labels)

    values = []

    for i in range(len(labels)):
        tp = cm[i, i]
        fn = cm[i, :].sum() - tp
        fp = cm[:, i].sum() - tp
        tn = cm.sum() - tp - fn - fp

        denominator = tn + fp
        value = tn / denominator if denominator else np.nan
        values.append(value)

    return float(np.nanmean(values)), values


def _calculate_auc(y_true, scores, classes):
    """ROC-AUC untuk binary dan multiclass."""
    if scores is None:
        return np.nan

    try:
        if len(classes) == 2:
            if scores.ndim == 2:
                return float(
                    roc_auc_score(y_true, scores[:, 1])
                )

            return float(roc_auc_score(y_true, scores))

        encoded = label_binarize(
            y_true,
            classes=classes
        )

        if scores.ndim != 2 or scores.shape[1] != len(classes):
            return np.nan

        return float(
            roc_auc_score(
                encoded,
                scores,
                average="weighted",
                multi_class="ovr",
            )
        )

    except Exception:
        return np.nan


def _evaluate_model(name, model, X_train, X_test, y_train, y_test):
    """Menghitung seluruh metrik evaluasi satu model."""
    predictions = model.predict(X_test)

    labels = list(pd.unique(
        pd.concat([
            pd.Series(y_train),
            pd.Series(y_test)
        ], ignore_index=True)
    ))

    labels = sorted(labels, key=lambda x: str(x))

    accuracy = accuracy_score(y_test, predictions)

    precision_macro = precision_score(
        y_test, predictions,
        average="macro", zero_division=0
    )

    recall_macro = recall_score(
        y_test, predictions,
        average="macro", zero_division=0
    )

    f1_macro = f1_score(
        y_test, predictions,
        average="macro", zero_division=0
    )

    precision_weighted = precision_score(
        y_test, predictions,
        average="weighted", zero_division=0
    )

    recall_weighted = recall_score(
        y_test, predictions,
        average="weighted", zero_division=0
    )

    f1_weighted = f1_score(
        y_test, predictions,
        average="weighted", zero_division=0
    )

    precision_micro = precision_score(
        y_test, predictions,
        average="micro", zero_division=0
    )

    recall_micro = recall_score(
        y_test, predictions,
        average="micro", zero_division=0
    )

    f1_micro = f1_score(
        y_test, predictions,
        average="micro", zero_division=0
    )

    specificity, specificity_each = _specificity(
        y_test, predictions, labels
    )

    scores, score_type = _predict_scores(model, X_test)
    auc = _calculate_auc(y_test, scores, labels)

    report = classification_report(
        y_test,
        predictions,
        labels=labels,
        output_dict=True,
        zero_division=0,
    )

    report_text = classification_report(
        y_test,
        predictions,
        labels=labels,
        zero_division=0,
    )

    cm = confusion_matrix(
        y_test,
        predictions,
        labels=labels,
    )

    return {
        "name": name,
        "model": model,
        "predictions": np.asarray(predictions),
        "scores": scores,
        "score_type": score_type,
        "classes": labels,
        "accuracy": float(accuracy),
        "precision": float(precision_macro),
        "recall": float(recall_macro),
        "f1": float(f1_macro),
        "precision_weighted": float(precision_weighted),
        "recall_weighted": float(recall_weighted),
        "f1_weighted": float(f1_weighted),
        "precision_micro": float(precision_micro),
        "recall_micro": float(recall_micro),
        "f1_micro": float(f1_micro),
        "specificity": specificity,
        "specificity_each": specificity_each,
        "roc_auc": auc,
        "report": report,
        "report_text": report_text,
        "confusion_matrix": cm,
        "y_true": np.asarray(y_test),
    }


# =========================================================
# 2. MENJALANKAN EVALUASI
# =========================================================

def _run_evaluation():
    split = _get_split()
    models = _get_models()

    if split is None:
        note(
            "Data train-test belum tersedia. "
            "Selesaikan Data Splitting pada Modul 05 terlebih dahulu.",
            "error",
        )
        return

    if not models:
        note(
            "Belum ada model terlatih. "
            "Latih minimal satu model pada Modul 06 terlebih dahulu.",
            "error",
        )
        return

    try:
        X_train, y_train = _clean_data(
            split["X_train"], split["y_train"]
        )

        X_test, y_test = _clean_data(
            split["X_test"], split["y_test"]
        )

        results = {}
        errors = []

        progress = st.progress(0)
        status = st.empty()

        for i, (name, item) in enumerate(models.items()):
            status.write(f"Mengevaluasi: **{name}**")

            try:
                result = _evaluate_model(
                    name,
                    item["model"],
                    X_train,
                    X_test,
                    y_train,
                    y_test,
                )

                results[name] = result

            except Exception as exc:
                errors.append(f"{name}: {exc}")

            progress.progress((i + 1) / len(models))

        progress.empty()
        status.empty()

        if not results:
            note("Tidak ada model yang berhasil dievaluasi.", "error")

            for error in errors:
                note(error, "warning")

            return

        signature = _dataset_signature(split, models)

        st.session_state["m7_evaluation"] = results
        st.session_state["m7_eval_signature"] = signature
        st.session_state["m7_evaluation_time"] = (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        history = st.session_state.get("m7_history", [])
        history.append({
            "time": st.session_state["m7_evaluation_time"],
            "models": list(results.keys()),
            "count": len(results),
        })

        st.session_state["m7_history"] = history[-30:]

        note(
            f"Evaluasi selesai. {len(results)} model berhasil dievaluasi.",
            "success",
        )

        for error in errors:
            note(error, "warning")

    except Exception as exc:
        note(f"Evaluasi gagal: {exc}", "error")


# =========================================================
# 3. TABEL PERBANDINGAN
# =========================================================

def _comparison_frame(results):
    rows = []

    for name, result in results.items():
        rows.append({
            "Model": name,
            "Accuracy": result["accuracy"],
            "Precision": result["precision"],
            "Recall": result["recall"],
            "F1-Score": result["f1"],
            "Specificity": result["specificity"],
            "ROC-AUC": result["roc_auc"],
        })

    return pd.DataFrame(rows)


def _metric_overview(results):
    section(
        "PERBANDINGAN PERFORMA MODEL",
        "Bandingkan seluruh model berdasarkan data pengujian",
    )

    frame = _comparison_frame(results)

    metric_options = {
        "F1-Score": "f1",
        "Accuracy": "accuracy",
        "Precision": "precision",
        "Recall": "recall",
        "Specificity": "specificity",
        "ROC-AUC": "roc_auc",
    }

    selected_metric = st.selectbox(
        "Pilih metrik untuk menentukan model terbaik",
        list(metric_options.keys()),
        key="m7_best_metric",
    )

    metric_key = metric_options[selected_metric]

    valid = frame.dropna(subset=[selected_metric])

    if valid.empty:
        note(
            "Metrik tersebut belum tersedia untuk model yang dievaluasi.",
            "warning",
        )
        return

    ranked = valid.sort_values(
        selected_metric,
        ascending=False
    ).reset_index(drop=True)

    best_name = ranked.iloc[0]["Model"]

    st.session_state["m7_best_model_name"] = best_name
    st.session_state["m7_best_model"] = (
        results[best_name]["model"]
    )

    st.write("**Model terbaik berdasarkan metrik pilihan**")

    best = results[best_name]

    kpi_row([
        ("Model Terbaik", str(best_name), "Peringkat pertama", "target", ""),
        (selected_metric, f"{best[metric_key]:.4f}", "Nilai metrik pilihan", "rows", ""),
        ("Jumlah Model", f"{len(results):,}", "Model dievaluasi", "cols", ""),
    ])

    _show_table(ranked, digits=4)

    st.write("**Grafik perbandingan metrik**")

    chart_metric = st.selectbox(
        "Metrik grafik",
        list(metric_options.keys()),
        key="m7_chart_metric",
    )

    chart_data = ranked.sort_values(
        chart_metric,
        ascending=True
    )

    fig = px.bar(
        chart_data,
        x=chart_metric,
        y="Model",
        orientation="h",
        text=chart_data[chart_metric].round(4),
        color_discrete_sequence=[GOLD],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, 1], title=chart_metric)
    fig.update_layout(yaxis_title="")
    _plot(
        fig,
        f"Perbandingan {chart_metric}",
        "m7_chart_compare",
        height=max(380, 52 * len(chart_data) + 120),
    )

    st.download_button(
        "Download tabel perbandingan CSV",
        frame.to_csv(index=False).encode("utf-8-sig"),
        file_name="perbandingan_model.csv",
        mime="text/csv",
        key="m7_download_comparison",
        use_container_width=True,
    )


# =========================================================
# 4. CONFUSION MATRIX DAN CLASSIFICATION REPORT
# =========================================================

def _show_confusion_matrix(results):
    section(
        "CONFUSION MATRIX",
        "Distribusi prediksi benar dan salah per kelas",
    )

    selected = st.selectbox(
        "Pilih model",
        list(results.keys()),
        key="m7_cm_model",
    )

    result = results[selected]
    cm = result["confusion_matrix"]
    labels = result["classes"]

    label_text = [str(x) for x in labels]

    fig = go.Figure(go.Heatmap(
        z=cm,
        x=label_text,
        y=label_text,
        colorscale=[[0, "#16161A"], [1, GOLD]],
        showscale=True,
        hovertemplate="Aktual: %{y}<br>Prediksi: %{x}<br>Jumlah: %{z}<extra></extra>",
        colorbar=dict(tickfont=dict(color="#EAEAEA")),
    ))

    threshold = cm.max() / 2 if cm.size else 0

    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            fig.add_annotation(
                x=label_text[j],
                y=label_text[i],
                text=str(cm[i, j]),
                showarrow=False,
                font=dict(
                    size=14,
                    color=("#111113" if cm[i, j] > threshold else "#EAEAEA"),
                ),
            )

    fig.update_xaxes(title="Prediksi", type="category", showgrid=False)
    fig.update_yaxes(
        title="Aktual", type="category",
        autorange="reversed", showgrid=False,
    )
    _plot(
        fig,
        f"Confusion Matrix - {selected}",
        f"m7_cm_plot_{_slug(selected)}",
        height=max(430, 60 * len(labels) + 200),
    )

    cm_df = pd.DataFrame(
        cm,
        index=[f"Aktual: {x}" for x in labels],
        columns=[f"Prediksi: {x}" for x in labels],
    )

    _show_table(cm_df, index=True)

    st.download_button(
        "Download Confusion Matrix CSV",
        cm_df.to_csv().encode("utf-8-sig"),
        file_name=f"confusion_matrix_{selected}.csv",
        mime="text/csv",
        key="m7_download_cm",
    )

    st.divider()
    st.write("**Classification Report**")

    report_df = pd.DataFrame(result["report"]).T

    _show_table(report_df, index=True, digits=4)

    st.download_button(
        "Download Classification Report",
        report_df.to_csv().encode("utf-8-sig"),
        file_name=f"classification_report_{selected}.csv",
        mime="text/csv",
        key="m7_download_report",
    )


# =========================================================
# 5. ROC CURVE DAN PRECISION-RECALL CURVE
# =========================================================

def _show_roc_curve(results):
    section(
        "ROC CURVE",
        "Kemampuan model membedakan kelas pada berbagai ambang batas",
    )

    available = [
        name for name, result in results.items()
        if result["scores"] is not None
        and result["score_type"] is not None
    ]

    if not available:
        note(
            "Tidak ada model yang menyediakan probabilitas "
            "atau decision score untuk ROC Curve.",
            "info",
        )
        return

    selected = st.selectbox(
        "Model ROC",
        available,
        key="m7_roc_model",
    )

    result = results[selected]
    y_true = result["y_true"]
    scores = result["scores"]
    classes = result["classes"]

    fig = go.Figure()

    try:
        if len(classes) == 2:
            y_binary = (y_true == classes[1]).astype(int)

            fpr, tpr, _ = roc_curve(
                y_binary,
                scores[:, 1],
            )

            auc_value = result["roc_auc"]

            fig.add_trace(go.Scatter(
                x=fpr, y=tpr, mode="lines",
                name=f"ROC AUC = {auc_value:.4f}",
                line={"color": GOLD, "width": 3},
            ))

        else:
            y_binary = label_binarize(
                y_true,
                classes=classes,
            )

            for i, class_name in enumerate(classes):
                if len(np.unique(y_binary[:, i])) < 2:
                    continue

                fpr, tpr, _ = roc_curve(
                    y_binary[:, i],
                    scores[:, i],
                )

                fig.add_trace(go.Scatter(
                    x=fpr, y=tpr, mode="lines",
                    name=f"Kelas {class_name}",
                    line={"color": PALETTE[i % len(PALETTE)], "width": 2.5},
                ))

        fig.add_trace(go.Scatter(
            x=[0, 1], y=[0, 1], mode="lines",
            name="Baseline",
            line={"color": "#8C8C8C", "dash": "dash"},
        ))

        fig.update_layout(
            xaxis_title="False Positive Rate",
            yaxis_title="True Positive Rate",
        )

        _plot(
            fig,
            f"ROC Curve - {selected}",
            f"m7_roc_plot_{_slug(selected)}",
            height=480,
        )

    except Exception as exc:
        note(f"ROC Curve tidak dapat dibuat: {exc}", "warning")


def _show_precision_recall(results):
    section(
        "PRECISION-RECALL CURVE",
        "Keseimbangan precision dan recall pada berbagai ambang batas",
    )

    available = [
        name for name, result in results.items()
        if result["scores"] is not None
    ]

    if not available:
        note(
            "Precision-Recall Curve tidak tersedia "
            "karena model tidak menyediakan skor prediksi.",
            "info",
        )
        return

    selected = st.selectbox(
        "Model Precision-Recall",
        available,
        key="m7_pr_model",
    )

    result = results[selected]

    y_true = result["y_true"]
    scores = result["scores"]
    classes = result["classes"]

    fig = go.Figure()

    try:
        if len(classes) == 2:
            y_binary = (y_true == classes[1]).astype(int)

            precision, recall, _ = precision_recall_curve(
                y_binary,
                scores[:, 1],
            )

            ap = average_precision_score(
                y_binary,
                scores[:, 1],
            )

            fig.add_trace(go.Scatter(
                x=recall, y=precision, mode="lines",
                name=f"Average Precision = {ap:.4f}",
                line={"color": GOLD, "width": 3},
            ))

        else:
            y_binary = label_binarize(
                y_true,
                classes=classes,
            )

            for i, class_name in enumerate(classes):
                if len(np.unique(y_binary[:, i])) < 2:
                    continue

                precision, recall, _ = precision_recall_curve(
                    y_binary[:, i],
                    scores[:, i],
                )

                ap = average_precision_score(
                    y_binary[:, i],
                    scores[:, i],
                )

                fig.add_trace(go.Scatter(
                    x=recall, y=precision, mode="lines",
                    name=f"{class_name} (AP={ap:.3f})",
                    line={"color": PALETTE[i % len(PALETTE)], "width": 2.5},
                ))

        fig.update_layout(
            xaxis_title="Recall",
            yaxis_title="Precision",
        )

        _plot(
            fig,
            f"Precision-Recall Curve - {selected}",
            f"m7_pr_plot_{_slug(selected)}",
            height=480,
        )

    except Exception as exc:
        note(
            f"Precision-Recall Curve tidak dapat dibuat: {exc}",
            "warning",
        )


# =========================================================
# 6. ANALISIS KESALAHAN PREDIKSI
# =========================================================

def _show_error_analysis(results):
    section(
        "ANALISIS KESALAHAN PREDIKSI",
        "Rincian prediksi benar dan salah pada data pengujian",
    )

    selected = st.selectbox(
        "Pilih model untuk analisis kesalahan",
        list(results.keys()),
        key="m7_error_model",
    )

    result = results[selected]

    actual = result["y_true"]
    predicted = result["predictions"]

    error_df = pd.DataFrame({
        "Aktual": actual,
        "Prediksi": predicted,
    })

    error_df["Status"] = np.where(
        error_df["Aktual"] == error_df["Prediksi"],
        "Benar",
        "Salah",
    )

    total = len(error_df)
    correct = int((error_df["Status"] == "Benar").sum())
    incorrect = total - correct

    kpi_row([
        ("Total Data Test", f"{total:,}", "Sampel pengujian", "db", ""),
        ("Prediksi Benar", f"{correct:,}", "Sesuai kelas aktual", "target", ""),
        ("Prediksi Salah", f"{incorrect:,}", "Tidak sesuai kelas aktual", "rows", ""),
    ])

    st.write("**Ringkasan kesalahan per kelas**")

    labels = result["classes"]
    cm = result["confusion_matrix"]

    error_rows = []

    for i, label in enumerate(labels):
        tp = cm[i, i]
        fn = cm[i, :].sum() - tp
        fp = cm[:, i].sum() - tp
        tn = cm.sum() - tp - fn - fp

        error_rows.append({
            "Kelas": label,
            "True Positive": int(tp),
            "False Negative": int(fn),
            "False Positive": int(fp),
            "True Negative": int(tn),
        })

    error_summary = pd.DataFrame(error_rows)

    _show_table(error_summary)

    st.write("**Data dengan prediksi salah**")

    wrong = error_df[error_df["Status"] == "Salah"]

    st.caption(f"Jumlah kesalahan prediksi: **{len(wrong)}**")

    _show_table(
        wrong,
        max_rows=500,
        badge_cols=("Status",),
    )

    st.download_button(
        "Download analisis kesalahan CSV",
        wrong.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"analisis_kesalahan_{selected}.csv",
        mime="text/csv",
        key="m7_download_errors",
    )


# =========================================================
# 7. CROSS-VALIDATION DAN LEARNING CURVE
# =========================================================

def _show_cross_validation(results):
    section(
        "CROSS-VALIDATION",
        "Validasi silang model pada data training",
    )

    st.caption(
        "Cross-validation dijalankan hanya pada data training. "
        "Data test tidak digunakan dalam proses ini."
    )

    selected = st.selectbox(
        "Model untuk Cross-Validation",
        list(results.keys()),
        key="m7_cv_model",
    )

    split = _get_split()
    X_train, y_train = _clean_data(
        split["X_train"], split["y_train"]
    )

    cv_config = st.session_state.get("m5_cv_config", {})

    default_folds = int(cv_config.get("n_splits", 5))
    folds = st.number_input(
        "Jumlah fold",
        min_value=2,
        max_value=10,
        value=max(2, min(default_folds, 10)),
        step=1,
        key="m7_cv_folds",
    )

    scoring_options = {
        "F1 Macro": "f1_macro",
        "F1 Weighted": "f1_weighted",
        "Accuracy": "accuracy",
        "Precision Macro": "precision_macro",
        "Recall Macro": "recall_macro",
    }

    scoring_label = st.selectbox(
        "Scoring",
        list(scoring_options.keys()),
        key="m7_cv_scoring",
    )

    if st.button(
        "Jalankan Cross-Validation",
        key="m7_run_cv",
        use_container_width=True,
    ):
        try:
            model = results[selected]["model"]

            scores = cross_val_score(
                clone(model),
                X_train,
                y_train,
                cv=int(folds),
                scoring=scoring_options[scoring_label],
                n_jobs=1,
                error_score="raise",
            )

            cv_result = {
                "model": selected,
                "scoring": scoring_label,
                "scores": scores.tolist(),
                "mean": float(np.mean(scores)),
                "std": float(np.std(scores)),
            }

            all_cv = st.session_state.get(
                "m7_cv_results", {}
            )

            all_cv[selected] = cv_result
            st.session_state["m7_cv_results"] = all_cv

            note("Cross-validation selesai.", "success")

        except Exception as exc:
            note(f"Cross-validation gagal: {exc}", "error")

    cv_results = st.session_state.get("m7_cv_results", {})
    current = cv_results.get(selected)

    if current:
        kpi_row([
            ("Rata-rata CV", f"{current['mean']:.4f}", current["scoring"], "target", ""),
            ("Standar Deviasi", f"{current['std']:.4f}", "Variasi antar fold", "rows", ""),
        ])

        st.write("**Skor setiap fold**")

        fold_df = pd.DataFrame({
            "Fold": range(1, len(current["scores"]) + 1),
            "Skor": current["scores"],
        })

        _show_table(fold_df)

        fig = px.bar(
            fold_df, x="Fold", y="Skor",
            text=fold_df["Skor"].round(4),
            color_discrete_sequence=[GOLD],
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_xaxes(type="category")
        _plot(
            fig,
            f"Skor setiap fold - {selected}",
            f"m7_cv_plot_{_slug(selected)}",
        )


def _show_learning_curve(results):
    section(
        "LEARNING CURVE",
        "Perkembangan skor model terhadap jumlah data training",
    )

    selected = st.selectbox(
        "Model Learning Curve",
        list(results.keys()),
        key="m7_learning_model",
    )

    split = _get_split()

    X_train, y_train = _clean_data(
        split["X_train"], split["y_train"]
    )

    scoring = st.selectbox(
        "Metrik Learning Curve",
        ["accuracy", "f1_macro", "f1_weighted"],
        key="m7_learning_scoring",
    )

    if st.button(
        "Buat Learning Curve",
        key="m7_run_learning",
        use_container_width=True,
    ):
        try:
            model = clone(results[selected]["model"])

            cv = min(5, int(pd.Series(y_train).value_counts().min()))

            if cv < 2:
                note(
                    "Jumlah anggota kelas terlalu sedikit "
                    "untuk membuat Learning Curve.",
                    "warning",
                )
                return

            sizes, train_scores, valid_scores = learning_curve(
                model,
                X_train,
                y_train,
                train_sizes=np.linspace(0.2, 1.0, 5),
                cv=cv,
                scoring=scoring,
                n_jobs=1,
                shuffle=True,
                random_state=42,
            )

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=sizes,
                y=train_scores.mean(axis=1),
                mode="lines+markers",
                name="Training",
                line={"color": GOLD},
            ))

            fig.add_trace(go.Scatter(
                x=sizes,
                y=valid_scores.mean(axis=1),
                mode="lines+markers",
                name="Cross-validation",
                line={"color": "#8C8C8C"},
            ))

            fig.update_layout(
                xaxis_title="Jumlah Data Training",
                yaxis_title=scoring,
            )

            _plot(
                fig,
                f"Learning Curve - {selected}",
                "m7_learning_plot",
                height=480,
            )

        except Exception as exc:
            note(f"Learning Curve gagal dibuat: {exc}", "error")


# =========================================================
# 8. EKSPOR HASIL EVALUASI
# =========================================================

def _show_export(results):
    section(
        "EKSPOR HASIL EVALUASI",
        "Unduh metrik dan laporan evaluasi seluruh model",
    )

    comparison = _comparison_frame(results)

    st.download_button(
        "Download seluruh metrik evaluasi CSV",
        comparison.to_csv(index=False).encode("utf-8-sig"),
        file_name="hasil_evaluasi_model.csv",
        mime="text/csv",
        key="m7_export_metrics",
        use_container_width=True,
    )

    report_data = {}

    for name, result in results.items():
        report_data[name] = {
            "metrics": {
                "accuracy": result["accuracy"],
                "precision_macro": result["precision"],
                "recall_macro": result["recall"],
                "f1_macro": result["f1"],
                "specificity": result["specificity"],
                "roc_auc": (
                    result["roc_auc"]
                    if np.isfinite(result["roc_auc"])
                    else None
                ),
            },
            "classification_report": result["report"],
            "confusion_matrix": result[
                "confusion_matrix"
            ].tolist(),
            "classes": [
                str(x) for x in result["classes"]
            ],
        }

    json_data = json.dumps(
        report_data,
        indent=4,
        ensure_ascii=False,
        default=str,
    )

    st.download_button(
        "Download laporan evaluasi JSON",
        json_data.encode("utf-8"),
        file_name="laporan_evaluasi_model.json",
        mime="application/json",
        key="m7_export_json",
        use_container_width=True,
    )

    st.caption(
        "File JSON memuat metrik, classification report, "
        "confusion matrix, dan daftar kelas untuk setiap model."
    )


# =========================================================
# 9. HALAMAN UTAMA
# =========================================================

def render():
    # CSS tampilan khusus Modul 07 (hanya visual)
    st.markdown(MODULE_CSS, unsafe_allow_html=True)

    page_header(
        "MODUL 07",
        "Model Evaluation & Comparison",
        "Evaluasi dan perbandingan performa model klasifikasi "
        "berdasarkan data pengujian.",
        "cols",
    )

    split = _get_split()
    models = _get_models()

    if split is None:
        note(
            "Data train-test belum tersedia. "
            "Silakan selesaikan Modul 05 terlebih dahulu.",
            "warning",
        )
        module_nav(NAME)
        return

    if not models:
        note(
            "Belum ada model terlatih. "
            "Silakan latih model pada Modul 06 terlebih dahulu.",
            "warning",
        )
        module_nav(NAME)
        return

    signature = _dataset_signature(split, models)

    old_signature = st.session_state.get(
        "m7_eval_signature"
    )

    if old_signature and old_signature != signature:
        note(
            "Dataset atau daftar model berubah. "
            "Jalankan evaluasi ulang agar hasil tetap sesuai.",
            "warning",
        )

    section(
        "RINGKASAN EVALUASI",
        "Ketersediaan model dan data untuk evaluasi akhir",
    )

    kpi_row([
        ("Model Tersedia", f"{len(models):,}", "Hasil Modul 06", "cols", ""),
        ("Data Training", f"{len(split['X_train']):,}", "Sampel pelatihan", "db", ""),
        ("Data Testing", f"{len(split['X_test']):,}", "Sampel pengujian", "rows", ""),
    ])

    st.caption(
        "Data testing hanya digunakan untuk evaluasi akhir. "
        "Pelatihan dan tuning tetap dilakukan pada Modul 06."
    )

    if st.button(
        "Jalankan Evaluasi Semua Model",
        type="primary",
        use_container_width=True,
        key="m7_run_evaluation",
    ):
        _run_evaluation()

    results = st.session_state.get(
        "m7_evaluation", {}
    )

    if not results:
        note(
            "Klik tombol evaluasi untuk menghitung performa "
            "seluruh model yang sudah dilatih.",
            "info",
        )
        module_nav(NAME)
        return

    if old_signature and old_signature != signature:
        if st.session_state.get("m7_eval_signature") != signature:
            module_nav(NAME)
            return

    st.caption(
        "Waktu evaluasi: **"
        + st.session_state.get(
            "m7_evaluation_time", "-"
        )
        + "**"
    )

    tabs = st.tabs([
        "Perbandingan Model",
        "Confusion Matrix & Report",
        "ROC & Precision-Recall",
        "Analisis Kesalahan",
        "Cross-Validation",
        "Learning Curve",
        "Ekspor Hasil",
    ])

    with tabs[0]:
        _metric_overview(results)

    with tabs[1]:
        _show_confusion_matrix(results)

    with tabs[2]:
        _show_roc_curve(results)
        st.divider()
        _show_precision_recall(results)

    with tabs[3]:
        _show_error_analysis(results)

    with tabs[4]:
        _show_cross_validation(results)

    with tabs[5]:
        _show_learning_curve(results)

    with tabs[6]:
        _show_export(results)

    module_nav(NAME)


def render_page():
    """Alias untuk pola pemanggilan modul yang menggunakan render_page()."""
    render()
