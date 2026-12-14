"""Modul 03 - Feature Selection & Data Splitting.

Menggunakan df_work dari Modul 01 dan target/problem_type dari Modul 02.
Menyimpan X_train, X_test, y_train, dan y_test pada state ``split`` agar
dapat digunakan oleh modul pemodelan dan evaluasi berikutnya.
"""

from __future__ import annotations

import hashlib

import pandas as pd
import streamlit as st
from sklearn.model_selection import train_test_split

from .common import (
    kpi_row,
    module_nav,
    note,
    page_header,
    panel,
    section,
    table,
    ui,
)

# Nama route internal dipertahankan agar tidak memutus navigasi app.py.
NAME = "Feature Selection & Data Splitting"

SPLIT_KEY = "split"
FEATURE_KEY = "features"
TARGET_KEY = "target"


def _active_df():
    df = st.session_state.get("df_work")
    if isinstance(df, pd.DataFrame) and not df.empty:
        return df.copy(deep=True)
    return None


def _problem_type():
    value = str(st.session_state.get("problem_type", "classification")).casefold()
    return "regression" if ("regression" in value or "regresi" in value) else "classification"


def _is_classification():
    return _problem_type() == "classification"


def _fmt_number(value):
    return f"{int(value):,}"


def _show_table(frame):
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        note("Belum ada informasi untuk ditampilkan.", "info")
        return
    headers = [str(c) for c in frame.columns]
    rows = []
    for row in frame.itertuples(index=False, name=None):
        rows.append([
            "—" if pd.isna(v) else (
                f"{v:,.3f}" if isinstance(v, float) else str(v)
            )
            for v in row
        ])
    ui(table(headers, rows))


def _dataset_key(df):
    raw = "|".join(map(str, df.columns)) + f"|{df.shape[0]}|{df.shape[1]}"
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:10]


def _identifier_reason(column):
    name = str(column).strip().casefold()
    tokens = {x for x in name.replace("-", "_").replace(" ", "_").split("_") if x}
    identifier_tokens = {
        "id", "kode", "nomor", "no", "nik", "nisn", "rekening",
        "telepon", "telephone", "phone", "postal", "postcode", "zip",
    }
    return bool(tokens.intersection(identifier_tokens)) or name.startswith(("id_", "kode_", "no_"))


def _leakage_review(df, target):
    """Temukan salinan langsung target dan nama kolom yang patut ditinjau."""
    direct_copies = []
    suspicious_names = []
    identifier_columns = []

    target_series = df[target]
    target_tokens = {
        "target", "label", "kelas", "class", "prediksi", "prediction",
        "outcome", "hasil_akhir", "status_akhir", "keputusan",
    }

    for col in df.columns:
        if col == target:
            continue

        try:
            if df[col].equals(target_series):
                direct_copies.append(col)
                continue
        except (TypeError, ValueError):
            pass

        normalized = str(col).strip().casefold().replace("-", "_").replace(" ", "_")
        tokens = {x for x in normalized.split("_") if x}
        if tokens.intersection(target_tokens):
            suspicious_names.append(col)

        if _identifier_reason(col):
            identifier_columns.append(col)

    return direct_copies, suspicious_names, identifier_columns


def _invalidate_model_results():
    """Hapus hasil lama agar tidak tertukar dengan pilihan fitur/split terbaru."""
    keys = (
        "models",
        "results",
        "m5_split_result",
        "m5_feature_selection",
        "m5_cv_config",
        "m3_split_info",
    )
    for key in keys:
        st.session_state.pop(key, None)


def _ratio_to_test_size(label, custom_percent):
    if label == "90:10":
        return 0.10
    if label == "80:20":
        return 0.20
    if label == "70:30":
        return 0.30
    if label == "60:40":
        return 0.40
    return float(custom_percent) / 100.0


def _render_dataset_summary(df):
    target = st.session_state.get(TARGET_KEY)
    features = st.session_state.get(FEATURE_KEY, [])
    kpi_row([
        ("Jumlah baris", _fmt_number(len(df)), "Dataset kerja Modul 01", "rows", ""),
        ("Jumlah variabel", _fmt_number(df.shape[1]), "Kolom tersedia", "rows", ""),
        ("Target aktif", str(target) if target in df.columns else "Belum dipilih",
         "Mengacu Modul 02", "bolt", ""),
        ("Fitur tersimpan", _fmt_number(len(features) if isinstance(features, list) else 0),
         "Pilihan variabel X", "eval", ""),
    ])


def _render_feature_selection(df):
    section(
        "1. PEMILIHAN VARIABEL FITUR (X) DAN TARGET (y)",
        "Tentukan kolom yang digunakan sebagai masukan model dan kolom yang ingin diprediksi.",
    )

    columns = list(df.columns)
    if len(columns) < 2:
        note("Dataset harus memiliki minimal dua kolom: satu target dan setidaknya satu fitur.", "warning")
        return None, []

    current_target = st.session_state.get(TARGET_KEY)
    target_index = columns.index(current_target) + 1 if current_target in columns else 0
    target_options = ["— Pilih variabel target —"] + columns

    target = st.selectbox(
        "Variabel target (y)",
        target_options,
        index=target_index,
        key=f"m3_target_{_dataset_key(df)}",
        help="Target adalah variabel yang akan diprediksi oleh model. Pilihan awal mengikuti Modul 02.",
    )

    if target == "— Pilih variabel target —":
        note("Tentukan target terlebih dahulu di Modul 02 atau pilih target pada bagian ini.", "warning")
        return None, []

    direct_copies, suspicious_names, identifier_columns = _leakage_review(df, target)

    if direct_copies:
        note(
            "Kolom berikut memiliki isi yang sama persis dengan target sehingga dikeluarkan dari pilihan fitur: "
            + ", ".join(map(str, direct_copies)),
            "warning",
        )

    available_features = [
        c for c in columns
        if c != target and c not in direct_copies
    ]

    if suspicious_names:
        note(
            "Periksa kemungkinan kebocoran informasi pada nama kolom berikut sebelum memasukkannya ke X: "
            + ", ".join(map(str, suspicious_names))
            + ". Kolom yang berisi hasil/label setelah kejadian tidak boleh menjadi fitur.",
            "warning",
        )

    if identifier_columns:
        note(
            "Kolom yang tampak seperti ID/kode terdeteksi: "
            + ", ".join(map(str, identifier_columns))
            + ". Pastikan kolom tersebut bukan nomor identitas unik yang membuat model menghafal data.",
            "info",
        )

    saved_features = st.session_state.get(FEATURE_KEY)
    if isinstance(saved_features, (list, tuple)):
        default_features = [
            c for c in saved_features if c in available_features
        ]
    else:
        default_features = list(available_features)

    # Gunakan key berbeda ketika target atau struktur dataset berubah.
    feature_key = f"m3_features_{_dataset_key(df)}_{hashlib.sha1(str(target).encode()).hexdigest()[:6]}"
    features = st.multiselect(
        "Variabel fitur (X)",
        options=available_features,
        default=default_features,
        key=feature_key,
        help="Pilih satu atau lebih variabel yang tersedia sebelum target diketahui.",
    )

    if not features:
        note("Pilih minimal satu variabel fitur selain target.", "warning")
        return target, []

    summary = pd.DataFrame({
        "Peran": ["Target (y)"] + ["Fitur (X)"] * len(features),
        "Variabel": [str(target)] + [str(c) for c in features],
        "Tipe data": [str(df[target].dtype)] + [str(df[c].dtype) for c in features],
        "Nilai kosong": [int(df[target].isna().sum())] + [int(df[c].isna().sum()) for c in features],
    })
    _show_table(summary)

    return target, list(features)


def _render_leakage_check(df, target, features):
    section(
        "2. PEMERIKSAAN DATA LEAKAGE",
        "Pastikan fitur hanya berisi informasi yang tersedia pada saat prediksi dilakukan.",
    )

    direct_copies, suspicious_names, identifier_columns = _leakage_review(df, target)
    target_in_features = target in features
    missing_target = int(df[target].isna().sum())
    checks = [
        ("Target tidak masuk ke fitur X", "Aman" if not target_in_features else "Perlu diperbaiki"),
        ("Salinan langsung target", "Aman" if not direct_copies else f"{len(direct_copies)} kolom terdeteksi"),
        ("Nama fitur yang perlu ditinjau", "Aman" if not set(suspicious_names).intersection(features) else "Perlu ditinjau"),
        ("Kolom identitas/kode", "Tidak terpilih" if not set(identifier_columns).intersection(features) else "Perlu ditinjau"),
    ]
    _show_table(pd.DataFrame(checks, columns=["Pemeriksaan", "Status"]))

    if target_in_features:
        note("Target tidak boleh menjadi bagian dari X. Hapus target dari pilihan fitur.", "error")
        return False

    selected_suspicious = [c for c in suspicious_names if c in features]
    selected_ids = [c for c in identifier_columns if c in features]

    if selected_suspicious:
        note(
            "Fitur yang perlu diperiksa: " + ", ".join(map(str, selected_suspicious))
            + ". Pastikan nilainya bukan informasi yang baru diketahui setelah target terjadi.",
            "warning",
        )
        confirmation = st.checkbox(
            "Saya sudah memeriksa fitur tersebut dan memastikan nilainya tersedia sebelum prediksi.",
            key=f"m3_leakage_confirm_{_dataset_key(df)}",
        )
        if not confirmation:
            return False

    if selected_ids:
        note(
            "Fitur ID/kode terpilih: " + ", ".join(map(str, selected_ids))
            + ". Pastikan bukan identitas unik atau nomor urut yang dapat membuat model menghafal data.",
            "warning",
        )
        id_confirmation = st.checkbox(
            "Saya memastikan kolom ID/kode terpilih memang relevan sebagai fitur.",
            key=f"m3_id_confirm_{_dataset_key(df)}",
        )
        if not id_confirmation:
            return False

    if direct_copies:
        note("Kolom yang sama persis dengan target tidak boleh digunakan sebagai fitur.", "error")
        return False

    if missing_target:
        note(
            f"Target memiliki {missing_target:,} nilai kosong. Baris dengan target kosong akan dikeluarkan dari proses split.",
            "warning",
        )

    note(
        "Pemeriksaan otomatis membantu menemukan pola leakage yang jelas, tetapi tidak dapat mengetahui seluruh hubungan sebab-akibat dari nama kolom saja. Pastikan fitur tidak memuat informasi masa depan.",
        "info",
    )
    return True


def _render_split_settings(df, target, features):
    section(
        "3. PENGATURAN TRAINING DAN TESTING",
        "Data training digunakan untuk melatih model. Data testing disimpan untuk mengukur performa pada data yang belum dilihat model.",
    )

    ratio = st.selectbox(
        "Rasio data training : testing",
        ["90:10", "80:20", "70:30", "60:40", "Custom"],
        index=1,
        key="m3_split_ratio",
    )
    custom_percent = 20
    if ratio == "Custom":
        custom_percent = st.slider(
            "Persentase data testing (%)",
            min_value=10,
            max_value=50,
            value=20,
            step=5,
            key="m3_split_custom",
        )

    test_size = _ratio_to_test_size(ratio, custom_percent)
    random_state = st.number_input(
        "Random state",
        min_value=0,
        max_value=999999,
        value=42,
        step=1,
        key="m3_split_random_state",
        help="Angka yang sama menghasilkan pembagian data yang konsisten.",
    )

    is_classification = _is_classification()
    stratify_enabled = False
    if is_classification:
        stratify_enabled = st.checkbox(
            "Gunakan stratified split (menjaga proporsi kelas)",
            value=True,
            key="m3_split_stratify",
        )
        st.caption("Stratified split direkomendasikan untuk klasifikasi agar proporsi kelas pada training dan testing relatif terjaga.")
    else:
        st.caption("Stratified split tidak digunakan untuk regresi.")

    valid_rows = df[target].notna()
    usable = df.loc[valid_rows, [*features, target]].copy()
    dropped_target = int((~valid_rows).sum())

    if len(usable) < 2:
        note("Data valid tidak cukup untuk dibagi menjadi training dan testing.", "error")
        return

    if usable[features].shape[1] == 0:
        note("Belum ada fitur X yang dipilih.", "error")
        return

    if usable[features].isna().any().any():
        missing_cols = usable[features].columns[usable[features].isna().any()].tolist()
        note(
            "Sebagian fitur masih memiliki nilai kosong: "
            + ", ".join(map(str, missing_cols))
            + ". Modul ini tidak mengisi nilai kosong; tangani melalui tahapan preprocessing sebelum pemodelan.",
            "warning",
        )

    if is_classification:
        class_counts = usable[target].value_counts(dropna=False)
        if len(class_counts) < 2:
            note("Target klasifikasi hanya memiliki satu kelas. Model klasifikasi belum dapat dilatih.", "error")
            return
        if stratify_enabled:
            n_test = max(1, int(round(len(usable) * test_size)))
            n_train = len(usable) - n_test
            if int(class_counts.min()) < 2 or n_test < len(class_counts) or n_train < len(class_counts):
                note(
                    "Stratified split tidak dapat dilakukan karena jumlah anggota kelas atau ukuran data testing/training terlalu sedikit. Ubah rasio atau nonaktifkan stratifikasi setelah mempertimbangkan dampaknya.",
                    "error",
                )
                return

    train_percent = int(round((1 - test_size) * 100))
    test_percent = int(round(test_size * 100))
    kpi_row([
        ("Training", f"{train_percent}%", f"{int(round(len(usable) * (1-test_size))):,} baris perkiraan", "db", ""),
        ("Testing", f"{test_percent}%", f"{int(round(len(usable) * test_size)):,} baris perkiraan", "sup", ""),
        ("Data digunakan", _fmt_number(len(usable)), "Setelah target kosong dikeluarkan", "rows", ""),
    ])

    if st.button(
        "Simpan Fitur dan Lakukan Train-Test Split",
        type="primary",
        use_container_width=True,
        key="m3_run_split",
    ):
        try:
            X = usable[features].copy()
            y = usable[target].copy()

            X_train, X_test, y_train, y_test = train_test_split(
                X,
                y,
                test_size=test_size,
                random_state=int(random_state),
                stratify=y if (is_classification and stratify_enabled) else None,
            )

            if X_train.empty or X_test.empty or y_train.empty or y_test.empty:
                raise ValueError("Hasil training atau testing kosong. Ubah rasio pembagian data.")

            # Sinkronkan pilihan dengan state bersama yang digunakan Modul 02 dan modul berikutnya.
            previous_target = st.session_state.get(TARGET_KEY)
            previous_features = st.session_state.get(FEATURE_KEY)
            st.session_state[TARGET_KEY] = target
            st.session_state[FEATURE_KEY] = list(features)

            if previous_target != target or list(previous_features or []) != list(features):
                _invalidate_model_results()

            st.session_state[SPLIT_KEY] = {
                "X_train": X_train,
                "X_test": X_test,
                "y_train": y_train,
                "y_test": y_test,
                "features": list(features),
                "target": target,
                "problem_type": _problem_type(),
                "random_state": int(random_state),
                "test_size": float(test_size),
                "stratify_enabled": bool(is_classification and stratify_enabled),
                "train_indices": X_train.index.tolist(),
                "test_indices": X_test.index.tolist(),
            }
            st.session_state["m3_split_info"] = {
                "ratio": f"{train_percent}:{test_percent}",
                "rows_total": len(usable),
                "rows_train": len(X_train),
                "rows_test": len(X_test),
                "dropped_target": dropped_target,
            }
            # Hasil model/evaluasi lama tidak boleh dipakai setelah split baru.
            for key in ("models", "results", "m4_model_results", "m5_prediction_result", "m5_what_if_result"):
                st.session_state.pop(key, None)

            st.success("Fitur dan pembagian data berhasil disimpan.")
            st.rerun()
        except Exception as exc:
            note(f"Train-test split gagal: {exc}", "error")


def _render_split_result():
    split = st.session_state.get(SPLIT_KEY)
    info = st.session_state.get("m3_split_info")
    if not isinstance(split, dict) or not info:
        note("Train-test split belum dilakukan. Atur fitur dan rasio, lalu jalankan pembagian data.", "info")
        return

    section(
        "4. HASIL PEMBAGIAN DATA",
        "Hasil ini tersimpan dan siap digunakan oleh proses pemodelan berikutnya.",
    )
    kpi_row([
        ("Data training", _fmt_number(info["rows_train"]), "X_train dan y_train", "db", ""),
        ("Data testing", _fmt_number(info["rows_test"]), "X_test dan y_test", "sup", ""),
        ("Rasio aktual", info["ratio"], "Training : testing", "eda", ""),
        ("Target kosong", _fmt_number(info["dropped_target"]), "Baris yang tidak disertakan", "clean", ""),
    ])

    details = pd.DataFrame([
        ("Target (y)", split["target"]),
        ("Jumlah fitur (X)", len(split["features"])),
        ("Problem type", split["problem_type"]),
        ("Random state", split["random_state"]),
        ("Stratified split", "Ya" if split["stratify_enabled"] else "Tidak"),
    ], columns=["Pengaturan", "Nilai"])
    _show_table(details)

    with st.expander("Lihat variabel fitur yang digunakan"):
        _show_table(pd.DataFrame({"Variabel X": [str(c) for c in split["features"]]}))

    with st.expander("Pratinjau data training"):
        train_preview = split["X_train"].copy()
        train_preview[split["target"]] = split["y_train"]
        st.dataframe(train_preview.head(10), use_container_width=True, hide_index=True)

    with st.expander("Pratinjau data testing"):
        test_preview = split["X_test"].copy()
        test_preview[split["target"]] = split["y_test"]
        st.dataframe(test_preview.head(10), use_container_width=True, hide_index=True)

    note(
        "Modul berikutnya harus melatih model hanya menggunakan X_train dan y_train. "
        "X_test dan y_test digunakan untuk evaluasi setelah model selesai dilatih.",
        "success",
    )


def render():
    page_header(
        "MODUL 03",
        "Feature Selection & Data Splitting",
        "Pilih variabel X dan target y, periksa potensi data leakage, lalu bagi dataset menjadi data training dan testing.",
        "clean",
    )

    df = _active_df()
    if df is None:
        note("Belum ada dataset kerja. Muat dataset melalui Modul 01 terlebih dahulu.", "warning")
        module_nav(NAME)
        return

    _render_dataset_summary(df)

    with st.container(border=True):
        section(
            "ALUR MODUL 03",
            "Modul ini menggunakan dataset kerja dari Modul 01 dan target/problem type dari Modul 02.",
        )
        st.markdown(
            "1. Menentukan variabel fitur (X).  \n"
            "2. Menentukan variabel target (y).  \n"
            "3. Memastikan tidak ada data leakage.  \n"
            "4. Mengatur rasio training dan testing.  \n"
            "5. Default pembagian data 80:20."
        )

    with st.container(border=True):
        target, features = _render_feature_selection(df)

    if target is not None and features:
        with st.container(border=True):
            leakage_ok = _render_leakage_check(df, target, features)

        if leakage_ok:
            with st.container(border=True):
                _render_split_settings(df, target, features)

    with st.container(border=True):
        _render_split_result()

    module_nav(NAME)


main = render
