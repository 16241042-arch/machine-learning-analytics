"""Modul 03 - Data Preprocessing & Target Formation.

Membersihkan dan menyiapkan dataset untuk klasifikasi.
df_raw tetap menjadi data asli.
df_work menyimpan dataset hasil pengolahan.
Konfigurasi imputasi, encoding, dan scaling disimpan untuk pipeline modeling.
"""

from __future__ import annotations

import html

import numpy as np
import pandas as pd
import streamlit as st

from .common import page_header


NAME = "Data Preprocessing & Target Formation"

RAW_KEY = "df_raw"
WORK_KEY = "df_work"
TARGET_KEY = "target"
CONFIG_KEY = "preprocessing_config"
HISTORY_KEY = "m3_preprocessing_history"


# =========================================================
# CSS TAMPILAN MODUL 03 (hanya visual, tidak mengubah logika)
# =========================================================

MODULE_CSS = """
<style>
/* ---------- SUBHEADER -> HEADER PANEL ---------- */
[data-testid="stMainBlockContainer"] [data-baseweb="tab-panel"] h3{
  display:flex; align-items:center; gap:10px;
  font-size:14.5px !important; font-weight:800 !important;
  letter-spacing:.9px; text-transform:uppercase; color:#fff !important;
  padding:12px 18px !important; margin:1.1rem 0 1rem !important;
  border-radius:12px; border:1px solid var(--ln2);
  background:linear-gradient(90deg,rgba(212,175,55,.18),transparent 85%);
}
[data-testid="stMainBlockContainer"] [data-baseweb="tab-panel"] h3::before{
  content:""; flex:none; width:0; height:0;
  border-left:7px solid var(--gold);
  border-top:5px solid transparent; border-bottom:5px solid transparent;
  filter:drop-shadow(0 0 5px rgba(212,175,55,.8));
}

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

/* ---------- TABEL HASIL (tema sama dengan modul 2) ---------- */
.m3-table-wrap{
  width:100%; max-height:440px; overflow:auto;
  border:1px solid rgba(212,175,55,.25); border-radius:13px;
  background:#111113; margin:8px 0 14px;
  scrollbar-width:thin; scrollbar-color:#8C742C #171719;
}
.m3-table-wrap::-webkit-scrollbar{ height:8px; width:8px; }
.m3-table-wrap::-webkit-scrollbar-thumb{ background:rgba(212,175,55,.40); border-radius:8px; }
.m3-table-wrap table.m3-table{
  display:table !important; width:100% !important; min-width:max-content;
  margin:0 !important; border:0 !important;
  border-collapse:separate !important; border-spacing:0 !important; font-size:12px;
}
.m3-table-wrap table.m3-table tr{ border:0 !important; }
.m3-table-wrap table.m3-table th,
.m3-table-wrap table.m3-table td{
  border:0 !important; border-bottom:1px solid #292929 !important;
  max-width:none !important; text-overflow:clip !important;
}
.m3-table-wrap table.m3-table th{
  position:sticky; top:0; z-index:2; padding:13px 14px !important;
  text-align:left; white-space:nowrap; color:#E8D99A;
  font-weight:800; letter-spacing:.45px;
  background:#292316; border-bottom:1px solid #8C742C !important;
}
.m3-table-wrap table.m3-table td{
  padding:11px 14px !important; color:#E8E5DC; white-space:nowrap;
}
.m3-table-wrap table.m3-table th.num,
.m3-table-wrap table.m3-table td.num{ text-align:right; font-variant-numeric:tabular-nums; }
.m3-table-wrap table.m3-table td.idx{ color:#E8D99A; font-weight:700; }
.m3-table-wrap table.m3-table tbody tr:nth-child(even) td{ background:#171719; }
.m3-table-wrap table.m3-table tbody tr:nth-child(odd) td{ background:#101012; }
.m3-table-wrap table.m3-table tbody tr{ transition:background .15s; }
.m3-table-wrap table.m3-table tbody tr:hover td{ background:rgba(212,175,55,.09); }
.m3-table-wrap table.m3-table tbody tr:last-child td{ border-bottom:0 !important; }

/* ---------- TABEL & EDITOR ---------- */
[data-testid="stMainBlockContainer"] [data-testid="stDataFrame"]{
  border:1px solid var(--ln2); border-radius:14px; overflow:hidden;
  background:#111113; box-shadow:0 12px 28px rgba(0,0,0,.28);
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

/* ---------- KOTAK PESAN (success / error / info / warning) ---------- */
[data-testid="stAlert"], [data-testid="stAlertContainer"]{ border-radius:14px !important; }
[data-testid="stAlert"] > div{ border-radius:14px !important; }
[data-testid="stAlert"]{ box-shadow:0 8px 22px rgba(0,0,0,.22); }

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


# =========================================================
# HELPERS
# =========================================================

def _get_data():
    """Mengambil dataset aktif dari session state."""
    df = st.session_state.get(WORK_KEY)

    if isinstance(df, pd.DataFrame) and not df.empty:
        return df.copy()

    return None


def _save_data(df: pd.DataFrame, action: str):
    """Menyimpan hasil pengolahan ke df_work."""
    st.session_state[WORK_KEY] = df.copy()

    history = st.session_state.setdefault(HISTORY_KEY, [])
    history.append({
        "Proses": action,
        "Baris": len(df),
        "Kolom": len(df.columns),
        "Waktu": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
    })

    # Perubahan dataset membuat hasil split/model sebelumnya tidak berlaku.
    for key in ("split", "models", "results"):
        st.session_state.pop(key, None)

    for key in ("m4_split_info", "m5_model_results"):
        st.session_state.pop(key, None)


def _set_config(name: str, value):
    config = st.session_state.setdefault(CONFIG_KEY, {})
    config[name] = value


def _numeric_columns(df):
    return df.select_dtypes(include=np.number).columns.tolist()


def _categorical_columns(df):
    return df.select_dtypes(
        include=["object", "category", "bool", "string"]
    ).columns.tolist()


def _box_chart(data):
    """Boxplot bertema emas.

    Pengganti st.box_chart, karena Streamlit tidak menyediakan
    komponen tersebut dan akan memunculkan AttributeError.
    """
    frame = pd.DataFrame(data)

    series_list = [
        pd.to_numeric(frame[col], errors="coerce").dropna()
        for col in frame.columns
    ]

    if not series_list or all(s.empty for s in series_list):
        st.info("Tidak ada nilai numerik valid untuk digambar.")
        return

    try:
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(9, 3.6))

        fig.patch.set_facecolor("#111113")
        ax.set_facecolor("#16161A")

        ax.boxplot(
            series_list,
            patch_artist=True,
            widths=0.45,
            boxprops=dict(
                facecolor="#D4AF37",
                alpha=0.35,
                edgecolor="#D4AF37",
            ),
            medianprops=dict(color="#F0DFA8", linewidth=2),
            whiskerprops=dict(color="#B8921F"),
            capprops=dict(color="#B8921F"),
            flierprops=dict(
                marker="o",
                markerfacecolor="#F87171",
                markeredgecolor="#F87171",
                markersize=4,
                alpha=0.8,
            ),
        )

        ax.set_xticklabels(
            [str(col) for col in frame.columns],
            color="#E8D99A",
        )
        ax.tick_params(axis="y", colors="#E8D99A")
        ax.grid(axis="y", color="#E8D99A", alpha=0.10)

        for spine in ax.spines.values():
            spine.set_color("#75683D")

        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    except Exception as exc:
        st.warning(f"Boxplot tidak dapat ditampilkan: {exc}")


def _show_comparison(before, after):
    c1, c2, c3 = st.columns(3)
    c1.metric("Baris sebelum", f"{len(before):,}")
    c2.metric("Baris sekarang", f"{len(after):,}")
    c3.metric(
        "Perubahan baris",
        f"{len(after) - len(before):+,}"
    )

    c1, c2 = st.columns(2)
    c1.metric("Kolom sebelum", len(before.columns))
    c2.metric("Kolom sekarang", len(after.columns))


def _record_action(df, action):
    _save_data(df, action)
    st.success(f"{action} berhasil diterapkan.")


def _page_header():
    page_header(
        "MODUL 03",
        "Data Preprocessing & Target Formation",
        (
            "Membersihkan, mentransformasi, dan menyiapkan dataset "
            "sebelum proses pemodelan klasifikasi."
        ),
        "db",
    )


# =========================================================
# A. RINGKASAN DATA
# =========================================================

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


def _show_table(data, index=False, max_rows=None):
    """Tabel Dark Gold, tampilannya sama dengan tabel di modul 2."""
    frame = (
        data.to_frame()
        if isinstance(data, pd.Series)
        else pd.DataFrame(data).copy()
    )

    if max_rows is not None:
        frame = frame.head(max_rows)

    if frame.empty:
        st.info("Belum ada data untuk ditampilkan.")
        return

    def esc(value):
        # "$" di-escape agar tidak dibaca sebagai rumus LaTeX.
        return html.escape(str(value)).replace("$", "&#36;")

    numeric_cols = [
        pd.api.types.is_numeric_dtype(frame[col])
        and not pd.api.types.is_bool_dtype(frame[col])
        for col in frame.columns
    ]

    head = []
    if index:
        head.append(f"<th>{esc(frame.index.name or '')}</th>")
    for col, is_num in zip(frame.columns, numeric_cols):
        css = ' class="num"' if is_num else ""
        head.append(f"<th{css}>{esc(col)}</th>")

    rows = []
    for idx, values in zip(
        frame.index, frame.itertuples(index=False, name=None)
    ):
        cells = []
        if index:
            cells.append(f'<td class="idx">{esc(idx)}</td>')
        for value, is_num in zip(values, numeric_cols):
            text, value_is_num = _cell_text(value)
            css = ' class="num"' if (is_num or value_is_num) else ""
            cells.append(f"<td{css}>{esc(text)}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")

    # Satu baris tanpa indentasi agar tidak dibaca sebagai code block.
    st.markdown(
        '<div class="m3-table-wrap"><table class="m3-table">'
        f'<thead><tr>{"".join(head)}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody>'
        "</table></div>",
        unsafe_allow_html=True,
    )


def _overview(df):
    st.subheader("Ringkasan Dataset")

    raw = st.session_state.get(RAW_KEY)
    if not isinstance(raw, pd.DataFrame):
        raw = df

    _show_comparison(raw, df)

    st.markdown("**Pratinjau dataset hasil pengolahan**")
    _show_table(df.head(10))

    with st.expander("Lihat informasi tipe data"):
        info = pd.DataFrame({
            "Variabel": df.columns,
            "Tipe Data": [str(x) for x in df.dtypes],
            "Missing": df.isna().sum().values,
            "Missing (%)": (
                df.isna().mean().values * 100
            ).round(2),
            "Jumlah Unik": df.nunique(dropna=True).values,
        })
        _show_table(info)


# =========================================================
# B. KONVERSI TIPE DATA DAN TRANSFORMASI
# =========================================================

def _conversion(df):
    st.subheader("Konversi Tipe Data")

    column = st.selectbox(
        "Pilih variabel",
        df.columns.tolist(),
        key="m3_conversion_column",
    )

    method = st.selectbox(
        "Jenis konversi",
        [
            "Numerik",
            "Tanggal",
            "Teks",
            "Kategori",
        ],
        key="m3_conversion_method",
    )

    if st.button(
        "Terapkan Konversi",
        key="m3_apply_conversion",
        type="primary",
    ):
        result = df.copy()

        try:
            if method == "Numerik":
                cleaned = (
                    result[column]
                    .astype("string")
                    .str.strip()
                    .str.replace("%", "", regex=False)
                    .str.replace(",", ".", regex=False)
                )
                result[column] = pd.to_numeric(
                    cleaned, errors="coerce"
                )

            elif method == "Tanggal":
                result[column] = pd.to_datetime(
                    result[column], errors="coerce"
                )

            elif method == "Teks":
                result[column] = result[column].astype("string")

            elif method == "Kategori":
                result[column] = result[column].astype("category")

            _record_action(
                result,
                f"Konversi {column} menjadi {method}",
            )
            st.rerun()

        except Exception as exc:
            st.error(f"Konversi gagal: {exc}")

    st.divider()
    st.subheader("Transformasi Variabel Numerik")

    numeric = _numeric_columns(df)

    if not numeric:
        st.info("Belum ada variabel numerik.")
        return

    col = st.selectbox(
        "Pilih variabel numerik",
        numeric,
        key="m3_transform_column",
    )

    transform = st.selectbox(
        "Pilih transformasi",
        ["Log1p", "Akar Kuadrat", "Nilai Absolut"],
        key="m3_transform_method",
    )

    if st.button("Terapkan Transformasi", key="m3_apply_transform"):
        result = df.copy()
        values = pd.to_numeric(result[col], errors="coerce")

        try:
            if transform == "Log1p":
                if (values.dropna() < 0).any():
                    st.error(
                        "Log1p tidak dapat diterapkan pada nilai negatif."
                    )
                    return
                result[col] = np.log1p(values)

            elif transform == "Akar Kuadrat":
                if (values.dropna() < 0).any():
                    st.error(
                        "Akar kuadrat tidak dapat diterapkan pada nilai negatif."
                    )
                    return
                result[col] = np.sqrt(values)

            else:
                result[col] = values.abs()

            _record_action(
                result,
                f"Transformasi {col}: {transform}",
            )
            st.rerun()

        except Exception as exc:
            st.error(f"Transformasi gagal: {exc}")


# =========================================================
# C. MISSING VALUES
# =========================================================

def _missing_values(df):
    st.subheader("Penanganan Missing Values")

    missing = df.isna().sum()
    missing = missing[missing > 0]

    if missing.empty:
        st.success("Tidak ditemukan missing values.")
    else:
        report = pd.DataFrame({
            "Jumlah Missing": missing,
            "Persentase (%)": (
                missing / len(df) * 100
            ).round(2),
        })
        _show_table(report, index=True)

    st.markdown("**Pilih variabel dan metode penanganan**")

    column = st.selectbox(
        "Variabel",
        df.columns.tolist(),
        key="m3_missing_column",
    )

    method = st.selectbox(
        "Metode",
        [
            "Mean",
            "Median",
            "Modus",
            "Konstanta",
            "Hapus baris",
            "Hapus kolom",
        ],
        key="m3_missing_method",
    )

    constant = None
    if method == "Konstanta":
        constant = st.text_input(
            "Nilai pengganti",
            value="0",
            key="m3_missing_constant",
        )

    if method in ("Mean", "Median", "Modus", "Konstanta"):
        st.info(
            "Metode ini disimpan sebagai konfigurasi pipeline. "
            "Nilai statistik akan dipelajari dari data training "
            "agar tidak terjadi data leakage."
        )

        if st.button(
            "Simpan Konfigurasi Missing Values",
            key="m3_save_imputation",
        ):
            config = st.session_state.setdefault(CONFIG_KEY, {})
            config.setdefault("imputation", {})[column] = {
                "method": method.lower(),
                "constant": constant,
            }
            st.success(
                f"Konfigurasi imputasi untuk {column} tersimpan."
            )

    elif st.button(
        "Terapkan Penanganan",
        key="m3_apply_missing",
        type="primary",
    ):
        result = df.copy()

        if method == "Hapus baris":
            result = result.dropna(subset=[column])

        elif method == "Hapus kolom":
            result = result.drop(columns=[column])

        _record_action(result, f"{method}: {column}")
        st.rerun()


# =========================================================
# D. DUPLIKAT
# =========================================================

def _duplicates(df):
    st.subheader("Pemeriksaan Data Duplikat")

    duplicate_count = int(df.duplicated().sum())

    c1, c2 = st.columns(2)
    c1.metric("Jumlah baris duplikat", duplicate_count)
    c2.metric(
        "Baris setelah penghapusan",
        len(df) - duplicate_count,
    )

    if duplicate_count:
        with st.expander("Pratinjau baris duplikat"):
            _show_table(df[df.duplicated(keep=False)].head(20))

        if st.button(
            "Hapus Semua Duplikat",
            key="m3_remove_duplicates",
            type="primary",
        ):
            result = df.drop_duplicates().reset_index(drop=True)
            _record_action(result, "Penghapusan data duplikat")
            st.rerun()
    else:
        st.success("Tidak ditemukan baris duplikat.")


# =========================================================
# E. OUTLIER
# =========================================================

def _outliers(df):
    st.subheader("Deteksi dan Penanganan Outlier")

    numeric = _numeric_columns(df)

    if not numeric:
        st.info("Tidak ada variabel numerik untuk diperiksa.")
        return

    column = st.selectbox(
        "Variabel numerik",
        numeric,
        key="m3_outlier_column",
    )

    method = st.radio(
        "Metode deteksi",
        ["IQR", "Z-Score"],
        horizontal=True,
        key="m3_outlier_method",
    )

    values = pd.to_numeric(df[column], errors="coerce")
    valid = values.dropna()

    if len(valid) < 3:
        st.warning("Data terlalu sedikit untuk deteksi outlier.")
        return

    if method == "IQR":
        q1 = valid.quantile(0.25)
        q3 = valid.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask = (values < lower) | (values > upper)

    else:
        mean = valid.mean()
        std = valid.std()

        if std == 0 or pd.isna(std):
            st.info("Standar deviasi nol; outlier tidak dapat dihitung.")
            return

        zscore = (values - mean) / std
        mask = zscore.abs() > 3
        lower = mean - 3 * std
        upper = mean + 3 * std

    count = int(mask.fillna(False).sum())

    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah outlier", count)
    c2.metric("Batas bawah", f"{lower:,.3f}")
    c3.metric("Batas atas", f"{upper:,.3f}")

    chart_data = pd.DataFrame({
        "Sebelum": values,
    })
    st.markdown("**Distribusi sebelum penanganan**")
    _box_chart(chart_data)

    if count == 0:
        st.success("Tidak ditemukan outlier berdasarkan metode ini.")
        return

    action = st.radio(
        "Tindakan terhadap outlier",
        [
            "Pertahankan",
            "Hapus baris outlier",
            "Capping (batasi nilai)",
        ],
        key="m3_outlier_action",
    )

    st.warning(
        "Catatan: batas IQR/Z-Score di sini dihitung dari dataset "
        "aktif untuk pemeriksaan dan tindakan eksploratif. Jika "
        "digunakan sebagai parameter model, batas tersebut perlu "
        "dihitung ulang hanya dari data training."
    )

    if st.button(
        "Terapkan Penanganan Outlier",
        key="m3_apply_outlier",
        type="primary",
    ):
        result = df.copy()

        if action == "Hapus baris outlier":
            result = result.loc[~mask.fillna(False)].copy()

        elif action == "Capping (batasi nilai)":
            result[column] = values.clip(lower, upper)

        _record_action(
            result,
            f"Outlier {column}: {action} ({method})",
        )
        st.rerun()

    st.markdown("**Boxplot setelah penanganan**")
    current = st.session_state.get(WORK_KEY, df)
    if isinstance(current, pd.DataFrame) and column in current:
        _box_chart(current[[column]])


# =========================================================
# F. ENCODING DAN SCALING
# =========================================================

def _encoding_scaling(df):
    st.subheader("Konfigurasi Encoding Kategorikal")

    categorical = _categorical_columns(df)

    if categorical:
        selected = st.multiselect(
            "Pilih variabel kategorikal",
            categorical,
            default=categorical,
            key="m3_encoding_columns",
        )

        encoding = st.selectbox(
            "Metode encoding",
            ["One-Hot Encoding", "Ordinal Encoding"],
            key="m3_encoding_method",
        )

        st.info(
            "Encoding disimpan sebagai konfigurasi. Proses fit "
            "dilakukan pada data training di pipeline modeling. "
            "One-Hot menggunakan penanganan kategori baru."
        )

        if st.button(
            "Simpan Konfigurasi Encoding",
            key="m3_save_encoding",
        ):
            _set_config("encoding", {
                "columns": selected,
                "method": encoding,
                "handle_unknown": "ignore",
            })
            st.success("Konfigurasi encoding berhasil disimpan.")
    else:
        st.info("Tidak ditemukan variabel kategorikal.")

    st.divider()
    st.subheader("Konfigurasi Normalisasi dan Scaling")

    numeric = _numeric_columns(df)

    if not numeric:
        st.info("Tidak ditemukan variabel numerik.")
        return

    selected_numeric = st.multiselect(
        "Pilih variabel numerik",
        numeric,
        default=numeric,
        key="m3_scaling_columns",
    )

    scaling = st.selectbox(
        "Metode scaling",
        ["StandardScaler", "MinMaxScaler", "RobustScaler"],
        key="m3_scaling_method",
    )

    st.info(
        "Scaling tidak langsung diterapkan ke seluruh dataset. "
        "Parameter scaling akan dipelajari dari data training "
        "melalui pipeline modeling."
    )

    if st.button(
        "Simpan Konfigurasi Scaling",
        key="m3_save_scaling",
    ):
        _set_config("scaling", {
            "columns": selected_numeric,
            "method": scaling,
        })
        st.success("Konfigurasi scaling berhasil disimpan.")


# =========================================================
# G. PEMBENTUKAN TARGET
# =========================================================

def _target_formation(df):
    st.subheader("Pembentukan Variabel Target")

    mode = st.radio(
        "Sumber variabel target",
        [
            "Gunakan variabel target yang sudah ada",
            "Bentuk target dari variabel numerik",
        ],
        key="m3_target_mode",
    )

    if mode == "Gunakan variabel target yang sudah ada":
        column = st.selectbox(
            "Pilih variabel target",
            df.columns.tolist(),
            key="m3_existing_target",
        )

        if st.button(
            "Tetapkan Variabel Target",
            key="m3_set_existing_target",
            type="primary",
        ):
            if df[column].isna().any():
                st.error(
                    "Target masih memiliki missing values. "
                    "Tangani terlebih dahulu."
                )
                return

            if df[column].nunique() < 2:
                st.error("Target harus memiliki minimal dua kelas.")
                return

            st.session_state[TARGET_KEY] = column
            st.success(f"Target ditetapkan: {column}")

        return

    numeric = _numeric_columns(df)

    if not numeric:
        st.warning("Dataset belum memiliki variabel numerik.")
        return

    source = st.selectbox(
        "Variabel numerik sumber",
        numeric,
        key="m3_target_source",
    )

    target_name = st.text_input(
        "Nama variabel target baru",
        value="Kelas_Target",
        key="m3_target_name",
    )

    class_type = st.radio(
        "Jenis klasifikasi",
        ["Binary (2 kelas)", "Multiclass"],
        horizontal=True,
        key="m3_target_type",
    )

    values = pd.to_numeric(df[source], errors="coerce")
    valid = values.dropna()

    if valid.empty:
        st.error("Variabel sumber tidak memiliki nilai numerik valid.")
        return

    st.caption(
        f"Rentang data: {valid.min():,.4f} sampai {valid.max():,.4f}"
    )

    if class_type == "Binary (2 kelas)":
        threshold = st.number_input(
            "Nilai batas kelas",
            min_value=float(valid.min()),
            max_value=float(valid.max()),
            value=float(valid.median()),
            key="m3_binary_threshold",
        )

        low_label = st.text_input(
            "Label untuk nilai di bawah atau sama dengan batas",
            value="Rendah",
            key="m3_binary_low",
        )

        high_label = st.text_input(
            "Label untuk nilai di atas batas",
            value="Tinggi",
            key="m3_binary_high",
        )

        if st.button(
            "Pratinjau Pembentukan Target",
            key="m3_preview_binary",
        ):
            if not target_name.strip():
                st.error("Nama target tidak boleh kosong.")
                return

            if not low_label.strip() or not high_label.strip():
                st.error("Label kelas tidak boleh kosong.")
                return

            if low_label.strip() == high_label.strip():
                st.error("Kedua label harus berbeda.")
                return

            preview = pd.Series(index=df.index, dtype="object")
            preview.loc[values.notna() & (values <= threshold)] = (
                low_label.strip()
            )
            preview.loc[values.notna() & (values > threshold)] = (
                high_label.strip()
            )

            _show_target_preview(preview)

            st.session_state["m3_pending_target"] = {
                "name": target_name.strip(),
                "series": preview,
                "source": source,
                "type": "binary",
                "threshold": float(threshold),
            }

    else:
        n_classes = st.number_input(
            "Jumlah kelas",
            min_value=3,
            max_value=10,
            value=3,
            step=1,
            key="m3_multi_n",
        )

        min_value = float(valid.min())
        max_value = float(valid.max())

        boundaries = np.linspace(
            min_value,
            max_value,
            int(n_classes) + 1,
        )

        default_rows = []
        for i in range(int(n_classes)):
            default_rows.append({
                "Label": f"Kelas_{i + 1}",
                "Batas Bawah": float(boundaries[i]),
                "Batas Atas": float(boundaries[i + 1]),
            })

        st.caption(
            "Rentang awal dibagi sama lebar. Kamu dapat mengedit "
            "label dan batas bawah/atas setiap kelas."
        )

        ranges = st.data_editor(
            pd.DataFrame(default_rows),
            key="m3_multiclass_ranges",
            use_container_width=True,
            hide_index=True,
            num_rows="fixed",
            column_config={
                "Label": st.column_config.TextColumn(
                    "Label kelas",
                    required=True,
                ),
                "Batas Bawah": st.column_config.NumberColumn(
                    "Batas bawah",
                    required=True,
                    format="%.4f",
                ),
                "Batas Atas": st.column_config.NumberColumn(
                    "Batas atas",
                    required=True,
                    format="%.4f",
                ),
            },
        )

        if st.button(
            "Pratinjau Pembentukan Target",
            key="m3_preview_multi",
        ):
            if not target_name.strip():
                st.error("Nama target tidak boleh kosong.")
                return

            labels = ranges["Label"].astype(str).str.strip()

            if labels.eq("").any() or labels.duplicated().any():
                st.error("Label kelas harus terisi dan tidak boleh sama.")
                return

            ranges = ranges.sort_values(
                "Batas Bawah"
            ).reset_index(drop=True)

            lower_values = ranges["Batas Bawah"].astype(float).tolist()
            upper_values = ranges["Batas Atas"].astype(float).tolist()

            if any(
                lower_values[i] >= upper_values[i]
                for i in range(len(ranges))
            ):
                st.error("Setiap batas bawah harus lebih kecil dari batas atas.")
                return

            if lower_values[0] > min_value or upper_values[-1] < max_value:
                st.error(
                    "Rentang kelas harus mencakup seluruh nilai minimum "
                    "hingga maksimum data."
                )
                return

            for i in range(len(ranges) - 1):
                if not np.isclose(
                    upper_values[i],
                    lower_values[i + 1],
                ):
                    st.error(
                        "Terdapat celah atau tumpang tindih antar-rentang. "
                        "Pastikan batas atas kelas sebelumnya sama dengan "
                        "batas bawah kelas berikutnya."
                    )
                    return

            preview = pd.Series(index=df.index, dtype="object")

            for i, row in ranges.iterrows():
                lower = float(row["Batas Bawah"])
                upper = float(row["Batas Atas"])

                if i == len(ranges) - 1:
                    mask = values.between(
                        lower, upper, inclusive="both"
                    )
                else:
                    mask = values.ge(lower) & values.lt(upper)

                preview.loc[mask] = str(row["Label"]).strip()

            _show_target_preview(preview)

            st.session_state["m3_pending_target"] = {
                "name": target_name.strip(),
                "series": preview,
                "source": source,
                "type": "multiclass",
                "ranges": ranges.to_dict("records"),
            }

    pending = st.session_state.get("m3_pending_target")

    if isinstance(pending, dict):
        if st.button(
            "Simpan Target ke Dataset",
            key="m3_save_target",
            type="primary",
        ):
            result = df.copy()
            target_series = pending["series"]

            if target_series.isna().any():
                st.error(
                    "Masih ada baris yang belum masuk ke rentang kelas. "
                    "Periksa missing values atau rentang target."
                )
                return

            if target_series.nunique() < 2:
                st.error("Target harus menghasilkan minimal dua kelas.")
                return

            result[pending["name"]] = target_series

            _record_action(
                result,
                f"Pembentukan target: {pending['name']}",
            )

            st.session_state[TARGET_KEY] = pending["name"]
            st.session_state.pop("m3_pending_target", None)
            st.rerun()


def _style_chart(chart):
    """Gaya seragam grafik: latar transparan, grid halus (tema emas)."""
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
    )


def _class_bar_chart(distribution):
    """Grafik batang distribusi kelas (tema emas, angka di batang)."""
    try:
        import altair as alt
    except ImportError:
        st.info("Grafik membutuhkan paket altair.")
        return

    data = distribution.copy()
    data["Kelas"] = data["Kelas"].astype(str)
    data = data[data["Kelas"].ne("nan")]

    if data.empty:
        return

    order = data["Kelas"].tolist()
    max_value = max(float(data["Jumlah"].max()), 1.0)

    tooltip = [
        alt.Tooltip("Kelas:N", title="Kelas"),
        alt.Tooltip("Jumlah:Q", title="Jumlah", format=",.0f"),
        alt.Tooltip("Persentase (%):Q", title="Persentase (%)", format=",.2f"),
    ]

    bars = alt.Chart(data).mark_bar(
        color="#D4AF37",
        cornerRadiusTopLeft=5,
        cornerRadiusTopRight=5,
    ).encode(
        x=alt.X(
            "Kelas:N",
            sort=order,
            title=None,
            scale=alt.Scale(paddingInner=0.35, paddingOuter=0.1),
            axis=alt.Axis(
                labelAngle=0,
                labelLimit=160,
                labelPadding=8,
                ticks=False,
                domain=False,
            ),
        ),
        y=alt.Y(
            "Jumlah:Q",
            title="Jumlah data",
            scale=alt.Scale(domain=[0, max_value * 1.15], nice=False),
            axis=alt.Axis(
                format=",.0f", tickCount=5, tickMinStep=1, grid=True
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
        x=alt.X("Kelas:N", sort=order),
        y=alt.Y("Jumlah:Q"),
        text=alt.Text("Jumlah:Q", format=",.0f"),
    )

    chart = alt.layer(bars, labels).properties(height=320)

    try:
        st.altair_chart(
            _style_chart(chart),
            use_container_width=True,
            theme=None,
        )
    except TypeError:
        st.altair_chart(_style_chart(chart), use_container_width=True)


def _show_target_preview(series):
    st.markdown("**Distribusi kelas hasil pratinjau**")

    distribution = (
        series.value_counts(dropna=False)
        .rename_axis("Kelas")
        .reset_index(name="Jumlah")
    )
    distribution["Persentase (%)"] = (
        distribution["Jumlah"] / len(series) * 100
    ).round(2)

    _show_table(distribution)

    _class_bar_chart(distribution)


# =========================================================
# H. RINGKASAN DAN RESET
# =========================================================

def _summary(df):
    st.subheader("Ringkasan Hasil Preprocessing")

    raw = st.session_state.get(RAW_KEY)
    if not isinstance(raw, pd.DataFrame):
        raw = df

    _show_comparison(raw, df)

    c1, c2 = st.columns(2)
    c1.metric("Total missing values", int(df.isna().sum().sum()))
    c2.metric("Total baris duplikat", int(df.duplicated().sum()))

    target = st.session_state.get(TARGET_KEY)
    if target and target in df.columns:
        st.markdown(f"**Variabel target aktif: `{target}`**")
        _show_table(
            df[target].value_counts(dropna=False).rename("Jumlah"),
            index=True,
        )

    st.markdown("**Riwayat preprocessing**")
    history = st.session_state.get(HISTORY_KEY, [])

    if history:
        _show_table(pd.DataFrame(history))
    else:
        st.info("Belum ada proses preprocessing yang diterapkan.")

    st.download_button(
        "Unduh Dataset Hasil Preprocessing (CSV)",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="dataset_hasil_preprocessing.csv",
        mime="text/csv",
        key="m3_download_processed",
    )

    st.divider()

    if st.button(
        "Reset Dataset ke Data Asli",
        key="m3_reset_dataset",
    ):
        original = st.session_state.get(RAW_KEY)

        if isinstance(original, pd.DataFrame):
            st.session_state[WORK_KEY] = original.copy()
            st.session_state.pop(TARGET_KEY, None)
            st.session_state.pop(CONFIG_KEY, None)
            st.session_state[HISTORY_KEY] = []

            for key in ("split", "models", "results"):
                st.session_state.pop(key, None)

            st.session_state.pop("m3_pending_target", None)

            st.success("Dataset berhasil dikembalikan ke data asli.")
            st.rerun()
        else:
            st.error("Data asli tidak ditemukan.")


# =========================================================
# MAIN RENDER
# =========================================================

def render():
    # CSS tampilan khusus Modul 03 (hanya visual)
    st.markdown(MODULE_CSS, unsafe_allow_html=True)

    _page_header()

    df = _get_data()

    if df is None:
        st.warning(
            "Dataset belum tersedia. Silakan unggah dataset melalui "
            "Modul 1 terlebih dahulu."
        )
        return

    tabs = st.tabs([
        "Ringkasan",
        "Konversi & Transformasi",
        "Missing Values",
        "Duplikat",
        "Outlier",
        "Encoding & Scaling",
        "Pembentukan Target",
        "Hasil & Riwayat",
    ])

    with tabs[0]:
        _overview(df)

    with tabs[1]:
        _conversion(df)

    with tabs[2]:
        _missing_values(df)

    with tabs[3]:
        _duplicates(df)

    with tabs[4]:
        _outliers(df)

    with tabs[5]:
        _encoding_scaling(df)

    with tabs[6]:
        _target_formation(df)

    with tabs[7]:
        _summary(df)


main = render