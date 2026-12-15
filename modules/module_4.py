"""Modul 04 - Exploratory Data Analysis (EDA).
Eksplorasi distribusi, hubungan antarvariabel, dan karakteristik target.
Tidak mengubah df_raw maupun df_work.
"""
from __future__ import annotations

import html
from io import BytesIO

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff
import plotly.graph_objects as go
import streamlit as st

from .common import page_header, section, note, module_nav


NAME = "Exploratory Data Analysis (EDA)"

GOLD = "#D4AF37"
DARK = "#171717"


# =========================================================
# CSS TAMPILAN MODUL 04 (hanya visual, tidak mengubah logika)
# =========================================================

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

/* ---------- TABEL HASIL (Dark Gold, sama dengan modul 1-3) ---------- */
.m4-table-wrap{
  width:100%; max-height:440px; overflow:auto;
  border:1px solid rgba(212,175,55,.25); border-radius:13px;
  background:#111113; margin:8px 0 14px;
  scrollbar-width:thin; scrollbar-color:#8C742C #171719;
}
.m4-table-wrap::-webkit-scrollbar{ height:8px; width:8px; }
.m4-table-wrap::-webkit-scrollbar-thumb{ background:rgba(212,175,55,.40); border-radius:8px; }
.m4-table-wrap table.m4-table{
  display:table !important; width:100% !important; min-width:max-content;
  margin:0 !important; border:0 !important;
  border-collapse:separate !important; border-spacing:0 !important; font-size:12px;
}
.m4-table-wrap table.m4-table tr{ border:0 !important; }
.m4-table-wrap table.m4-table th,
.m4-table-wrap table.m4-table td{
  border:0 !important; border-bottom:1px solid #292929 !important;
  max-width:none !important; text-overflow:clip !important;
}
.m4-table-wrap table.m4-table th{
  position:sticky; top:0; z-index:2; padding:13px 14px !important;
  text-align:left; white-space:nowrap; color:#E8D99A;
  font-weight:800; letter-spacing:.45px;
  background:#292316; border-bottom:1px solid #8C742C !important;
}
.m4-table-wrap table.m4-table td{
  padding:11px 14px !important; color:#E8E5DC; white-space:nowrap;
}
.m4-table-wrap table.m4-table th.num,
.m4-table-wrap table.m4-table td.num{ text-align:right; font-variant-numeric:tabular-nums; }
.m4-table-wrap table.m4-table td.idx{ color:#E8D99A; font-weight:700; }
.m4-table-wrap table.m4-table tbody tr:nth-child(even) td{ background:#171719; }
.m4-table-wrap table.m4-table tbody tr:nth-child(odd) td{ background:#101012; }
.m4-table-wrap table.m4-table tbody tr{ transition:background .15s; }
.m4-table-wrap table.m4-table tbody tr:hover td{ background:rgba(212,175,55,.09); }
.m4-table-wrap table.m4-table tbody tr:last-child td{ border-bottom:0 !important; }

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

/* ---------- KOTAK PESAN ---------- */
[data-testid="stAlert"], [data-testid="stAlertContainer"]{ border-radius:14px !important; }
[data-testid="stAlert"] > div{ border-radius:14px !important; }
[data-testid="stAlert"]{ box-shadow:0 8px 22px rgba(0,0,0,.22); }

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
.stApp [data-baseweb="input"]{ min-height:44px; }

@media (max-width:900px){
  [data-testid="stMetricValue"]{ font-size:21px !important; }
}
</style>
"""


def _active_df():
    df = st.session_state.get("df_work")
    if isinstance(df, pd.DataFrame) and not df.empty:
        return df.copy()
    return None


def _numeric_columns(df):
    return df.select_dtypes(include=np.number).columns.tolist()


def _categorical_columns(df):
    return [
        col for col in df.columns
        if col not in _numeric_columns(df)
        and df[col].nunique(dropna=True) <= 100
    ]


def _target_column(df):
    target = st.session_state.get("target")
    if target in df.columns:
        return target
    return None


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


def _show_table(data, index=False, max_rows=None, right=()):
    """Tabel Dark Gold, tampilannya sama dengan tabel di modul 1-3.

    right = nama kolom teks (mis. persentase berformat) yang
    ingin diratakan ke kanan seperti kolom angka.
    """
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
        (
            pd.api.types.is_numeric_dtype(frame[col])
            and not pd.api.types.is_bool_dtype(frame[col])
        )
        or col in right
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
            cells.append(f"<td{css}>{clean(text)}</td>")

        rows.append("<tr>" + "".join(cells) + "</tr>")

    # Satu baris tanpa indentasi agar tidak dibaca sebagai code block.
    st.markdown(
        '<div class="m4-table-wrap"><table class="m4-table">'
        f'<thead><tr>{"".join(head)}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody>'
        "</table></div>",
        unsafe_allow_html=True,
    )


def _style(fig, title, height=430):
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


def _numeric_series(df, column):
    return pd.to_numeric(df[column], errors="coerce").replace(
        [np.inf, -np.inf], np.nan
    ).dropna()


def _filter_data(df):
    section("FILTER DATA", "Pilih data yang ingin dieksplorasi")

    filtered = df.copy()
    categories = _categorical_columns(df)

    if categories:
        with st.expander("Filter berdasarkan kategori", expanded=False):
            selected_col = st.selectbox(
                "Kolom kategori",
                categories,
                key="m4_filter_column"
            )

            values = sorted(
                df[selected_col].dropna().astype(str).unique().tolist()
            )

            selected_values = st.multiselect(
                "Nilai yang ditampilkan",
                values,
                default=values,
                key="m4_filter_values"
            )

            if selected_values:
                filtered = filtered[
                    filtered[selected_col].astype(str).isin(selected_values)
                ]
            else:
                filtered = filtered.iloc[0:0]

    st.caption(
        f"Data setelah filter: {len(filtered):,} dari {len(df):,} baris."
    )
    return filtered


def _overview(df):
    section("RINGKASAN EDA", "Gambaran umum dataset aktif")

    numeric = _numeric_columns(df)
    categorical = _categorical_columns(df)

    cols = st.columns(4)
    metrics = [
        ("Jumlah Baris", f"{len(df):,}"),
        ("Jumlah Kolom", f"{len(df.columns):,}"),
        ("Variabel Numerik", f"{len(numeric):,}"),
        ("Variabel Kategorikal", f"{len(categorical):,}"),
    ]

    for col, (label, value) in zip(cols, metrics):
        with col:
            st.metric(label, value)

    missing = int(df.isna().sum().sum())
    duplicates = int(df.duplicated().sum())

    c1, c2 = st.columns(2)
    with c1:
        st.metric("Total Missing Values", f"{missing:,}")
    with c2:
        st.metric("Total Duplikat", f"{duplicates:,}")

    with st.expander("Lihat ringkasan struktur data"):
        structure = pd.DataFrame({
            "Variabel": df.columns,
            "Tipe Data": df.dtypes.astype(str).values,
            "Jumlah Data": df.notna().sum().values,
            "Missing": df.isna().sum().values,
            "Nilai Unik": df.nunique(dropna=True).values,
        })
        _show_table(structure)


def _distribution_analysis(df):
    section("ANALISIS DISTRIBUSI", "Eksplorasi karakteristik masing-masing variabel")

    numeric = _numeric_columns(df)
    categorical = _categorical_columns(df)

    chart_type = st.selectbox(
        "Jenis visualisasi distribusi",
        [
            "Histogram",
            "Bar Chart",
            "Pie Chart",
            "Boxplot",
            "Violin Plot",
            "Density Plot",
        ],
        key="m4_distribution_type"
    )

    if chart_type == "Histogram":
        if not numeric:
            note("Tidak ditemukan variabel numerik.", "warning")
            return

        col = st.selectbox(
            "Pilih variabel numerik",
            numeric,
            key="m4_hist_column"
        )
        bins = st.slider(
            "Jumlah bins",
            5, 100, 30,
            key="m4_hist_bins"
        )

        data = _numeric_series(df, col)
        if data.empty:
            note("Tidak ada nilai numerik valid.", "warning")
            return

        fig = px.histogram(
            pd.DataFrame({col: data}),
            x=col,
            nbins=bins,
            color_discrete_sequence=[GOLD],
            marginal="box",
            opacity=0.85,
        )
        fig.update_traces(
            marker_line_color="#FFFFFF",
            marker_line_width=0.4
        )
        st.plotly_chart(
            _style(fig, f"Distribusi {col}"),
            use_container_width=True
        )

        _show_table(
            data.describe().to_frame("Nilai Statistik"),
            index=True,
        )

    elif chart_type in ["Bar Chart", "Pie Chart"]:
        if not categorical:
            note("Tidak ditemukan variabel kategorikal yang sesuai.", "warning")
            return

        col = st.selectbox(
            "Pilih variabel kategori",
            categorical,
            key="m4_category_column"
        )
        limit = st.slider(
            "Jumlah kategori yang ditampilkan",
            3, 30, 10,
            key="m4_category_limit"
        )

        counts = (
            df[col].fillna("Missing")
            .astype(str)
            .value_counts()
            .head(limit)
            .rename_axis("Kategori")
            .reset_index(name="Jumlah")
        )

        if chart_type == "Bar Chart":
            fig = px.bar(
                counts,
                x="Kategori",
                y="Jumlah",
                text="Jumlah",
                color="Jumlah",
                color_continuous_scale=["#6D5420", GOLD, "#FFE89A"],
            )
        else:
            fig = px.pie(
                counts,
                names="Kategori",
                values="Jumlah",
                hole=0.38,
                color_discrete_sequence=px.colors.sequential.Oranges,
            )

        st.plotly_chart(
            _style(fig, f"{chart_type}: {col}"),
            use_container_width=True
        )
        _show_table(counts)

    elif chart_type in ["Boxplot", "Violin Plot", "Density Plot"]:
        if not numeric:
            note("Tidak ditemukan variabel numerik.", "warning")
            return

        col = st.selectbox(
            "Pilih variabel numerik",
            numeric,
            key="m4_box_column"
        )

        data = _numeric_series(df, col)
        if data.empty:
            note("Tidak ada nilai numerik valid.", "warning")
            return

        plot_df = pd.DataFrame({col: data})

        if chart_type == "Boxplot":
            fig = px.box(
                plot_df,
                y=col,
                points="outliers",
                color_discrete_sequence=[GOLD],
            )
        elif chart_type == "Violin Plot":
            fig = px.violin(
                plot_df,
                y=col,
                box=True,
                points="all",
                color_discrete_sequence=[GOLD],
            )
        else:
            fig = ff.create_distplot(
                [data.tolist()],
                [col],
                show_hist=True,
                show_rug=False,
                colors=[GOLD],
            )

        st.plotly_chart(
            _style(fig, f"{chart_type}: {col}"),
            use_container_width=True
        )


def _relationship_analysis(df):
    section("ANALISIS HUBUNGAN", "Eksplorasi hubungan antarvariabel")

    numeric = _numeric_columns(df)
    categorical = _categorical_columns(df)

    chart_type = st.selectbox(
        "Jenis analisis hubungan",
        [
            "Scatter Plot",
            "Correlation Heatmap",
            "Pairplot",
            "Numerik berdasarkan Target",
            "Kategori berdasarkan Target",
        ],
        key="m4_relationship_type"
    )

    if chart_type == "Scatter Plot":
        if len(numeric) < 2:
            note("Dibutuhkan minimal dua variabel numerik.", "warning")
            return

        c1, c2 = st.columns(2)
        with c1:
            x = st.selectbox(
                "Variabel X",
                numeric,
                key="m4_scatter_x"
            )
        with c2:
            y = st.selectbox(
                "Variabel Y",
                [c for c in numeric if c != x],
                key="m4_scatter_y"
            )

        color_options = ["Tidak ada"] + categorical
        color = st.selectbox(
            "Warna berdasarkan kategori (opsional)",
            color_options,
            key="m4_scatter_color"
        )

        plot_df = df.copy()
        plot_df[x] = pd.to_numeric(plot_df[x], errors="coerce")
        plot_df[y] = pd.to_numeric(plot_df[y], errors="coerce")
        plot_df = plot_df.dropna(subset=[x, y])

        fig = px.scatter(
            plot_df,
            x=x,
            y=y,
            color=None if color == "Tidak ada" else color,
            opacity=0.75,
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        st.plotly_chart(
            _style(fig, f"Hubungan {x} dan {y}"),
            use_container_width=True
        )

        if len(plot_df) >= 2:
            corr = plot_df[x].corr(plot_df[y])
            st.metric("Korelasi Pearson", f"{corr:.4f}")

    elif chart_type == "Correlation Heatmap":
        if len(numeric) < 2:
            note("Dibutuhkan minimal dua variabel numerik.", "warning")
            return

        selected = st.multiselect(
            "Pilih variabel numerik",
            numeric,
            default=numeric[:min(10, len(numeric))],
            key="m4_heatmap_columns"
        )

        if len(selected) < 2:
            note("Pilih minimal dua variabel.", "warning")
            return

        corr = df[selected].corr()
        fig = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto",
        )
        st.plotly_chart(
            _style(fig, "Correlation Heatmap", 550),
            use_container_width=True
        )

        st.caption(
            "Korelasi menunjukkan hubungan linear, bukan hubungan sebab-akibat."
        )

    elif chart_type == "Pairplot":
        if len(numeric) < 2:
            note("Dibutuhkan minimal dua variabel numerik.", "warning")
            return

        selected = st.multiselect(
            "Pilih variabel (maksimal 5)",
            numeric,
            default=numeric[:min(3, len(numeric))],
            max_selections=5,
            key="m4_pair_columns"
        )

        if len(selected) < 2:
            note("Pilih minimal dua variabel.", "warning")
            return

        color = _target_column(df)
        plot_df = df[selected + ([color] if color else [])].dropna()

        if len(plot_df) > 1000:
            plot_df = plot_df.sample(1000, random_state=42)

        fig = px.scatter_matrix(
            plot_df,
            dimensions=selected,
            color=color,
            opacity=0.65,
        )
        fig.update_traces(diagonal_visible=False)
        st.plotly_chart(
            _style(fig, "Pairplot Variabel Numerik", 750),
            use_container_width=True
        )

    elif chart_type == "Numerik berdasarkan Target":
        target = _target_column(df)

        if target is None:
            note("Target belum ditentukan. Tentukan target terlebih dahulu di Modul 3.", "warning")
            return

        if not numeric:
            note("Tidak ditemukan variabel numerik.", "warning")
            return

        feature = st.selectbox(
            "Pilih variabel numerik",
            [c for c in numeric if c != target] or numeric,
            key="m4_target_numeric"
        )

        plot_df = df[[feature, target]].copy()
        plot_df[feature] = pd.to_numeric(
            plot_df[feature], errors="coerce"
        )
        plot_df = plot_df.dropna()

        fig = px.box(
            plot_df,
            x=target,
            y=feature,
            color=target,
            color_discrete_sequence=px.colors.qualitative.Bold,
            points="outliers",
        )
        st.plotly_chart(
            _style(fig, f"{feature} berdasarkan {target}"),
            use_container_width=True
        )

        _show_table(
            plot_df.groupby(target)[feature].describe().round(3),
            index=True,
        )

    else:
        target = _target_column(df)

        if target is None:
            note("Target belum ditentukan. Tentukan target terlebih dahulu di Modul 3.", "warning")
            return

        available = [c for c in categorical if c != target]
        if not available:
            note("Tidak ditemukan variabel kategorikal lain.", "warning")
            return

        feature = st.selectbox(
            "Pilih variabel kategori",
            available,
            key="m4_target_category"
        )

        counts = (
            df.groupby([target, feature], dropna=False)
            .size()
            .reset_index(name="Jumlah")
        )

        fig = px.bar(
            counts,
            x=feature,
            y="Jumlah",
            color=target,
            barmode="group",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        st.plotly_chart(
            _style(fig, f"{feature} berdasarkan {target}"),
            use_container_width=True
        )


def _target_analysis(df):
    section("ANALISIS TARGET", "Distribusi dan keseimbangan kelas target")

    target = _target_column(df)

    if target is None:
        note(
            "Target belum tersedia. Bentuk atau pilih variabel target di Modul 3.",
            "warning"
        )
        return

    counts = (
        df[target]
        .fillna("Missing")
        .astype(str)
        .value_counts()
        .rename_axis("Kelas")
        .reset_index(name="Jumlah")
    )

    counts["Persentase"] = (
        counts["Jumlah"] / counts["Jumlah"].sum() * 100
    )

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            counts,
            x="Kelas",
            y="Jumlah",
            text="Jumlah",
            color="Kelas",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        st.plotly_chart(
            _style(fig, f"Distribusi Kelas: {target}"),
            use_container_width=True
        )

    with c2:
        fig = px.pie(
            counts,
            names="Kelas",
            values="Jumlah",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        st.plotly_chart(
            _style(fig, f"Proporsi Kelas: {target}"),
            use_container_width=True
        )

    display = counts.copy()
    display["Persentase"] = display["Persentase"].map(
        lambda value: f"{value:.2f}%"
    )
    _show_table(display, right=("Persentase",))

    if len(counts) >= 2:
        majority = counts["Jumlah"].max()
        minority = counts["Jumlah"].min()
        ratio = majority / minority if minority else np.inf

        if ratio >= 3:
            note(
                f"Distribusi kelas menunjukkan indikasi ketidakseimbangan. "
                f"Rasio kelas mayoritas terhadap minoritas: {ratio:.2f}:1.",
                "warning"
            )
        else:
            note(
                "Distribusi kelas relatif tidak menunjukkan ketimpangan ekstrem "
                "berdasarkan batas pemeriksaan rasio 3:1.",
                "info"
            )


def _export_section(df):
    section("EKSPOR HASIL EDA", "Unduh ringkasan eksplorasi data")

    summary = pd.DataFrame({
        "Variabel": df.columns,
        "Tipe Data": df.dtypes.astype(str).values,
        "Jumlah Data": df.notna().sum().values,
        "Missing Values": df.isna().sum().values,
        "Nilai Unik": df.nunique(dropna=True).values,
    })

    c1, c2 = st.columns(2)

    with c1:
        st.download_button(
            "Unduh Ringkasan EDA (CSV)",
            summary.to_csv(index=False).encode("utf-8-sig"),
            file_name="ringkasan_eda.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with c2:
        numeric = _numeric_columns(df)
        if numeric:
            stats = df[numeric].describe().T.reset_index()
            st.download_button(
                "Unduh Statistik Deskriptif (CSV)",
                stats.to_csv(index=False).encode("utf-8-sig"),
                file_name="statistik_deskriptif_eda.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.caption("Tidak ada variabel numerik untuk diekspor.")


def render():
    # CSS tampilan khusus Modul 04 (hanya visual)
    st.markdown(MODULE_CSS, unsafe_allow_html=True)

    page_header(
        "MODUL 04",
        "Exploratory Data Analysis (EDA)",
        "Eksplorasi distribusi, hubungan antarvariabel, dan karakteristik target.",
        "eda"
    )

    df = _active_df()

    if df is None:
        note(
            "Dataset kerja belum tersedia. Silakan muat dataset melalui Modul 1.",
            "warning"
        )
        module_nav(NAME)
        return

    _overview(df)

    filtered = _filter_data(df)

    if filtered.empty:
        note("Tidak ada data yang sesuai dengan filter.", "warning")
        module_nav(NAME)
        return

    tab1, tab2, tab3, tab4 = st.tabs([
        "Distribusi Variabel",
        "Hubungan Variabel",
        "Analisis Target",
        "Ekspor EDA",
    ])

    with tab1:
        _distribution_analysis(filtered)

    with tab2:
        _relationship_analysis(filtered)

    with tab3:
        _target_analysis(filtered)

    with tab4:
        _export_section(filtered)

    module_nav(NAME)


main = render
