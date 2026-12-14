"""Executive Dashboard - ringkasan hasil analisis dari alur Modul 01-08.

Halaman ini hanya membaca state yang sudah ada. Tidak melatih ulang model,
 tidak mengubah df_raw/df_work, dan tidak menulis hasil ke modul lain.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import streamlit as st

try:
    import plotly.express as px
except ImportError:  # dashboard tetap dapat menampilkan tabel tanpa Plotly
    px = None

from .common import esc, note, page_header, section

NAME = "Executive Dashboard"
GOLD = "#D4AF37"
PRED_KEY = "m8_last_predictions"
EVAL_KEY = "m7_evaluation"


# -----------------------------------------------------------------------------
# Data helpers
# -----------------------------------------------------------------------------
def _split():
    value = st.session_state.get("m5_split_result")
    required = ("X_train", "X_test", "y_train", "y_test")
    if not isinstance(value, dict) or not all(k in value for k in required):
        return None
    return value


def _models():
    value = st.session_state.get("m6_model_results")
    if not isinstance(value, dict):
        return {}
    return {str(k): v for k, v in value.items()
            if isinstance(v, dict) and v.get("model") is not None}


def _evaluation_signature(split, models):
    X_train, X_test = split["X_train"], split["X_test"]
    return (
        tuple((name, id(item.get("model"))) for name, item in models.items()),
        len(X_train), len(X_test),
        tuple(map(str, getattr(X_train, "columns", []))),
        tuple(map(str, getattr(X_test, "columns", []))),
        repr(getattr(X_train, "index", [])[:3]),
        repr(getattr(X_test, "index", [])[:3]),
        str(st.session_state.get("target")),
    )


def _valid_evaluations(split, models):
    values = st.session_state.get(EVAL_KEY, {})
    if not isinstance(values, dict) or split is None or not models:
        return {}
    if st.session_state.get("m7_eval_signature") != _evaluation_signature(split, models):
        return {}
    return values


def _find_column(frame: pd.DataFrame, candidates):
    normalized = {str(col).strip().casefold(): col for col in frame.columns}
    for candidate in candidates:
        if candidate.casefold() in normalized:
            return normalized[candidate.casefold()]
    for col in frame.columns:
        name = str(col).strip().casefold()
        if any(token in name for token in candidates):
            return col
    return None


def _build_prediction_data():
    """Ambil prediksi batch Modul 08; jika tidak ada, inferensikan df_work.

    Prediksi dari df_work diberi penanda bahwa ia merupakan inferensi pada dataset
    aktif, bukan hasil validasi independen.
    """
    saved = st.session_state.get(PRED_KEY)
    if isinstance(saved, dict) and saved.get("kind") == "batch":
        result = saved.get("result")
        models_now = _models()
        saved_model_name = saved.get("model")
        current_model = models_now.get(saved_model_name, {}).get("model")
        model_is_current = (
            current_model is not None
            and saved.get("model_id") == id(current_model)
        )
        if (model_is_current and isinstance(result, pd.DataFrame)
                and "Prediksi" in result.columns):
            return result.copy(), str(saved_model_name), "Batch prediction Modul 08"

    df = st.session_state.get("df_work")
    split = _split()
    models = _models()
    if not isinstance(df, pd.DataFrame) or df.empty or split is None or not models:
        return None, None, None

    best_name = st.session_state.get("m6_best_model")
    if best_name not in models:
        best_name = next(iter(models))
    model = models[best_name]["model"]
    feature_cols = list(split["X_train"].columns)
    missing = [col for col in feature_cols if col not in df.columns]
    if missing:
        return None, best_name, None
    try:
        X = df.loc[:, feature_cols].copy()
        prediction = np.asarray(model.predict(X)).reshape(-1)
        if len(prediction) != len(df):
            return None, best_name, None
        result = df.copy()
        result["Prediksi"] = prediction
        return result, str(best_name), "Inferensi model pada dataset aktif"
    except Exception:
        return None, best_name, None


def _metric_summary(evaluations):
    rows = []
    for model_name, item in evaluations.items():
        metrics = item.get("metrics", {}) if isinstance(item, dict) else {}
        rows.append({
            "Model": model_name,
            "Accuracy": metrics.get("Accuracy", np.nan),
            "Precision (Macro)": metrics.get("Precision (Macro)", np.nan),
            "Recall (Macro)": metrics.get("Recall (Macro)", np.nan),
            "F1-Score (Macro)": metrics.get("F1-Score (Macro)", np.nan),
            "ROC-AUC": metrics.get("ROC-AUC", np.nan),
        })
    return pd.DataFrame(rows)


def _kpi(label, value, hint=""):
    st.metric(label, value, help=hint or None)


def _class_counts(frame):
    return frame["Prediksi"].astype(str).value_counts(dropna=False).rename_axis("Kelas").reset_index(name="Jumlah")


# -----------------------------------------------------------------------------
# Map helpers
# -----------------------------------------------------------------------------
def _render_geojson_map(frame, region_col, prediction_col="Prediksi"):
    st.markdown("#### Peta wilayah")
    geo_file = st.file_uploader(
        "Unggah GeoJSON batas administrasi Indonesia (provinsi atau kabupaten/kota)",
        type=["geojson", "json"], key="exec_geojson_upload",
        help="GeoJSON harus memiliki properti nama wilayah yang cocok dengan kolom wilayah pada dataset.",
    )
    if geo_file is not None:
        try:
            geojson = json.load(geo_file)
            features = geojson.get("features", [])
            if not features:
                raise ValueError("GeoJSON tidak memiliki features.")
            properties = list((features[0].get("properties") or {}).keys())
            if not properties:
                raise ValueError("GeoJSON tidak memiliki properti wilayah.")
            property_key = st.selectbox("Kolom nama wilayah di GeoJSON", properties, key="exec_geojson_property")
            if px is None:
                note("Plotly belum terpasang. Peta choropleth memerlukan plotly.", "warn")
                return
            map_data = frame[[region_col, prediction_col]].copy()
            map_data[region_col] = map_data[region_col].astype(str).str.strip()
            map_data[prediction_col] = map_data[prediction_col].astype(str)
            map_data = map_data.groupby(region_col, as_index=False)[prediction_col].agg(
                lambda values: values.mode().iloc[0] if not values.mode().empty else values.iloc[0]
            )
            featureidkey = f"properties.{property_key}"
            fig = px.choropleth(
                map_data, geojson=geojson, locations=region_col,
                featureidkey=featureidkey, color=prediction_col,
                hover_name=region_col,
                title=f"Persebaran hasil klasifikasi · {region_col}",
                color_discrete_sequence=["#D4AF37", "#C65A5A", "#477FC1", "#8C8C8C"],
            )
            fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
            fig.update_layout(
                template="plotly_dark", height=620,
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=55, b=0),
                legend_title_text="Hasil klasifikasi",
            )
            st.plotly_chart(fig, use_container_width=True, key="exec_choropleth_map")
            st.caption("Warna menunjukkan kelas prediksi yang paling sering muncul pada wilayah tersebut.")
        except Exception as exc:
            note(f"GeoJSON belum dapat digunakan: {esc(exc)}", "error")
        return

    lat_col = _find_column(frame, ["latitude", "lat", "lintang"])
    lon_col = _find_column(frame, ["longitude", "lon", "long", "bujur"])
    if px is not None and lat_col is not None and lon_col is not None:
        points = frame.copy()
        points[lat_col] = pd.to_numeric(points[lat_col], errors="coerce")
        points[lon_col] = pd.to_numeric(points[lon_col], errors="coerce")
        points = points.dropna(subset=[lat_col, lon_col])
        points = points[points[lat_col].between(-12, 8) & points[lon_col].between(94, 142)]
        if not points.empty:
            fig = px.scatter_geo(
                points, lat=lat_col, lon=lon_col, color=prediction_col,
                hover_name=region_col if region_col else None,
                scope="asia", projection="natural earth",
                title="Lokasi observasi dan hasil klasifikasi",
                color_discrete_sequence=["#D4AF37", "#C65A5A", "#477FC1", "#8C8C8C"],
            )
            fig.update_geos(
                lonaxis_range=[94, 142], lataxis_range=[-12, 8],
                showcountries=True, countrycolor="#8A8A8A", showland=True,
                landcolor="#20242D", showocean=True, oceancolor="#10141C",
            )
            fig.update_layout(template="plotly_dark", height=560, paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=0,r=0,t=55,b=0))
            st.plotly_chart(fig, use_container_width=True, key="exec_coordinate_map")
            st.caption("Peta titik memakai koordinat pada dataset. Untuk batas wilayah berwarna, unggah GeoJSON.")
            return
    note(
        "Peta batas provinsi/kabupaten belum dapat digambar karena file GeoJSON batas administrasi "
        "belum diunggah dan dataset tidak menyediakan pasangan latitude–longitude. Unggah GeoJSON "
        "yang sesuai agar peta choropleth dapat ditampilkan.", "info",
    )


# -----------------------------------------------------------------------------
# Main page
# -----------------------------------------------------------------------------
def render():
    page_header(
        "EXECUTIVE SUMMARY", NAME,
        "Ringkasan hasil akhir analisis klasifikasi dari seluruh tahapan platform.",
        "eval",
    )

    df_work = st.session_state.get("df_work")
    df_raw = st.session_state.get("df_raw")
    target = st.session_state.get("target")
    problem_type = st.session_state.get("problem_type", "classification")
    split = _split()
    models = _models()
    evaluations = _valid_evaluations(split, models)

    if not isinstance(df_work, pd.DataFrame) or df_work.empty:
        note("Belum ada dataset aktif. Mulai dari Dataset Management, lalu selesaikan alur analisis.", "warn")
        return

    prediction_frame, prediction_model, prediction_source = _build_prediction_data()
    if prediction_frame is None:
        note(
            "Ringkasan dataset tersedia, tetapi hasil prediksi belum dapat ditampilkan. "
            "Pastikan Modul 05 sudah menghasilkan split, Modul 06 memiliki model terlatih, "
            "dan jalankan prediksi batch di Modul 08 atau pastikan fitur dataset aktif sesuai skema training.",
            "warn",
        )

    section("RINGKASAN DATASET", "Informasi dataset yang sedang aktif dalam sesi analisis")
    cols = st.columns(4)
    with cols[0]: _kpi("Total observasi", f"{len(df_work):,}")
    with cols[1]: _kpi("Jumlah variabel", f"{len(df_work.columns):,}")
    with cols[2]: _kpi("Target analisis", str(target) if target in df_work.columns else (str(target) if target else "Belum ditetapkan"))
    with cols[3]: _kpi("Tipe masalah", str(problem_type).title())
    st.caption(f"Dataset: {st.session_state.get('ds_name') or 'Tidak diketahui'} · Data asli: {len(df_raw):,} baris" if isinstance(df_raw, pd.DataFrame) else "Dataset asli tidak tersedia.")

    section("MODEL & EVALUASI", "Metrik evaluasi hanya ditampilkan jika signature hasil Modul 07 masih sesuai dengan model dan split saat ini")
    metric_frame = _metric_summary(evaluations)
    if not metric_frame.empty:
        metric_cols = st.columns(4)
        for col, metric_name in zip(metric_cols, ["Accuracy", "Precision (Macro)", "Recall (Macro)", "F1-Score (Macro)"]):
            valid = pd.to_numeric(metric_frame[metric_name], errors="coerce").dropna()
            with col:
                _kpi(f"{metric_name} terbaik", f"{valid.max():.3f}" if not valid.empty else "—")
        st.dataframe(metric_frame.round(4), use_container_width=True, hide_index=True)
        if px is not None:
            chart_data = metric_frame.melt(id_vars="Model", value_vars=["Accuracy", "Precision (Macro)", "Recall (Macro)", "F1-Score (Macro)"], var_name="Metrik", value_name="Skor")
            fig = px.bar(chart_data, x="Model", y="Skor", color="Metrik", barmode="group", title="Perbandingan performa model", color_discrete_sequence=[GOLD, "#477FC1", "#C65A5A", "#78A88B"])
            fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_range=[0, 1])
            st.plotly_chart(fig, use_container_width=True, key="exec_model_metrics_chart")
    else:
        note("Evaluasi Modul 07 belum tersedia atau sudah kedaluwarsa. Jalankan ulang evaluasi sebelum membaca metrik model di halaman ini.", "info")

    if prediction_frame is not None:
        prediction_col = "Prediksi"
        class_counts = _class_counts(prediction_frame)
        section("HASIL KLASIFIKASI", "Distribusi kelas prediksi dari hasil Modul 08 atau inferensi dataset aktif")
        kcols = st.columns(4)
        with kcols[0]: _kpi("Observasi dengan prediksi", f"{len(prediction_frame):,}")
        with kcols[1]: _kpi("Jumlah kelas terprediksi", f"{prediction_frame[prediction_col].nunique(dropna=True):,}")
        with kcols[2]: _kpi("Model prediksi", prediction_model or "—")
        with kcols[3]: _kpi("Sumber prediksi", prediction_source or "—")
        if px is not None:
            left, right = st.columns([1, 1.4])
            with left:
                fig = px.pie(class_counts, names="Kelas", values="Jumlah", hole=0.58, title="Proporsi kelas hasil prediksi", color_discrete_sequence=[GOLD, "#C65A5A", "#477FC1", "#78A88B"])
                fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True, key="exec_class_donut")
            with right:
                fig = px.bar(class_counts, x="Kelas", y="Jumlah", title="Jumlah observasi per kelas", color="Kelas", color_discrete_sequence=[GOLD, "#C65A5A", "#477FC1", "#78A88B"])
                fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
                st.plotly_chart(fig, use_container_width=True, key="exec_class_bar")
        st.dataframe(class_counts, use_container_width=True, hide_index=True)
        if prediction_source == "Inferensi model pada dataset aktif":
            note("Penting: prediksi ini dibuat dengan model terlatih pada seluruh dataset aktif untuk pemetaan ringkasan. Baris yang pernah masuk training dapat merupakan prediksi in-sample; gunakan metrik testing Modul 07 untuk menilai performa generalisasi.", "warn")

        # Geographic region selectors are derived only from columns actually present.
        province_guess = _find_column(prediction_frame, ["provinsi", "province"])
        city_guess = _find_column(prediction_frame, ["kabupaten_kota", "kabupaten/kota", "kabupaten", "kota", "regency", "city"])
        region_options = [c for c in [province_guess, city_guess] if c is not None]
        section("PETA PERSEBARAN WILAYAH", "Pemetaan hanya dilakukan jika identitas atau koordinat wilayah tersedia")
        if region_options:
            region_col = st.selectbox("Kolom wilayah untuk hover / agregasi", region_options, index=len(region_options)-1, key="exec_region_column")
            _render_geojson_map(prediction_frame, region_col, prediction_col)
            if province_guess is not None and city_guess is not None:
                st.markdown("#### Rekapitulasi provinsi dan kabupaten/kota")
                regional = prediction_frame.groupby([province_guess, city_guess], dropna=False)[prediction_col].agg(
                    Jumlah_Data="size",
                    Kelas_Dominan=lambda s: s.astype(str).mode().iloc[0] if not s.astype(str).mode().empty else "Tidak tersedia",
                ).reset_index()
                st.dataframe(regional.sort_values([province_guess, city_guess]), use_container_width=True, hide_index=True)
                st.download_button("Unduh rekap wilayah CSV", regional.to_csv(index=False).encode("utf-8-sig"), "rekap_hasil_klasifikasi_wilayah.csv", "text/csv", key="exec_region_download")
        else:
            note("Kolom provinsi/kabupaten/kota tidak terdeteksi otomatis. Peta dan rekap wilayah memerlukan kolom identitas wilayah pada dataset atau file prediksi batch.", "warn")

        st.markdown("#### Rincian observasi hasil klasifikasi")
        display_cols = [c for c in [province_guess, city_guess, target, prediction_col] if c is not None and c in prediction_frame.columns]
        if not display_cols:
            display_cols = [prediction_col]
        st.dataframe(prediction_frame[display_cols].head(1000), use_container_width=True, hide_index=True)
        st.download_button("Unduh seluruh hasil klasifikasi CSV", prediction_frame.to_csv(index=False).encode("utf-8-sig"), "executive_dashboard_hasil_klasifikasi.csv", "text/csv", key="exec_predictions_download")

    section("RINGKASAN TAHAPAN ANALISIS", "Status dibaca dari state aktual; halaman ini tidak mengubah hasil modul sebelumnya")
    status_rows = [
        ("01 · Dataset Management", isinstance(df_work, pd.DataFrame) and not df_work.empty, "Dataset aktif tersedia" if isinstance(df_work, pd.DataFrame) and not df_work.empty else "Dataset belum tersedia"),
        ("02 · Data Understanding", bool(target), f"Target: {target}" if target else "Target belum ditetapkan"),
        ("03 · Data Preprocessing", isinstance(df_work, pd.DataFrame), "Working dataset tersedia" if isinstance(df_work, pd.DataFrame) else "Belum tersedia"),
        ("04 · Exploratory Data Analysis", True, "Hasil eksplorasi tetap tersedia di halaman EDA"),
        ("05 · Data Splitting & Feature Selection", split is not None, "Split tersedia" if split is not None else "Split belum tersedia"),
        ("06 · Modeling & Hyperparameter Tuning", bool(models), f"{len(models)} model terlatih" if models else "Model belum tersedia"),
        ("07 · Model Evaluation & Comparison", bool(evaluations), "Evaluasi valid tersedia" if evaluations else "Evaluasi belum ada / kedaluwarsa"),
        ("08 · Prediction & Insights", prediction_frame is not None, "Hasil prediksi tersedia" if prediction_frame is not None else "Hasil prediksi belum tersedia"),
    ]
    status_df = pd.DataFrame([{"Tahapan": name, "Status": "Tersedia" if ok else "Belum tersedia", "Keterangan": detail} for name, ok, detail in status_rows])
    st.dataframe(status_df, use_container_width=True, hide_index=True)

    note("Executive Dashboard merupakan ringkasan visual. Untuk detail proses, konfigurasi, dan interpretasi teknis, buka kembali modul sumbernya. Peta kabupaten/kota membutuhkan GeoJSON batas administrasi yang sesuai dengan nama wilayah dalam dataset.", "info")
