"""Modul 04 - Modeling & Evaluation.
Melatih Decision Tree dan Random Forest menggunakan split dari Modul 03.
Seluruh preprocessing di-fit hanya pada data training untuk mencegah leakage.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, label_binarize
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, classification_report, confusion_matrix,
    roc_curve, auc,
)
import matplotlib.pyplot as plt
import plotly.graph_objects as go

from .common import page_header, section, note, kpi_row, module_nav

NAME = "Modeling & Evaluation"


def _get_split():
    split = st.session_state.get("split")
    required = {"X_train", "X_test", "y_train", "y_test", "features", "target"}
    if not isinstance(split, dict) or not required.issubset(split):
        return None
    if any(not isinstance(split[k], (pd.DataFrame, pd.Series)) for k in
           ("X_train", "X_test", "y_train", "y_test")):
        return None
    return split


def _make_preprocessor(X):
    numeric = X.select_dtypes(include=np.number).columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]
    transformers = []
    if numeric:
        num_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ])
        transformers.append(("num", num_pipe, numeric))
    if categorical:
        cat_pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ])
        transformers.append(("cat", cat_pipe, categorical))
    if not transformers:
        raise ValueError("Tidak ada fitur numerik atau kategorik yang dapat diproses.")
    return ColumnTransformer(transformers, remainder="drop")


def _build_pipeline(X, estimator):
    return Pipeline([
        ("preprocessor", _make_preprocessor(X)),
        ("model", estimator),
    ])


def _feature_names(pipe, columns):
    try:
        names = pipe.named_steps["preprocessor"].get_feature_names_out()
        return [str(x) for x in names]
    except Exception:
        return [str(x) for x in columns]


def _format_metric(value):
    return "—" if value is None or not np.isfinite(value) else f"{value:.4f}"


def _evaluate(pipe, X_test, y_test):
    pred = pipe.predict(X_test)
    labels = list(pd.unique(pd.concat([pd.Series(y_test), pd.Series(pred)])))
    average = "binary" if len(pd.unique(y_test)) == 2 else "weighted"
    kwargs = {"average": average, "zero_division": 0}
    if average == "binary":
        kwargs["pos_label"] = sorted(pd.unique(y_test), key=str)[-1]

    metrics = {
        "Accuracy": accuracy_score(y_test, pred),
        "Precision": precision_score(y_test, pred, **kwargs),
        "Recall": recall_score(y_test, pred, **kwargs),
        "F1-Score": f1_score(y_test, pred, **kwargs),
    }

    auc_value = None
    try:
        classes = list(pipe.classes_)
        if len(classes) == 2:
            scores = pipe.predict_proba(X_test)[:, classes.index(sorted(classes, key=str)[-1])]
            auc_value = roc_auc_score((pd.Series(y_test).astype(str) == str(sorted(classes, key=str)[-1])).astype(int), scores)
        elif len(classes) > 2:
            probs = pipe.predict_proba(X_test)
            auc_value = roc_auc_score(y_test, probs, multi_class="ovr", average="weighted", labels=classes)
    except Exception:
        auc_value = None
    metrics["ROC-AUC"] = auc_value

    report = pd.DataFrame(classification_report(
        y_test, pred, output_dict=True, zero_division=0
    )).T
    cm = confusion_matrix(y_test, pred, labels=labels)
    return metrics, report, cm, labels, pred


def _plot_confusion(cm, labels, model_name):
    labels_text = [str(x) for x in labels]

    fig = go.Figure(
        data=go.Heatmap(
            z=cm,
            x=labels_text,
            y=labels_text,
            colorscale=[
                [0.0, "#17191F"],
                [0.35, "#59451D"],
                [0.7, "#B88932"],
                [1.0, "#F2C66D"],
            ],
            text=cm,
            texttemplate="%{text}",
            textfont=dict(size=16, color="#FFFFFF"),
            hovertemplate=(
                "<b>Confusion Matrix</b><br>"
                "Prediksi: %{x}<br>"
                "Aktual: %{y}<br>"
                "Jumlah: <b>%{z}</b>"
                "<extra></extra>"
            ),
            colorbar=dict(
                title=dict(
                    text="Jumlah",
                    font=dict(color="#D8D8D8"),
                ),
                tickfont=dict(color="#D8D8D8"),
            ),
        )
    )

    fig.update_layout(
        title=dict(
            text=f"Confusion Matrix — {model_name}",
            font=dict(color="#F2C66D", size=18),
        ),
        xaxis_title="Prediksi",
        yaxis_title="Aktual",
        paper_bgcolor="#17191F",
        plot_bgcolor="#17191F",
        font=dict(color="#E8E8E8"),
        height=450,
        margin=dict(l=60, r=30, t=70, b=60),
    )

    fig.update_xaxes(
        side="bottom",
        gridcolor="#383838",
        zerolinecolor="#383838",
    )

    fig.update_yaxes(
        autorange="reversed",
        gridcolor="#383838",
        zerolinecolor="#383838",
    )

    return fig

def _render_roc(pipelines, split):
    y = split["y_test"]

    if len(pd.unique(y)) != 2:
        note(
            "ROC Curve ditampilkan untuk klasifikasi biner. "
            "Target saat ini memiliki lebih dari dua kelas.",
            "info"
        )
        return

    fig = go.Figure()
    plotted = False

    for name, pipe in pipelines.items():
        try:
            classes = list(pipe.classes_)
            positive = sorted(classes, key=str)[-1]

            score = pipe.predict_proba(split["X_test"])[
                :, classes.index(positive)
            ]

            y_bin = (
                pd.Series(y).astype(str) == str(positive)
            ).astype(int)

            fpr, tpr, _ = roc_curve(y_bin, score)
            auc_value = auc(fpr, tpr)

            fig.add_trace(
                go.Scatter(
                    x=fpr,
                    y=tpr,
                    mode="lines",
                    name=f"{name} (AUC = {auc_value:.4f})",
                    line=dict(width=3),
                    customdata=np.column_stack([
                        np.zeros(len(fpr)),
                        np.zeros(len(fpr)),
                    ]),
                    hovertemplate=(
                        "<b>" + name + "</b><br>"
                        "False Positive Rate: %{x:.4f}<br>"
                        "True Positive Rate: %{y:.4f}<br>"
                        f"AUC: {auc_value:.4f}"
                        "<extra></extra>"
                    ),
                )
            )
            plotted = True

        except Exception:
            continue

    if plotted:
        fig.add_trace(
            go.Scatter(
                x=[0, 1],
                y=[0, 1],
                mode="lines",
                name="Baseline",
                line=dict(color="#888888", dash="dash", width=2),
                hovertemplate=(
                    "Baseline<br>"
                    "FPR: %{x:.4f}<br>"
                    "TPR: %{y:.4f}"
                    "<extra></extra>"
                ),
            )
        )

        fig.update_layout(
            title=dict(
                text="ROC Curve — Perbandingan Model",
                font=dict(color="#F2C66D", size=18),
            ),
            xaxis_title="False Positive Rate",
            yaxis_title="True Positive Rate",
            paper_bgcolor="#17191F",
            plot_bgcolor="#17191F",
            font=dict(color="#E8E8E8"),
            height=500,
            hovermode="closest",
            legend=dict(
                bgcolor="#22252C",
                bordercolor="#59451D",
                borderwidth=1,
            ),
            margin=dict(l=60, r=30, t=70, b=60),
        )

        fig.update_xaxes(
            range=[0, 1],
            gridcolor="#383838",
            zerolinecolor="#383838",
        )
        fig.update_yaxes(
            range=[0, 1.05],
            gridcolor="#383838",
            zerolinecolor="#383838",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="m4_roc_curve"
        )

    else:
        note(
            "ROC Curve tidak dapat dihitung dari hasil model saat ini.",
            "warning"
        )

def _run_training(split, max_depth, n_estimators, random_state):
    X_train, y_train = split["X_train"], split["y_train"]
    if y_train.nunique(dropna=True) < 2:
        raise ValueError("Data training hanya memiliki satu kelas. Model klasifikasi membutuhkan minimal dua kelas.")
    models = {
        "Decision Tree": DecisionTreeClassifier(
            max_depth=None if max_depth == 0 else int(max_depth),
            class_weight="balanced", random_state=int(random_state),
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=int(n_estimators), max_depth=None if max_depth == 0 else int(max_depth),
            class_weight="balanced", random_state=int(random_state), n_jobs=-1,
        ),
    }
    fitted, results = {}, {}
    for name, estimator in models.items():
        pipe = _build_pipeline(X_train, estimator)
        pipe.fit(X_train, y_train)
        metrics, report, cm, labels, pred = _evaluate(pipe, split["X_test"], split["y_test"])
        fitted[name] = pipe
        results[name] = {
            "metrics": metrics, "report": report, "confusion_matrix": cm,
            "labels": labels, "predictions": pd.Series(pred, index=split["y_test"].index),
        }
    st.session_state["models"] = fitted
    st.session_state["results"] = results
    st.session_state["m4_model_results"] = {
        "target": split["target"], "features": list(split["features"]),
        "trained_at": pd.Timestamp.now().isoformat(),
        "split_ratio": st.session_state.get("m3_split_info", {}).get("ratio", "80:20"),
    }


def render():
    page_header("MODUL 04", "Modeling & Evaluation",
                "Latih Decision Tree dan Random Forest, lalu evaluasi dan bandingkan performanya.",
                "sup")
    split = _get_split()
    if split is None:
        note("Train-test split belum tersedia. Selesaikan Modul 03 terlebih dahulu.", "warning")
        module_nav(NAME)
        return

    section("DATA PEMODELAN", "Data training dan testing yang digunakan")
    kpi_row([
        ("Training", f"{len(split['X_train']):,}", "Baris untuk melatih model", "db", ""),
        ("Testing", f"{len(split['X_test']):,}", "Baris untuk evaluasi", "rows", ""),
        ("Fitur", str(len(split["features"])), "Variabel X", "cols", ""),
        ("Target", str(split["target"]), "Variabel y", "bolt", ""),
    ])
    st.caption("Preprocessing numerik/kategorik di-fit di dalam pipeline menggunakan data training saja.")

    with st.expander("Pengaturan model", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            max_depth = st.selectbox("Kedalaman maksimum pohon", [0, 3, 5, 8, 12, 20], index=0,
                                     format_func=lambda x: "Tidak dibatasi" if x == 0 else str(x))
        with c2:
            n_estimators = st.slider("Jumlah pohon Random Forest", 50, 500, 200, 50)
        with c3:
            random_state = st.number_input("Random state", 0, 999999, int(split.get("random_state", 42)))
        if st.button("Latih dan Evaluasi Kedua Model", type="primary", use_container_width=True,
                     key="m4_train_both"):
            try:
                with st.spinner("Melatih Decision Tree dan Random Forest..."):
                    _run_training(split, max_depth, n_estimators, random_state)
                st.success("Kedua model berhasil dilatih dan dievaluasi menggunakan data testing.")
                st.rerun()
            except Exception as exc:
                note(f"Pelatihan model gagal: {exc}", "error")

    results = st.session_state.get("results", {})
    models = st.session_state.get("models", {})
    if not results or not models:
        note("Model belum dilatih. Atur parameter, lalu tekan tombol pelatihan.", "info")
        module_nav(NAME)
        return

    section("PERBANDINGAN PERFORMA", "Metrik dihitung dari prediksi pada data testing")
    rows = []
    for name, result in results.items():
        rows.append([name] + [_format_metric(result["metrics"].get(k)) for k in
                              ("Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC")])
    st.dataframe(pd.DataFrame(rows, columns=["Model", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"]),
                 use_container_width=True, hide_index=True)

    for name, result in results.items():
        with st.expander(f"Hasil evaluasi — {name}", expanded=(name == "Random Forest")):
            st.write("**Classification Report**")
            st.dataframe(result["report"].round(4), use_container_width=True)
            st.write("**Confusion Matrix**")
            st.plotly_chart(
                _plot_confusion(
                    result["confusion_matrix"],
                    result["labels"],
                    name
                ),
                use_container_width=True,
                key=f"m4_confusion_matrix_{name.lower().replace(' ', '_')}"
        )

    section("ROC CURVE", "Perbandingan kemampuan model membedakan kelas")
    _render_roc(models, split)

    section("VISUALISASI POHON KEPUTUSAN", "Struktur pohon dari model Decision Tree")
    try:
        tree_pipe = models["Decision Tree"]
        tree_model = tree_pipe.named_steps["model"]
        names = _feature_names(tree_pipe, split["features"])
        fig, ax = plt.subplots(figsize=(18, 9))
        plot_tree(tree_model, feature_names=names, class_names=[str(x) for x in tree_model.classes_],
                  filled=True, rounded=True, max_depth=3, fontsize=7, ax=ax)
        ax.set_title("Decision Tree (ditampilkan hingga kedalaman 3)")
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.caption("Visualisasi dibatasi hingga kedalaman 3 agar tetap terbaca; model dapat memiliki pohon lebih dalam.")
    except Exception as exc:
        note(f"Visualisasi pohon keputusan belum dapat ditampilkan: {exc}", "warning")

    module_nav(NAME)


main = render
