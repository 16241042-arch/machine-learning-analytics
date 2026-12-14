"""Modul 01 - Dataset & Exploratory Data Analysis.

Fokus modul:
- Mengunggah dan mengelola dataset asli.
- Menampilkan informasi file dan preview dataset.
- Memeriksa masalah kualitas data awal.
- Menyimpan riwayat serta menyediakan unduhan dataset.

Struktur data, statistik deskriptif awal, kualitas data, distribusi wilayah,
dan distribusi variabel dianalisis pada modul ini. Preprocessing dan pembentukan
target dilakukan pada modul berikutnya.

Dataset asli (df_raw) dipisahkan dari dataset kerja (df_work).
"""

import csv
import hashlib
import math
import re
from collections import Counter
from datetime import datetime
from io import BytesIO

import pandas as pd
import streamlit as st

from .state import set_dataset
from .common import (
    card,
    esc,
    module_nav,
    note,
    page_header,
    panel,
    section,
    table,
    ui,
)

NAME = "Dataset & Exploratory Data Analysis"  # Dipertahankan agar kompatibel dengan navigasi common.py saat ini.
SUPPORTED_TYPES = ["csv", "xlsx", "xls"]


# ---------------------------------------------------------------------
# Pembacaan file
# ---------------------------------------------------------------------

def _unique_column_names(columns):
    """Membuat nama kolom internal unik dan mencatat header duplikat."""
    result = []
    seen = Counter()
    used = set()
    duplicate_names = []

    for index, raw_name in enumerate(columns):
        blank = pd.isna(raw_name) or str(raw_name).strip() == ""
        display_name = "" if blank else str(raw_name).strip()
        normalized = display_name.casefold()

        if display_name and seen[normalized]:
            duplicate_names.append(display_name)
        seen[normalized] += 1

        base = display_name if display_name else f"Kolom_tanpa_nama_{index + 1}"
        candidate = base
        suffix = 2

        while candidate.casefold() in used:
            candidate = f"{base}__duplikat_{suffix}"
            suffix += 1

        used.add(candidate.casefold())
        result.append(candidate)

    return result, duplicate_names


def _read_csv_bytes(file_bytes):
    """Membaca CSV dengan beberapa encoding dan delimiter umum."""
    last_error = None

    for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            text = file_bytes.decode(encoding)

            try:
                dialect = csv.Sniffer().sniff(
                    text[:8192], delimiters=",;\t|"
                )
                separator = dialect.delimiter
            except csv.Error:
                separator = ","

            raw = pd.read_csv(
                BytesIO(file_bytes),
                encoding=encoding,
                sep=separator,
                header=None,
                dtype="object",
                keep_default_na=True,
            )

            if raw.empty:
                raise ValueError(
                    "File CSV tidak memiliki header atau baris data."
                )

            headers = raw.iloc[0].tolist()
            df = raw.iloc[1:].reset_index(drop=True).copy()
            df.columns = headers
            return df, encoding, separator

        except Exception as exc:
            last_error = exc

    raise ValueError(f"CSV tidak dapat dibaca. Detail: {last_error}")


def _read_uploaded_file(uploaded_file):
    file_bytes = uploaded_file.getvalue()
    file_name = uploaded_file.name
    extension = file_name.rsplit(".", 1)[-1].lower()

    if extension == "csv":
        df, encoding, separator = _read_csv_bytes(file_bytes)

    elif extension in ("xlsx", "xls"):
        try:
            raw = pd.read_excel(
                BytesIO(file_bytes),
                header=None,
                dtype="object",
            )
        except ImportError as exc:
            if extension == "xls":
                raise ValueError(
                    "File XLS membutuhkan paket xlrd. Aktifkan environment "
                    "proyek lalu jalankan: pip install xlrd"
                ) from exc
            raise

        if raw.empty:
            raise ValueError(
                "File Excel tidak memiliki header atau baris data."
            )

        headers = raw.iloc[0].tolist()
        df = raw.iloc[1:].reset_index(drop=True).copy()
        df.columns = headers
        encoding = "Tidak berlaku"
        separator = "Tidak berlaku"

    else:
        raise ValueError(
            "Format tidak didukung. Gunakan CSV, XLSX, atau XLS."
        )

    original_headers = list(df.columns)
    safe_headers, duplicates = _unique_column_names(original_headers)
    df.columns = safe_headers

    blank_header_count = sum(
        1 for value in original_headers
        if pd.isna(value) or str(value).strip() == ""
    )

    metadata = {
        "file_name": file_name,
        "file_bytes": file_bytes,
        "file_size": len(file_bytes),
        "file_hash": hashlib.sha256(file_bytes).hexdigest(),
        "extension": extension,
        "encoding": encoding,
        "separator": separator,
        "duplicate_headers": duplicates,
        "blank_header_count": blank_header_count,
        "original_headers": [
            "" if pd.isna(value) else str(value)
            for value in original_headers
        ],
    }

    return df, metadata


# ---------------------------------------------------------------------
# Utilitas internal untuk validasi kualitas
# Catatan: hasil deteksi tipe tidak ditampilkan sebagai profiling.
# ---------------------------------------------------------------------

def _parse_numeric_text(series):
    """Membaca angka yang tersimpan sebagai teks dengan koma/titik."""
    def parse_one(value):
        text = str(value).strip().replace("\u00a0", "").replace(" ", "")
        if not text:
            return float("nan")

        text = re.sub(r"[^0-9, .+\-eE]", "", text).replace(" ", "")

        if "," in text and "." in text:
            if text.rfind(",") > text.rfind("."):
                text = text.replace(".", "").replace(",", ".")
            else:
                text = text.replace(",", "")
        elif "," in text:
            parts = text.split(",")
            if len(parts[-1]) <= 6:
                text = "".join(parts[:-1]) + "." + parts[-1]
            else:
                text = "".join(parts)
        elif text.count(".") > 1:
            parts = text.split(".")
            text = "".join(parts[:-1]) + "." + parts[-1]

        try:
            return float(text)
        except (TypeError, ValueError):
            return float("nan")

    return series.map(parse_one).astype("float64")


def _normalized_category(value):
    return re.sub(r"\s+", " ", str(value)).strip().casefold()


def _detect_column_type(series):
    """Deteksi internal untuk membantu pemeriksaan format data."""
    non_null = series.dropna()

    if non_null.empty:
        return "Kosong", "Tidak dapat ditentukan"
    if pd.api.types.is_bool_dtype(series):
        return "Boolean", str(series.dtype)
    if pd.api.types.is_numeric_dtype(series):
        return "Numerik", str(series.dtype)
    if pd.api.types.is_datetime64_any_dtype(series):
        return "Tanggal/Waktu", str(series.dtype)

    text = non_null.astype(str).str.strip()
    numeric_parsed = _parse_numeric_text(text)
    numeric_ratio = float(numeric_parsed.notna().mean())

    date_parsed = pd.to_datetime(text, errors="coerce", dayfirst=True)
    date_ratio = float(date_parsed.notna().mean())

    if numeric_ratio >= 0.85:
        return (
            "Numerik (tersimpan sebagai teks)",
            f"≈ {numeric_ratio:.0%} dapat dibaca sebagai angka",
        )

    if date_ratio >= 0.85:
        return (
            "Tanggal/Waktu (terdeteksi)",
            f"≈ {date_ratio:.0%} dapat dibaca sebagai tanggal",
        )

    unique_count = int(non_null.nunique(dropna=True))
    unique_ratio = unique_count / max(len(non_null), 1)

    if unique_count <= 30 or unique_ratio <= 0.5:
        return "Kategorikal", str(series.dtype)

    return "Teks/Lainnya", str(series.dtype)


def _quality_checks(df, metadata):
    """Pemeriksaan kualitas awal tanpa membuat ringkasan statistik Modul 02."""
    checks = []

    empty_columns = [
        str(col) for col in df.columns if df[col].isna().all()
    ]
    checks.append({
        "Pemeriksaan": "Kolom kosong",
        "Jumlah temuan": len(empty_columns),
        "Detail": (
            ", ".join(empty_columns)
            if empty_columns else "Tidak ditemukan"
        ),
        "Status": "Perlu diperiksa" if empty_columns else "Baik",
    })

    duplicate_headers = metadata.get("duplicate_headers", [])
    blank_headers = int(metadata.get("blank_header_count", 0))
    header_details = []

    if duplicate_headers:
        header_details.append(
            "Duplikat: " + ", ".join(map(str, duplicate_headers[:8]))
        )
    if blank_headers:
        header_details.append(f"Header kosong: {blank_headers}")

    checks.append({
        "Pemeriksaan": "Nama kolom duplikat / kosong",
        "Jumlah temuan": len(duplicate_headers) + blank_headers,
        "Detail": (
            "; ".join(header_details)
            if header_details else "Tidak ditemukan"
        ),
        "Status": "Perlu diperiksa" if header_details else "Baik",
    })

    missing_count = int(df.isna().sum().sum())
    checks.append({
        "Pemeriksaan": "Missing values",
        "Jumlah temuan": missing_count,
        "Detail": f"{missing_count:,} sel kosong",
        "Status": "Perlu diperiksa" if missing_count else "Baik",
    })

    duplicate_rows = int(df.duplicated().sum())
    checks.append({
        "Pemeriksaan": "Duplicate rows",
        "Jumlah temuan": duplicate_rows,
        "Detail": f"{duplicate_rows:,} baris duplikat",
        "Status": "Perlu diperiksa" if duplicate_rows else "Baik",
    })

    format_issues = []
    invalid_values = []
    inconsistent_categories = []

    for col in df.columns:
        series = df[col]
        detected, _ = _detect_column_type(series)
        non_null = series.dropna()

        if (
            pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
        ) and len(non_null):
            text = non_null.astype(str).str.strip()

            if detected == "Numerik (tersimpan sebagai teks)":
                failed = int(_parse_numeric_text(text).isna().sum())
                if failed:
                    format_issues.append(
                        f"{col}: {failed} nilai tidak sesuai pola numerik"
                    )

            elif detected == "Tanggal/Waktu (terdeteksi)":
                parsed = pd.to_datetime(
                    text, errors="coerce", dayfirst=True
                )
                failed = int(parsed.isna().sum())
                if failed:
                    format_issues.append(
                        f"{col}: {failed} nilai tidak terbaca sebagai tanggal"
                    )

            else:
                numeric_probe = _parse_numeric_text(text)
                ratio = float(numeric_probe.notna().mean())
                if 0.20 <= ratio < 0.85:
                    format_issues.append(
                        f"{col}: format campuran (≈ {ratio:.0%} numerik)"
                    )

            normalized_groups = {}
            for value in text.unique():
                normalized_groups.setdefault(
                    _normalized_category(value), set()
                ).add(value)

            variants = [
                sorted(values)
                for values in normalized_groups.values()
                if len(values) > 1
            ]

            if variants:
                inconsistent_categories.append(
                    f"{col}: " + "; ".join(
                        " / ".join(values[:4]) for values in variants[:5]
                    )
                )

            if (text == "").any():
                invalid_values.append(
                    f"{col}: {int((text == '').sum())} teks kosong"
                )

        if pd.api.types.is_numeric_dtype(series):
            numeric = pd.to_numeric(series, errors="coerce").dropna()
            non_finite = int((~numeric.map(math.isfinite)).sum())

            if non_finite:
                invalid_values.append(
                    f"{col}: {non_finite} nilai tak hingga"
                )

            finite = numeric[numeric.map(math.isfinite)]
            if len(finite) >= 4:
                q1, q3 = finite.quantile([0.25, 0.75])
                iqr = q3 - q1

                if iqr > 0:
                    outlier_count = int(
                        (
                            (finite < q1 - 1.5 * iqr)
                            | (finite > q3 + 1.5 * iqr)
                        ).sum()
                    )
                    if outlier_count:
                        invalid_values.append(
                            f"{col}: {outlier_count} indikasi nilai ekstrem "
                            "(IQR; perlu verifikasi, bukan otomatis salah)"
                        )

    checks.extend([
        {
            "Pemeriksaan": "Format data tidak sesuai",
            "Jumlah temuan": len(format_issues),
            "Detail": (
                "; ".join(format_issues)
                if format_issues else "Tidak ditemukan indikasi"
            ),
            "Status": "Perlu diperiksa" if format_issues else "Baik",
        },
        {
            "Pemeriksaan": "Nilai tidak valid",
            "Jumlah temuan": len(invalid_values),
            "Detail": (
                "; ".join(invalid_values)
                if invalid_values else "Tidak ditemukan indikasi dasar"
            ),
            "Status": "Perlu diperiksa" if invalid_values else "Baik",
        },
        {
            "Pemeriksaan": "Kategori tidak konsisten",
            "Jumlah temuan": len(inconsistent_categories),
            "Detail": (
                "; ".join(inconsistent_categories)
                if inconsistent_categories
                else "Tidak ditemukan variasi spasi/kapitalisasi"
            ),
            "Status": (
                "Perlu diperiksa"
                if inconsistent_categories else "Baik"
            ),
        },
    ])

    structure_issues = []
    if len(df.columns) == 0:
        structure_issues.append("Tidak ada kolom")
    if len(df) == 0:
        structure_issues.append("Tidak ada baris data")
    if metadata.get("read_warning"):
        structure_issues.append(str(metadata["read_warning"]))

    checks.append({
        "Pemeriksaan": "Struktur dataset",
        "Jumlah temuan": len(structure_issues),
        "Detail": (
            "; ".join(structure_issues)
            if structure_issues
            else f"{len(df):,} baris × {len(df.columns):,} kolom"
        ),
        "Status": "Tidak valid" if structure_issues else "Baik",
    })

    return pd.DataFrame(checks)


# ---------------------------------------------------------------------
# Riwayat, format tampilan, dan unduhan
# ---------------------------------------------------------------------

def _record_history(metadata, df):
    history = st.session_state.get("m1_dataset_history", [])
    file_hash = metadata["file_hash"]

    if not any(item.get("hash") == file_hash for item in history):
        history.insert(0, {
            "name": metadata["file_name"],
            "rows": len(df),
            "columns": len(df.columns),
            "size": metadata["file_size"],
            "loaded_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "hash": file_hash,
        })

    st.session_state["m1_dataset_history"] = history[:20]


def _csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8-sig")


def _table_card(title, subtitle, headers, rows):
    card(title, table(headers, rows), subtitle)


def _display_value(value):
    if pd.isna(value):
        return "—"
    if isinstance(value, float):
        return f"{value:,.3f}".rstrip("0").rstrip(".")
    return esc(str(value))


def _dataframe_rows(frame, limit=None):
    view = frame.head(limit) if limit is not None else frame
    headers = [esc(str(column)) for column in view.columns]
    rows = [
        [_display_value(value) for value in row]
        for row in view.itertuples(index=False, name=None)
    ]
    return headers, rows


# ---------------------------------------------------------------------
# Tab 1: Upload dataset
# ---------------------------------------------------------------------

def _tab_upload():
    left, right = st.columns([1.5, 1], gap="medium")

    with left:
        with panel(
            "m1_upload",
            "Dataset Upload",
            "Unggah dataset CSV, XLSX, atau XLS",
        ):
            uploaded_file = st.file_uploader(
                "Unggah dataset",
                type=SUPPORTED_TYPES,
                key="m1_file",
                label_visibility="collapsed",
            )

            if uploaded_file is not None:
                try:
                    file_bytes = uploaded_file.getvalue()
                    file_hash = hashlib.sha256(file_bytes).hexdigest()

                    if (
                        st.session_state.get("m1_loaded_hash") == file_hash
                        and st.session_state.get("df_work") is not None
                    ):
                        note(
                            f"Dataset <b>{esc(uploaded_file.name)}</b> sudah aktif.",
                            "success",
                        )
                    else:
                        df, metadata = _read_uploaded_file(uploaded_file)

                        if df.empty:
                            note("Dataset tidak memiliki baris data.", "error")
                        elif len(df.columns) == 0:
                            note("Dataset tidak memiliki kolom.", "error")
                        else:
                            set_dataset(df.copy(), uploaded_file.name)
                            st.session_state["df_raw"] = df.copy(deep=True)
                            st.session_state["df_work"] = df.copy(deep=True)
                            st.session_state["m1_metadata"] = metadata
                            st.session_state["m1_original_bytes"] = file_bytes
                            st.session_state["m1_loaded_hash"] = file_hash
                            st.session_state["m1_file_size"] = len(file_bytes)
                            _record_history(metadata, df)

                            note(
                                f"Dataset berhasil dimuat: "
                                f"<b>{esc(uploaded_file.name)}</b> "
                                f"({len(df):,} baris × {len(df.columns):,} kolom).",
                                "success",
                            )

                            if metadata["duplicate_headers"]:
                                note(
                                    "Nama kolom duplikat ditemukan. Nama internal "
                                    "dibuat unik agar kolom dapat diproses; "
                                    "file asli tetap disimpan utuh.",
                                    "warn",
                                )

                            if metadata["blank_header_count"]:
                                note(
                                    f"Ditemukan {metadata['blank_header_count']} "
                                    "header kosong. Header internal diberi nama sementara.",
                                    "warn",
                                )

                            if df.isna().all().any():
                                empty = df.columns[df.isna().all()].tolist()
                                note(
                                    "Kolom tanpa nilai terdeteksi: "
                                    + ", ".join(map(str, empty)),
                                    "warn",
                                )

                except Exception as exc:
                    note(
                        f"Gagal membaca dataset: {esc(str(exc))}",
                        "error",
                    )

    with right:
        info = table(
            ["Ketentuan", "Keterangan"],
            [
                ("Format", "CSV, XLSX, XLS"),
                ("Encoding CSV", "UTF-8, CP1252, Latin-1"),
                ("Pemisah CSV", "Koma, titik koma, tab, atau |"),
                ("Data asli", "Disimpan terpisah dan tidak diubah"),
            ],
        )
        card(
            "Informasi Format File",
            info,
            "Dataset dapat diperiksa setelah diunggah",
        )


# ---------------------------------------------------------------------
# Tab 2: Informasi file dan preview dataset
# ---------------------------------------------------------------------

def _tab_preview():
    df = st.session_state.get("df_work")

    if df is None:
        note(
            "Belum ada dataset aktif. Silakan unggah dataset terlebih dahulu.",
            "warn",
        )
        return

    metadata = st.session_state.get("m1_metadata", {})
    size = metadata.get(
        "file_size",
        st.session_state.get("m1_file_size", 0),
    )

    size_label = (
        f"{size / (1024 * 1024):.2f} MB"
        if size >= 1024 * 1024
        else f"{size / 1024:.2f} KB"
    )

    section("FILE INFORMATION", "Informasi File Dataset")

    info_rows = [[
        esc(str(st.session_state.get("ds_name", "—"))),
        esc(str(metadata.get("extension", "—")).upper()),
        size_label,
        f"{df.memory_usage(deep=True).sum() / 1024:.2f} KB",
    ]]

    _table_card(
        "Dataset File Details",
        "Informasi sumber file dan penggunaan memori dataset kerja",
        ["Nama file", "Format", "Ukuran file", "Memori dataset kerja"],
        info_rows,
    )

    if metadata.get("extension") == "csv":
        st.caption(
            f"Encoding terdeteksi: {metadata.get('encoding', '—')} · "
            f"Pemisah: {repr(metadata.get('separator', '—'))}"
        )

    st.write("")
    section("DATASET PREVIEW", "Pratinjau Dataset")
    st.caption(
        "Menampilkan 20 baris pertama dari dataset kerja. "
        "Pratinjau ini digunakan untuk melihat isi data, bukan untuk "
        "mengulang ringkasan statistik pada Modul 02."
    )

    headers, rows = _dataframe_rows(df.head(20))
    ui(table(headers, rows))


# ---------------------------------------------------------------------
# Tab 3: Pemeriksaan kualitas dataset
# ---------------------------------------------------------------------

def _tab_quality():
    df = st.session_state.get("df_work")

    if df is None:
        note(
            "Belum ada dataset aktif. Unggah dataset terlebih dahulu.",
            "warn",
        )
        return

    section(
        "DATASET VALIDATION",
        "Pemeriksaan Kualitas Dataset",
    )
    st.caption(
        "Pemeriksaan ini berfokus pada potensi masalah data yang perlu "
        "ditinjau sebelum analisis dan preprocessing. Statistik deskriptif "
        "serta struktur variabel tersedia di Modul 02."
    )

    metadata = st.session_state.get("m1_metadata", {})
    checks = _quality_checks(df, metadata)

    headers, rows = _dataframe_rows(checks)
    _table_card(
        "Data Quality Checks",
        "Pemeriksaan otomatis terhadap kelengkapan, konsistensi, dan validitas awal data",
        headers,
        rows,
    )

    issue_count = int((checks["Status"] != "Baik").sum())

    if issue_count:
        note(
            f"Ditemukan <b>{issue_count}</b> jenis pemeriksaan yang perlu ditinjau. "
            "Temuan otomatis merupakan indikasi awal, bukan keputusan bahwa "
            "data pasti salah. Nilai ekstrem juga tidak otomatis berarti salah.",
            "warn",
        )
    else:
        note(
            "Tidak ditemukan masalah pada pemeriksaan kualitas otomatis dasar.",
            "success",
        )


# ---------------------------------------------------------------------
# Tab 4: Riwayat dan unduhan
# ---------------------------------------------------------------------

def _tab_history_download():
    df_work = st.session_state.get("df_work")
    df_raw = st.session_state.get("df_raw")

    section("DATASET HISTORY", "Riwayat Dataset")
    history = st.session_state.get("m1_dataset_history", [])

    if history:
        history_df = pd.DataFrame([
            {
                "Nama dataset": item["name"],
                "Baris": item["rows"],
                "Kolom": item["columns"],
                "Ukuran (KB)": round(item["size"] / 1024, 2),
                "Waktu dimuat": item["loaded_at"],
            }
            for item in history
        ])

        headers, rows = _dataframe_rows(history_df)
        _table_card(
            "Recently Loaded Datasets",
            "Riwayat dataset yang dimuat selama sesi dashboard ini",
            headers,
            rows,
        )
    else:
        note("Belum ada riwayat dataset pada sesi ini.", "info")

    st.write("")
    section("DATASET DOWNLOAD", "Unduh Dataset")

    if df_raw is None or df_work is None:
        note(
            "Unggah dataset terlebih dahulu untuk mengaktifkan unduhan.",
            "warn",
        )
        return

    original_name = st.session_state.get("ds_name", "dataset")
    base_name = original_name.rsplit(".", 1)[0]
    original_bytes = st.session_state.get("m1_original_bytes")

    left, right = st.columns(2, gap="medium")

    with left:
        with panel(
            "m1_original_download",
            "Original Dataset",
            "File sumber yang diunggah, tanpa perubahan",
        ):
            if original_bytes is not None:
                st.download_button(
                    "Download Dataset Asli",
                    data=original_bytes,
                    file_name=original_name,
                    mime="application/octet-stream",
                    use_container_width=True,
                    key="m1_download_original",
                )

    with right:
        with panel(
            "m1_processed_download",
            "Working Dataset",
            "Isi dataset kerja saat ini dalam format CSV",
        ):
            st.download_button(
                "Download Dataset Hasil Preprocessing",
                data=_csv_bytes(df_work),
                file_name=f"{base_name}_hasil_preprocessing.csv",
                mime="text/csv",
                use_container_width=True,
                key="m1_download_processed",
                help=(
                    "Mengunduh isi df_work saat ini. Jika belum ada preprocessing, "
                    "isinya masih sama dengan dataset awal."
                ),
            )

    st.caption(
        "Dataset asli diunduh dalam format file semula. Dataset kerja diunduh "
        "sebagai CSV. Keduanya disimpan terpisah."
    )




# ---------------------------------------------------------------------
# EDA awal: struktur, statistik, distribusi wilayah, dan variabel
# ---------------------------------------------------------------------

def _tab_structure_statistics():
    df = st.session_state.get("df_work")
    if df is None:
        note("Unggah dataset terlebih dahulu untuk melihat struktur dan statistik.", "warn")
        return

    section("DATA STRUCTURE", "Struktur dan Tipe Data")
    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah Baris", f"{len(df):,}")
    c2.metric("Jumlah Kolom", f"{len(df.columns):,}")
    c3.metric("Total Sel", f"{df.size:,}")

    structure = pd.DataFrame({
        "Variabel": [str(c) for c in df.columns],
        "Tipe Data": [str(df[c].dtype) for c in df.columns],
        "Data Terisi": [int(df[c].notna().sum()) for c in df.columns],
        "Missing": [int(df[c].isna().sum()) for c in df.columns],
        "Missing (%)": [
            round(float(df[c].isna().mean() * 100), 2) for c in df.columns
        ],
        "Nilai Unik": [int(df[c].nunique(dropna=True)) for c in df.columns],
    })
    st.dataframe(structure, use_container_width=True, hide_index=True)

    st.write("")
    section("INITIAL DESCRIPTIVE STATISTICS", "Statistik Deskriptif Awal")
    st.caption(
        "Statistik dihitung langsung dari dataset kerja yang sedang aktif. "
        "Variabel numerik menampilkan ukuran numerik; variabel kategorikal "
        "menampilkan jumlah kategori dan nilai yang paling sering muncul."
    )
    try:
        desc = df.describe(include="all").transpose().reset_index()
        desc = desc.rename(columns={"index": "Variabel"})
        st.dataframe(desc, use_container_width=True, hide_index=True)
    except Exception as exc:
        note(f"Statistik deskriptif belum dapat dihitung: {esc(exc)}", "warn")


def _column_guess(columns, aliases):
    normalized = {
        re.sub(r"[^a-z0-9]", "", str(col).casefold()): col
        for col in columns
    }
    for alias in aliases:
        key = re.sub(r"[^a-z0-9]", "", alias.casefold())
        if key in normalized:
            return normalized[key]
    for col in columns:
        key = re.sub(r"[^a-z0-9]", "", str(col).casefold())
        if any(re.sub(r"[^a-z0-9]", "", a.casefold()) in key for a in aliases):
            return col
    return None


def _tab_geographic_distribution():
    df = st.session_state.get("df_work")
    if df is None:
        note("Unggah dataset terlebih dahulu untuk menganalisis distribusi wilayah.", "warn")
        return

    section("GEOGRAPHIC DISTRIBUTION", "Distribusi Kabupaten/Kota per Provinsi")
    columns = list(df.columns)
    if not columns:
        note("Dataset belum memiliki kolom yang dapat dianalisis.", "warn")
        return

    province_guess = _column_guess(
        columns, ["provinsi", "province", "nama provinsi", "prov"]
    )
    region_guess = _column_guess(
        columns, ["kabupaten/kota", "kabupaten", "kota", "nama kabupaten",
                  "nama kota", "kabkota", "kab_kota", "regency", "city"]
    )
    left, right = st.columns(2)
    with left:
        province_col = st.selectbox(
            "Pilih kolom Provinsi",
            options=columns,
            index=columns.index(province_guess) if province_guess in columns else 0,
            key="m1_geo_province_col",
        )
    with right:
        region_options = ["— Tidak digunakan —"] + columns
        region_default = (
            region_options.index(region_guess)
            if region_guess in region_options else 0
        )
        region_col = st.selectbox(
            "Pilih kolom Kabupaten/Kota",
            options=region_options,
            index=region_default,
            key="m1_geo_region_col",
        )

    province_values = df[province_col].astype("string").str.strip()
    valid_province = province_values.notna() & province_values.ne("")
    if not valid_province.any():
        note("Kolom provinsi yang dipilih tidak memiliki nilai yang dapat dihitung.", "warn")
        return

    if region_col != "— Tidak digunakan —" and region_col != province_col:
        region_values = df[region_col].astype("string").str.strip()
        geo = pd.DataFrame({
            "Provinsi": province_values[valid_province],
            "Kabupaten/Kota": region_values[valid_province],
        })
        geo = geo[
            geo["Kabupaten/Kota"].notna()
            & geo["Kabupaten/Kota"].ne("")
        ].drop_duplicates()
        counts = (
            geo.groupby("Provinsi", dropna=False)["Kabupaten/Kota"]
            .nunique()
            .sort_values(ascending=False)
            .rename("Jumlah Kabupaten/Kota")
            .reset_index()
        )
        st.caption(
            "Jumlah wilayah dihitung dari nama kabupaten/kota unik pada setiap "
            "provinsi. Baris duplikat wilayah tidak dihitung berulang."
        )
        st.dataframe(counts, use_container_width=True, hide_index=True)
        if not counts.empty:
            st.bar_chart(counts.set_index("Provinsi")["Jumlah Kabupaten/Kota"])
            st.metric("Provinsi teridentifikasi", f"{len(counts):,}")
            st.metric(
                "Kabupaten/Kota unik teridentifikasi",
                f"{int(counts['Jumlah Kabupaten/Kota'].sum()):,}",
            )
    else:
        counts = (
            province_values[valid_province]
            .value_counts()
            .rename_axis("Provinsi")
            .reset_index(name="Jumlah Baris")
        )
        note(
            "Kolom kabupaten/kota belum dipilih. Grafik berikut menunjukkan "
            "jumlah baris data per provinsi, bukan jumlah kabupaten/kota unik.",
            "info",
        )
        st.dataframe(counts, use_container_width=True, hide_index=True)
        st.bar_chart(counts.set_index("Provinsi")["Jumlah Baris"])


def _tab_variable_distribution():
    df = st.session_state.get("df_work")
    if df is None:
        note("Unggah dataset terlebih dahulu untuk melihat distribusi variabel.", "warn")
        return

    section("VARIABLE DISTRIBUTION", "Visualisasi Distribusi Variabel")
    if len(df.columns) == 0:
        note("Dataset tidak memiliki variabel untuk divisualisasikan.", "warn")
        return

    selected = st.selectbox(
        "Pilih variabel yang ingin dianalisis",
        options=list(df.columns),
        key="m1_distribution_variable",
    )
    series = df[selected]
    non_null = series.dropna()
    if non_null.empty:
        note("Variabel ini seluruh nilainya kosong sehingga tidak dapat divisualisasikan.", "warn")
        return

    numeric = pd.to_numeric(series, errors="coerce")
    numeric_ratio = float(numeric.notna().sum() / max(series.notna().sum(), 1))
    if pd.api.types.is_numeric_dtype(series) or numeric_ratio >= 0.85:
        values = numeric.dropna()
        if values.empty:
            note("Tidak ada nilai numerik valid pada variabel yang dipilih.", "warn")
            return
        bins = st.slider(
            "Jumlah kelompok histogram",
            min_value=5,
            max_value=40,
            value=20,
            step=1,
            key="m1_hist_bins",
        )
        histogram = pd.cut(values, bins=bins, duplicates="drop").value_counts().sort_index()
        hist_frame = histogram.rename_axis("Rentang Nilai").rename("Frekuensi").reset_index()
        hist_frame["Rentang Nilai"] = hist_frame["Rentang Nilai"].astype(str)
        st.bar_chart(hist_frame.set_index("Rentang Nilai")["Frekuensi"])
        st.caption(
            f"Histogram berdasarkan {len(values):,} nilai numerik yang berhasil dibaca. "
            f"{series.isna().sum():,} nilai kosong/tidak terbaca tidak disertakan."
        )
        st.dataframe(hist_frame, use_container_width=True, hide_index=True)
    else:
        labels = series.astype("string").fillna("(Missing)").str.strip()
        labels = labels.replace("", "(Kosong)")
        counts = labels.value_counts().head(25).rename_axis("Kategori").reset_index(name="Frekuensi")
        st.caption("Ditampilkan maksimal 25 kategori dengan frekuensi tertinggi.")
        st.bar_chart(counts.set_index("Kategori")["Frekuensi"])
        st.dataframe(counts, use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------
# Render modul
# ---------------------------------------------------------------------

def render():
    page_header(
        "MODUL 01",
        "Dataset & Exploratory Data Analysis",
        "Muat dataset, pahami struktur dan kualitas data, serta eksplorasi distribusi wilayah dan variabel.",
        "db",
    )

    tabs = st.tabs([
        "Upload Dataset",
        "Preview Dataset",
        "Struktur & Statistik",
        "Kualitas Data",
        "Distribusi Wilayah",
        "Distribusi Variabel",
        "History & Download",
    ])

    with tabs[0]:
        _tab_upload()

    with tabs[1]:
        _tab_preview()

    with tabs[2]:
        _tab_structure_statistics()

    with tabs[3]:
        _tab_quality()

    with tabs[4]:
        _tab_geographic_distribution()

    with tabs[5]:
        _tab_variable_distribution()

    with tabs[6]:
        _tab_history_download()

    module_nav(NAME)
