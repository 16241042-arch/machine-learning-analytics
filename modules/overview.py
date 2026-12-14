
import streamlit as st

from .common import (
    MODULES,
    chips,
    esc,
    go_to,
    ic,
    kpi_row,
    section,
    ui,
    table,
    DEMO_TAG,
)


# =============================================================
# 1. WORKSPACE HELPERS
# =============================================================

def _count_items(value):
    """Menghitung jumlah model atau hasil secara aman."""
    if isinstance(value, (dict, list, tuple, set)):
        return len(value)

    return 0


def _has_content(value):
    """Memeriksa apakah suatu hasil proses tersedia."""
    if value is None:
        return False

    # Menghindari ambiguous truth value pada DataFrame/Series.
    if hasattr(value, "empty"):
        return not value.empty

    if isinstance(value, (dict, list, tuple, set, str)):
        return len(value) > 0

    return True


def _get_analysis_status(
    has_dataset,
    model_count,
    has_evaluation,
):
    """Menentukan status workspace berdasarkan proses aktual."""

    if not has_dataset:
        return (
            "Idle",
            "Mulai dengan mengunggah dataset di Modul 01",
            "warn",
        )

    if has_evaluation:
        return (
            "Evaluated",
            "Model telah melalui proses evaluasi",
            "ok",
        )

    if model_count > 0:
        return (
            "Model Trained",
            "Model berhasil dilatih dan siap dievaluasi",
            "ok",
        )

    return (
        "Ready",
        "Dataset tersedia dan siap dianalisis",
        "ok",
    )


# =============================================================
# 2. MODULE NAVIGATION CARD
# =============================================================

def _module_card(i, mod):
    """Menampilkan kartu navigasi modul."""

    name, icon, desc, subs = mod

    li = "".join(
        f"<li>{esc(item)}</li>"
        for item in subs
    )

    with st.container(key=f"mcard_{i}"):
        ui(f"""
        <div class="mc-top">
            <span class="mc-num">MODUL {i + 1:02d}</span>
            <span class="mc-ico">{ic(icon, 22)}</span>
        </div>

        <div class="mc-name">{esc(name)}</div>

        <div class="mc-desc">{esc(desc)}</div>

        <ul class="mc-list">{li}</ul>
        """)

        st.button(
            "Buka modul  →",
            key=f"btnmod_{i}",
            on_click=go_to,
            args=(name,),
            use_container_width=True,
        )


# =============================================================
# 3. WELCOME & NAVIGATION CENTER
# =============================================================

def render():

    # ---------------------------------------------------------
    # A. WORKSPACE STATE
    # ---------------------------------------------------------

    username = st.session_state.get("username", "User")
    user = esc(username)

    df = st.session_state.get("df_work")
    ds_name = st.session_state.get("ds_name")

    model_results = st.session_state.get(
        "m6_model_results",
        {},
    )

    split_result = st.session_state.get(
        "m5_split_result"
    )

    evaluation = st.session_state.get(
        "m7_evaluation"
    )

    target = st.session_state.get("target")

    has_dataset = (
        df is not None
        and hasattr(df, "shape")
        and len(df.shape) == 2
    )

    model_count = _count_items(model_results)

    has_split = _has_content(split_result)
    has_evaluation = _has_content(evaluation)

    if not target and isinstance(split_result, dict):
        target = split_result.get("target")

    # ---------------------------------------------------------
    # B. WELCOME HERO
    # ---------------------------------------------------------

    if has_dataset:
        welcome_status = "Dataset tersedia"
    else:
        welcome_status = "Menunggu dataset"

    ui(f"""
    <div class="dx-hero">

        <div class="dx-eyebrow">
            MACHINE LEARNING ANALYTICS
        </div>

        <div class="dx-hero-title">
            Selamat datang, <span>{user}</span>
        </div>

        <div class="dx-desc">
            Selamat datang di platform analisis Data Mining
            terintegrasi. Jelajahi setiap tahapan mulai dari
            pengelolaan dataset, persiapan data, eksplorasi,
            pembangunan model Machine Learning, hingga
            prediksi dan insight.
        </div>

        {chips([
            "8 modul terintegrasi",
            "End-to-End Data Mining",
            f"Status: {welcome_status}",
        ])}

    </div>
    """)

    # ---------------------------------------------------------
    # C. WORKSPACE SUMMARY
    # ---------------------------------------------------------

    section(
        "WORKSPACE SUMMARY",
        "Ringkasan kondisi workspace saat ini",
    )

    status, status_desc, status_color = _get_analysis_status(
        has_dataset,
        model_count,
        has_evaluation,
    )

    kpi_row([
        (
            "Active Dataset",
            "1" if has_dataset else "0",
            ds_name if has_dataset and ds_name else (
                "Belum ada dataset aktif"
            ),
            "db",
            "",
        ),
        (
            "Trained Models",
            str(model_count),
            "Model yang tercatat telah dilatih",
            "sup",
            "",
        ),
        (
            "Analysis Status",
            status,
            status_desc,
            "bolt",
            status_color,
        ),
    ])

    # ---------------------------------------------------------
    # D. EXPLORE YOUR ANALYSIS JOURNEY
    # ---------------------------------------------------------

    section(
        "EXPLORE YOUR ANALYSIS JOURNEY",
        "Pilih tahapan analisis yang ingin kamu kerjakan",
    )

    total_modules = len(MODULES)

    for start in range(0, total_modules, 4):

        cols = st.columns(4, gap="medium")

        for offset, col in enumerate(cols):

            idx = start + offset

            if idx >= total_modules:
                continue

            with col:
                _module_card(
                    idx,
                    MODULES[idx],
                )

        st.write("")

    # ---------------------------------------------------------
    # E. WORKSPACE INFORMATION
    # ---------------------------------------------------------

    section(
        "WORKSPACE INFORMATION",
        "Aktivitas terbaru dan informasi dataset aktif",
    )

    activity_col, dataset_col = st.columns(
        [1.15, 1],
        gap="medium",
    )

    # ---------------------------------------------------------
    # E1. RECENT ACTIVITIES
    # ---------------------------------------------------------

    with activity_col:

        activity = st.session_state.get(
            "activity",
            [],
        )

        if isinstance(activity, (list, tuple)) and activity:

            items = [
                (
                    str(message),
                    "Aktivitas terbaru",
                    "ok",
                )
                for message in activity[:5]
            ]

            activity_tag = ""

        else:

            items = [
                (
                    "Belum ada aktivitas",
                    "Aktivitas pengguna akan muncul di sini",
                    "demo",
                )
            ]

            activity_tag = DEMO_TAG

        timeline = "".join(
            (
                f'<div class="dx-tl {kind}">'
                f'<i></i>'
                f'<div>'
                f'<b>{esc(title)}</b>'
                f'<span>{esc(description)}</span>'
                f'</div>'
                f'</div>'
            )
            for title, description, kind in items
        )

        ui(
            f'<div class="dx-card">'
            f'<div class="pn-head">'
            f'<div>'
            f'<div class="pn-title">Recent Activities</div>'
            f'<div class="pn-sub">'
            f'Aktivitas terbaru pengguna'
            f'</div>'
            f'</div>'
            f'{activity_tag}'
            f'</div>'
            f'<div class="dx-tlwrap">{timeline}</div>'
            f'</div>'
        )

    # ---------------------------------------------------------
    # E2. ACTIVE DATASET
    # ---------------------------------------------------------

    with dataset_col:

        if has_dataset:

            extension = (
                str(ds_name).rsplit(".", 1)[-1].upper()
                if ds_name and "." in str(ds_name)
                else "Tidak diketahui"
            )

            target_value = (
                str(target)
                if target is not None
                and str(target).strip()
                else "Belum ditentukan"
            )

            split_status = (
                "Sudah dilakukan"
                if has_split
                else "Belum dilakukan"
            )

            rows = [
                (
                    "Nama dataset",
                    ds_name or "Tanpa nama",
                ),
                (
                    "Format",
                    extension,
                ),
                (
                    "Observasi",
                    f"{df.shape[0]:,}",
                ),
                (
                    "Variabel",
                    f"{df.shape[1]:,}",
                ),
                (
                    "Target",
                    target_value,
                ),
                (
                    "Data splitting",
                    split_status,
                ),
            ]

        else:

            rows = [
                ("Nama dataset", "Belum tersedia"),
                ("Format", "—"),
                ("Observasi", "—"),
                ("Variabel", "—"),
                ("Target", "Belum ditentukan"),
                ("Data splitting", "Belum dilakukan"),
            ]

        body = table(
            ["Atribut", "Nilai"],
            [
                (esc(key), esc(value))
                for key, value in rows
            ],
        )

        ui(
            f'<div class="dx-card">'
            f'<div class="pn-head">'
            f'<div>'
            f'<div class="pn-title">Active Dataset</div>'
            f'<div class="pn-sub">'
            f'Dataset yang sedang digunakan'
            f'</div>'
            f'</div>'
            f'</div>'
            f'{body}'
            f'</div>'
        )
