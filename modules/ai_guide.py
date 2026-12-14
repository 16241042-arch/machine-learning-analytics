"""
Animated AI Guide
=================
Floating, context-aware guide for the Streamlit Data Mining dashboard.

Integration:
    from modules import ai_guide

    # At the end of dashboard_page(), after the active page is rendered:
    ai_guide.render(st.session_state.nav_page)

This module is intentionally self-contained. It does not modify Overview,
Modules 01-08, modules.common, or modules.state.
"""

import html
import streamlit as st


_GUIDE_CONTENT = {
    "overview": {
        "title": "Welcome to your analytics workspace!",
        "message": (
            "Saya akan menemani alur analisis dari pengelolaan dataset "
            "hingga menghasilkan insight dan prediksi."
        ),
        "steps": [
            "Mulai dari Dataset Management untuk mengunggah dan memvalidasi data.",
            "Pahami karakteristik data melalui Data Understanding dan EDA.",
            "Lakukan preprocessing sebelum membagi data dan memilih fitur.",
            "Bangun serta evaluasi model, lalu gunakan model untuk prediksi.",
        ],
    },
    "module_1": {
        "title": "Let's prepare your dataset!",
        "message": (
            "Di tahap ini, unggah dataset dan pastikan struktur serta kualitas "
            "datanya sudah sesuai sebelum analisis dilanjutkan."
        ),
        "steps": [
            "Unggah file CSV, XLSX, atau XLS.",
            "Periksa preview, jumlah baris, kolom, dan tipe data.",
            "Tinjau missing values, duplikasi, dan masalah kualitas data.",
            "Tentukan target dan jenis permasalahan jika diperlukan.",
            "Simpan atau unduh dataset sesuai kebutuhan.",
        ],
    },
    "module_2": {
        "title": "Understand your data!",
        "message": (
            "Kenali isi dataset sebelum melakukan transformasi atau pemodelan. "
            "Perhatikan ringkasan statistik dan distribusi setiap variabel."
        ),
        "steps": [
            "Periksa ringkasan dataset dan tipe variabel.",
            "Bandingkan statistik variabel numerik dan kategorikal.",
            "Tinjau missing values, duplikasi, dan nilai unik.",
            "Periksa distribusi target, korelasi, dan kemungkinan outlier.",
            "Gunakan insight berbasis data untuk menentukan langkah berikutnya.",
        ],
    },
    "module_3": {
        "title": "Let's clean and prepare the data!",
        "message": (
            "Lakukan preprocessing secara terkontrol. Periksa dampak setiap "
            "transformasi dan hindari data leakage."
        ),
        "steps": [
            "Tentukan penanganan missing values dan data duplikat.",
            "Perbaiki tipe data serta konsistensi kategori.",
            "Pilih encoding untuk variabel kategorikal.",
            "Tinjau penanganan outlier dan scaling jika diperlukan.",
            "Bandingkan kondisi sebelum dan sesudah preprocessing.",
        ],
    },
    "module_4": {
        "title": "Explore patterns in your data!",
        "message": (
            "Gunakan visualisasi untuk memahami distribusi, hubungan antarvariabel, "
            "dan pola yang relevan terhadap target."
        ),
        "steps": [
            "Pilih variabel dan jenis visualisasi yang sesuai.",
            "Gunakan histogram atau count plot untuk melihat distribusi.",
            "Gunakan boxplot untuk memeriksa sebaran dan outlier.",
            "Gunakan scatter plot, pair plot, atau heatmap untuk melihat hubungan.",
            "Tuliskan interpretasi berdasarkan pola yang benar-benar terlihat.",
        ],
    },
    "module_5": {
        "title": "Prepare the training strategy!",
        "message": (
            "Atur pembagian data dan seleksi fitur dengan benar agar evaluasi "
            "model tetap adil dan terhindar dari data leakage."
        ),
        "steps": [
            "Tentukan target dan fitur prediktor.",
            "Atur rasio train-test dan random state.",
            "Gunakan stratifikasi jika sesuai dengan karakteristik target.",
            "Pilih metode feature selection yang relevan.",
            "Pastikan seleksi fitur dilakukan tanpa memanfaatkan data test.",
        ],
    },
    "module_6": {
        "title": "Build and tune your models!",
        "message": (
            "Latih beberapa algoritma, bandingkan baseline, lalu lakukan "
            "hyperparameter tuning sesuai kebutuhan."
        ),
        "steps": [
            "Pilih algoritma klasifikasi yang ingin diuji.",
            "Tentukan parameter awal dan latih model baseline.",
            "Bandingkan performa beberapa model.",
            "Gunakan cross-validation dan tuning jika diperlukan.",
            "Simpan model terbaik beserta pipeline preprocessing-nya.",
        ],
    },
    "module_7": {
        "title": "Evaluate model performance!",
        "message": (
            "Jangan hanya melihat satu metrik. Evaluasi model dengan metrik "
            "yang sesuai dan periksa kemampuan generalisasinya."
        ),
        "steps": [
            "Tinjau accuracy, precision, recall, dan F1-score.",
            "Periksa confusion matrix dan classification report.",
            "Gunakan ROC-AUC jika sesuai dengan jenis target.",
            "Bandingkan performa train dan test untuk mendeteksi overfitting.",
            "Pilih model berdasarkan bukti evaluasi yang relevan.",
        ],
    },
    "module_8": {
        "title": "Turn your model into useful predictions!",
        "message": (
            "Gunakan model terpilih untuk prediksi data baru dan pahami faktor "
            "yang berkontribusi terhadap hasil prediksi."
        ),
        "steps": [
            "Pilih model atau pipeline yang akan digunakan.",
            "Masukkan satu data baru atau unggah data batch.",
            "Periksa hasil prediksi dan probabilitas jika tersedia.",
            "Tinjau feature importance atau penjelasan model.",
            "Unduh hasil dan rangkum insight berdasarkan hasil aktual.",
        ],
    },
}

_PAGE_ALIASES = (
    ("module_1", ("dataset management", "module 01", "modul 01", "module 1", "modul 1")),
    ("module_2", ("data understanding", "module 02", "modul 02", "module 2", "modul 2")),
    ("module_3", ("data preprocessing", "module 03", "modul 03", "module 3", "modul 3")),
    ("module_4", ("exploratory data", "eda", "module 04", "modul 04", "module 4", "modul 4")),
    ("module_5", ("data splitting", "feature selection", "module 05", "modul 05", "module 5", "modul 5")),
    ("module_6", ("modeling", "hyperparameter", "module 06", "modul 06", "module 6", "modul 6")),
    ("module_7", ("model evaluation", "evaluation", "module 07", "modul 07", "module 7", "modul 7")),
    ("module_8", ("prediction", "insights", "module 08", "modul 08", "module 8", "modul 8")),
)


def _resolve_page(page_name):
    """Map the active navigation label to a guide section."""
    label = str(page_name or "").strip().lower()

    if "overview" in label or not label:
        return "overview"

    for guide_key, aliases in _PAGE_ALIASES:
        if any(alias in label for alias in aliases):
            return guide_key

    # Fallback for labels such as "01. Dataset Management".
    for number in range(1, 9):
        if label.startswith(f"{number:02d}") or label.startswith(f"{number}."):
            return f"module_{number}"

    return "overview"


def _robot_markup(size="large", pose="idle"):
    """Pure HTML/CSS robot mascot; no external image or JavaScript required."""
    size_class = "ai-robot-small" if size == "small" else "ai-robot-large"
    pose_class = f"ai-pose-{pose}"
    return f"""
        <div class="ai-robot {size_class} {pose_class}" aria-label="Animated AI robot guide">
            <div class="ai-robot-shadow"></div>
            <div class="ai-robot-antenna"><i></i></div>
            <div class="ai-robot-head">
                <div class="ai-robot-ear left"></div>
                <div class="ai-robot-ear right"></div>
                <div class="ai-robot-face">
                    <i class="ai-robot-eye left"></i>
                    <i class="ai-robot-eye right"></i>
                    <span class="ai-robot-mouth"></span>
                </div>
            </div>
            <div class="ai-robot-neck"></div>
            <div class="ai-robot-body">
                <div class="ai-robot-chest"><i></i></div>
                <div class="ai-robot-arm left"><i></i></div>
                <div class="ai-robot-arm right"><i></i></div>
            </div>
            <div class="ai-robot-leg left"></div>
            <div class="ai-robot-leg right"></div>
            <div class="ai-robot-foot left"></div>
            <div class="ai-robot-foot right"></div>
            <span class="ai-robot-spark s1">✦</span>
            <span class="ai-robot-spark s2">✧</span>
        </div>
    """


def _inject_styles():
    st.markdown(
        """
        <style>
        .st-key-ai_guide_widget {
            position: fixed !important;
            right: 22px !important;
            bottom: 20px !important;
            z-index: 99990 !important;
            width: min(350px, calc(100vw - 28px)) !important;
            background: transparent !important;
            pointer-events: none;
        }
        .st-key-ai_guide_widget > div,
        .st-key-ai_guide_widget [data-testid="stVerticalBlock"] {
            gap: .45rem;
        }
        .st-key-ai_guide_widget .stButton,
        .st-key-ai_guide_widget .stLinkButton,
        .st-key-ai_guide_widget .ai-guide-panel,
        .st-key-ai_guide_widget .ai-guide-closed {
            pointer-events: auto;
        }
        .st-key-ai_guide_widget .stButton > button,
        .st-key-ai_guide_widget .stLinkButton > a {
            border: 1px solid rgba(212,175,55,.48) !important;
            border-radius: 12px !important;
            background: linear-gradient(145deg, #19191D, #101013) !important;
            color: #F4F1EA !important;
            min-height: 42px;
            box-shadow: 0 8px 28px rgba(0,0,0,.35);
            transition: border-color .2s ease, transform .2s ease, box-shadow .2s ease;
        }
        .st-key-ai_guide_widget .stButton > button:hover,
        .st-key-ai_guide_widget .stLinkButton > a:hover {
            border-color: #D4AF37 !important;
            color: #F0DFA8 !important;
            transform: translateY(-1px);
            box-shadow: 0 10px 30px rgba(212,175,55,.16);
        }
        .ai-guide-panel {
            padding: 14px;
            border: 1px solid rgba(212,175,55,.42);
            border-radius: 18px;
            background:
                radial-gradient(circle at 12% 0%, rgba(212,175,55,.13), transparent 42%),
                linear-gradient(155deg, #1B1B20 0%, #101013 100%);
            box-shadow: 0 18px 55px rgba(0,0,0,.50);
            color: #F4F1EA;
            animation: aiPanelIn .28s ease both;
            max-height: min(72vh, 650px);
            overflow-y: auto;
        }
        .ai-guide-top {
            display: flex;
            align-items: center;
            gap: 12px;
            min-height: 112px;
            margin: -4px 0 8px;
        }
        .ai-guide-copy { flex: 1; min-width: 0; }
        .ai-guide-brand {
            color: #D4AF37;
            font-size: 10px;
            font-weight: 800;
            letter-spacing: .16em;
        }
        .ai-guide-status {
            color: #A8A49A;
            font-size: 11px;
            margin-top: 4px;
        }
        .ai-guide-title {
            color: #F4F1EA;
            font-size: 15px;
            font-weight: 750;
            line-height: 1.35;
            margin: 7px 0;
        }
        .ai-guide-message {
            color: #C7C2B6;
            font-size: 12px;
            line-height: 1.55;
            margin-bottom: 10px;
        }
        .ai-guide-hint {
            color: #D4AF37;
            font-size: 10px;
            letter-spacing: .08em;
            font-weight: 700;
            margin: 4px 0 8px;
        }
        .ai-guide-closed {
            display: flex;
            align-items: end;
            justify-content: flex-end;
            gap: 10px;
            min-height: 132px;
            padding: 4px 6px 0;
        }
        .ai-guide-bubble {
            align-self: center;
            max-width: 205px;
            padding: 10px 12px;
            border: 1px solid rgba(212,175,55,.40);
            border-radius: 14px 14px 4px 14px;
            background: rgba(17,17,20,.96);
            color: #E9E4D8;
            font-size: 11px;
            line-height: 1.45;
            box-shadow: 0 8px 24px rgba(0,0,0,.28);
            animation: aiBubbleIn .35s ease both;
        }
        .ai-guide-bubble strong { color: #D4AF37; }
        .ai-guide-step {
            display: flex;
            gap: 9px;
            margin: 8px 0;
            color: #D0CCC2;
            font-size: 12px;
            line-height: 1.45;
        }
        .ai-guide-step-number {
            flex: 0 0 24px;
            color: #D4AF37;
            font-size: 10px;
            font-weight: 800;
            padding-top: 1px;
        }

        /* Robot mascot: white ceramic shell, dark visor, navy joints, gold details. */
        .ai-robot {
            --robot-scale: 1;
            position: relative;
            flex: 0 0 auto;
            width: calc(112px * var(--robot-scale));
            height: calc(126px * var(--robot-scale));
            transform-origin: 50% 90%;
            animation: aiRobotFloat 3.2s ease-in-out infinite;
            filter: drop-shadow(0 8px 13px rgba(0,0,0,.28));
        }
        .ai-robot-small { --robot-scale: .78; margin: 0 2px -4px 0; }
        .ai-robot-large { --robot-scale: .88; margin: -3px 0 -7px 0; }
        .ai-robot-shadow {
            position: absolute;
            left: 22%; bottom: 1%;
            width: 56%; height: 9%;
            border-radius: 50%;
            background: rgba(0,0,0,.42);
            filter: blur(5px);
            animation: aiShadow 3.2s ease-in-out infinite;
        }
        .ai-robot-antenna {
            position: absolute;
            top: 0; left: 49%;
            width: 3px; height: 15px;
            border-radius: 3px;
            background: linear-gradient(#E8D5A3, #A88421);
            z-index: 2;
        }
        .ai-robot-antenna i {
            position: absolute; width: 9px; height: 9px;
            left: -3px; top: -5px; border-radius: 50%;
            background: #F0DFA8;
            box-shadow: 0 0 8px #D4AF37, 0 0 17px rgba(212,175,55,.7);
            animation: aiAntennaPulse 1.8s ease-in-out infinite;
        }
        .ai-robot-head {
            position: absolute;
            z-index: 3;
            left: 18%; top: 10%;
            width: 64%; height: 43%;
            border-radius: 35% 35% 31% 31%;
            background: linear-gradient(145deg, #FFFFFF 0%, #E8E8E3 42%, #9C9D9F 100%);
            border: 1px solid rgba(255,255,255,.8);
            box-shadow: inset -5px -6px 9px rgba(20,24,34,.18),
                        inset 3px 3px 6px rgba(255,255,255,.95),
                        0 3px 8px rgba(0,0,0,.22);
        }
        .ai-robot-face {
            position: absolute;
            left: 9%; top: 24%;
            width: 82%; height: 57%;
            border-radius: 29% 29% 35% 35%;
            background: linear-gradient(160deg, #202733, #090D15 70%);
            border: 1px solid rgba(212,175,55,.7);
            box-shadow: inset 0 0 10px rgba(54,104,150,.24), 0 0 8px rgba(212,175,55,.13);
        }
        .ai-robot-eye {
            position: absolute;
            top: 35%;
            width: 7px; height: 9px;
            border-radius: 50%;
            background: #E8D5A3;
            box-shadow: 0 0 7px #D4AF37, 0 0 12px rgba(212,175,55,.75);
            animation: aiBlink 4.8s infinite;
        }
        .ai-robot-eye.left { left: 25%; }
        .ai-robot-eye.right { right: 25%; }
        .ai-robot-mouth {
            position: absolute;
            left: 42%; bottom: 19%;
            width: 16%; height: 2px;
            border-radius: 4px;
            background: #D4AF37;
            box-shadow: 0 0 5px rgba(212,175,55,.7);
        }
        .ai-robot-ear {
            position: absolute;
            top: 42%; width: 9px; height: 17px;
            border-radius: 5px;
            background: linear-gradient(90deg, #A88421, #F0DFA8);
            border: 1px solid #E8D5A3;
        }
        .ai-robot-ear.left { left: -7px; }
        .ai-robot-ear.right { right: -7px; }
        .ai-robot-neck {
            position: absolute;
            z-index: 2; top: 51%; left: 44%;
            width: 12%; height: 9%;
            background: linear-gradient(90deg, #555963, #D6D6D1, #555963);
            border-radius: 3px;
        }
        .ai-robot-body {
            position: absolute;
            z-index: 2;
            left: 27%; top: 57%;
            width: 46%; height: 29%;
            border-radius: 27% 27% 23% 23%;
            background: linear-gradient(145deg, #FFFFFF 0%, #D9DAD7 45%, #777C83 100%);
            border: 1px solid rgba(255,255,255,.65);
            box-shadow: inset -4px -5px 7px rgba(12,16,24,.2),
                        inset 3px 2px 5px rgba(255,255,255,.9);
        }
        .ai-robot-chest {
            position: absolute; left: 36%; top: 24%;
            width: 28%; height: 39%;
            display: grid; place-items: center;
            border-radius: 7px;
            background: linear-gradient(145deg, #252A33, #0D1119);
            border: 1px solid rgba(212,175,55,.7);
            box-shadow: 0 0 9px rgba(212,175,55,.17);
        }
        .ai-robot-chest i {
            width: 7px; height: 7px; border-radius: 50%;
            background: #E8D5A3;
            box-shadow: 0 0 8px #D4AF37, 0 0 13px rgba(212,175,55,.7);
            animation: aiCorePulse 1.7s ease-in-out infinite;
        }
        .ai-robot-arm {
            position: absolute; top: 12%;
            width: 15%; height: 69%;
            border-radius: 10px;
            background: linear-gradient(90deg, #777C83, #F7F7F1, #B4B6B6);
            border: 1px solid rgba(255,255,255,.7);
            transform-origin: 50% 12%;
        }
        .ai-robot-arm.left { left: -16%; transform: rotate(15deg); }
        .ai-robot-arm.right { right: -16%; transform: rotate(-15deg); }
        .ai-robot-arm i {
            position: absolute; bottom: -7px; left: -3px;
            width: 17px; height: 13px;
            border-radius: 45% 45% 55% 55%;
            background: linear-gradient(145deg, #F8F8F3, #A7AAAC);
            border: 1px solid rgba(255,255,255,.7);
        }
        .ai-robot-leg {
            position: absolute; z-index: 1; top: 82%;
            width: 13%; height: 12%;
            border-radius: 4px 4px 7px 7px;
            background: linear-gradient(90deg, #666C75, #E8E8E3, #777C83);
        }
        .ai-robot-leg.left { left: 36%; }
        .ai-robot-leg.right { right: 36%; }
        .ai-robot-foot {
            position: absolute; z-index: 2; top: 90%;
            width: 22%; height: 8%;
            border-radius: 7px 7px 5px 5px;
            background: linear-gradient(145deg, #343A45, #10141C);
            border-bottom: 2px solid #D4AF37;
        }
        .ai-robot-foot.left { left: 29%; }
        .ai-robot-foot.right { right: 29%; }
        .ai-robot-spark {
            position: absolute; color: #E8D5A3;
            text-shadow: 0 0 9px rgba(212,175,55,.8);
            animation: aiSparkle 2.4s ease-in-out infinite;
        }
        .ai-robot-spark.s1 { top: 27%; right: 0; font-size: 14px; }
        .ai-robot-spark.s2 { top: 57%; left: 0; font-size: 11px; animation-delay: .8s; }

        .ai-pose-wave .ai-robot-arm.right {
            animation: aiWave .72s ease-in-out 3;
        }
        .ai-pose-guide .ai-robot-arm.right {
            transform: rotate(-58deg);
            animation: aiPoint 1.2s ease-in-out infinite alternate;
        }
        .ai-pose-celebrate .ai-robot-arm {
            animation: aiCelebrate .9s ease-in-out infinite alternate;
        }
        @keyframes aiRobotFloat {
            0%,100% { transform: translateY(0) rotate(0); }
            50% { transform: translateY(-5px) rotate(-1deg); }
        }
        @keyframes aiShadow {
            0%,100% { transform: scale(1); opacity: .65; }
            50% { transform: scale(.82); opacity: .4; }
        }
        @keyframes aiAntennaPulse {
            0%,100% { opacity: .65; transform: scale(.85); }
            50% { opacity: 1; transform: scale(1.2); }
        }
        @keyframes aiBlink {
            0%, 43%, 47%, 100% { transform: scaleY(1); }
            45% { transform: scaleY(.12); }
        }
        @keyframes aiCorePulse {
            0%,100% { transform: scale(.8); opacity: .65; }
            50% { transform: scale(1.25); opacity: 1; }
        }
        @keyframes aiWave {
            0%,100% { transform: rotate(-15deg); }
            25%,75% { transform: rotate(-105deg); }
            50% { transform: rotate(-78deg); }
        }
        @keyframes aiPoint {
            from { transform: rotate(-45deg); }
            to { transform: rotate(-68deg); }
        }
        @keyframes aiCelebrate {
            from { transform: rotate(-55deg); }
            to { transform: rotate(-105deg); }
        }
        @keyframes aiSparkle {
            0%,100% { opacity: .25; transform: scale(.7) rotate(0); }
            50% { opacity: 1; transform: scale(1.2) rotate(25deg); }
        }
        @keyframes aiPanelIn {
            from { opacity: 0; transform: translateY(12px) scale(.98); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }
        @keyframes aiBubbleIn {
            from { opacity: 0; transform: translateY(6px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @media (max-width: 640px) {
            .st-key-ai_guide_widget {
                right: 10px !important;
                bottom: 10px !important;
                width: min(320px, calc(100vw - 20px)) !important;
            }
        }
        @media (prefers-reduced-motion: reduce) {
            .ai-robot, .ai-robot *, .ai-guide-bubble {
                animation: none !important;
                transition: none !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render(page_name):
    """
    Render the floating, animated AI companion for the active dashboard page.
    Call only from the authenticated dashboard flow, after the page renderer.
    """
    page_key = _resolve_page(page_name)
    guide = _GUIDE_CONTENT[page_key]

    if "ai_guide_open" not in st.session_state:
        st.session_state.ai_guide_open = False
    if "ai_guide_workflow" not in st.session_state:
        st.session_state.ai_guide_workflow = False
    if "ai_guide_last_page" not in st.session_state:
        st.session_state.ai_guide_last_page = page_key
    if "ai_guide_pose" not in st.session_state:
        st.session_state.ai_guide_pose = "wave"

    # A page change triggers a short greeting pose and a page-specific bubble.
    if st.session_state.ai_guide_last_page != page_key:
        st.session_state.ai_guide_last_page = page_key
        st.session_state.ai_guide_pose = "wave"
    elif st.session_state.ai_guide_open and st.session_state.ai_guide_workflow:
        st.session_state.ai_guide_pose = "guide"
    else:
        st.session_state.ai_guide_pose = "idle"

    pose = st.session_state.ai_guide_pose
    _inject_styles()

    with st.container(key="ai_guide_widget"):
        if not st.session_state.ai_guide_open:
            bubble = (
                f"<strong>{html.escape(str(page_name))}</strong><br>"
                f"{html.escape(guide['message'])}"
            )
            st.markdown(
                f'<div class="ai-guide-closed">'
                f'<div class="ai-guide-bubble">{bubble}</div>'
                f'{_robot_markup("small", pose)}</div>',
                unsafe_allow_html=True,
            )
            if st.button(
                "💬  Bicara dengan AI Guide",
                key="ai_guide_toggle_open",
                use_container_width=True,
            ):
                st.session_state.ai_guide_open = True
                st.session_state.ai_guide_workflow = False
                st.session_state.ai_guide_pose = "wave"
                st.rerun()
        else:
            safe_title = html.escape(guide["title"])
            safe_message = html.escape(guide["message"])
            st.markdown(
                f"""
                <div class="ai-guide-panel">
                    <div class="ai-guide-top">
                        {_robot_markup("large", pose)}
                        <div class="ai-guide-copy">
                            <div class="ai-guide-brand">YOUR AI COMPANION</div>
                            <div class="ai-guide-status">● ONLINE · {html.escape(str(page_name))}</div>
                            <div class="ai-guide-title">{safe_title}</div>
                            <div class="ai-guide-message">{safe_message}</div>
                        </div>
                    </div>
                    <div class="ai-guide-hint">LET'S EXPLORE THIS PAGE TOGETHER</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                "🧭  Guide My Workflow",
                key="ai_guide_workflow_toggle",
                use_container_width=True,
            ):
                st.session_state.ai_guide_workflow = not st.session_state.ai_guide_workflow
                st.session_state.ai_guide_pose = (
                    "guide" if st.session_state.ai_guide_workflow else "idle"
                )
                st.rerun()

            if st.session_state.ai_guide_workflow:
                for index, step in enumerate(guide["steps"], start=1):
                    st.markdown(
                        f'<div class="ai-guide-step">'
                        f'<span class="ai-guide-step-number">{index:02d}</span>'
                        f'<span>{html.escape(step)}</span></div>',
                        unsafe_allow_html=True,
                    )

            st.link_button(
                "Ask ChatGPT ↗",
                "https://chatgpt.com/",
                use_container_width=True,
            )

            if st.button(
                "Tutup",
                key="ai_guide_toggle_close",
                use_container_width=True,
            ):
                st.session_state.ai_guide_open = False
                st.session_state.ai_guide_workflow = False
                st.session_state.ai_guide_pose = "idle"
                st.rerun()
