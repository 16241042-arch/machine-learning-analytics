"""Modul 02 - Data Understanding & Overview.

Fokus:
1. Struktur dataset dan identifikasi tipe variabel.
2. Statistik deskriptif numerik dan kategorikal.
3. Pemeriksaan kualitas data.
4. Rekomendasi awal sebelum preprocessing.

Modul ini hanya membaca df_work dan tidak mengubah dataset,
target, maupun konfigurasi pemodelan.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from .common import (
    kpi_row,
    module_nav,
    note,
    page_header,
    section,
    table,
    ui,
    esc,
)
from .module_1 import _parse_numeric_text as _numeric_text


NAME = "Data Understanding & Overview"


# ================================================================
# CSS TAMPILAN MODUL 02 (hanya visual, tidak mengubah logika)
# ================================================================

MODULE_CSS = """
<style>
/* ---------- TABEL DASHBOARD ---------- */
.m2-scroll{
  overflow-x:auto; margin-bottom:8px; border-radius:14px;
  scrollbar-width:thin; scrollbar-color:rgba(212,175,55,.45) transparent;
}
.m2-scroll::-webkit-scrollbar{ height:8px; }
.m2-scroll::-webkit-scrollbar-thumb{ background:rgba(212,175,55,.40); border-radius:8px; }
.m2-scroll table{ min-width:100%; }
.m2-scroll tbody tr:nth-child(even) td{ background:rgba(255,255,255,.022); }
.m2-scroll tbody tr{ transition:background .15s; }
.m2-scroll tbody tr:hover td{ background:rgba(212,175,55,.075); }
.m2-scroll td, .m2-scroll th{ white-space:nowrap; }

/* ---------- LENCANA STATUS ---------- */
.m2-b{
  display:inline-block; padding:3px 11px; border-radius:30px;
  font-size:10.5px; font-weight:800; letter-spacing:.4px; white-space:nowrap;
  border:1px solid transparent;
}
.m2-b.ok  { color:#4ADE80; background:rgba(74,222,128,.10);  border-color:rgba(74,222,128,.35); }
.m2-b.warn{ color:#FBBF24; background:rgba(251,191,36,.10);  border-color:rgba(251,191,36,.38); }
.m2-b.info{ color:#7DB8FF; background:rgba(96,165,250,.10);  border-color:rgba(96,165,250,.35); }
.m2-b.imp { color:#0B0B0D; background:linear-gradient(135deg,#F0DFA8,#D4AF37); }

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
@media (max-width:900px){
  [data-testid="stMetricValue"]{ font-size:21px !important; }
}

/* ---------- GRAFIK & GAMBAR ---------- */
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"]{
  padding:18px 14px 10px; border-radius:16px;
  border:1px solid var(--ln2);
  background:linear-gradient(160deg,#16161A,#111113);
  box-shadow:0 12px 28px rgba(0,0,0,.28);
}
[data-testid="stMainBlockContainer"] [data-testid="stImage"] img{
  border-radius:16px; border:1px solid var(--ln2);
  box-shadow:0 12px 28px rgba(0,0,0,.30);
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

/* ---------- EXPANDER ---------- */
[data-testid="stExpander"]{
  border:1px solid var(--ln2) !important; border-radius:14px !important;
  background:linear-gradient(160deg,#16161A,#111113) !important;
  overflow:hidden; transition:border-color .2s;
}
[data-testid="stExpander"]:hover{ border-color:var(--ln) !important; }
[data-testid="stExpander"] summary{ padding:12px 16px !important; font-weight:700; }
[data-testid="stExpander"] summary:hover{ background:rgba(212,175,55,.06); }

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

/* ---------- INPUT & TOMBOL ---------- */
.stApp [data-baseweb="select"] > div,
.stApp [data-baseweb="input"]{ min-height:44px; }
[data-testid="stMainBlockContainer"] [data-testid^="stBaseButton"]{ min-height:44px; }
</style>
"""

# Kata status yang ditampilkan sebagai lencana berwarna.
_BADGES = {
    "Baik": "ok",
    "Normal": "ok",
    "Perlu diperiksa": "warn",
    "Perlu ditinjau": "warn",
    "Konstan": "warn",
    "Informasi": "info",
    "Penting": "imp",
}


# ================================================================
# UTILITAS DATA
# ================================================================

def _active_df():
    """Mengambil salinan dataset kerja aktif tanpa mengubah sumber."""
    df = st.session_state.get("df_work")

    if isinstance(df, pd.DataFrame) and not df.empty:
        return df.copy(deep=True)

    return None


def _fmt(value, digits=3):
    if value is None or pd.isna(value):
        return "—"

    if isinstance(value, (int, np.integer)):
        return f"{value:,}"

    if isinstance(value, (float, np.floating)):
        return f"{value:,.{digits}f}"

    return str(value)



def _show_table(data, max_rows=None):
    """Tabel Dark Gold dengan badge status yang benar-benar dirender."""
    frame = (
        data.copy()
        if isinstance(data, pd.DataFrame)
        else pd.DataFrame(data)
    )

    if max_rows is not None:
        frame = frame.head(max_rows)

    if frame.empty:
        note("Belum ada informasi untuk ditampilkan.", "info")
        return

    headers = "".join(
        f"<th>{esc(col)}</th>" for col in frame.columns
    )

    body = []

    for values in frame.itertuples(index=False, name=None):
        cells = []

        for value in values:
            if value is None or (
                np.isscalar(value) and pd.isna(value)
            ):
                content = "—"

            elif isinstance(value, (float, np.floating)):
                content = f"{value:,.3f}"

            elif isinstance(value, (int, np.integer)):
                content = f"{value:,}"

            else:
                text_value = str(value)
                badge = _BADGES.get(text_value)

                if badge:
                    content = (
                        f'<span class="m2-b {badge}">'
                        f'{esc(text_value)}</span>'
                    )
                else:
                    content = esc(text_value)

            cells.append(f"<td>{content}</td>")

        body.append("<tr>" + "".join(cells) + "</tr>")

    html_table = f"""
    <style>
      .m2-table-wrap {{
        width:100%;
        max-height:520px;
        overflow:auto;
        border:1px solid rgba(212,175,55,.25);
        border-radius:13px;
        background:#111113;
        margin:8px 0 14px;
        scrollbar-width:thin;
        scrollbar-color:#8C742C #171719;
      }}
      .m2-table {{
        width:100%;
        min-width:max-content;
        border-collapse:separate;
        border-spacing:0;
        font-size:12px;
      }}
      .m2-table th {{
        position:sticky;
        top:0;
        z-index:2;
        padding:13px 14px;
        text-align:left;
        white-space:nowrap;
        color:#E8D99A;
        font-weight:800;
        letter-spacing:.45px;
        background:#292316;
        border-bottom:1px solid #8C742C;
      }}
      .m2-table td {{
        padding:11px 14px;
        color:#E8E5DC;
        border-bottom:1px solid #292929;
        white-space:nowrap;
      }}
      .m2-table tbody tr:nth-child(even) td {{
        background:#171719;
      }}
      .m2-table tbody tr:nth-child(odd) td {{
        background:#101012;
      }}
      .m2-table tbody tr:hover td {{
        background:rgba(212,175,55,.09);
      }}
      .m2-table tbody tr:last-child td {{
        border-bottom:0;
      }}
    </style>
    <div class="m2-table-wrap">
      <table class="m2-table">
        <thead><tr>{headers}</tr></thead>
        <tbody>{"".join(body)}</tbody>
      </table>
    </div>
    """

    ui(html_table)


# ================================================================
# GRAFIK (Altair, tema Dark Gold)
# ================================================================

def _fill_for(color, horizontal=True):
    """Warna isi batang. Dibuat solid agar batang selalu terisi penuh
    (gradasi bisa gagal dirender sehingga batang tampak hanya sebagai garis)."""
    return color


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


def _ordered_bar(
    frame,
    value_label="Nilai",
    horizontal=False,
    height=320,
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
            "warning",
        )
        return

    # Label tampilan dipersingkat, nama lengkap tetap ada di tooltip.
    limit = 48 if horizontal else 16

    def shorten_label(value):
        value = str(value)
        if len(value) > limit:
            return value[:limit - 1] + "…"
        return value

    data["Label"] = data["Kategori"].map(shorten_label)

    # Mencegah label tampilan yang sama.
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

    fill = _fill_for(color, horizontal)

    if horizontal:
        bars = alt.Chart(data).mark_bar(
            color=fill,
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
            color=fill,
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


def _histogram(values, color="#D4AF37", height=340):
    """Histogram sungguhan: batang menempel, sumbu-X berupa angka,
    jumlah ditulis di atas batang, dan garis median."""
    try:
        import altair as alt
    except ImportError:
        note(
            "Visualisasi membutuhkan Altair. "
            "Pastikan paket altair tersedia di environment dashboard.",
            "warning",
        )
        return

    values = pd.Series(values).dropna()

    if values.empty:
        note("Tidak ada nilai numerik valid.", "warning")
        return

    bin_count = min(12, max(6, int(np.sqrt(len(values)))))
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

    counts = alt.Chart(data).transform_filter(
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

    median_value = float(values.median())

    median_frame = pd.DataFrame({
        "Median": [median_value],
        "Label": [f"Median {median_value:,.{tip_decimals}f}"],
    })

    near_right = (
        (median_value - float(edges[0])) / max(span, 1e-12) > 0.7
    )

    rule = alt.Chart(median_frame).mark_rule(
        color="#F0DFA8",
        strokeDash=[6, 4],
        strokeWidth=1.6,
    ).encode(
        x=alt.X("Median:Q", scale=x_scale),
        tooltip=[alt.Tooltip("Label:N", title="Statistik")],
    )

    rule_label = alt.Chart(median_frame).mark_text(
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

    chart = alt.layer(
        bars, counts, rule, rule_label
    ).properties(height=height)

    _show_chart(_style_chart(chart))


def _quality_heatmap(heatmap_data):
    """Heatmap kualitas data: sel membulat dengan angka persen."""
    import altair as alt

    data = heatmap_data.copy()
    data.columns = ["Missing value (%)", "Nilai tidak valid (%)"]
    data.index.name = "Variabel"
    data = data.reset_index()

    # Label tampilan dipersingkat, nama lengkap tetap ada di tooltip.
    short_labels = []

    for position, name in enumerate(data["Variabel"].astype(str)):
        label = name if len(name) <= 44 else name[:43] + "…"

        if label in short_labels:
            label = f"{label} ({position + 1})"

        short_labels.append(label)

    data["Label"] = short_labels

    long = data.melt(
        id_vars=["Variabel", "Label"],
        value_vars=["Missing value (%)", "Nilai tidak valid (%)"],
        var_name="Indikator",
        value_name="Persen",
    )

    vmax = max(float(long["Persen"].max()), 1.0)

    color_scale = alt.Scale(
        domain=[0, vmax / 3, vmax * 2 / 3, vmax],
        range=["#1A1A1E", "#7A6420", "#D4AF37", "#F87171"],
    )

    base = alt.Chart(long).encode(
        x=alt.X(
            "Indikator:N",
            title=None,
            sort=["Missing value (%)", "Nilai tidak valid (%)"],
            axis=alt.Axis(
                orient="top",
                labelAngle=0,
                labelPadding=8,
                labelFontSize=11,
                ticks=False,
                domain=False,
            ),
        ),
        y=alt.Y(
            "Label:N",
            sort=short_labels,
            title=None,
            axis=alt.Axis(
                labelLimit=340,
                labelPadding=8,
                ticks=False,
                domain=False,
            ),
        ),
    )

    rect = base.mark_rect(
        cornerRadius=5,
        stroke="#111113",
        strokeWidth=2,
    ).encode(
        color=alt.Color(
            "Persen:Q",
            scale=color_scale,
            legend=alt.Legend(
                title="Persentase (%)",
                orient="bottom",
                gradientLength=240,
                format=".0f",
            ),
        ),
        tooltip=[
            alt.Tooltip("Variabel:N", title="Variabel"),
            alt.Tooltip("Indikator:N", title="Indikator"),
            alt.Tooltip("Persen:Q", title="Persentase", format=".2f"),
        ],
    )

    text = base.mark_text(
        fontSize=11,
        fontWeight="bold",
    ).encode(
        text=alt.Text("Persen:Q", format=".1f"),
        color=alt.condition(
            f"datum.Persen > {vmax * 0.55}",
            alt.value("#0B0B0D"),
            alt.value("#E8E5DC"),
        ),
    )

    chart = alt.layer(rect, text).properties(
        height=max(260, 30 * len(short_labels) + 70),
    )

    _show_chart(_style_chart(chart))


def _numeric_series(series):
    """Membaca nilai numerik menggunakan parser Modul 01."""
    try:
        return _numeric_text(series)
    except Exception:
        return pd.to_numeric(series, errors="coerce")


def _infer_columns(df):
    """Mengidentifikasi numerik, kategorikal, tanggal, dan teks."""
    numeric = []
    categorical = []
    dates = []
    text_columns = []

    for col in df.columns:
        series = df[col]

        if pd.api.types.is_datetime64_any_dtype(series):
            dates.append(col)
            continue

        if pd.api.types.is_numeric_dtype(series):
            numeric.append(col)
            continue

        non_missing = series.dropna()

        if non_missing.empty:
            categorical.append(col)
            continue

        parsed_numeric = _numeric_series(non_missing)
        numeric_ratio = parsed_numeric.notna().mean()

        if numeric_ratio >= 0.80:
            numeric.append(col)
            continue

        parsed_dates = pd.to_datetime(
            non_missing.astype(str),
            errors="coerce",
            dayfirst=True,
        )
        date_ratio = parsed_dates.notna().mean()

        if date_ratio >= 0.80:
            dates.append(col)
            continue

        unique_count = non_missing.nunique()
        unique_ratio = unique_count / max(len(non_missing), 1)

        # Identifikasi teks berdasarkan banyaknya nilai unik.
        if (
            unique_count > 50
            and unique_ratio >= 0.50
        ):
            text_columns.append(col)
        else:
            categorical.append(col)

    return numeric, categorical, dates, text_columns


def _column_quality(df):
    """Menghitung kualitas data per variabel."""
    rows = []

    for col in df.columns:
        series = df[col]
        missing = int(series.isna().sum())

        # String kosong atau hanya spasi dianggap tidak valid.
        blank = 0
        if (
            pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
        ):
            blank = int(
                series.astype("string")
                .str.strip()
                .eq("")
                .fillna(False)
                .sum()
            )

        invalid_numeric = 0
        invalid_infinite = 0

        if pd.api.types.is_numeric_dtype(series):
            try:
                numeric = pd.to_numeric(series, errors="coerce")
                invalid_infinite = int(
                    np.isinf(numeric.dropna()).sum()
                )
            except (TypeError, ValueError):
                pass

        else:
            non_missing = series.dropna()

            if len(non_missing) > 0:
                parsed = _numeric_series(non_missing)
                nonblank = non_missing.astype(str).str.strip().ne("")
                numeric_like = (
                    parsed.notna().sum() / max(int(nonblank.sum()), 1)
                )

                if numeric_like >= 0.50:
                    invalid_numeric = int(
                        (parsed.isna() & nonblank.to_numpy()).sum()
                    )

        invalid_total = blank + invalid_numeric + invalid_infinite
        unique_count = int(series.nunique(dropna=True))

        rows.append({
            "Variabel": str(col),
            "Data Kosong": missing,
            "Kosong (%)": missing / max(len(df), 1) * 100,
            "Nilai Tidak Valid": invalid_total,
            "Nilai Unik": unique_count,
            "Status": (
                "Perlu diperiksa"
                if missing or invalid_total
                else "Baik"
            ),
        })

    return pd.DataFrame(rows)


def _dataset_structure(df, numeric, categorical, dates, text_columns):
    rows = []

    for col in df.columns:
        series = df[col]

        if col in numeric:
            kind = "Numerik"
        elif col in categorical:
            kind = "Kategorikal"
        elif col in dates:
            kind = "Tanggal"
        else:
            kind = "Teks"

        unique_count = int(series.nunique(dropna=True))

        rows.append({
            "Variabel": str(col),
            "Kategori Tipe": kind,
            "Tipe Data": str(series.dtype),
            "Data Terisi": int(series.notna().sum()),
            "Data Kosong": int(series.isna().sum()),
            "Nilai Unik": unique_count,
            "Status": (
                "Konstan"
                if unique_count <= 1
                else "Normal"
            ),
        })

    return pd.DataFrame(rows)


# ================================================================
# 1. STRUKTUR DATASET
# ================================================================

def _structure_section(
    df,
    numeric,
    categorical,
    dates,
    text_columns,
):
    section(
        "STRUKTUR DATASET",
        "Informasi dimensi, tipe variabel, dan karakteristik kolom.",
    )

    rows, columns = df.shape

    constant_count = sum(
        df[col].nunique(dropna=True) <= 1
        for col in df.columns
    )

    kpi_row([
        ("Jumlah Baris", f"{rows:,}", "Observasi dataset", "rows", ""),
        ("Jumlah Kolom", f"{columns:,}", "Variabel tersedia", "cols", ""),
        ("Variabel Numerik", f"{len(numeric):,}", "Data angka", "cube", ""),
        (
            "Variabel Kategorikal",
            f"{len(categorical):,}",
            "Data kategori",
            "file",
            "",
        ),
    ])

    kpi_row([
        ("Variabel Tanggal", f"{len(dates):,}", "Data waktu", "calendar", ""),
        ("Variabel Teks", f"{len(text_columns):,}", "Data teks", "file", ""),
        ("Variabel Konstan", f"{constant_count:,}", "Nilai unik ≤ 1", "alert-circle", ""),
    ])

    structure = _dataset_structure(
        df,
        numeric,
        categorical,
        dates,
        text_columns,
    )

    _show_table(structure)

    constants = structure[
        structure["Status"] == "Konstan"
    ]

    if not constants.empty:
        note(
            "Variabel konstan terdeteksi: "
            + ", ".join(constants["Variabel"].tolist())
            + ". Variabel ini tidak memberikan variasi informasi "
            "dan perlu ditinjau pada tahap preprocessing.",
            "warning",
        )

    with st.expander("Lihat daftar variabel berdasarkan tipe"):
        for label, columns_list in [
            ("Numerik", numeric),
            ("Kategorikal", categorical),
            ("Tanggal", dates),
            ("Teks", text_columns),
        ]:
            st.markdown(f"**{label}**")

            if columns_list:
                st.write(", ".join(map(str, columns_list)))
            else:
                st.caption("Tidak ditemukan.")


# ================================================================
# 2. STATISTIK DESKRIPTIF
# ================================================================

def _statistics(df, numeric, categorical, dates):
    section(
        "STATISTIK DESKRIPTIF NUMERIK",
        "Ukuran pemusatan, penyebaran, dan posisi data.",
    )

    if numeric:
        numeric_df = pd.DataFrame(index=df.index)

        for col in numeric:
            numeric_df[col] = _numeric_series(df[col])

        rows = []

        for col in numeric:
            values = numeric_df[col].replace(
                [np.inf, -np.inf],
                np.nan,
            ).dropna()

            if values.empty:
                continue

            quantiles = values.quantile([
                0.10, 0.25, 0.50, 0.75, 0.90, 0.95
            ])

            modes = values.mode()

            rows.append({
                "Variabel": str(col),
                "Jumlah": len(values),
                "Mean": _fmt(values.mean()),
                "Median": _fmt(values.median()),
                "Modus": (
                    _fmt(modes.iloc[0])
                    if not modes.empty else "—"
                ),
                "Std": _fmt(values.std()),
                "Min": _fmt(values.min()),
                "P10": _fmt(quantiles.loc[0.10]),
                "Q1": _fmt(quantiles.loc[0.25]),
                "Q2": _fmt(quantiles.loc[0.50]),
                "Q3": _fmt(quantiles.loc[0.75]),
                "P90": _fmt(quantiles.loc[0.90]),
                "P95": _fmt(quantiles.loc[0.95]),
                "Max": _fmt(values.max()),
            })

        _show_table(pd.DataFrame(rows))

    else:
        note("Tidak ditemukan variabel numerik.", "info")

    section(
        "STATISTIK KATEGORIKAL",
        "Frekuensi kategori, jumlah kategori, dan kategori terbanyak.",
    )

    if categorical:
        rows = []

        for col in categorical:
            values = df[col].dropna().astype(str)
            modes = values.mode()

            rows.append({
                "Variabel": str(col),
                "Jumlah Data": len(values),
                "Jumlah Kategori": values.nunique(),
                "Modus": (
                    str(modes.iloc[0])[:80]
                    if not modes.empty else "—"
                ),
                "Frekuensi Modus": (
                    int((values == modes.iloc[0]).sum())
                    if not modes.empty else 0
                ),
            })

        _show_table(pd.DataFrame(rows))

    else:
        note("Tidak ditemukan variabel kategorikal.", "info")

    if dates:
        section(
            "RINGKASAN VARIABEL TANGGAL",
            "Rentang waktu pada setiap variabel tanggal.",
        )

        rows = []

        for col in dates:
            values = pd.to_datetime(
                df[col],
                errors="coerce",
                dayfirst=True,
            ).dropna()

            rows.append({
                "Variabel": str(col),
                "Jumlah Tanggal Valid": len(values),
                "Tanggal Awal": (
                    str(values.min()) if not values.empty else "—"
                ),
                "Tanggal Akhir": (
                    str(values.max()) if not values.empty else "—"
                ),
            })

        _show_table(pd.DataFrame(rows))


# ================================================================
# 3. DISTRIBUSI VARIABEL
# ================================================================


def _distribution_section(df, numeric, categorical, text_columns):
    section(
        "DISTRIBUSI VARIABEL",
        "Pilih variabel untuk melihat pola sebaran atau frekuensi.",
    )

    available = numeric + categorical + text_columns

    if not available:
        note("Tidak ada variabel yang dapat divisualisasikan.", "info")
        return

    selected = st.selectbox(
        "Pilih variabel",
        available,
        key="m2_distribution_variable",
    )

    if selected in numeric:
        values = _numeric_series(df[selected])
        values = values.replace(
            [np.inf, -np.inf],
            np.nan,
        ).dropna()

        if values.empty:
            note("Tidak ada nilai numerik valid.", "warning")
            return

        c1, c2, c3 = st.columns(3)
        c1.metric("Data Valid", f"{len(values):,}")
        c2.metric("Nilai Minimum", _fmt(values.min(), 2))
        c3.metric("Nilai Maksimum", _fmt(values.max(), 2))

        if values.nunique() == 1:
            counts = pd.DataFrame({
                "Kategori": [str(values.iloc[0])],
                "Frekuensi": [len(values)],
            })

            _ordered_bar(
                counts,
                value_label="Frekuensi",
                height=300,
            )

        else:
            st.caption(
                "Histogram menunjukkan frekuensi nilai pada rentang "
                "yang berurutan. Garis putus-putus menandai median."
            )

            _histogram(values, height=340)

    else:
        counts = (
            df[selected]
            .dropna()
            .astype(str)
            .value_counts()
            .head(15)
        )

        if counts.empty:
            note("Tidak terdapat kategori terisi.", "warning")
            return

        st.caption(
            f"Menampilkan maksimal 15 kategori teratas "
            f"dari {df[selected].nunique(dropna=True):,} kategori."
        )

        chart_data = counts.rename(
            "Jumlah"
        ).rename_axis("Kategori").reset_index()

        _ordered_bar(
            chart_data,
            value_label="Jumlah",
            horizontal=True,
            height=max(340, 34 * len(counts) + 70),
        )

    # ---------------------------------------------------------
    # DISTRIBUSI JUMLAH NILAI UNIK
    # ---------------------------------------------------------

    section(
        "DISTRIBUSI JUMLAH NILAI UNIK",
        "Membandingkan tingkat variasi setiap variabel.",
    )

    unique_counts = (
        df.nunique(dropna=True)
        .sort_values(ascending=False)
    )

    unique_data = (
        unique_counts.rename("Jumlah Nilai Unik")
        .rename_axis("Variabel")
        .reset_index()
    )

    _ordered_bar(
        unique_data,
        value_label="Jumlah Nilai Unik",
        horizontal=True,
        height=max(360, 36 * len(unique_counts) + 80),
    )

# ================================================================
# 4. PEMERIKSAAN KUALITAS DATA
# ================================================================

def _quality_section(df):
    section(
        "PEMERIKSAAN KUALITAS DATA",
        "Mengidentifikasi missing value, duplikat, dan nilai yang perlu diperiksa.",
    )

    quality = _column_quality(df)

    missing_total = int(df.isna().sum().sum())
    duplicate_total = int(df.duplicated().sum())
    blank_total = 0

    for col in df.columns:
        if (
            pd.api.types.is_object_dtype(df[col])
            or pd.api.types.is_string_dtype(df[col])
        ):
            blank_total += int(
                df[col].astype("string")
                .str.strip()
                .eq("")
                .fillna(False)
                .sum()
            )

    invalid_total = int(quality["Nilai Tidak Valid"].sum())

    kpi_row([
        ("Missing Value", f"{missing_total:,}", "Sel kosong", "alert-circle", ""),
        ("Duplikat", f"{duplicate_total:,}", "Baris duplikat", "copy", ""),
        ("Nilai Tidak Valid", f"{invalid_total:,}", "Perlu pemeriksaan", "alert-triangle", ""),
        ("Sel Kosong Teks", f"{blank_total:,}", "Teks kosong atau spasi", "file", ""),
    ])

    section(
        "RINGKASAN KUALITAS PER VARIABEL",
        "Jumlah dan persentase masalah pada setiap kolom.",
    )

    display = quality.copy()
    display["Kosong (%)"] = display["Kosong (%)"].map(
        lambda x: f"{x:.2f}%"
    )

    _show_table(display)

    # Visualisasi missing value.
    section(
        "VISUALISASI MISSING VALUE",
        "Persentase nilai kosong pada masing-masing variabel.",
    )

    missing_percent = (
        df.isna().mean() * 100
    ).sort_values(ascending=False)

    missing_percent = missing_percent[missing_percent > 0]

    if not missing_percent.empty:
        _ordered_bar(
            missing_percent.rename("Missing Value (%)")
            .rename_axis("Variabel")
            .reset_index(),
            value_label="Missing Value (%)",
            horizontal=True,
            height=max(300, 30 * len(missing_percent) + 60),
            color="#F87171",
        )
    else:
        note("Tidak ditemukan missing value.", "success")

    # Visualisasi heatmap kualitas data.
    section(
        "DATA QUALITY HEATMAP",
        "Warna menunjukkan persentase missing value dan nilai tidak valid.",
    )

    heatmap_data = quality.set_index("Variabel")[
        ["Kosong (%)", "Nilai Tidak Valid"]
    ].copy()

    heatmap_data["Nilai Tidak Valid (%)"] = (
        heatmap_data["Nilai Tidak Valid"]
        / max(len(df), 1)
        * 100
    )

    heatmap_data = heatmap_data[
        ["Kosong (%)", "Nilai Tidak Valid (%)"]
    ]

    if not heatmap_data.empty:
        try:
            _quality_heatmap(heatmap_data)

        except Exception as exc:
            note(
                f"Heatmap tidak dapat ditampilkan: {esc(str(exc))}",
                "warning",
            )

    # Ringkasan kualitas keseluruhan.
    section(
        "RINGKASAN KUALITAS DATASET",
        "Gambaran umum kondisi dataset sebelum preprocessing.",
    )

    total_cells = max(df.shape[0] * df.shape[1], 1)
    missing_rate = missing_total / total_cells * 100
    duplicate_rate = duplicate_total / max(len(df), 1) * 100

    summary = pd.DataFrame([
        ("Total observasi", len(df)),
        ("Total variabel", df.shape[1]),
        ("Total sel", total_cells),
        ("Missing value", missing_total),
        ("Persentase missing value", f"{missing_rate:.2f}%"),
        ("Baris duplikat", duplicate_total),
        ("Persentase baris duplikat", f"{duplicate_rate:.2f}%"),
        ("Nilai tidak valid terdeteksi", invalid_total),
    ], columns=["Indikator", "Hasil"])

    _show_table(summary)

    if missing_total == 0 and duplicate_total == 0 and invalid_total == 0:
        note(
            "Tidak ditemukan masalah kualitas data utama berdasarkan "
            "pemeriksaan otomatis.",
            "success",
        )
    else:
        note(
            "Dataset masih memiliki beberapa hal yang perlu ditinjau "
            "sebelum masuk ke tahap preprocessing.",
            "warning",
        )


# ================================================================
# 5. REKOMENDASI AWAL
# ================================================================

def _recommendations(
    df,
    numeric,
    categorical,
    dates,
    text_columns,
):
    section(
        "REKOMENDASI AWAL",
        "Saran pemeriksaan berdasarkan karakteristik dataset yang ditemukan.",
    )

    quality = _column_quality(df)
    recommendations = []

    missing_columns = quality[
        quality["Data Kosong"] > 0
    ]["Variabel"].tolist()

    if missing_columns:
        recommendations.append({
            "Kategori": "Missing Value",
            "Temuan": ", ".join(missing_columns),
            "Rekomendasi": (
                "Periksa pola nilai kosong. Pertimbangkan imputasi "
                "mean/median untuk numerik, modus untuk kategorikal, "
                "atau penghapusan jika memang diperlukan."
            ),
            "Prioritas": "Perlu ditinjau",
        })
    else:
        recommendations.append({
            "Kategori": "Missing Value",
            "Temuan": "Tidak ditemukan",
            "Rekomendasi": "Tidak diperlukan penanganan missing value saat ini.",
            "Prioritas": "Baik",
        })

    duplicate_count = int(df.duplicated().sum())

    recommendations.append({
        "Kategori": "Duplikat",
        "Temuan": f"{duplicate_count:,} baris",
        "Rekomendasi": (
            "Periksa apakah baris duplikat merupakan pencatatan ganda "
            "atau observasi yang memang berulang."
        ),
        "Prioritas": (
            "Perlu ditinjau" if duplicate_count else "Baik"
        ),
    })

    if text_columns:
        recommendations.append({
            "Kategori": "Variabel Teks",
            "Temuan": ", ".join(map(str, text_columns)),
            "Rekomendasi": (
                "Tinjau apakah kolom teks perlu dibersihkan, "
                "dikategorikan, atau diubah menjadi fitur yang sesuai."
            ),
            "Prioritas": "Perlu ditinjau",
        })

    if dates:
        recommendations.append({
            "Kategori": "Variabel Tanggal",
            "Temuan": ", ".join(map(str, dates)),
            "Rekomendasi": (
                "Pastikan format tanggal konsisten. Jika dibutuhkan, "
                "ekstrak informasi tahun, bulan, atau periode pada preprocessing."
            ),
            "Prioritas": "Perlu ditinjau",
        })

    if categorical:
        recommendations.append({
            "Kategori": "Variabel Kategorikal",
            "Temuan": ", ".join(map(str, categorical)),
            "Rekomendasi": (
                "Periksa konsistensi penulisan kategori dan tentukan "
                "encoding yang sesuai pada tahap preprocessing."
            ),
            "Prioritas": "Perlu ditinjau",
        })

    constants = [
        str(col)
        for col in df.columns
        if df[col].nunique(dropna=True) <= 1
    ]

    if constants:
        recommendations.append({
            "Kategori": "Variabel Konstan",
            "Temuan": ", ".join(constants),
            "Rekomendasi": (
                "Pertimbangkan menghapus variabel yang tidak memiliki "
                "variasi setelah memastikan variabel tersebut tidak dibutuhkan."
            ),
            "Prioritas": "Perlu ditinjau",
        })

    if numeric:
        recommendations.append({
            "Kategori": "Variabel Numerik",
            "Temuan": f"{len(numeric):,} variabel numerik",
            "Rekomendasi": (
                "Periksa rentang nilai, satuan, format angka, "
                "dan kemungkinan outlier sebelum pemodelan."
            ),
            "Prioritas": "Informasi",
        })

    recommendations.append({
        "Kategori": "Persiapan Klasifikasi",
        "Temuan": "Kesiapan target dan fitur",
        "Rekomendasi": (
            "Pastikan target memiliki label yang jelas, jumlah kelas "
            "memadai, tidak didominasi satu kelas, dan tidak terjadi "
            "kebocoran informasi dari fitur."
        ),
        "Prioritas": "Penting",
    })

    _show_table(pd.DataFrame(recommendations))

    note(
        "Rekomendasi ini bersifat pemeriksaan awal. Modul 2 tidak "
        "menerapkan perubahan otomatis. Penanganan data dilakukan "
        "pada Modul 3 – Data Preprocessing.",
        "info",
    )


# ================================================================
# RENDER UTAMA
# ================================================================

def render():
    # CSS tampilan khusus Modul 02 (hanya visual)
    st.markdown(MODULE_CSS, unsafe_allow_html=True)

    page_header(
        "MODUL 02",
        "Data Understanding & Overview",
        (
            "Pahami struktur, karakteristik, statistik, dan kualitas "
            "dataset sebelum melakukan preprocessing."
        ),
        "db",
    )

    df = _active_df()

    if df is None:
        note(
            "Belum ada dataset aktif. Silakan unggah dataset melalui "
            "Modul 01 – Dataset Management.",
            "warning",
        )
        module_nav(NAME)
        return

    numeric, categorical, dates, text_columns = _infer_columns(df)

    tabs = st.tabs([
        "Struktur Dataset",
        "Statistik Deskriptif",
        "Distribusi Variabel",
        "Kualitas Data",
        "Rekomendasi Awal",
    ])

    with tabs[0]:
        _structure_section(
            df,
            numeric,
            categorical,
            dates,
            text_columns,
        )

    with tabs[1]:
        _statistics(
            df,
            numeric,
            categorical,
            dates,
        )

    with tabs[2]:
        _distribution_section(
            df,
            numeric,
            categorical,
            text_columns,
        )

    with tabs[3]:
        _quality_section(df)

    with tabs[4]:
        _recommendations(
            df,
            numeric,
            categorical,
            dates,
            text_columns,
        )

    module_nav(NAME)


main = render