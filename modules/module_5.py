"""Modul 05 - Final Analysis & Prediction.
Memakai model hasil Modul 04 untuk interpretasi, simulasi prediksi, What-If,
ekspor, dan peta jika dataset menyediakan koordinat geografis.
"""
from __future__ import annotations

from io import BytesIO
import json

import numpy as np
import pandas as pd
import streamlit as st

from .common import page_header, section, note, kpi_row, module_nav


NAME = "Final Analysis & Prediction"


def _ready():
    models = st.session_state.get("models", {})
    results = st.session_state.get("results", {})
    split = st.session_state.get("split")
    if not isinstance(models, dict) or not models or not results or not isinstance(split, dict):
        return None
    return models, results, split


def _source_feature(transformed_name, columns):
    text = str(transformed_name)
    # ColumnTransformer memberi nama num__kolom atau cat__kolom_kategori.
    for col in sorted(columns, key=lambda x: len(str(x)), reverse=True):
        col_text = str(col)
        if text.startswith("num__" + col_text) or text.startswith("cat__" + col_text):
            return col
    return None


def _importance(models, features):
    records = []
    for model_name, pipe in models.items():
        try:
            estimator = pipe.named_steps["model"]
            if not hasattr(estimator, "feature_importances_"):
                continue
            names = pipe.named_steps["preprocessor"].get_feature_names_out()
            values = estimator.feature_importances_
            totals = {}
            for name, value in zip(names, values):
                source = _source_feature(name, features)
                if source is not None:
                    totals[source] = totals.get(source, 0.0) + float(value)
            for feature, value in totals.items():
                records.append({"Model": model_name, "Indikator": str(feature),
                                "Importance": value})
        except Exception:
            continue
    return pd.DataFrame(records)


def _baseline_row(df, features):
    row = {}
    for col in features:
        series = df[col]
        if pd.api.types.is_numeric_dtype(series):
            value = pd.to_numeric(series, errors="coerce").median()
            row[col] = float(value) if pd.notna(value) else 0.0
        else:
            modes = series.dropna().mode()
            row[col] = modes.iloc[0] if not modes.empty else ""
    return pd.DataFrame([row], columns=features)


def _prediction_inputs(df, features, prefix):
    values = {}
    cols = st.columns(2)
    for i, col in enumerate(features):
        with cols[i % 2]:
            series = df[col]
            label = str(col)
            if pd.api.types.is_numeric_dtype(series):
                median = pd.to_numeric(series, errors="coerce").median()
                default = float(median) if pd.notna(median) else 0.0
                values[col] = st.number_input(label, value=default, key=f"{prefix}_{i}")
            else:
                options = list(series.dropna().astype(str).unique())
                if not options:
                    options = ["Tidak diketahui"]
                values[col] = st.selectbox(label, options, key=f"{prefix}_{i}")
    return pd.DataFrame([values], columns=features)


def _make_eval_csv(results):
    rows = []
    for model, result in results.items():
        row = {"Model": model}
        row.update(result.get("metrics", {}))
        rows.append(row)
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig")


def render():
    page_header("MODUL 05", "Final Analysis & Prediction",
                "Interpretasikan indikator, lakukan simulasi prediksi, dan ekspor hasil analisis.",
                "bolt")
    ready = _ready()
    if ready is None:
        note("Hasil model belum tersedia. Selesaikan pembagian data di Modul 03 dan pelatihan model di Modul 04 terlebih dahulu.", "warning")
        module_nav(NAME)
        return

    models, results, split = ready
    features = list(split["features"])
    target = split["target"]
    df = st.session_state.get("df_work")
    if not isinstance(df, pd.DataFrame) or df.empty:
        note("Dataset kerja tidak ditemukan. Muat ulang dataset dari Modul 01.", "warning")
        module_nav(NAME)
        return

    section("RINGKASAN HASIL MODEL", "Metrik berikut berasal dari evaluasi data testing di Modul 04")
    comparison = []
    for model, result in results.items():
        comparison.append({"Model": model, **result.get("metrics", {})})
    st.dataframe(pd.DataFrame(comparison).round(4), use_container_width=True, hide_index=True)

    section("FEATURE IMPORTANCE", "Peringkat indikator berdasarkan kontribusi model")
    importance = _importance(models, features)
    if importance.empty:
        note("Feature importance tidak tersedia dari estimator yang tersimpan.", "warning")
    else:
        chosen_model = st.selectbox("Pilih model untuk melihat peringkat indikator",
                                    importance["Model"].unique().tolist(),
                                    key="m5_importance_model")
        ranking = (importance[importance["Model"] == chosen_model]
                   .sort_values("Importance", ascending=False).reset_index(drop=True))
        ranking.insert(0, "Peringkat", np.arange(1, len(ranking) + 1))
        st.dataframe(ranking, use_container_width=True, hide_index=True)
        st.bar_chart(ranking.set_index("Indikator")["Importance"])
        st.caption("Nilai kategori one-hot dijumlahkan kembali ke indikator asal.")

    section("SIMULASI PREDIKSI", "Masukkan nilai fitur untuk memperoleh prediksi dari kedua model")
    with st.form("m5_prediction_form"):
        input_df = _prediction_inputs(df, features, "m5_pred")
        submitted = st.form_submit_button("Prediksi dengan Kedua Model", type="primary",
                                          use_container_width=True)
    if submitted:
        predictions = {}
        for name, pipe in models.items():
            try:
                predictions[name] = str(pipe.predict(input_df)[0])
            except Exception as exc:
                predictions[name] = f"Gagal: {exc}"
        st.session_state["m5_prediction_result"] = {
            "input": input_df.to_dict(orient="records")[0],
            "predictions": predictions,
        }
    saved_prediction = st.session_state.get("m5_prediction_result")
    if isinstance(saved_prediction, dict):
        st.write("**Hasil prediksi terakhir**")
        st.dataframe(pd.DataFrame([
            {"Model": name, "Hasil prediksi": value}
            for name, value in saved_prediction.get("predictions", {}).items()
        ]), use_container_width=True, hide_index=True)

    section("SIMULASI WHAT-IF", "Ubah nilai indikator dan amati perubahan hasil prediksi")
    with st.form("m5_what_if_form"):
        what_if = _prediction_inputs(df, features, "m5_whatif")
        what_if_submitted = st.form_submit_button("Jalankan Simulasi What-If",
                                                  use_container_width=True)
    if what_if_submitted:
        what_if_result = {}
        for name, pipe in models.items():
            try:
                pred = pipe.predict(what_if)[0]
                proba = pipe.predict_proba(what_if)[0] if hasattr(pipe, "predict_proba") else None
                confidence = float(np.max(proba)) if proba is not None else None
                what_if_result[name] = {"prediction": str(pred), "confidence": confidence}
            except Exception as exc:
                what_if_result[name] = {"prediction": f"Gagal: {exc}", "confidence": None}
        st.session_state["m5_what_if_result"] = {
            "input": what_if.to_dict(orient="records")[0], "results": what_if_result
        }
    saved_whatif = st.session_state.get("m5_what_if_result")
    if isinstance(saved_whatif, dict):
        rows = []
        for name, item in saved_whatif.get("results", {}).items():
            rows.append({"Model": name, "Prediksi": item["prediction"],
                         "Keyakinan model": "—" if item["confidence"] is None else f"{item['confidence']:.2%}"})
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    section("KESIMPULAN DAN SARAN OTOMATIS", "Dihasilkan dari metrik evaluasi dan feature importance aktual")
    best_model = None
    if comparison:
        best_model = max(comparison, key=lambda r: (
            r.get("F1-Score") if pd.notna(r.get("F1-Score")) else -1,
            r.get("Accuracy") if pd.notna(r.get("Accuracy")) else -1
        ))
        st.markdown(
            f"- Model dengan F1-Score tertinggi pada data testing adalah **{best_model['Model']}** "
            f"(F1-Score: {best_model.get('F1-Score', float('nan')):.4f})."
        )
    if not importance.empty:
        top = (importance.groupby("Indikator")["Importance"].mean()
               .sort_values(ascending=False))
        if not top.empty:
            st.markdown(f"- Indikator dengan rata-rata feature importance tertinggi adalah **{top.index[0]}**.")
    st.markdown(
        "- Gunakan hasil ini sebagai bahan interpretasi, bukan bukti hubungan sebab-akibat. "
        "Periksa kualitas data, distribusi kelas, dan relevansi indikator sebelum mengambil keputusan."
    )

    section("EXPORT DATASET DAN LAPORAN", "Unduh dataset kerja dan ringkasan evaluasi model")
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("Unduh Dataset Bersih (CSV)",
                           df.to_csv(index=False).encode("utf-8-sig"),
                           file_name="dataset_bersih.csv", mime="text/csv",
                           use_container_width=True)
    with c2:
        st.download_button("Unduh Laporan Evaluasi (CSV)",
                           _make_eval_csv(results),
                           file_name="laporan_evaluasi_model.csv", mime="text/csv",
                           use_container_width=True)

    section("PETA PERSEBARAN KLASIFIKASI INDONESIA", "Peta hanya dibuat jika data memiliki kolom latitude dan longitude")
    lower_map = {str(c).strip().casefold(): c for c in df.columns}
    lat_col = next((lower_map[k] for k in ("latitude", "lat", "lintang") if k in lower_map), None)
    lon_col = next((lower_map[k] for k in ("longitude", "lon", "long", "bujur") if k in lower_map), None)
    if lat_col is None or lon_col is None:
        note("Peta belum dapat ditampilkan karena dataset tidak memiliki kolom koordinat latitude/longitude. Nama provinsi atau kabupaten/kota saja belum cukup untuk memetakan titik secara akurat tanpa data koordinat atau batas wilayah.", "info")
    else:
        map_df = df[[lat_col, lon_col]].copy()
        map_df[lat_col] = pd.to_numeric(map_df[lat_col], errors="coerce")
        map_df[lon_col] = pd.to_numeric(map_df[lon_col], errors="coerce")
        map_df = map_df.dropna()
        map_df = map_df.rename(columns={lat_col: "latitude", lon_col: "longitude"})
        if not map_df.empty:
            st.map(map_df, latitude="latitude", longitude="longitude", use_container_width=True)
            st.caption(f"Peta menampilkan {len(map_df):,} titik koordinat dari dataset aktif.")
        else:
            note("Kolom koordinat tersedia, tetapi tidak memiliki pasangan latitude/longitude numerik yang valid.", "warning")

    module_nav(NAME)


main = render
