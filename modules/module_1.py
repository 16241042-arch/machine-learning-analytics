"""Modul 01 - Dataset & Exploratory Data Analysis.

Fokus modul:
- Mengunggah dan mengelola dataset CSV, XLSX, dan XLS.
- Memilih sheet Excel serta mengatur delimiter dan encoding CSV.
- Menampilkan informasi file dan preview dataset.
- Memeriksa masalah kualitas data awal.
- Menyimpan dan mengaktifkan kembali riwayat dataset selama sesi.
- Mengganti, menghapus, dan mengunduh dataset.

Dataset asli (df_raw) dipisahkan dari dataset kerja (df_work).
"""

import csv
import hashlib
import html
import math
import re
from collections import Counter
from datetime import datetime
from io import BytesIO

import numpy as np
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

NAME = "Dataset & Exploratory Data Analysis"
SUPPORTED_TYPES = ["csv", "xlsx", "xls"]

MAX_HISTORY = 20
LARGE_FILE_MB = 50
LARGE_ROWS = 500_000

CSV_ENCODINGS = [
    "utf-8-sig",
    "utf-8",
    "cp1252",
    "latin-1",
]

CSV_SEPARATORS = {
    "Koma (,)": ",",
    "Titik koma (;)": ";",
    "Tab": "\t",
    "Pipa (|)": "|",
    "Otomatis": None,
}


# ---------------------------------------------------------------------
# CSS TAMPILAN MODUL 01 (hanya visual, tidak mengubah logika)
# ---------------------------------------------------------------------

MODULE_CSS = """
<style>
/* ---------- METRIC -> KARTU DASHBOARD ---------- */
[data-testid="stMainBlockContainer"] [data-testid="stMetric"]{
  position:relative; overflow:hidden; height:100%;
  padding:18px 20px 16px; border-radius:16px;
  background:linear-gradient(145deg,#18181C,#121215);
  border:1px solid var(--ln2);
  box-shadow:0 12px 28px rgba(0,0,0,.28);
  transition:border-color .2s, transform .2s, box-shadow .2s;
}
[data-testid="stMainBlockContainer"] [data-testid="stMetric"]::before{
  content:""; position:absolute; top:0; left:0; width:44px; height:3px;
  border-radius:0 0 4px 0;
  background:linear-gradient(90deg,#B8921F,#E8D5A3);
  box-shadow:0 0 12px rgba(212,175,55,.6);
}
[data-testid="stMainBlockContainer"] [data-testid="stMetric"]:hover{
  border-color:var(--ln); transform:translateY(-2px);
  box-shadow:0 16px 34px rgba(212,175,55,.10);
}
[data-testid="stMetricLabel"] p{
  color:var(--mu) !important; font-size:10.5px !important; font-weight:700 !important;
  letter-spacing:1.1px; text-transform:uppercase;
}
[data-testid="stMetricValue"]{
  color:#fff !important; font-size:26px !important; font-weight:800 !important;
  line-height:1.25 !important;
}

/* ---------- TABEL HASIL (Dark Gold, sama dengan modul 2 & 3) ---------- */
.m1-table-wrap{
  width:100%; max-height:440px; overflow:auto;
  border:1px solid rgba(212,175,55,.25); border-radius:13px;
  background:#111113; margin:8px 0 14px;
  scrollbar-width:thin; scrollbar-color:#8C742C #171719;
}
.m1-table-wrap::-webkit-scrollbar{ height:8px; width:8px; }
.m1-table-wrap::-webkit-scrollbar-thumb{ background:rgba(212,175,55,.40); border-radius:8px; }
.m1-table{
  width:100%; min-width:max-content; margin:0;
  border-collapse:separate; border-spacing:0; font-size:12px;
}
.m1-table th{
  position:sticky; top:0; z-index:2; padding:13px 14px;
  text-align:left; white-space:nowrap; color:#E8D99A;
  font-weight:800; letter-spacing:.45px;
  background:#292316; border-bottom:1px solid #8C742C;
}
.m1-table td{
  padding:11px 14px; color:#E8E5DC; white-space:nowrap;
  max-width:360px; overflow:hidden; text-overflow:ellipsis;
  border-bottom:1px solid #292929;
}
.m1-table.wrap td{
  white-space:normal; max-width:520px; line-height:1.55;
  vertical-align:top; overflow:visible;
}
.m1-table th.num, .m1-table td.num{ text-align:right; font-variant-numeric:tabular-nums; }
.m1-table td.idx{ color:#E8D99A; font-weight:700; }
.m1-table tbody tr:nth-child(even) td{ background:#171719; }
.m1-table tbody tr:nth-child(odd) td{ background:#101012; }
.m1-table tbody tr{ transition:background .15s; }
.m1-table tbody tr:hover td{ background:rgba(212,175,55,.09); }
.m1-table tbody tr:last-child td{ border-bottom:0; }

/* ---------- LENCANA STATUS ---------- */
.m1-b{
  display:inline-block; padding:3px 11px; border-radius:30px;
  font-size:10.5px; font-weight:800; letter-spacing:.4px; white-space:nowrap;
  border:1px solid transparent;
}
.m1-b.ok  { color:#4ADE80; background:rgba(74,222,128,.10);  border-color:rgba(74,222,128,.35); }
.m1-b.warn{ color:#FBBF24; background:rgba(251,191,36,.10);  border-color:rgba(251,191,36,.38); }
.m1-b.bad { color:#F87171; background:rgba(248,113,113,.10); border-color:rgba(248,113,113,.38); }

/* ---------- TABEL INTERAKTIF (st.dataframe) ---------- */
[data-testid="stMainBlockContainer"] [data-testid="stDataFrame"]{
  border:1px solid var(--ln2); border-radius:14px; overflow:hidden;
  background:#111113; box-shadow:0 12px 28px rgba(0,0,0,.28);
}

/* ---------- GRAFIK ---------- */
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"]{
  padding:18px 14px 10px; border-radius:16px;
  border:1px solid var(--ln2);
  background:linear-gradient(160deg,#16161A,#111113);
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

/* ---------- TOMBOL & DOWNLOAD ---------- */
[data-testid="stMainBlockContainer"] [data-testid^="stBaseButton"]{ min-height:44px; }
[data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"]:hover{
  box-shadow:0 8px 20px rgba(212,175,55,.14);
}

/* ---------- UPLOADER ---------- */
[data-testid="stFileUploaderDropzone"]{ transition:border-color .2s, background .2s, box-shadow .2s; }
[data-testid="stFileUploaderDropzone"]:hover{
  border-color:var(--gold); background:rgba(212,175,55,.08);
  box-shadow:0 0 30px rgba(212,175,55,.12);
}

/* ---------- INPUT & SELECT ---------- */
.stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="input"]{ min-height:44px; }

@media (max-width:900px){
  [data-testid="stMetricValue"]{ font-size:21px !important; }
}
</style>
"""

# Status yang ditampilkan sebagai lencana berwarna pada tabel.
_BADGES = {
    "Baik": "ok",
    "Perlu diperiksa": "warn",
    "Tidak valid": "bad",
}


# ---------------------------------------------------------------------
# UTILITAS UMUM
# ---------------------------------------------------------------------

def _get_history():
    history = st.session_state.get("m1_dataset_history", [])
    if not isinstance(history, list):
        history = []
    return history


def _set_history(history):
    st.session_state["m1_dataset_history"] = history[:MAX_HISTORY]


def _format_size(size):
    size = int(size or 0)

    if size >= 1024 ** 3:
        return f"{size / (1024 ** 3):.2f} GB"
    if size >= 1024 ** 2:
        return f"{size / (1024 ** 2):.2f} MB"
    if size >= 1024:
        return f"{size / 1024:.2f} KB"

    return f"{size} byte"


def _file_hash(file_bytes):
    return hashlib.sha256(file_bytes).hexdigest()


def _csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8-sig")


def _display_value(value):
    try:
        if pd.isna(value):
            return "—"
    except (TypeError, ValueError):
        pass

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


def _table_card(title, subtitle, headers, rows):
    card(title, table(headers, rows), subtitle)


# ---------------------------------------------------------------------
# TABEL DARK GOLD (tampilan saja)
# ---------------------------------------------------------------------

def _cell_text(value):
    """Format satu sel tabel (hanya tampilan)."""
    if value is None or (np.isscalar(value) and pd.isna(value)):
        return "—", False

    if isinstance(value, (bool, np.bool_)):
        return str(value), False

    if isinstance(value, (int, np.integer)):
        return str(value), True

    if isinstance(value, (float, np.floating)):
        text = f"{value:,.4f}".rstrip("0").rstrip(".")
        return (text if text not in ("", "-0") else "0"), True

    return str(value), False


def _show_table(
    data,
    index=False,
    max_rows=None,
    wrap=False,
    badges=False,
    max_height=None,
):
    """Tabel Dark Gold, tampilannya sama dengan tabel modul 2 dan 3."""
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

        for value, is_num in zip(values, numeric_cols):
            text, value_is_num = _cell_text(value)
            css = ' class="num"' if (is_num or value_is_num) else ""
            badge = _BADGES.get(text) if badges else None

            if badge:
                content = f'<span class="m1-b {badge}">{clean(text)}</span>'
                cells.append(f"<td>{content}</td>")
            else:
                title = "" if wrap else f' title="{clean(text)}"'
                cells.append(f"<td{css}{title}>{clean(text)}</td>")

        rows.append("<tr>" + "".join(cells) + "</tr>")

    table_class = "m1-table wrap" if wrap else "m1-table"
    wrap_style = (
        f' style="max-height:{int(max_height)}px"' if max_height else ""
    )

    # Satu baris tanpa indentasi agar tidak dibaca sebagai code block.
    st.markdown(
        f'<div class="m1-table-wrap"{wrap_style}>'
        f'<table class="{table_class}">'
        f'<thead><tr>{"".join(head)}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody>'
        "</table></div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------
# GRAFIK DARK GOLD (Altair, tampilan saja)
# ---------------------------------------------------------------------

def _style_chart(chart):
    """Gaya seragam untuk semua grafik: latar transparan, grid halus."""
    return (
        chart.configure(background="transparent")
        .configure_view(stroke=None)
        .configure_axis(
            labelColor="#D8D2C2",
            titleColor="#D4AF37",
            domainColor="#45413A",
            gridColor="#2E2D33",
            gridDash=[3, 3],
            tickColor="#45413A",
            labelFontSize=11,
            titleFontSize=11,
            titleFontWeight="bold",
            titlePadding=12,
        )
        .configure_legend(
            labelColor="#D8D2C2",
            titleColor="#D4AF37",
            labelFontSize=10,
            titleFontSize=10,
        )
    )


def _show_chart(chart):
    """Menampilkan grafik tanpa ditimpa tema bawaan Streamlit."""
    try:
        st.altair_chart(
            chart,
            use_container_width=True,
            theme=None,
        )
    except TypeError:
        st.altair_chart(chart, use_container_width=True)


def _bar_chart(
    frame,
    value_label="Nilai",
    horizontal=True,
    height=None,
    color="#D4AF37",
):
    """Grafik batang Dark Gold dengan angka di setiap batang.

    Kolom pertama frame = kategori, kolom kedua = nilai.
    Urutan batang mengikuti urutan data.
    """
    data = frame.iloc[:, :2].copy()
    data.columns = ["Kategori", "Nilai"]

    data["Kategori"] = data["Kategori"].astype(str)
    data["Nilai"] = pd.to_numeric(
        data["Nilai"], errors="coerce"
    ).fillna(0)

    if data.empty:
        note("Tidak ada data untuk divisualisasikan.", "info")
        return

    try:
        import altair as alt
    except ImportError:
        note(
            "Visualisasi membutuhkan Altair. "
            "Pastikan paket altair tersedia di environment dashboard.",
            "warn",
        )
        return

    if height is None:
        height = (
            max(300, 32 * len(data) + 70) if horizontal else 320
        )

    # Label tampilan dipersingkat, nama lengkap tetap ada di tooltip.
    limit = 48 if horizontal else 16

    def shorten_label(value):
        value = str(value)
        if len(value) > limit:
            return value[:limit - 1] + "…"
        return value

    data["Label"] = data["Kategori"].map(shorten_label)

    if data["Label"].duplicated().any():
        data["Label"] = [
            f"{label} ({i + 1})"
            for i, label in enumerate(data["Label"])
        ]

    order = data["Label"].tolist()

    is_integer = bool(
        np.allclose(data["Nilai"], data["Nilai"].round())
    )
    value_format = ",.0f" if is_integer else ",.1f"
    tooltip_format = ",.0f" if is_integer else ",.3f"
    max_value = max(float(data["Nilai"].max()), 1.0)

    tooltip = [
        alt.Tooltip("Kategori:N", title="Kategori"),
        alt.Tooltip(
            "Nilai:Q",
            title=value_label,
            format=tooltip_format,
        ),
    ]

    if horizontal:
        bars = alt.Chart(data).mark_bar(
            color=color,
            cornerRadiusEnd=5,
        ).encode(
            y=alt.Y(
                "Label:N",
                sort=order,
                title=None,
                scale=alt.Scale(paddingInner=0.36, paddingOuter=0.1),
                axis=alt.Axis(
                    labelLimit=360,
                    labelPadding=10,
                    ticks=False,
                    domain=False,
                ),
            ),
            x=alt.X(
                "Nilai:Q",
                title=value_label,
                scale=alt.Scale(
                    domain=[0, max_value * 1.14],
                    nice=False,
                ),
                axis=alt.Axis(
                    format=value_format,
                    tickCount=5,
                    grid=True,
                ),
            ),
            tooltip=tooltip,
        )

        labels = alt.Chart(data).mark_text(
            align="left",
            baseline="middle",
            dx=7,
            color="#E8D99A",
            fontSize=11,
            fontWeight="bold",
        ).encode(
            y=alt.Y("Label:N", sort=order),
            x=alt.X("Nilai:Q"),
            text=alt.Text("Nilai:Q", format=value_format),
        )

    else:
        bars = alt.Chart(data).mark_bar(
            color=color,
            cornerRadiusTopLeft=5,
            cornerRadiusTopRight=5,
        ).encode(
            x=alt.X(
                "Label:N",
                sort=order,
                title=None,
                scale=alt.Scale(paddingInner=0.3, paddingOuter=0.1),
                axis=alt.Axis(
                    labelAngle=-30,
                    labelLimit=140,
                    labelPadding=8,
                    ticks=False,
                    domain=False,
                ),
            ),
            y=alt.Y(
                "Nilai:Q",
                title=value_label,
                scale=alt.Scale(
                    domain=[0, max_value * 1.14],
                    nice=False,
                ),
                axis=alt.Axis(
                    format=value_format,
                    tickCount=5,
                    grid=True,
                ),
            ),
            tooltip=tooltip,
        )

        labels = alt.Chart(data).mark_text(
            align="center",
            baseline="bottom",
            dy=-6,
            color="#E8D99A",
            fontSize=11,
            fontWeight="bold",
        ).encode(
            x=alt.X("Label:N", sort=order),
            y=alt.Y("Nilai:Q"),
            text=alt.Text("Nilai:Q", format=value_format),
        )

    chart = alt.layer(bars, labels).properties(height=height)

    _show_chart(_style_chart(chart))


def _histogram(values, bins=None, color="#D4AF37", height=340):
    """Histogram Dark Gold: batang menempel, sumbu-X berupa angka,
    jumlah di atas batang (bila tidak terlalu rapat), dan garis median."""
    try:
        import altair as alt
    except ImportError:
        note(
            "Visualisasi membutuhkan Altair. "
            "Pastikan paket altair tersedia di environment dashboard.",
            "warn",
        )
        return

    values = pd.Series(values).dropna()

    if values.empty:
        note("Tidak ada nilai numerik valid.", "warn")
        return

    bin_count = (
        int(bins)
        if bins
        else min(12, max(6, int(np.sqrt(len(values)))))
    )
    hist, edges = np.histogram(values, bins=bin_count)

    span = float(edges[-1] - edges[0])
    decimals = 0 if span >= 50 else (1 if span >= 5 else 2)
    axis_format = f",.{decimals}f"
    tip_decimals = decimals + 1

    data = pd.DataFrame({
        "Awal": edges[:-1],
        "Akhir": edges[1:],
        "Tengah": (edges[:-1] + edges[1:]) / 2,
        "Frekuensi": hist,
        "Dasar": 0,
    })

    data["Rentang"] = [
        f"{a:,.{tip_decimals}f} – {b:,.{tip_decimals}f}"
        for a, b in zip(data["Awal"], data["Akhir"])
    ]

    x_scale = alt.Scale(
        domain=[float(edges[0]), float(edges[-1])],
        nice=False,
    )
    y_scale = alt.Scale(
        domain=[0, max(int(hist.max()), 1) * 1.2],
        nice=False,
    )

    bars = alt.Chart(data).mark_bar(
        color=color,
        opacity=0.92,
        cornerRadiusTopLeft=3,
        cornerRadiusTopRight=3,
        stroke="#111113",
        strokeWidth=1.5,
    ).encode(
        x=alt.X(
            "Awal:Q",
            title="Rentang nilai",
            scale=x_scale,
            axis=alt.Axis(
                format=axis_format,
                tickCount=8,
                labelAngle=0,
                grid=False,
            ),
        ),
        x2="Akhir",
        y=alt.Y(
            "Frekuensi:Q",
            title="Frekuensi",
            scale=y_scale,
            axis=alt.Axis(
                tickMinStep=1,
                format="d",
                tickCount=5,
                grid=True,
            ),
        ),
        y2="Dasar:Q",
        tooltip=[
            alt.Tooltip("Rentang:N", title="Rentang"),
            alt.Tooltip(
                "Frekuensi:Q",
                title="Frekuensi",
                format=",.0f",
            ),
        ],
    )

    layers = [bars]

    # Angka di atas batang hanya bila batang tidak terlalu rapat.
    if bin_count <= 20:
        layers.append(
            alt.Chart(data).transform_filter(
                "datum.Frekuensi > 0"
            ).mark_text(
                dy=-9,
                color="#E8D99A",
                fontSize=10,
                fontWeight="bold",
            ).encode(
                x=alt.X("Tengah:Q", scale=x_scale),
                y=alt.Y("Frekuensi:Q"),
                text=alt.Text("Frekuensi:Q", format=",.0f"),
            )
        )

    median_value = float(values.median())

    median_frame = pd.DataFrame({
        "Median": [median_value],
        "Label": [f"Median {median_value:,.{tip_decimals}f}"],
    })

    near_right = (
        (median_value - float(edges[0])) / max(span, 1e-12) > 0.7
    )

    layers.append(
        alt.Chart(median_frame).mark_rule(
            color="#F0DFA8",
            strokeDash=[6, 4],
            strokeWidth=1.6,
        ).encode(
            x=alt.X("Median:Q", scale=x_scale),
            tooltip=[alt.Tooltip("Label:N", title="Statistik")],
        )
    )

    layers.append(
        alt.Chart(median_frame).mark_text(
            align="right" if near_right else "left",
            baseline="top",
            dx=-6 if near_right else 6,
            color="#F0DFA8",
            fontSize=10,
            fontWeight="bold",
        ).encode(
            x=alt.X("Median:Q", scale=x_scale),
            y=alt.value(4),
            text="Label:N",
        )
    )

    chart = alt.layer(*layers).properties(height=height)

    _show_chart(_style_chart(chart))


# ---------------------------------------------------------------------
# PENAMAAN KOLOM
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

        base = (
            display_name
            if display_name
            else f"Kolom_tanpa_nama_{index + 1}"
        )

        candidate = base
        suffix = 2

        while candidate.casefold() in used:
            candidate = f"{base}__duplikat_{suffix}"
            suffix += 1

        used.add(candidate.casefold())
        result.append(candidate)

    return result, duplicate_names


# ---------------------------------------------------------------------
# PEMBACAAN CSV DAN EXCEL
# ---------------------------------------------------------------------

def _detect_separator(text):
    try:
        dialect = csv.Sniffer().sniff(
            text[:8192],
            delimiters=",;\t|",
        )
        return dialect.delimiter
    except csv.Error:
        return ","


def _read_csv_bytes(file_bytes, encoding="Otomatis", separator="Otomatis"):
    """Membaca CSV dengan encoding dan delimiter yang dapat dipilih."""

    if encoding == "Otomatis":
        encodings = CSV_ENCODINGS
    else:
        encodings = [encoding]

    if separator == "Otomatis":
        separators = [None]
    else:
        separators = [separator]

    errors = []

    for current_encoding in encodings:
        try:
            decoded = file_bytes.decode(current_encoding)

            for current_separator in separators:
                try:
                    sep = (
                        _detect_separator(decoded)
                        if current_separator is None
                        else current_separator
                    )

                    raw = pd.read_csv(
                        BytesIO(file_bytes),
                        encoding=current_encoding,
                        sep=sep,
                        dtype="object",
                        keep_default_na=True,
                        on_bad_lines="error",
                    )

                    if len(raw.columns) == 0:
                        raise ValueError("CSV tidak memiliki kolom.")

                    if len(raw) == 0:
                        raise ValueError(
                            "CSV hanya memiliki header tanpa baris data."
                        )

                    return raw, current_encoding, sep

                except Exception as exc:
                    errors.append(str(exc))

        except UnicodeDecodeError as exc:
            errors.append(str(exc))

    detail = errors[-1] if errors else "Format CSV tidak dikenali."
    raise ValueError(f"CSV tidak dapat dibaca. Detail: {detail}")


def _excel_sheet_names(file_bytes, extension):
    """Mengambil daftar sheet Excel."""
    engine = "xlrd" if extension == "xls" else "openpyxl"

    try:
        excel = pd.ExcelFile(BytesIO(file_bytes), engine=engine)
        return excel.sheet_names
    except ImportError as exc:
        if extension == "xls":
            raise ValueError(
                "File XLS membutuhkan paket xlrd. Jalankan: pip install xlrd"
            ) from exc

        raise ValueError(
            "File XLSX membutuhkan paket openpyxl. "
            "Jalankan: pip install openpyxl"
        ) from exc


def _read_uploaded_file(
    file_bytes,
    file_name,
    encoding="Otomatis",
    separator="Otomatis",
    sheet_name=None,
):
    extension = file_name.rsplit(".", 1)[-1].lower()

    if extension == "csv":
        df, used_encoding, used_separator = _read_csv_bytes(
            file_bytes,
            encoding=encoding,
            separator=separator,
        )

        selected_sheet = None

    elif extension in ("xlsx", "xls"):
        engine = "xlrd" if extension == "xls" else "openpyxl"

        try:
            df = pd.read_excel(
                BytesIO(file_bytes),
                sheet_name=sheet_name,
                engine=engine,
                dtype="object",
            )
        except ImportError as exc:
            if extension == "xls":
                raise ValueError(
                    "File XLS membutuhkan paket xlrd. "
                    "Jalankan: pip install xlrd"
                ) from exc

            raise ValueError(
                "File XLSX membutuhkan paket openpyxl. "
                "Jalankan: pip install openpyxl"
            ) from exc

        used_encoding = "Tidak berlaku"
        used_separator = "Tidak berlaku"
        selected_sheet = sheet_name

    else:
        raise ValueError(
            "Format tidak didukung. Gunakan CSV, XLSX, atau XLS."
        )

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Data tidak dapat dibaca sebagai tabel.")

    if len(df.columns) == 0:
        raise ValueError("Dataset tidak memiliki kolom.")

    original_headers = list(df.columns)
    safe_headers, duplicates = _unique_column_names(original_headers)
    df.columns = safe_headers

    blank_header_count = sum(
        1
        for value in original_headers
        if pd.isna(value) or str(value).strip() == ""
    )

    metadata = {
        "file_name": file_name,
        "file_bytes": file_bytes,
        "file_size": len(file_bytes),
        "file_hash": _file_hash(file_bytes),
        "extension": extension,
        "encoding": used_encoding,
        "separator": used_separator,
        "sheet_name": selected_sheet,
        "duplicate_headers": duplicates,
        "blank_header_count": blank_header_count,
        "original_headers": [
            "" if pd.isna(value) else str(value)
            for value in original_headers
        ],
    }

    return df, metadata


# ---------------------------------------------------------------------
# AKTIVASI DATASET
# ---------------------------------------------------------------------

def _activate_dataset(df, metadata):
    """Mengaktifkan dataset dan menyimpan salinan untuk riwayat sesi."""

    df_raw = df.copy(deep=True)

    set_dataset(df_raw, metadata["file_name"])

    st.session_state["df_raw"] = df_raw.copy(deep=True)
    st.session_state["df_work"] = df_raw.copy(deep=True)

    st.session_state["m1_metadata"] = {
        key: value
        for key, value in metadata.items()
        if key != "file_bytes"
    }

    st.session_state["m1_original_bytes"] = metadata.get("file_bytes")
    st.session_state["m1_loaded_hash"] = metadata.get("file_hash")
    st.session_state["m1_file_size"] = metadata.get("file_size", 0)

    _record_history(metadata, df_raw)


def _record_history(metadata, df):
    """Menyimpan metadata dan salinan dataset agar dapat diaktifkan kembali."""

    history = _get_history()
    file_hash = metadata["file_hash"]

    existing_index = next(
        (
            index
            for index, item in enumerate(history)
            if item.get("hash") == file_hash
        ),
        None,
    )

    item = {
        "name": metadata["file_name"],
        "rows": len(df),
        "columns": len(df.columns),
        "size": metadata["file_size"],
        "loaded_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "hash": file_hash,
        "df": df.copy(deep=True),
        "metadata": {
            key: value
            for key, value in metadata.items()
            if key != "file_bytes"
        },
        "file_bytes": metadata.get("file_bytes"),
    }

    if existing_index is not None:
        history.pop(existing_index)

    history.insert(0, item)
    _set_history(history)


# ---------------------------------------------------------------------
# PEMERIKSAAN KUALITAS DATA
# ---------------------------------------------------------------------

def _parse_numeric_text(series):
    """Membaca angka yang tersimpan sebagai teks dengan koma/titik."""

    def parse_one(value):
        text = (
            str(value)
            .strip()
            .replace("\u00a0", "")
            .replace(" ", "")
        )

        if not text:
            return float("nan")

        text = re.sub(r"[^0-9, .+\-eE]", "", text)
        text = text.replace(" ", "")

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
    numeric_ratio = float(_parse_numeric_text(text).notna().mean())

    date_ratio = float(
        pd.to_datetime(
            text,
            errors="coerce",
            dayfirst=True,
        ).notna().mean()
    )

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
    checks = []

    empty_columns = [
        str(col)
        for col in df.columns
        if df[col].isna().all()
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
                    text,
                    errors="coerce",
                    dayfirst=True,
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
                    _normalized_category(value),
                    set(),
                ).add(value)

            variants = [
                sorted(values)
                for values in normalized_groups.values()
                if len(values) > 1
            ]

            if variants:
                inconsistent_categories.append(
                    f"{col}: "
                    + "; ".join(
                        " / ".join(values[:4])
                        for values in variants[:5]
                    )
                )

            if (text == "").any():
                invalid_values.append(
                    f"{col}: {int((text == '').sum())} teks kosong"
                )

        if pd.api.types.is_numeric_dtype(series):
            numeric = pd.to_numeric(
                series,
                errors="coerce",
            ).dropna()

            non_finite = int(
                (~numeric.map(math.isfinite)).sum()
            )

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
# TAB 1 - UPLOAD DATASET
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
                file_bytes = uploaded_file.getvalue()
                extension = uploaded_file.name.rsplit(".", 1)[-1].lower()

                st.caption(
                    f"File dipilih: {uploaded_file.name} · "
                    f"{_format_size(len(file_bytes))}"
                )

                encoding = "Otomatis"
                separator = "Otomatis"
                sheet_name = None

                if extension == "csv":
                    st.markdown("**Pengaturan CSV**")

                    c1, c2 = st.columns(2)

                    with c1:
                        encoding = st.selectbox(
                            "Encoding",
                            ["Otomatis"] + CSV_ENCODINGS,
                            key="m1_csv_encoding",
                        )

                    with c2:
                        separator_label = st.selectbox(
                            "Delimiter",
                            list(CSV_SEPARATORS.keys()),
                            key="m1_csv_separator",
                        )
                        separator = CSV_SEPARATORS[separator_label]

                elif extension in ("xlsx", "xls"):
                    try:
                        sheets = _excel_sheet_names(
                            file_bytes,
                            extension,
                        )

                        if not sheets:
                            raise ValueError(
                                "File Excel tidak memiliki sheet."
                            )

                        sheet_name = st.selectbox(
                            "Pilih sheet Excel",
                            sheets,
                            key="m1_excel_sheet",
                        )

                    except Exception as exc:
                        note(
                            f"Gagal membaca daftar sheet: {esc(str(exc))}",
                            "error",
                        )
                        return

                if st.button(
                    "Muat Dataset",
                    key="m1_load_button",
                    use_container_width=True,
                    type="primary",
                ):
                    try:
                        file_hash = _file_hash(file_bytes)

                        current_hash = st.session_state.get(
                            "m1_loaded_hash"
                        )

                        if (
                            current_hash == file_hash
                            and st.session_state.get("df_work") is not None
                            and st.session_state.get("ds_name")
                            == uploaded_file.name
                        ):
                            note(
                                "Dataset ini sudah aktif.",
                                "success",
                            )

                        else:
                            df, metadata = _read_uploaded_file(
                                file_bytes,
                                uploaded_file.name,
                                encoding=encoding,
                                separator=separator,
                                sheet_name=sheet_name,
                            )

                            if df.empty:
                                raise ValueError(
                                    "Dataset tidak memiliki baris data."
                                )

                            _activate_dataset(df, metadata)

                            note(
                                f"Dataset berhasil dimuat: "
                                f"<b>{esc(uploaded_file.name)}</b> "
                                f"({len(df):,} baris × "
                                f"{len(df.columns):,} kolom).",
                                "success",
                            )

                            if metadata["duplicate_headers"]:
                                note(
                                    "Nama kolom duplikat ditemukan. "
                                    "Nama internal dibuat unik agar dapat "
                                    "diproses. File asli tetap disimpan utuh.",
                                    "warn",
                                )

                            if metadata["blank_header_count"]:
                                note(
                                    f"Ditemukan {metadata['blank_header_count']} "
                                    "header kosong. Header internal diberi "
                                    "nama sementara.",
                                    "warn",
                                )

                            if df.isna().all().any():
                                empty = df.columns[
                                    df.isna().all()
                                ].tolist()

                                note(
                                    "Kolom tanpa nilai terdeteksi: "
                                    + ", ".join(map(str, empty)),
                                    "warn",
                                )

                            if len(df) >= LARGE_ROWS:
                                note(
                                    "Dataset memiliki jumlah baris sangat "
                                    "besar. Beberapa visualisasi mungkin "
                                    "membutuhkan waktu lebih lama.",
                                    "warn",
                                )

                            if len(file_bytes) >= LARGE_FILE_MB * 1024 ** 2:
                                note(
                                    "Ukuran file cukup besar. Pastikan "
                                    "perangkat memiliki memori yang cukup.",
                                    "warn",
                                )

                    except Exception as exc:
                        note(
                            f"Gagal memuat dataset: {esc(str(exc))}",
                            "error",
                        )

    with right:
        info = table(
            ["Ketentuan", "Keterangan"],
            [
                ("Format", "CSV, XLSX, XLS"),
                ("Encoding CSV", "Otomatis atau manual"),
                ("Delimiter CSV", "Koma, titik koma, tab, pipa"),
                ("Excel", "Dapat memilih sheet"),
                ("Data asli", "Disimpan terpisah dari data kerja"),
                ("Riwayat", "Maksimal 20 dataset per sesi"),
            ],
        )

        card(
            "Informasi Format File",
            info,
            "Pengaturan file dapat disesuaikan sebelum dataset dimuat",
        )

        st.caption(
            "Mengunggah dataset baru akan mengganti dataset aktif. "
            "Dataset sebelumnya tetap tersedia pada riwayat sesi."
        )


# ---------------------------------------------------------------------
# TAB 2 - INFORMASI DAN PREVIEW
# ---------------------------------------------------------------------

def _tab_preview():
    df = st.session_state.get("df_work")

    if df is None:
        note(
            "Belum ada dataset aktif. Silakan unggah dataset terlebih dahulu.",
            "warn",
        )
        return

    metadata = st.session_state.get("m1_metadata") or {}

    size = metadata.get(
        "file_size",
        st.session_state.get("m1_file_size", 0),
    )

    section("DATASET INFORMATION", "Informasi Dataset")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Jumlah Baris", f"{len(df):,}")
    c2.metric("Jumlah Kolom", f"{len(df.columns):,}")
    c3.metric("Ukuran File", _format_size(size))
    c4.metric(
        "Memori Dataset",
        _format_size(df.memory_usage(deep=True).sum()),
    )

    info_rows = [[
        esc(str(st.session_state.get("ds_name") or "—")),
        str(metadata.get("extension", "—")).upper(),
        _format_size(size),
        str(metadata.get("sheet_name") or "—"),
    ]]

    _table_card(
        "Dataset File Details",
        "Informasi sumber file yang sedang aktif",
        ["Nama dataset", "Format", "Ukuran file", "Sheet"],
        info_rows,
    )

    if metadata.get("extension") == "csv":
        st.caption(
            f"Encoding: {metadata.get('encoding', '—')} · "
            f"Delimiter: {repr(metadata.get('separator', '—'))}"
        )

    st.write("")

    section("DATASET PREVIEW", "Pratinjau Dataset")

    preview_count = st.selectbox(
        "Jumlah baris yang ditampilkan",
        [10, 20, 50, 100],
        index=1,
        key="m1_preview_count",
    )

    preview_mode = st.radio(
        "Bagian dataset",
        ["Baris pertama", "Baris terakhir"],
        horizontal=True,
        key="m1_preview_mode",
    )

    if preview_mode == "Baris pertama":
        preview = df.head(preview_count)
    else:
        preview = df.tail(preview_count)

    _show_table(preview, max_height=520)

    st.caption(
        f"Menampilkan {len(preview):,} dari total {len(df):,} baris."
    )


# ---------------------------------------------------------------------
# TAB 3 - STRUKTUR DAN STATISTIK
# ---------------------------------------------------------------------

def _tab_structure_statistics():
    df = st.session_state.get("df_work")

    if df is None:
        note(
            "Unggah dataset terlebih dahulu untuk melihat struktur dan statistik.",
            "warn",
        )
        return

    section("DATA STRUCTURE", "Struktur dan Tipe Data")

    c1, c2, c3 = st.columns(3)

    c1.metric("Jumlah Baris", f"{len(df):,}")
    c2.metric("Jumlah Kolom", f"{len(df.columns):,}")
    c3.metric("Total Sel", f"{df.size:,}")

    structure = pd.DataFrame({
        "Variabel": [str(c) for c in df.columns],
        "Tipe Data": [str(df[c].dtype) for c in df.columns],
        "Data Terisi": [
            int(df[c].notna().sum())
            for c in df.columns
        ],
        "Missing": [
            int(df[c].isna().sum())
            for c in df.columns
        ],
        "Missing (%)": [
            round(float(df[c].isna().mean() * 100), 2)
            for c in df.columns
        ],
        "Nilai Unik": [
            int(df[c].nunique(dropna=True))
            for c in df.columns
        ],
    })

    _show_table(structure, max_height=520)

    st.write("")

    section(
        "INITIAL DESCRIPTIVE STATISTICS",
        "Statistik Deskriptif Awal",
    )

    try:
        desc = (
            df.describe(include="all")
            .transpose()
            .reset_index()
            .rename(columns={"index": "Variabel"})
        )

        _show_table(desc, max_height=520)

    except Exception as exc:
        note(
            f"Statistik deskriptif belum dapat dihitung: {esc(str(exc))}",
            "warn",
        )


# ---------------------------------------------------------------------
# TAB 4 - KUALITAS DATA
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
        "Pemeriksaan otomatis untuk menemukan potensi masalah "
        "kelengkapan, format, konsistensi, dan validitas data."
    )

    metadata = st.session_state.get("m1_metadata") or {}
    checks = _quality_checks(df, metadata)

    st.markdown("**Data Quality Checks**")
    st.caption("Hasil pemeriksaan otomatis dataset")

    _show_table(checks, wrap=True, badges=True, max_height=620)

    issue_count = int((checks["Status"] != "Baik").sum())

    c1, c2 = st.columns(2)

    c1.metric("Jenis Pemeriksaan", len(checks))
    c2.metric("Perlu Ditinjau", issue_count)

    if issue_count:
        note(
            f"Ditemukan <b>{issue_count}</b> jenis pemeriksaan yang "
            "perlu ditinjau. Temuan otomatis merupakan indikasi awal, "
            "bukan keputusan bahwa data pasti salah.",
            "warn",
        )
    else:
        note(
            "Tidak ditemukan masalah pada pemeriksaan kualitas otomatis dasar.",
            "success",
        )


# ---------------------------------------------------------------------
# TAB 5 - DISTRIBUSI WILAYAH
# ---------------------------------------------------------------------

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

        if any(
            re.sub(r"[^a-z0-9]", "", alias.casefold()) in key
            for alias in aliases
        ):
            return col

    return None


def _tab_geographic_distribution():
    df = st.session_state.get("df_work")

    if df is None:
        note(
            "Unggah dataset terlebih dahulu untuk menganalisis distribusi wilayah.",
            "warn",
        )
        return

    section(
        "GEOGRAPHIC DISTRIBUTION",
        "Distribusi Kabupaten/Kota per Provinsi",
    )

    columns = list(df.columns)

    if not columns:
        note(
            "Dataset belum memiliki kolom yang dapat dianalisis.",
            "warn",
        )
        return

    province_guess = _column_guess(
        columns,
        ["provinsi", "province", "nama provinsi", "prov"],
    )

    region_guess = _column_guess(
        columns,
        [
            "kabupaten/kota",
            "kabupaten",
            "kota",
            "nama kabupaten",
            "nama kota",
            "kabkota",
            "kab_kota",
            "regency",
            "city",
        ],
    )

    left, right = st.columns(2)

    with left:
        province_col = st.selectbox(
            "Pilih kolom Provinsi",
            options=columns,
            index=(
                columns.index(province_guess)
                if province_guess in columns else 0
            ),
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

    province_values = (
        df[province_col]
        .astype("string")
        .str.strip()
    )

    valid_province = (
        province_values.notna()
        & province_values.ne("")
    )

    if not valid_province.any():
        note(
            "Kolom provinsi yang dipilih tidak memiliki nilai yang dapat dihitung.",
            "warn",
        )
        return

    if (
        region_col != "— Tidak digunakan —"
        and region_col != province_col
    ):
        region_values = (
            df[region_col]
            .astype("string")
            .str.strip()
        )

        geo = pd.DataFrame({
            "Provinsi": province_values[valid_province],
            "Kabupaten/Kota": region_values[valid_province],
        })

        geo = geo[
            geo["Kabupaten/Kota"].notna()
            & geo["Kabupaten/Kota"].ne("")
        ].drop_duplicates()

        counts = (
            geo.groupby("Provinsi")["Kabupaten/Kota"]
            .nunique()
            .sort_values(ascending=False)
            .rename("Jumlah Kabupaten/Kota")
            .reset_index()
        )

        st.caption(
            "Jumlah wilayah dihitung dari nama kabupaten/kota unik "
            "pada setiap provinsi."
        )

        if not counts.empty:
            c1, c2 = st.columns(2)

            c1.metric(
                "Provinsi teridentifikasi",
                f"{len(counts):,}",
            )

            c2.metric(
                "Kabupaten/Kota unik",
                f"{int(counts['Jumlah Kabupaten/Kota'].sum()):,}",
            )

            _bar_chart(
                counts,
                value_label="Jumlah Kabupaten/Kota",
                horizontal=True,
            )

        _show_table(counts, max_height=520)

    else:
        counts = (
            province_values[valid_province]
            .value_counts()
            .rename_axis("Provinsi")
            .reset_index(name="Jumlah Baris")
        )

        note(
            "Kolom kabupaten/kota belum dipilih. "
            "Grafik menunjukkan jumlah baris per provinsi.",
            "info",
        )

        _bar_chart(
            counts,
            value_label="Jumlah Baris",
            horizontal=True,
        )

        _show_table(counts, max_height=520)


# ---------------------------------------------------------------------
# TAB 6 - DISTRIBUSI VARIABEL
# ---------------------------------------------------------------------

def _tab_variable_distribution():
    df = st.session_state.get("df_work")

    if df is None:
        note(
            "Unggah dataset terlebih dahulu untuk melihat distribusi variabel.",
            "warn",
        )
        return

    section(
        "VARIABLE DISTRIBUTION",
        "Visualisasi Distribusi Variabel",
    )

    if len(df.columns) == 0:
        note(
            "Dataset tidak memiliki variabel untuk divisualisasikan.",
            "warn",
        )
        return

    selected = st.selectbox(
        "Pilih variabel yang ingin dianalisis",
        options=list(df.columns),
        key="m1_distribution_variable",
    )

    series = df[selected]
    non_null = series.dropna()

    if non_null.empty:
        note(
            "Variabel ini seluruh nilainya kosong.",
            "warn",
        )
        return

    numeric = (
        pd.to_numeric(series, errors="coerce")
        if pd.api.types.is_numeric_dtype(series)
        else _parse_numeric_text(series.dropna()).reindex(series.index)
    )

    numeric_ratio = float(
        numeric.notna().sum() / max(series.notna().sum(), 1)
    )

    if (
        pd.api.types.is_numeric_dtype(series)
        or numeric_ratio >= 0.85
    ):
        values = numeric.dropna()

        if values.empty:
            note(
                "Tidak ada nilai numerik valid pada variabel yang dipilih.",
                "warn",
            )
            return

        bins = st.slider(
            "Jumlah kelompok histogram",
            min_value=5,
            max_value=40,
            value=20,
            step=1,
            key="m1_hist_bins",
        )

        if values.nunique() <= 1:
            counts = pd.DataFrame({
                "Nilai": [str(values.iloc[0])],
                "Frekuensi": [len(values)],
            })

            _bar_chart(
                counts,
                value_label="Frekuensi",
                horizontal=False,
                height=300,
            )

        else:
            histogram = (
                pd.cut(
                    values,
                    bins=bins,
                    duplicates="drop",
                )
                .value_counts()
                .sort_index()
            )

            hist_frame = (
                histogram.rename_axis("Rentang Nilai")
                .rename("Frekuensi")
                .reset_index()
            )

            hist_frame["Rentang Nilai"] = (
                hist_frame["Rentang Nilai"].astype(str)
            )

            st.caption(
                "Garis putus-putus pada histogram menandai median."
            )

            _histogram(values, bins=bins, height=340)

            _show_table(hist_frame, max_height=420)

        st.caption(
            f"Histogram menggunakan {len(values):,} nilai numerik valid."
        )

    else:
        labels = (
            series.astype("string")
            .fillna("(Missing)")
            .str.strip()
            .replace("", "(Kosong)")
        )

        counts = (
            labels.value_counts()
            .head(25)
            .rename_axis("Kategori")
            .reset_index(name="Frekuensi")
        )

        st.caption(
            "Ditampilkan maksimal 25 kategori dengan frekuensi tertinggi."
        )

        _bar_chart(
            counts,
            value_label="Frekuensi",
            horizontal=True,
        )

        _show_table(counts, max_height=420)


# ---------------------------------------------------------------------
# TAB 7 - PENGELOLAAN DATASET AKTIF
# ---------------------------------------------------------------------

def _tab_dataset_management():
    section(
        "ACTIVE DATASET MANAGEMENT",
        "Pengelolaan Dataset Aktif",
    )

    df = st.session_state.get("df_work")

    if df is None:
        note(
            "Belum ada dataset aktif.",
            "info",
        )
        return

    current_name = st.session_state.get("ds_name") or "dataset"

    st.markdown(f"**Dataset aktif:** {esc(current_name)}")

    st.caption(
        f"{len(df):,} baris · {len(df.columns):,} kolom"
    )

    new_name = st.text_input(
        "Nama dataset",
        value=current_name,
        key="m1_rename_input",
    )

    if st.button(
        "Simpan Nama Dataset",
        key="m1_rename_button",
    ):
        cleaned_name = new_name.strip()

        if not cleaned_name:
            note(
                "Nama dataset tidak boleh kosong.",
                "error",
            )
        else:
            st.session_state["ds_name"] = cleaned_name

            metadata = st.session_state.get("m1_metadata") or {}

            if metadata:
                metadata["display_name"] = cleaned_name
                st.session_state["m1_metadata"] = metadata

            note(
                "Nama dataset berhasil diperbarui.",
                "success",
            )

    st.divider()

    st.markdown("**Hapus dataset aktif**")

    st.caption(
        "Tindakan ini menghapus dataset aktif dan hasil analisis "
        "yang terkait. Riwayat dataset tidak ikut dihapus."
    )

    confirm_delete = st.checkbox(
        "Saya yakin ingin menghapus dataset aktif.",
        key="m1_confirm_delete",
    )

    if st.button(
        "Hapus Dataset Aktif",
        key="m1_delete_active",
        disabled=not confirm_delete,
    ):
        from .state import clear_dataset

        clear_dataset()

        st.session_state["m1_confirm_delete"] = False

        note(
            "Dataset aktif berhasil dihapus. Riwayat tetap tersedia.",
            "success",
        )

        st.rerun()


# ---------------------------------------------------------------------
# TAB 8 - RIWAYAT DAN DOWNLOAD
# ---------------------------------------------------------------------

def _tab_history_download():
    section(
        "DATASET HISTORY",
        "Riwayat Dataset",
    )

    history = _get_history()

    if history:
        history_df = pd.DataFrame([
            {
                "Nama dataset": item["name"],
                "Baris": item["rows"],
                "Kolom": item["columns"],
                "Ukuran": _format_size(item["size"]),
                "Waktu dimuat": item["loaded_at"],
            }
            for item in history
        ])

        _show_table(history_df, max_height=420)

        st.caption(
            "Riwayat tersimpan selama sesi dashboard berlangsung. "
            "Riwayat tidak otomatis tersimpan permanen setelah sesi berakhir."
        )

        st.markdown("**Aktifkan kembali dataset sebelumnya**")

        history_options = [
            (
                f"{index + 1}. {item['name']} "
                f"({item['rows']:,} baris × {item['columns']:,} kolom)"
            )
            for index, item in enumerate(history)
        ]

        selected_label = st.selectbox(
            "Pilih dataset dari riwayat",
            history_options,
            key="m1_history_select",
        )

        selected_index = history_options.index(selected_label)

        if st.button(
            "Aktifkan Dataset Terpilih",
            key="m1_reactivate_button",
        ):
            item = history[selected_index]

            if not isinstance(item.get("df"), pd.DataFrame):
                note(
                    "Salinan dataset tidak tersedia pada riwayat ini.",
                    "error",
                )
            else:
                df = item["df"].copy(deep=True)
                metadata = dict(item.get("metadata") or {})

                metadata.update({
                    "file_name": item["name"],
                    "file_size": item["size"],
                    "file_hash": item["hash"],
                    "file_bytes": item.get("file_bytes"),
                })

                _activate_dataset(df, metadata)

                note(
                    f"Dataset <b>{esc(item['name'])}</b> berhasil diaktifkan kembali.",
                    "success",
                )

                st.rerun()

        st.divider()

        confirm_history_delete = st.checkbox(
            "Saya yakin ingin menghapus seluruh riwayat dataset.",
            key="m1_confirm_history_delete",
        )

        if st.button(
            "Hapus Seluruh Riwayat",
            key="m1_clear_history",
            disabled=not confirm_history_delete,
        ):
            _set_history([])

            st.session_state["m1_confirm_history_delete"] = False

            note(
                "Riwayat dataset berhasil dihapus.",
                "success",
            )

            st.rerun()

    else:
        note(
            "Belum ada riwayat dataset pada sesi ini.",
            "info",
        )

    st.write("")

    section(
        "DATASET DOWNLOAD",
        "Unduh Dataset",
    )

    df_work = st.session_state.get("df_work")
    df_raw = st.session_state.get("df_raw")

    if df_raw is None or df_work is None:
        note(
            "Unggah dataset terlebih dahulu untuk mengaktifkan unduhan.",
            "warn",
        )
        return

    original_name = st.session_state.get("ds_name") or "dataset"
    base_name = original_name.rsplit(".", 1)[0]

    original_bytes = st.session_state.get("m1_original_bytes")

    left, right = st.columns(2, gap="medium")

    with left:
        with panel(
            "m1_original_download",
            "Original Dataset",
            "File sumber yang diunggah tanpa perubahan",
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
            else:
                note(
                    "File asli tidak tersedia untuk dataset ini.",
                    "warn",
                )

    with right:
        with panel(
            "m1_working_download",
            "Working Dataset",
            "Isi dataset kerja saat ini dalam format CSV",
        ):
            st.download_button(
                "Download Dataset Kerja",
                data=_csv_bytes(df_work),
                file_name=f"{base_name}_hasil_preprocessing.csv",
                mime="text/csv",
                use_container_width=True,
                key="m1_download_working",
            )

    st.caption(
        "Dataset asli diunduh dalam format sumber. "
        "Dataset kerja diunduh sebagai CSV."
    )


# ---------------------------------------------------------------------
# RENDER MODUL
# ---------------------------------------------------------------------

def render():
    # CSS tampilan khusus Modul 01 (hanya visual)
    st.markdown(MODULE_CSS, unsafe_allow_html=True)

    page_header(
        "MODUL 01",
        "Dataset & Exploratory Data Analysis",
        (
            "Unggah, kelola, periksa, dan eksplorasi dataset "
            "sebelum melanjutkan ke tahap analisis berikutnya."
        ),
        "db",
    )

    tabs = st.tabs([
        "Upload Dataset",
        "Preview Dataset",
        "Struktur & Statistik",
        "Kualitas Data",
        "Distribusi Wilayah",
        "Distribusi Variabel",
        "Kelola Dataset",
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
        _tab_dataset_management()

    with tabs[7]:
        _tab_history_download()

    module_nav(NAME)
