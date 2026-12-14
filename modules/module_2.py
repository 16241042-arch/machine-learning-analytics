"""Module 02 - Data Understanding & Overview.


Fokus:
1. Ringkasan dataset.
2. Statistik deskriptif.
3. Distribusi variabel.
4. Hubungan antarvariabel.
5. Pembentukan atau penetapan variabel target supervised learning.


Dataset asli (df_raw) tidak diubah. Target hasil pembentukan disimpan di df_work.
"""


import numpy as np
import pandas as pd
import streamlit as st


from .common import (
    kpi_row, module_nav, note, page_header, section, table, ui, esc
)
from .module_1 import _parse_numeric_text as _numeric_text




NAME = "Data Preprocessing & Target Formation"



# ================================================================
# UTILITAS DATA
# ================================================================


def _active_df():
    """Mengambil salinan dataset kerja aktif."""
    df = st.session_state.get("df_work")
    if isinstance(df, pd.DataFrame) and not df.empty:
        return df.copy(deep=True)
    return None




def _infer_columns(df):
    """Mengelompokkan kolom menjadi numerik, kategorikal, dan tanggal."""
    numeric, categorical, dates = [], [], []


    for col in df.columns:
        series = df[col]


        if pd.api.types.is_datetime64_any_dtype(series):
            dates.append(col)
            continue


        if pd.api.types.is_numeric_dtype(series):
            numeric.append(col)
            continue


        non_missing = int(series.notna().sum())
        if non_missing == 0:
            categorical.append(col)
            continue


        parsed_numeric = _numeric_text(series)
        numeric_ratio = parsed_numeric.notna().sum() / non_missing


        if numeric_ratio >= 0.80:
            numeric.append(col)
            continue


        parsed_dates = pd.to_datetime(series, errors="coerce", dayfirst=True)
        date_ratio = parsed_dates.notna().sum() / non_missing


        if date_ratio >= 0.80:
            dates.append(col)
        else:
            categorical.append(col)


    return numeric, categorical, dates




def _numeric_frame(df, columns):
    result = pd.DataFrame(index=df.index)
    for col in columns:
        result[col] = _numeric_text(df[col])
    return result




def _fmt(value, digits=3):
    if value is None or pd.isna(value):
        return "—"
    if isinstance(value, (int, np.integer)):
        return f"{value:,}"
    if isinstance(value, (float, np.floating)):
        return f"{value:,.{digits}f}"
    return str(value)




def _show_table(data, max_rows=None):
    """Menampilkan tabel melalui komponen tabel dashboard."""
    frame = data.copy() if isinstance(data, pd.DataFrame) else pd.DataFrame(data)


    if max_rows is not None:
        frame = frame.head(max_rows)


    headers = [str(col) for col in frame.columns]
    rows = []


    for values in frame.itertuples(index=False, name=None):
        rendered = []
        for value in values:
            if value is None or (np.isscalar(value) and pd.isna(value)):
                rendered.append("—")
            elif isinstance(value, (float, np.floating)):
                rendered.append(f"{value:,.3f}")
            elif isinstance(value, (int, np.integer)):
                rendered.append(f"{value:,}")
            else:
                rendered.append(esc(str(value)))
        rows.append(rendered)


    ui(table(headers, rows))




def _dataset_signature():
    metadata = st.session_state.get("m1_metadata", {})
    if not isinstance(metadata, dict):
        metadata = {}
    return metadata.get("file_hash") or st.session_state.get("m1_loaded_hash")




def _sync_target_config():
    """Mencegah konfigurasi target lama dipakai untuk dataset yang berbeda."""
    config = st.session_state.get("m2_target_config")
    if not isinstance(config, dict):
        return


    current_signature = _dataset_signature()
    saved_signature = config.get("dataset_signature")


    if (
        saved_signature
        and current_signature
        and saved_signature != current_signature
    ):
        st.session_state["m2_target_config"] = None




def _invalidate_downstream():
    """Mengosongkan hasil modul lanjutan setelah target berubah."""
    keys = (
        "split",
        "m5_split_result",
        "m5_feature_selection",
        "m5_cv_config",
        "m6_model_results",
        "m7_evaluation",
        "m8_prediction_result",
    )
    for key in keys:
        if key in st.session_state:
            st.session_state[key] = None




def _remove_previous_generated_target(df):
    """Menghapus hanya target turunan yang tercatat dibuat oleh Modul 02."""
    config = st.session_state.get("m2_target_config")
    if not isinstance(config, dict) or not config.get("generated"):
        return df


    previous_target = config.get("target")
    if previous_target in df.columns:
        return df.drop(columns=[previous_target])


    return df




def _set_target(target, problem_type, features, config):
    st.session_state["target"] = target
    st.session_state["problem_type"] = problem_type
    st.session_state["features"] = list(features)
    st.session_state["m2_target_config"] = config
    _invalidate_downstream()




# ================================================================
# 1. RINGKASAN DATASET
# ================================================================


def _overview_summary(df, numeric_cols, categorical_cols, date_cols):
    n_rows, n_cols = df.shape


    kpi_row([
        ("Observasi", f"{n_rows:,}", "Jumlah baris dataset kerja", "rows", ""),
        ("Variabel", f"{n_cols:,}", "Jumlah kolom dataset kerja", "cols", ""),
        ("Numerik", f"{len(numeric_cols):,}", "Variabel numerik", "cube", ""),
        (
            "Kategorikal & Tanggal",
            f"{len(categorical_cols) + len(date_cols):,}",
            "Variabel kategorikal dan tanggal",
            "file",
            "",
        ),
    ])


    target = st.session_state.get("target")
    if target and target in df.columns:
        note(
            f"Target aktif: <b>{esc(str(target))}</b> · Jenis analisis: "
            f"<b>{esc(str(st.session_state.get('problem_type') or '—'))}</b>.",
            "success",
        )
    else:
        note(
            "Target belum ditetapkan. Jika menggunakan supervised learning, "
            "tentukan target pada bagian Pembentukan Target.",
            "info",
        )


    section("STRUKTUR DATASET", "Tipe data dan karakteristik setiap variabel")


    rows = []
    for col in df.columns:
        series = df[col]
        if col in numeric_cols:
            kind = "Numerik"
        elif col in date_cols:
            kind = "Tanggal"
        else:
            kind = "Kategorikal"


        rows.append({
            "Variabel": str(col),
            "Tipe Variabel": kind,
            "Tipe Data": str(series.dtype),
            "Data Terisi": int(series.notna().sum()),
            "Data Kosong": int(series.isna().sum()),
            "Nilai Unik": int(series.nunique(dropna=True)),
        })


    _show_table(pd.DataFrame(rows))




# ================================================================
# 2. STATISTIK DESKRIPTIF
# ================================================================


def _statistics(df, numeric_cols, categorical_cols, date_cols):
    section(
        "STATISTIK NUMERIK",
        "Ukuran pemusatan, penyebaran, dan posisi data numerik",
    )


    if numeric_cols:
        numeric_df = _numeric_frame(df, numeric_cols)
        rows = []


        for col in numeric_cols:
            values = numeric_df[col].dropna()
            if values.empty:
                continue


            q1, q3 = values.quantile([0.25, 0.75])
            modes = values.mode()


            rows.append({
                "Variabel": str(col),
                "Jumlah": len(values),
                "Mean": _fmt(values.mean()),
                "Median": _fmt(values.median()),
                "Modus": _fmt(modes.iloc[0]) if not modes.empty else "—",
                "Std": _fmt(values.std()),
                "Min": _fmt(values.min()),
                "Q1": _fmt(q1),
                "Q3": _fmt(q3),
                "Max": _fmt(values.max()),
            })


        _show_table(pd.DataFrame(rows))
    else:
        note("Tidak ditemukan variabel numerik pada dataset aktif.", "info")


    section(
        "STATISTIK KATEGORIKAL",
        "Jumlah kategori dan kategori yang paling sering muncul",
    )


    if categorical_cols:
        rows = []


        for col in categorical_cols:
            values = df[col].dropna().astype(str)
            modes = values.mode()


            rows.append({
                "Variabel": str(col),
                "Jumlah Data": len(values),
                "Jumlah Kategori": values.nunique(),
                "Modus": str(modes.iloc[0])[:80] if not modes.empty else "—",
                "Frekuensi Modus": (
                    int((values == modes.iloc[0]).sum())
                    if not modes.empty else 0
                ),
            })


        _show_table(pd.DataFrame(rows))
    else:
        note("Tidak ditemukan variabel kategorikal.", "info")


    if date_cols:
        section("RINGKASAN TANGGAL", "Rentang waktu pada variabel tanggal")
        rows = []


        for col in date_cols:
            values = pd.to_datetime(
                df[col], errors="coerce", dayfirst=True
            ).dropna()


            rows.append({
                "Variabel": str(col),
                "Jumlah Data": len(values),
                "Tanggal Awal": str(values.min()) if not values.empty else "—",
                "Tanggal Akhir": str(values.max()) if not values.empty else "—",
            })


        _show_table(pd.DataFrame(rows))




# ================================================================
# 3. DISTRIBUSI VARIABEL
# ================================================================


def _variable_distribution(df, numeric_cols, categorical_cols):
    section(
        "DISTRIBUSI VARIABEL",
        "Pilih satu variabel untuk melihat sebaran nilai atau frekuensi kategori",
    )


    available = numeric_cols + categorical_cols
    if not available:
        note("Tidak ada variabel numerik atau kategorikal untuk ditampilkan.", "info")
        return


    selected = st.selectbox(
        "Variabel yang dianalisis",
        options=available,
        key="m2_distribution_variable",
    )


    if selected in numeric_cols:
        values = _numeric_text(df[selected]).dropna()


        if values.empty:
            note("Variabel ini tidak memiliki nilai numerik valid.", "warn")
            return


        st.caption(
            f"Data valid: {len(values):,} · "
            f"Minimum: {_fmt(values.min())} · "
            f"Maksimum: {_fmt(values.max())}"
        )


        if values.nunique() == 1:
            counts = pd.Series(
                [len(values)],
                index=[str(values.iloc[0])],
                name="Frekuensi",
            )
        else:
            bin_count = min(10, max(2, int(np.ceil(np.sqrt(len(values))))))
            categories = pd.cut(values, bins=bin_count, include_lowest=True)
            counts = categories.value_counts(sort=False)
            counts.index = counts.index.astype(str)
            counts.name = "Frekuensi"


        st.bar_chart(counts, height=300, use_container_width=True)


    else:
        counts = df[selected].dropna().astype(str).value_counts().head(20)


        if counts.empty:
            note("Variabel ini tidak memiliki kategori terisi.", "warn")
            return


        st.caption(
            f"Menampilkan maksimal 20 kategori teratas dari "
            f"{df[selected].nunique(dropna=True):,} kategori."
        )
        st.bar_chart(counts.rename("Jumlah"), height=300, use_container_width=True)




# ================================================================
# 4. HUBUNGAN ANTARVARIABEL
# ================================================================


def _variable_relationships(df, numeric_cols):
    section(
        "KORELASI ANTARVARIABEL NUMERIK",
        "Mengukur arah dan kekuatan hubungan antarvariabel numerik",
    )


    if len(numeric_cols) < 2:
        note(
            "Diperlukan minimal dua variabel numerik untuk menghitung korelasi.",
            "info",
        )
        return


    method = st.radio(
        "Metode korelasi",
        options=["pearson", "spearman"],
        format_func=lambda value: value.title(),
        horizontal=True,
        key="m2_correlation_method",
        help="Pearson mengukur hubungan linear; Spearman menggunakan peringkat.",
    )


    correlation = _numeric_frame(df, numeric_cols).corr(
        method=method,
        min_periods=2,
    )


    section("MATRIKS KORELASI", f"Metode {method.title()}")
    display = correlation.copy()
    display.insert(0, "Variabel", display.index.astype(str))
    _show_table(display)


    pairs = []
    for index, first in enumerate(correlation.columns):
        for second in correlation.columns[index + 1:]:
            value = correlation.loc[first, second]
            if pd.notna(value):
                pairs.append((first, second, float(value)))


    if not pairs:
        note(
            "Belum ada pasangan variabel dengan data yang cukup untuk menghitung korelasi.",
            "warn",
        )
        return


    first, second, value = max(pairs, key=lambda item: abs(item[2]))
    magnitude = abs(value)


    if magnitude >= 0.70:
        strength = "kuat"
    elif magnitude >= 0.40:
        strength = "sedang"
    else:
        strength = "lemah"


    direction = "positif" if value > 0 else "negatif"


    note(
        f"Korelasi absolut tertinggi terdapat antara "
        f"<b>{esc(str(first))}</b> dan <b>{esc(str(second))}</b>: "
        f"{direction} {strength} ({value:.3f}). "
        "Korelasi tidak otomatis menunjukkan hubungan sebab-akibat.",
        "info",
    )




# ================================================================
# 5. PEMBENTUKAN / PENETAPAN TARGET
# ================================================================


def _target_distribution(df, target):
    if target not in df.columns:
        return


    values = df[target].dropna()
    if values.empty:
        note("Target belum memiliki nilai terisi.", "warn")
        return


    counts = values.astype(str).value_counts()
    total = int(counts.sum())


    distribution = pd.DataFrame({
        "Kelas / Nilai Target": counts.index,
        "Jumlah": counts.values,
        "Persentase": [
            f"{count / total * 100:.2f}%"
            for count in counts.values
        ],
    })


    _show_table(distribution)
    st.bar_chart(counts.rename("Jumlah"), height=260, use_container_width=True)




def _target_summary():
    target = st.session_state.get("target")
    working = st.session_state.get("df_work")


    if (
        not target
        or not isinstance(working, pd.DataFrame)
        or target not in working.columns
    ):
        return


    section("TARGET AKTIF", "Target yang akan digunakan pada modul berikutnya")
    note(
        f"Target: <b>{esc(str(target))}</b> · Jenis analisis: "
        f"<b>{esc(str(st.session_state.get('problem_type') or '—'))}</b>.",
        "success",
    )


    if st.session_state.get("problem_type") == "classification":
        _target_distribution(working, target)
    else:
        values = _numeric_text(working[target]).dropna()
        if not values.empty:
            st.caption(
                f"Data target valid: {len(values):,} · "
                f"Minimum: {_fmt(values.min())} · "
                f"Maksimum: {_fmt(values.max())}"
            )




def _set_existing_target(df, problem_type):
    """Menetapkan target yang memang sudah tersedia pada dataset."""
    options = list(df.columns)


    if problem_type == "regression":
        numeric_cols, _, _ = _infer_columns(df)
        options = numeric_cols


    if not options:
        note("Tidak ada kolom yang sesuai untuk dijadikan target.", "warn")
        return


    target = st.selectbox(
        "Pilih kolom target yang sudah tersedia",
        options=options,
        key="m2_existing_target",
        help="Gunakan cara ini jika dataset sudah memiliki label/target.",
    )


    if problem_type == "regression":
        values = _numeric_text(df[target]).dropna()
        st.caption(
            f"Data numerik valid: {len(values):,} · "
            f"Minimum: {_fmt(values.min()) if not values.empty else '—'} · "
            f"Maksimum: {_fmt(values.max()) if not values.empty else '—'}"
        )
        valid_target = len(values) >= 2 and values.nunique() >= 2
    else:
        values = df[target].dropna()
        st.caption(
            f"Jumlah data berlabel: {len(values):,} · "
            f"Jumlah kelas: {values.nunique():,}"
        )
        valid_target = len(values) > 0 and values.nunique() >= 2


    if st.button(
        "Tetapkan Target",
        type="primary",
        use_container_width=True,
        key="m2_apply_existing_target",
        disabled=not valid_target,
    ):
        working = st.session_state.get("df_work")
        if not isinstance(working, pd.DataFrame):
            note("Dataset kerja tidak ditemukan.", "error")
            return


        working = _remove_previous_generated_target(working.copy(deep=True))
        st.session_state["df_work"] = working


        _set_target(
            target=target,
            problem_type=problem_type,
            features=[col for col in working.columns if col != target],
            config={
                "generated": False,
                "method": "existing",
                "target": target,
                "problem_type": problem_type,
                "dataset_signature": _dataset_signature(),
            },
        )
        st.rerun()




def _build_rule_based_target(df):
    """Membentuk label biner atau multikelas dari aturan nilai numerik."""
    numeric_cols, _, _ = _infer_columns(df)


    if not numeric_cols:
        note(
            "Tidak ditemukan variabel numerik sebagai sumber aturan pembentukan label.",
            "warn",
        )
        return


    source = st.selectbox(
        "Variabel sumber aturan",
        options=numeric_cols,
        key="m2_rule_source",
        help=(
            "Kolom ini hanya menjadi dasar aturan pembentukan label, "
            "bukan target akhir."
        ),
    )


    values = _numeric_text(df[source])
    valid = values.dropna()


    if valid.empty:
        note("Variabel sumber tidak memiliki nilai numerik valid.", "warn")
        return


    minimum, maximum = float(valid.min()), float(valid.max())
    if minimum == maximum:
        note(
            "Variabel sumber hanya memiliki satu nilai berbeda sehingga "
            "tidak dapat membentuk beberapa kelas.",
            "warn",
        )
        return


    class_type = st.radio(
        "Bentuk klasifikasi",
        options=["Biner", "Multikelas"],
        horizontal=True,
        key="m2_rule_class_type",
    )


    if class_type == "Biner":
        threshold = st.number_input(
            "Nilai batas (threshold)",
            min_value=minimum,
            max_value=maximum,
            value=float(valid.median()),
            step=0.001,
            format="%.3f",
            key="m2_rule_binary_threshold",
        )
        lower_label = st.text_input(
            "Label untuk nilai ≤ threshold",
            value="Rendah",
            key="m2_rule_binary_lower_label",
        ).strip()
        upper_label = st.text_input(
            "Label untuk nilai > threshold",
            value="Tinggi",
            key="m2_rule_binary_upper_label",
        ).strip()


        labels = pd.Series(index=df.index, dtype="object")
        valid_mask = values.notna()
        labels.loc[valid_mask] = np.where(
            values.loc[valid_mask] <= threshold,
            lower_label,
            upper_label,
        )
        rule_description = (
            f"{source} ≤ {threshold:,.3f} → {lower_label}; "
            f"{source} > {threshold:,.3f} → {upper_label}"
        )
        boundaries = [float(threshold)]


    else:
        st.caption(
            f"Rentang nilai sumber: {_fmt(minimum)} sampai {_fmt(maximum)}. "
            "Tentukan dua batas untuk membentuk tiga kelas."
        )
        default_low = float(valid.quantile(0.33))
        default_high = float(valid.quantile(0.67))


        low_default = min(max(default_low, minimum), maximum)
        high_default = min(max(default_high, minimum), maximum)


        if low_default >= high_default:
            low_default = minimum + (maximum - minimum) / 3
            high_default = minimum + 2 * (maximum - minimum) / 3


        low_threshold = st.number_input(
            "Batas kelas Rendah / Sedang",
            min_value=minimum,
            max_value=maximum,
            value=float(low_default),
            step=0.001,
            format="%.3f",
            key="m2_rule_multi_low",
        )
        high_threshold = st.number_input(
            "Batas kelas Sedang / Tinggi",
            min_value=minimum,
            max_value=maximum,
            value=float(max(high_default, low_threshold)),
            step=0.001,
            format="%.3f",
            key="m2_rule_multi_high",
        )


        low_label = st.text_input(
            "Label kelas pertama",
            value="Rendah",
            key="m2_rule_multi_label_1",
        ).strip()
        middle_label = st.text_input(
            "Label kelas kedua",
            value="Sedang",
            key="m2_rule_multi_label_2",
        ).strip()
        high_label = st.text_input(
            "Label kelas ketiga",
            value="Tinggi",
            key="m2_rule_multi_label_3",
        ).strip()


        if low_threshold >= high_threshold:
            note("Batas kedua harus lebih besar daripada batas pertama.", "warn")
            return


        valid_mask = values.notna()
        labels = pd.Series(index=df.index, dtype="object")
        labels.loc[valid_mask] = np.select(
            [
                values.loc[valid_mask] <= low_threshold,
                values.loc[valid_mask] <= high_threshold,
            ],
            [low_label, middle_label],
            default=high_label,
        )
        rule_description = (
            f"{source} ≤ {low_threshold:,.3f} → {low_label}; "
            f"{low_threshold:,.3f} < {source} ≤ {high_threshold:,.3f} "
            f"→ {middle_label}; {source} > {high_threshold:,.3f} → {high_label}"
        )
        boundaries = [float(low_threshold), float(high_threshold)]


    target_name = st.text_input(
        "Nama kolom target baru",
        value="kelas_target",
        key="m2_rule_target_name",
    ).strip()


    st.caption(f"Aturan label: {rule_description}")


    preview_counts = labels.dropna().value_counts()
    section("PRATINJAU LABEL", "Distribusi kelas sebelum target disimpan")
    if not preview_counts.empty:
        _show_table(pd.DataFrame({
            "Label": preview_counts.index,
            "Jumlah": preview_counts.values,
            "Persentase": [
                f"{count / preview_counts.sum() * 100:.2f}%"
                for count in preview_counts.values
            ],
        }))


    missing_count = int(labels.isna().sum())
    if missing_count:
        note(
            f"{missing_count:,} baris tidak memiliki nilai sumber valid; "
            "target pada baris tersebut akan kosong.",
            "warn",
        )


    if preview_counts.size < 2:
        note(
            "Aturan saat ini hanya menghasilkan satu kelas. "
            "Ubah batas atau label agar minimal dua kelas terbentuk.",
            "warn",
        )


    if class_type == "Biner":
        labels_valid = (
            bool(lower_label)
            and bool(upper_label)
            and lower_label != upper_label
        )
    else:
        labels_valid = (
            bool(low_label)
            and bool(middle_label)
            and bool(high_label)
            and len({low_label, middle_label, high_label}) == 3
        )


    if not labels_valid:
        note(
            "Setiap kelas harus memiliki nama yang terisi dan berbeda.",
            "warn",
        )


    if st.button(
        "Bentuk Target Klasifikasi",
        type="primary",
        use_container_width=True,
        key="m2_create_rule_target",
        disabled=(not target_name or not labels_valid or preview_counts.size < 2),
    ):
        working = st.session_state.get("df_work")
        if not isinstance(working, pd.DataFrame):
            note("Dataset kerja tidak ditemukan.", "error")
            return


        working = _remove_previous_generated_target(working.copy(deep=True))
        if target_name in working.columns:
            note(
                f"Nama kolom <b>{esc(target_name)}</b> sudah digunakan. "
                "Gunakan nama lain agar kolom asli tidak tertimpa.",
                "error",
            )
            return


        final_values = _numeric_text(working[source])
        final_valid = final_values.notna()


        if class_type == "Biner":
            final_labels = pd.Series(pd.NA, index=working.index, dtype="object")
            final_labels.loc[final_valid] = np.where(
                final_values.loc[final_valid] <= threshold,
                lower_label,
                upper_label,
            )
            class_labels = [lower_label, upper_label]
        else:
            final_labels = pd.Series(pd.NA, index=working.index, dtype="object")
            final_labels.loc[final_valid] = np.select(
                [
                    final_values.loc[final_valid] <= low_threshold,
                    final_values.loc[final_valid] <= high_threshold,
                ],
                [low_label, middle_label],
                default=high_label,
            )
            class_labels = [low_label, middle_label, high_label]


        if final_labels.dropna().nunique() < 2:
            note("Target hasil aturan hanya memiliki satu kelas.", "error")
            return


        working[target_name] = final_labels
        st.session_state["df_work"] = working


        # Sumber aturan dikeluarkan dari fitur agar tidak terjadi target leakage.
        _set_target(
            target=target_name,
            problem_type="classification",
            features=[
                col for col in working.columns
                if col not in (target_name, source)
            ],
            config={
                "generated": True,
                "method": "rule_based",
                "source": source,
                "target": target_name,
                "class_labels": class_labels,
                "thresholds": boundaries,
                "rule": rule_description,
                "dataset_signature": _dataset_signature(),
            },
        )
        st.rerun()




def _build_mapped_target(df, method_label):
    """Membuat label dari nilai kategori/kejadian yang sudah ada."""
    available = [
        col for col in df.columns
        if df[col].dropna().nunique() >= 2
    ]


    if not available:
        note("Tidak ada kolom dengan nilai yang cukup untuk dipetakan menjadi label.", "warn")
        return


    source = st.selectbox(
        "Kolom sumber nilai/kejadian",
        options=available,
        key=f"m2_{method_label}_source",
        help="Kolom ini menyediakan nilai yang akan dipetakan menjadi label target.",
    )


    observed_values = df[source].dropna().astype(str).value_counts()
    if observed_values.empty:
        note("Kolom sumber tidak memiliki nilai yang dapat dipetakan.", "warn")
        return


    max_categories = 100
    if len(observed_values) > max_categories:
        note(
            f"Kolom memiliki {len(observed_values):,} nilai berbeda. "
            f"Pemetaan manual dibatasi pada {max_categories} nilai teratas; "
            "gunakan kolom kategori yang lebih sesuai.",
            "warn",
        )
        observed_values = observed_values.head(max_categories)


    st.caption(
        "Tentukan label untuk setiap nilai sumber. Cara ini dapat digunakan "
        "untuk pelabelan manual berbasis kategori maupun pemetaan kejadian historis."
    )


    mapping = {}
    for index, raw_value in enumerate(observed_values.index):
        default_label = str(raw_value)
        mapping[raw_value] = st.text_input(
            f"Nilai: {raw_value} ({int(observed_values.loc[raw_value]):,} baris)",
            value=default_label,
            key=f"m2_{method_label}_map_{index}",
        ).strip()


    target_name = st.text_input(
        "Nama kolom target baru",
        value="label_target",
        key=f"m2_{method_label}_target_name",
    ).strip()


    mapped_preview = df[source].astype("string").map(mapping)
    counts = mapped_preview.dropna().value_counts()


    section("PRATINJAU LABEL", "Hasil pemetaan sebelum target disimpan")
    if not counts.empty:
        _show_table(pd.DataFrame({
            "Label": counts.index,
            "Jumlah": counts.values,
            "Persentase": [
                f"{count / counts.sum() * 100:.2f}%"
                for count in counts.values
            ],
        }))


    if len(observed_values) < 2 or counts.empty or counts.index.nunique() < 2:
        note("Pemetaan perlu menghasilkan minimal dua label kelas yang berbeda.", "warn")


    if st.button(
        "Simpan Label Target",
        type="primary",
        use_container_width=True,
        key=f"m2_save_{method_label}_target",
        disabled=(
            not target_name
            or len(set(value for value in mapping.values() if value)) < 2
        ),
    ):
        working = st.session_state.get("df_work")
        if not isinstance(working, pd.DataFrame):
            note("Dataset kerja tidak ditemukan.", "error")
            return


        working = _remove_previous_generated_target(working.copy(deep=True))
        if target_name in working.columns:
            note(
                f"Nama kolom <b>{esc(target_name)}</b> sudah digunakan. "
                "Gunakan nama lain agar kolom asli tidak tertimpa.",
                "error",
            )
            return


        final_labels = working[source].astype("string").map(mapping)
        if final_labels.dropna().nunique() < 2:
            note("Hasil pemetaan harus memiliki minimal dua kelas berbeda.", "error")
            return


        working[target_name] = final_labels
        st.session_state["df_work"] = working


        _set_target(
            target=target_name,
            problem_type="classification",
            features=[
                col for col in working.columns
                if col not in (target_name, source)
            ],
            config={
                "generated": True,
                "method": method_label,
                "source": source,
                "target": target_name,
                "mapping": mapping,
                "dataset_signature": _dataset_signature(),
            },
        )
        st.rerun()




def _target_builder(df):
    section(
        "PEMBENTUKAN VARIABEL TARGET",
        "Tentukan label atau nilai yang ingin diprediksi oleh model",
    )
    note(
        "Dataset asli (df_raw) tidak diubah. Target yang dibentuk akan disimpan "
        "pada dataset kerja (df_work).",
        "info",
    )


    current_problem = st.session_state.get("problem_type")
    if current_problem not in ("classification", "regression"):
        current_problem = "classification"


    problem_type = st.radio(
        "Jenis analisis",
        options=["classification", "regression"],
        format_func=lambda value: (
            "Klasifikasi" if value == "classification" else "Regresi"
        ),
        index=0 if current_problem == "classification" else 1,
        horizontal=True,
        key="m2_problem_type",
    )


    if problem_type == "classification":
        section(
            "JENIS KLASIFIKASI",
            "Pilih pendekatan pembentukan atau penggunaan label",
        )
        target_method = st.radio(
            "Cara memperoleh label",
            options=[
                "Target sudah tersedia",
                "Aturan nilai (threshold)",
                "Pelabelan manual / kejadian",
            ],
            horizontal=False,
            key="m2_classification_method",
        )


        base_df = _remove_previous_generated_target(df.copy(deep=True))


        if target_method == "Target sudah tersedia":
            _set_existing_target(base_df, "classification")
        elif target_method == "Aturan nilai (threshold)":
            _build_rule_based_target(base_df)
        else:
            mapping_method = st.radio(
                "Jenis pemetaan",
                options=["Pelabelan manual", "Kejadian historis"],
                horizontal=True,
                key="m2_mapping_submethod",
            )
            method_key = (
                "manual_labeling"
                if mapping_method == "Pelabelan manual"
                else "event_based"
            )
            _build_mapped_target(base_df, method_key)


        st.caption(
            "Catatan: satu kolom target klasifikasi mewakili satu kelas untuk "
            "setiap baris. Klasifikasi multilabel memerlukan beberapa label "
            "sekaligus dan belum diaktifkan pada alur pemodelan dashboard ini."
        )


    else:
        section(
            "TARGET REGRESI",
            "Pilih target numerik kontinu yang akan diprediksi",
        )
        base_df = _remove_previous_generated_target(df.copy(deep=True))
        _set_existing_target(base_df, "regression")


    st.write("")
    _target_summary()


    current_target = st.session_state.get("target")
    current_df = st.session_state.get("df_work")


    if (
        current_target
        and isinstance(current_df, pd.DataFrame)
        and current_target in current_df.columns
    ):
        if st.button("Hapus Target Aktif", key="m2_clear_target"):
            config = st.session_state.get("m2_target_config")
            cleaned = current_df.copy(deep=True)


            if isinstance(config, dict) and config.get("generated"):
                generated_name = config.get("target")
                if generated_name in cleaned.columns:
                    cleaned = cleaned.drop(columns=[generated_name])


            st.session_state["df_work"] = cleaned
            st.session_state["target"] = None
            st.session_state["problem_type"] = None
            st.session_state["features"] = []
            st.session_state["m2_target_config"] = None
            _invalidate_downstream()
            st.rerun()






# ================================================================
# 6. PEMERIKSAAN DAN PREPROCESSING DATA
# ================================================================


def _apply_preprocessing(working, changed_columns=None, removed_columns=None, message=None):
    """Menyimpan perubahan hanya ke df_work dan menyegarkan hasil lanjutan."""
    changed_columns = set(changed_columns or [])
    removed_columns = set(removed_columns or [])
    config = st.session_state.get("m2_target_config")
    target = st.session_state.get("target")

    # Target hasil aturan/pemetaan harus dibentuk ulang jika kolom sumbernya berubah.
    if isinstance(config, dict) and config.get("generated"):
        source = config.get("source")
        generated_target = config.get("target")
        if source in changed_columns or source in removed_columns or generated_target in removed_columns:
            if generated_target in working.columns:
                working = working.drop(columns=[generated_target])
            st.session_state["target"] = None
            st.session_state["problem_type"] = None
            st.session_state["features"] = []
            st.session_state["m2_target_config"] = None
            note(
                "Target turunan dihapus karena variabel sumbernya berubah. "
                "Bentuk kembali target setelah preprocessing selesai.",
                "warn",
            )

    # Jika target aktif dihapus, bersihkan konfigurasi target.
    target = st.session_state.get("target")
    if target and target not in working.columns:
        st.session_state["target"] = None
        st.session_state["problem_type"] = None
        st.session_state["features"] = []
        st.session_state["m2_target_config"] = None

    st.session_state["df_work"] = working.copy(deep=True)

    target = st.session_state.get("target")
    if target and target in working.columns:
        old_features = st.session_state.get("features", [])
        valid_features = [col for col in old_features if col in working.columns and col != target]
        # Kolom baru/tidak terdaftar tetap tersedia sebagai kandidat fitur.
        for col in working.columns:
            if col != target and col not in valid_features:
                valid_features.append(col)
        st.session_state["features"] = valid_features

    _invalidate_downstream()
    if message:
        st.session_state["m2_preprocessing_message"] = message
    st.rerun()


def _post_conversion_statistics(df):
    section("STATISTIK DESKRIPTIF SETELAH KONVERSI", "Ringkasan dihitung dari tipe data pada dataset kerja saat ini")
    numeric_cols, categorical_cols, date_cols = _infer_columns(df)
    if numeric_cols:
        numeric_df = _numeric_frame(df, numeric_cols)
        rows = []
        for col in numeric_cols:
            values = numeric_df[col].dropna()
            if values.empty:
                continue
            rows.append({
                "Variabel": str(col),
                "Tipe Data": str(df[col].dtype),
                "Jumlah Valid": int(values.count()),
                "Mean": _fmt(values.mean()),
                "Median": _fmt(values.median()),
                "Std": _fmt(values.std()),
                "Minimum": _fmt(values.min()),
                "Maksimum": _fmt(values.max()),
            })
        if rows:
            _show_table(pd.DataFrame(rows))
        else:
            note("Belum ada nilai numerik valid setelah konversi.", "info")
    else:
        note("Belum ada variabel numerik pada dataset kerja.", "info")

    if categorical_cols:
        rows = []
        for col in categorical_cols:
            values = df[col].dropna().astype(str)
            rows.append({
                "Variabel": str(col),
                "Jumlah Data": int(values.size),
                "Jumlah Kategori": int(values.nunique()),
                "Kategori Terbanyak": str(values.mode().iloc[0])[:80] if not values.empty else "—",
            })
        section("RINGKASAN KATEGORIKAL", "Jumlah kategori setelah konversi")
        _show_table(pd.DataFrame(rows))

    if date_cols:
        rows = []
        for col in date_cols:
            values = pd.to_datetime(df[col], errors="coerce", dayfirst=True).dropna()
            rows.append({
                "Variabel": str(col),
                "Jumlah Tanggal Valid": int(values.size),
                "Tanggal Awal": str(values.min()) if not values.empty else "—",
                "Tanggal Akhir": str(values.max()) if not values.empty else "—",
            })
        section("RINGKASAN TANGGAL", "Rentang tanggal setelah konversi")
        _show_table(pd.DataFrame(rows))


def _preprocessing_data(df):
    """Fitur tambahan preprocessing; tidak mengubah df_raw atau fungsi lama."""
    flash = st.session_state.pop("m2_preprocessing_message", None)
    if flash:
        note(esc(str(flash)), "success")

    note(
        "Seluruh tindakan pada bagian ini diterapkan ke dataset kerja (df_work). "
        "Dataset asli (df_raw) tetap dipertahankan.",
        "info",
    )

    # A. Konversi tipe data
    with st.expander("1. Konversi Tipe Data", expanded=True):
        section("KONVERSI FORMAT VARIABEL", "Ubah kolom teks menjadi numerik, tanggal, atau kategorikal")
        columns = list(df.columns)
        selected_col = st.selectbox("Pilih variabel yang akan dikonversi", columns, key="m2_convert_column")
        conversion = st.selectbox(
            "Tipe data tujuan",
            ["Numerik", "Tanggal", "Kategorikal (category)", "Teks (string)"],
            key="m2_convert_type",
        )
        if conversion == "Numerik":
            st.caption("Menggunakan parser numerik yang sama dengan Modul 01 untuk membaca format angka koma/titik.")
        if st.button("Terapkan Konversi", key="m2_apply_conversion", type="primary", use_container_width=True):
            working = st.session_state.get("df_work")
            if not isinstance(working, pd.DataFrame) or selected_col not in working.columns:
                note("Dataset kerja atau kolom yang dipilih tidak tersedia.", "error")
            else:
                before_nonempty = int(working[selected_col].notna().sum())
                if conversion == "Numerik":
                    converted = _numeric_text(working[selected_col])
                elif conversion == "Tanggal":
                    converted = pd.to_datetime(working[selected_col], errors="coerce", dayfirst=True)
                elif conversion == "Kategorikal (category)":
                    converted = working[selected_col].astype("category")
                else:
                    converted = working[selected_col].astype("string")
                invalid = max(0, before_nonempty - int(converted.notna().sum()))
                working[selected_col] = converted
                _apply_preprocessing(
                    working,
                    changed_columns=[selected_col],
                    message=f"Konversi kolom '{selected_col}' berhasil. Nilai yang menjadi kosong/tidak valid: {invalid:,}.",
                )

    # B. Pemeriksaan dan penanganan missing values
    with st.expander("2. Missing Value Handling", expanded=False):
        missing_counts = df.isna().sum()
        missing_table = pd.DataFrame({
            "Variabel": [str(col) for col in df.columns],
            "Jumlah Missing": [int(missing_counts[col]) for col in df.columns],
            "Persentase Missing": [f"{missing_counts[col] / max(len(df), 1) * 100:.2f}%" for col in df.columns],
        })
        _show_table(missing_table)
        candidates = [col for col in df.columns if int(missing_counts[col]) > 0]
        if candidates:
            missing_col = st.selectbox("Pilih variabel yang memiliki data kosong", candidates, key="m2_missing_column")
            is_numeric = pd.api.types.is_numeric_dtype(df[missing_col])
            is_datetime = pd.api.types.is_datetime64_any_dtype(df[missing_col])
            strategies = (["Mean", "Median", "Nilai konstan", "Hapus baris", "Hapus kolom"] if is_numeric
                          else ["Modus", "Nilai konstan", "Hapus baris", "Hapus kolom"])
            strategy = st.selectbox("Metode penanganan", strategies, key="m2_missing_strategy")
            constant_value = None
            if strategy == "Nilai konstan":
                constant_value = st.text_input("Nilai pengganti", value="Tidak diketahui", key="m2_missing_constant")
            if st.button("Terapkan Penanganan Missing Value", key="m2_apply_missing", type="primary", use_container_width=True):
                working = st.session_state.get("df_work")
                if not isinstance(working, pd.DataFrame) or missing_col not in working.columns:
                    note("Dataset kerja atau kolom tidak tersedia.", "error")
                else:
                    removed = []
                    changed = []
                    if strategy == "Mean":
                        fill_value = pd.to_numeric(working[missing_col], errors="coerce").mean()
                        if pd.isna(fill_value):
                            note("Mean tidak dapat dihitung karena tidak ada nilai numerik valid.", "error")
                            return
                        working[missing_col] = working[missing_col].fillna(fill_value)
                        changed = [missing_col]
                    elif strategy == "Median":
                        fill_value = pd.to_numeric(working[missing_col], errors="coerce").median()
                        if pd.isna(fill_value):
                            note("Median tidak dapat dihitung karena tidak ada nilai numerik valid.", "error")
                            return
                        working[missing_col] = working[missing_col].fillna(fill_value)
                        changed = [missing_col]
                    elif strategy == "Modus":
                        modes = working[missing_col].mode(dropna=True)
                        if modes.empty:
                            note("Modus tidak dapat dihitung karena tidak ada nilai valid.", "error")
                            return
                        working[missing_col] = working[missing_col].fillna(modes.iloc[0])
                        changed = [missing_col]
                    elif strategy == "Nilai konstan":
                        fill_value = constant_value
                        if is_numeric:
                            try:
                                fill_value = float(constant_value)
                            except (TypeError, ValueError):
                                note("Untuk kolom numerik, nilai konstan harus berupa angka.", "error")
                                return
                        elif is_datetime:
                            fill_value = pd.to_datetime(constant_value, errors="coerce", dayfirst=True)
                            if pd.isna(fill_value):
                                note("Untuk kolom tanggal, masukkan tanggal yang valid, misalnya 2026-01-31.", "error")
                                return
                        if isinstance(working[missing_col].dtype, pd.CategoricalDtype):
                            if fill_value not in working[missing_col].cat.categories:
                                working[missing_col] = working[missing_col].cat.add_categories([fill_value])
                        working[missing_col] = working[missing_col].fillna(fill_value)
                        changed = [missing_col]
                    elif strategy == "Hapus baris":
                        working = working.dropna(subset=[missing_col]).copy()
                    elif strategy == "Hapus kolom":
                        working = working.drop(columns=[missing_col])
                        removed = [missing_col]
                    _apply_preprocessing(
                        working,
                        changed_columns=changed,
                        removed_columns=removed,
                        message=f"Penanganan missing value pada '{missing_col}' dengan metode {strategy} berhasil.",
                    )
        else:
            note("Tidak ditemukan missing value pada dataset kerja.", "success")

    # C. Pemeriksaan dan penghapusan duplikat
    with st.expander("3. Duplicate Handling", expanded=False):
        duplicate_count = int(df.duplicated().sum())
        st.caption(f"Jumlah baris duplikat berdasarkan seluruh kolom: {duplicate_count:,}")
        if duplicate_count:
            if st.button("Hapus Baris Duplikat", key="m2_remove_duplicates", type="primary", use_container_width=True):
                working = st.session_state.get("df_work")
                if isinstance(working, pd.DataFrame):
                    before = len(working)
                    working = working.drop_duplicates(keep="first").copy()
                    removed = before - len(working)
                    _apply_preprocessing(working, message=f"{removed:,} baris duplikat berhasil dihapus. Baris pertama dipertahankan.")
        else:
            note("Tidak ditemukan baris duplikat.", "success")

    # D. Deteksi dan penanganan outlier untuk seluruh variabel numerik
    with st.expander("4. Deteksi Outlier dan Boxplot", expanded=False):
        numeric_cols, _, _ = _infer_columns(df)
        if not numeric_cols:
            note("Tidak ditemukan variabel numerik untuk pemeriksaan outlier.", "info")
        else:
            multiplier = st.number_input(
                "Pengali IQR",
                min_value=0.5,
                max_value=5.0,
                value=1.5,
                step=0.5,
                key="m2_outlier_iqr",
                help="Nilai ini digunakan bersama untuk menghitung batas outlier seluruh variabel numerik.",
            )

            # Hitung batas IQR dan jumlah outlier untuk semua variabel sekaligus.
            outlier_stats = {}
            boxplot_data = []
            summary_rows = []

            for col in numeric_cols:
                values = _numeric_text(df[col])
                valid = values.dropna()

                if len(valid) < 2:
                    summary_rows.append({
                        "Variabel": str(col),
                        "Data Valid": int(len(valid)),
                        "Batas Bawah": "—",
                        "Batas Atas": "—",
                        "Jumlah Outlier": 0,
                        "Persentase Outlier": "—",
                        "Status": "Data tidak cukup",
                    })
                    continue

                q1, q3 = valid.quantile([0.25, 0.75])
                iqr = q3 - q1
                lower_bound = float(q1 - multiplier * iqr)
                upper_bound = float(q3 + multiplier * iqr)
                outlier_mask = values.notna() & (
                    (values < lower_bound) | (values > upper_bound)
                )
                outlier_count = int(outlier_mask.sum())
                percentage = outlier_count / max(len(valid), 1) * 100

                outlier_stats[col] = {
                    "lower": lower_bound,
                    "upper": upper_bound,
                    "count": outlier_count,
                    "valid_count": int(len(valid)),
                    "percentage": percentage,
                }
                boxplot_data.append((str(col), valid.to_numpy()))

                summary_rows.append({
                    "Variabel": str(col),
                    "Data Valid": int(len(valid)),
                    "Batas Bawah": _fmt(lower_bound),
                    "Batas Atas": _fmt(upper_bound),
                    "Jumlah Outlier": outlier_count,
                    "Persentase Outlier": f"{percentage:.2f}%",
                    "Status": "Terdapat outlier" if outlier_count else "Tidak ada outlier",
                })

            total_outliers = sum(item["count"] for item in outlier_stats.values())
            variables_with_outliers = sum(
                item["count"] > 0 for item in outlier_stats.values()
            )
            st.caption(
                f"Variabel numerik diperiksa: {len(numeric_cols):,} · "
                f"Variabel dengan outlier: {variables_with_outliers:,} · "
                f"Total outlier: {total_outliers:,}"
            )

            section(
                "RINGKASAN OUTLIER SELURUH VARIABEL",
                "Hasil deteksi menggunakan metode IQR pada semua variabel numerik",
            )
            _show_table(pd.DataFrame(summary_rows))

            section(
                "BOXPLOT SELURUH VARIABEL NUMERIK",
                "Setiap variabel ditampilkan sekaligus dan menggunakan skala sumbu masing-masing",
            )
            if boxplot_data:
                try:
                    import matplotlib.pyplot as plt

                    plot_height = max(3.4, 0.72 * len(boxplot_data) + 1.2)
                    fig, axes = plt.subplots(
                        nrows=len(boxplot_data),
                        ncols=1,
                        figsize=(11, plot_height),
                        squeeze=False,
                    )
                    fig.patch.set_facecolor("#111111")

                    for index, (column_name, values_array) in enumerate(boxplot_data):
                        ax = axes[index, 0]
                        ax.set_facecolor("#191919")
                        bp = ax.boxplot(
                            values_array,
                            vert=False,
                            patch_artist=True,
                            widths=0.48,
                            medianprops={"color": "#FFF1B8", "linewidth": 2},
                            whiskerprops={"color": "#C8B46A", "linewidth": 1.2},
                            capprops={"color": "#C8B46A", "linewidth": 1.2},
                            boxprops={
                                "facecolor": "#9B7A25",
                                "edgecolor": "#E0C66B",
                                "linewidth": 1.4,
                            },
                            flierprops={
                                "marker": "o",
                                "markerfacecolor": "#D9B84F",
                                "markeredgecolor": "#F2D982",
                                "markersize": 4,
                                "alpha": 0.8,
                            },
                        )
                        ax.set_yticks([])
                        ax.set_ylabel(
                            column_name,
                            color="#E8D99A",
                            rotation=0,
                            ha="right",
                            va="center",
                            labelpad=12,
                            fontsize=9,
                        )
                        ax.tick_params(axis="x", colors="#D8D0B5", labelsize=8)
                        ax.grid(axis="x", color="#6F684F", alpha=0.28, linewidth=0.7)
                        for spine in ax.spines.values():
                            spine.set_color("#75683D")
                            spine.set_linewidth(0.7)

                    fig.subplots_adjust(
                        left=0.28,
                        right=0.98,
                        top=0.98,
                        bottom=0.06,
                        hspace=0.75,
                    )
                    st.pyplot(fig, use_container_width=True)
                    plt.close(fig)
                except Exception as exc:
                    note(
                        f"Boxplot tidak dapat ditampilkan: {esc(str(exc))}",
                        "warn",
                    )
            else:
                note("Tidak ada variabel dengan data numerik valid untuk dibuatkan boxplot.", "info")

            # Penanganan tetap dapat dipilih per variabel, tetapi hasil pemeriksaan
            # dan visualisasinya sudah mencakup seluruh variabel sekaligus.
            actionable_cols = [
                col for col, stats in outlier_stats.items()
                if stats["count"] > 0
            ]
            if actionable_cols:
                section(
                    "PENANGANAN OUTLIER",
                    "Pilih variabel yang akan ditangani setelah meninjau hasil seluruh variabel",
                )
                outlier_col = st.selectbox(
                    "Variabel yang akan ditangani",
                    actionable_cols,
                    format_func=lambda col: (
                        f"{col} — {outlier_stats[col]['count']:,} outlier"
                    ),
                    key="m2_outlier_action_column",
                )
                selected_stats = outlier_stats[outlier_col]
                st.caption(
                    f"Batas bawah: {_fmt(selected_stats['lower'])} · "
                    f"Batas atas: {_fmt(selected_stats['upper'])} · "
                    f"Outlier: {selected_stats['count']:,} "
                    f"({selected_stats['percentage']:.2f}%)"
                )
                outlier_action = st.radio(
                    "Tindakan terhadap outlier",
                    [
                        "Pertahankan",
                        "Hapus baris outlier",
                        "Capping (batasi ke batas IQR)",
                    ],
                    horizontal=False,
                    key="m2_outlier_action",
                )
                if st.button(
                    "Terapkan Penanganan Outlier",
                    key="m2_apply_outlier",
                    type="primary",
                    use_container_width=True,
                    disabled=outlier_action == "Pertahankan",
                ):
                    working = st.session_state.get("df_work")
                    if not isinstance(working, pd.DataFrame) or outlier_col not in working.columns:
                        note("Dataset kerja atau variabel yang dipilih tidak tersedia.", "error")
                    elif outlier_action == "Hapus baris outlier":
                        current_values = _numeric_text(working[outlier_col])
                        keep_mask = current_values.isna() | (
                            (current_values >= selected_stats["lower"])
                            & (current_values <= selected_stats["upper"])
                        )
                        working = working.loc[keep_mask].copy()
                        _apply_preprocessing(
                            working,
                            message=(
                                f"{selected_stats['count']:,} baris outlier pada "
                                f"'{outlier_col}' berhasil dihapus."
                            ),
                        )
                    else:
                        working[outlier_col] = _numeric_text(
                            working[outlier_col]
                        ).clip(
                            selected_stats["lower"],
                            selected_stats["upper"],
                        )
                        _apply_preprocessing(
                            working,
                            changed_columns=[outlier_col],
                            message=(
                                f"Outlier pada '{outlier_col}' berhasil ditangani "
                                "dengan metode capping."
                            ),
                        )
            else:
                note(
                    "Tidak ditemukan outlier pada variabel numerik yang memiliki "
                    "minimal dua data valid berdasarkan batas IQR yang dipilih.",
                    "success",
                )

    # E. Statistik setelah konversi dan preprocessing
    with st.expander("5. Statistik Setelah Preprocessing", expanded=False):
        _post_conversion_statistics(df)

    st.caption("Catatan: penghapusan baris/kolom dan imputasi dapat memengaruhi jumlah data serta hasil analisis. Periksa kembali ringkasan dataset setelah setiap tindakan.")


# ================================================================
# RENDER UTAMA
# ================================================================


def render():
    page_header(
        "MODUL 02",
        "Data Understanding & Overview",
        "Pahami struktur, statistik, distribusi, dan hubungan variabel sebelum preprocessing.",
        "db",
    )


    df = _active_df()
    if df is None:
        note(
            "Belum ada dataset aktif. Silakan unggah dataset melalui "
            "Modul 01 · Dataset Management.",
            "warn",
        )
        module_nav(NAME)
        return


    _sync_target_config()


    numeric_cols, categorical_cols, date_cols = _infer_columns(df)


    tabs = st.tabs([
        "Ringkasan Dataset",
        "Statistik Deskriptif",
        "Distribusi Variabel",
        "Hubungan Variabel",
        "Pemeriksaan & Preprocessing",
        "Pembentukan Target",
    ])


    with tabs[0]:
        _overview_summary(df, numeric_cols, categorical_cols, date_cols)


    with tabs[1]:
        _statistics(df, numeric_cols, categorical_cols, date_cols)


    with tabs[2]:
        _variable_distribution(df, numeric_cols, categorical_cols)


    with tabs[3]:
        _variable_relationships(df, numeric_cols)


    with tabs[4]:
        _preprocessing_data(df)


    with tabs[5]:
        # Ambil ulang df_work agar target builder membaca hasil preprocessing terbaru.
        latest_df = _active_df()
        if latest_df is not None:
            _target_builder(latest_df)


    module_nav(NAME)




main = render



