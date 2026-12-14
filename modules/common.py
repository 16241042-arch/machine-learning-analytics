"""Komponen, ikon, data navigasi, dan helper UI bersama."""
import html
from contextlib import contextmanager

import streamlit as st


def esc(x):
    return html.escape(str(x))


def ui(content):
    st.html(content)


# ---------------------------------------------------------
# IKON (outline, 24x24, konsisten)
# ---------------------------------------------------------
_ICONS = {
    "home": '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/>',
    "db": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v6c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 11v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/>',
    "clean": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
    "eda": '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>',
    "sup": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    "unsup": '<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="8" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M8 7l8 1M7 8l4 8M17 10l-4 6"/>',
    "eval": '<path d="M12 3l8 3v6c0 5-3.4 8.4-8 9-4.6-.6-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "export": '<path d="M12 3v12"/><path d="M7 11l5 5 5-5"/><path d="M4 20h16"/>',
    "up": '<path d="M12 16V4"/><path d="M7 9l5-5 5 5"/><path d="M4 20h16"/>',
    "rows": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "cols": '<path d="M6 4v16M12 4v16M18 4v16"/>',
    "alert": '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>',
    "copy": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M4 16V6a2 2 0 0 1 2-2h10"/>',
    "cube": '<path d="M12 2l9 5v10l-9 5-9-5V7z"/><path d="M12 12l9-5M12 12L3 7M12 12v10"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "file": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 13h6M9 17h6"/>',
    "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
}


def ic(name, size=20):
    return (
        f'<svg class="ic" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
        f'{_ICONS[name]}</svg>'
    )


# ---------------------------------------------------------
# DATA MODUL & NAVIGASI
# ---------------------------------------------------------


MODULES = [
    ("Dataset & Exploratory Data Analysis", "db",
     "Mengelola dataset, memahami struktur, dan mengeksplorasi data.",
     [
         "Upload dan validasi dataset",
         "Struktur dan tipe data",
         "Statistik deskriptif",
         "Missing values dan duplikat",
         "Distribusi wilayah dan variabel",
         "Visualisasi eksplorasi data",
     ]),

    ("Data Preprocessing & Target Formation", "clean",
     "Membersihkan data dan membentuk variabel target.",
     [
         "Konversi tipe data dan format angka",
         "Statistik setelah konversi",
         "Penanganan missing values",
         "Pemeriksaan duplikat",
         "Deteksi outlier dengan boxplot",
         "Pembentukan kelas target Rendah dan Tinggi",
     ]),

    ("Feature Selection & Data Splitting", "cols",
     "Menentukan fitur dan membagi dataset untuk pemodelan.",
     [
         "Pemilihan fitur dan target",
         "Pencegahan data leakage",
         "Pengaturan train-test split",
         "Pembagian data 80:20 sebagai default",
     ]),

    ("Modeling & Evaluation", "sup",
     "Melatih dan mengevaluasi model klasifikasi.",
     [
         "Decision Tree",
         "Random Forest",
         "Accuracy, Precision, Recall, F1-Score, ROC-AUC",
         "Classification Report",
         "Confusion Matrix dan ROC Curve",
         "Visualisasi Decision Tree",
     ]),

    ("Final Analysis & Prediction", "bolt",
     "Menyajikan hasil akhir, prediksi, dan kesimpulan analisis.",
     [
         "Feature Importance",
         "Ranking indikator sosial ekonomi",
         "Simulasi prediksi kedua model",
         "What-If Analysis",
         "Kesimpulan dan rekomendasi otomatis",
         "Ekspor dataset dan laporan evaluasi",
         "Peta distribusi klasifikasi Indonesia",
     ]),
]


PAGE_NAMES = ["Overview"] + [m[0] for m in MODULES]
PAGE_ICON = {"Overview": "home", **{m[0]: m[1] for m in MODULES}}


def nav_label(name):
    if name == "Overview":
        return "◆  Overview"

    if name not in PAGE_NAMES:
        return str(name)

    return f"{PAGE_NAMES.index(name):02d}  {name}"


def go_to(page_name):
    if page_name in PAGE_NAMES:
        st.session_state.nav_page = page_name


# ---------------------------------------------------------
# KOMPONEN UI
# ---------------------------------------------------------
DEMO_TAG = '<span class="dx-demo">DEMO / SAMPLE DATA</span>'



def page_header(code, title, desc, icon):
    df = st.session_state.get("df_work")

    if df is None:
        status = "Dataset aktif: belum dimuat"
        sub = "Menunggu dataset"
        dot = ""
    else:
        status = f"Dataset aktif: {esc(st.session_state.get('ds_name') or 'Tanpa nama')}"
        sub = f"{df.shape[0]:,} baris · {df.shape[1]} kolom"
        dot = ' style="background:var(--ok);box-shadow:0 0 10px var(--ok)"'

    ui(f"""
    <div class="dx-head">
        <div class="dx-head-ico">{ic(icon, 28)}</div>
        <div class="dx-head-txt">
            <div class="dx-eyebrow">{esc(code)}</div>
            <div class="dx-title">{esc(title)}</div>
            <div class="dx-desc">{esc(desc)}</div>
        </div>
        <div class="dx-status">
            <div><span class="dot"{dot}></span>{status}</div>
            <div class="sub">{sub}</div>
        </div>
    </div>""")


def demo_note():
    ui('<div class="dx-note">Seluruh angka, tabel, dan grafik pada halaman ini adalah '
       '<b>DEMO / SAMPLE DATA</b> untuk keperluan tata letak. Bukan hasil analisis dataset Anda.</div>')


def note(text, kind=""):
    ui(f'<div class="dx-note {kind}">{text}</div>')


def section(label, title=""):
    ui(f'<div class="dx-section">{esc(label)}</div>' + (f'<div class="dx-section-title">{esc(title)}</div>' if title else ""))


def kpi_html(label, value, foot="", icon="cube", tone=""):
    return (
        f'<div class="dx-kpi {tone}"><div class="dx-kpi-top"><span>{esc(label)}</span><i>{ic(icon, 17)}</i></div>'
        f'<div class="dx-kpi-val">{esc(value)}</div><div class="dx-kpi-foot">{esc(foot)}</div></div>'
    )


def kpi_row(items):
    cols = st.columns(len(items), gap="medium")
    for col, it in zip(cols, items):
        with col:
            ui(kpi_html(*it))


@contextmanager
def panel(key, title="", sub="", demo=False):
    """Panel dark-card yang dapat memuat widget Streamlit."""
    with st.container(key=f"pn_{key}"):
        if title:
            ui(
                f'<div class="pn-head"><div><div class="pn-title">{title}</div>'
                + (f'<div class="pn-sub">{sub}</div>' if sub else "")
                + f'</div>{DEMO_TAG if demo else ""}</div>'
            )
        yield


def card(title, body, sub="", demo=False):
    ui(
        f'<div class="dx-card"><div class="pn-head"><div><div class="pn-title">{title}</div>'
        + (f'<div class="pn-sub">{sub}</div>' if sub else "")
        + f'</div>{DEMO_TAG if demo else ""}</div>{body}</div>'
    )


def _isnum(s):
    try:
        float(str(s).replace(",", "").replace("%", "").replace("−", "-").strip())
        return True
    except ValueError:
        return False


def table(headers, rows):
    th = "".join(
        f"<th>{esc(h)}</th>"
        for h in headers
    )

    tr = "".join(
        "<tr>" + "".join(
            f'<td class="{"r" if _isnum(c) else ""}">{esc(c)}</td>'
            for c in r
        ) + "</tr>"
        for r in rows
    )

    return (
        '<div class="dx-tbl"><table>'
        f'<thead><tr>{th}</tr></thead>'
        f'<tbody>{tr}</tbody>'
        '</table></div>'
    )

def formula(*lines):
    return '<div class="dx-formula">' + "".join(f"<div>{ln}</div>" for ln in lines) + "</div>"


def chips(items):
    return '<div class="dx-chips">' + "".join(f"<span>{esc(i)}</span>" for i in items) + "</div>"


def chart(svg):
    return f'<div class="dx-chart">{svg}</div>'


def placeholder(text="Area hasil. Akan terisi setelah analisis dijalankan pada tahap pengembangan berikutnya."):
    ui(f'<div class="dx-ph">{ic("clock", 22)}<div>{esc(text)}</div></div>')


def action(label, key, primary=True):
    """Tombol placeholder visual: tidak menjalankan analisis."""
    if st.button(label, key=key, type="primary" if primary else "secondary", use_container_width=True):
        st.toast("Fitur analisis akan diaktifkan pada tahap pengembangan berikutnya.", icon="ℹ️")


def module_nav(current):
    if current not in PAGE_NAMES:
        st.warning(
            f"Nama halaman '{current}' belum terdaftar di common.py."
        )
        return

    i = PAGE_NAMES.index(current)

    st.write("")
    c1, c2, c3 = st.columns([1, 1.6, 1])

    with c1:
        if i > 0:
            prev = PAGE_NAMES[i - 1]
            prev_label = "Overview" if i == 1 else f"Modul {i - 1}"

            st.button(
                "←  " + prev_label,
                key=f"nav_prev_{i}",
                on_click=go_to,
                args=(prev,),
                use_container_width=True
            )

    with c2:
        if current == "Executive Dashboard":
            mid_label = "Ringkasan Akhir · Executive Dashboard"
        elif current == "Overview":
            mid_label = "Halaman Overview"
        else:
            mid_label = f"Modul {i} dari {len(MODULES)} · {current}"

        ui(f'<div class="dx-navmid">{esc(mid_label)}</div>')

    with c3:
        if current != "Executive Dashboard" and i < len(MODULES):
            nxt = PAGE_NAMES[i + 1]

            st.button(
                f"Modul {i + 1}  →",
                key=f"nav_next_{i}",
                type="primary",
                on_click=go_to,
                args=(nxt,),
                use_container_width=True
            )