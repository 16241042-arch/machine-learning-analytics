import html
import hashlib
import math
import random
import secrets

from supabase import create_client
from urllib.parse import quote


import streamlit as st
from modules import ai_guide
from modules.state import init_state, clear_dataset 


# =========================================================
# 1. KONFIGURASI APLIKASI
# =========================================================


st.set_page_config(
    page_title="Data Mining | Analytics Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


PBKDF2_ITERATIONS = 310_000


# =========================================================
# 2. DATABASE DAN AUTENTIKASI (SUPABASE)
# =========================================================


@st.cache_resource
def get_supabase_client():
    """Membuat koneksi Supabase menggunakan Secrets di Streamlit."""
    url = st.secrets.get("SUPABASE_URL", "")
    secret_key = st.secrets.get("SUPABASE_SECRET_KEY", "")

    if not url or not secret_key:
        raise RuntimeError(
            "Konfigurasi Supabase belum lengkap. Periksa SUPABASE_URL "
            "dan SUPABASE_SECRET_KEY pada Secrets."
        )

    return create_client(url, secret_key)


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        PBKDF2_ITERATIONS,
    ).hex()


def register_user(username, password):
    username = username.strip()

    if not username or not password:
        return False, "Username dan password wajib diisi."
    if len(username) < 3:
        return False, "Username minimal 3 karakter."
    if len(username) > 30:
        return False, "Username maksimal 30 karakter."

    salt = secrets.token_bytes(16).hex()
    password_hash = hash_password(password, salt)

    try:
        get_supabase_client().table("dashboard_users").insert(
            {
                "username": username,
                "salt": salt,
                "password_hash": password_hash,
            }
        ).execute()
        return True, "Akun berhasil dibuat! Silakan masuk."
    except Exception as exc:
        error_code = getattr(exc, "code", None)
        error_text = str(exc)
        if error_code == "23505" or "23505" in error_text or "duplicate key" in error_text.lower():
            return False, "Username sudah digunakan."
        return False, (
            "Pendaftaran belum berhasil karena koneksi database bermasalah. "
            "Periksa konfigurasi Supabase lalu coba lagi."
        )


def login_user(username, password):
    username = username.strip()

    response = (
        get_supabase_client()
        .table("dashboard_users")
        .select("salt, password_hash")
        .eq("username", username)
        .limit(1)
        .execute()
    )
    users = response.data or []

    if not users:
        return False

    user = users[0]
    entered_hash = hash_password(password, user["salt"])
    return secrets.compare_digest(entered_hash, user["password_hash"])


# =========================================================
# 3. SESSION STATE
# =========================================================


DEFAULT_STATE = {
    "logged_in": False,
    "username": "",
    "active_page": "Overview",
}

for _key, _value in DEFAULT_STATE.items():
    if _key not in st.session_state:
        st.session_state[_key] = _value


# =========================================================
# 4. HELPER
# =========================================================


def render_html(content):
    st.html(content)


def svg_uri(svg):
    """Ubah SVG menjadi url(data:...) untuk CSS background-image."""
    svg = " ".join(svg.split())
    return 'url("data:image/svg+xml;utf8,' + quote(svg, safe="") + '")'


# =========================================================
# 5. ASET SVG (dipakai lewat CSS)
# =========================================================


SVG_USER = """
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none'
stroke='#6F7F9E' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'>
<circle cx='12' cy='8' r='4'/><path d='M4 21c0-4 4-6 8-6s8 2 8 6'/></svg>
"""

SVG_LOCK = """
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none'
stroke='#6F7F9E' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'>
<rect x='4' y='10' width='16' height='11' rx='2.5'/><path d='M8 10V7a4 4 0 0 1 8 0v3'/></svg>
"""

SVG_SHIELD = """
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'>
<path d='M12 2l8 3v6c0 5-3.4 9.4-8 11-4.6-1.6-8-6-8-11V5l8-3z' fill='#2F7CF2'/>
<path d='M8.5 12l2.5 2.5 4.5-5' stroke='white' stroke-width='2' fill='none'
stroke-linecap='round' stroke-linejoin='round'/></svg>
"""

SVG_TERMINAL = """
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none'
stroke='white' stroke-width='2.3' stroke-linecap='round' stroke-linejoin='round'>
<path d='M5 8l5 4-5 4'/><path d='M13 17h6'/></svg>
"""

SVG_BARS = """
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 16'>
<rect x='0' y='8' width='5' height='8' rx='1.2' fill='#3F9BFF'/>
<rect x='7.5' y='4' width='5' height='12' rx='1.2' fill='#3F9BFF'/>
<rect x='15' y='0' width='5' height='16' rx='1.2' fill='#3F9BFF'/></svg>
"""

SVG_SPARK = """
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'>
<path d='M12 1l2.4 8.6L23 12l-8.6 2.4L12 23l-2.4-8.6L1 12l8.6-2.4z' fill='#4AA3FF'/></svg>
"""

SVG_DIAMOND = """
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none'
stroke='#4AA3FF' stroke-width='2.6' stroke-linejoin='round'>
<path d='M12 2l10 10-10 10L2 12z'/></svg>
"""

SVG_BG = """
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 800' preserveAspectRatio='none'>
<defs>
<linearGradient id='t' x1='0' y1='0' x2='1' y2='1'>
<stop offset='0' stop-color='#5AA8FF' stop-opacity='.24'/>
<stop offset='1' stop-color='#5AA8FF' stop-opacity='.03'/></linearGradient>
<linearGradient id='b' x1='0' y1='0' x2='0' y2='1'>
<stop offset='0' stop-color='#2F8CFF' stop-opacity='.55'/>
<stop offset='1' stop-color='#1B63E6' stop-opacity='.10'/></linearGradient>
<radialGradient id='g' cx='.8' cy='1' r='.65'>
<stop offset='0' stop-color='#3FA0FF' stop-opacity='.55'/>
<stop offset='1' stop-color='#3FA0FF' stop-opacity='0'/></radialGradient>
</defs>
<rect width='1000' height='800' fill='url(#g)'/>
<path d='M530 0 C610 135 790 232 1000 262 L1000 0 Z' fill='url(#t)'
stroke='#7FBFFF' stroke-opacity='.6' stroke-width='1.5' vector-effect='non-scaling-stroke'/>
<path d='M690 0 C760 95 870 160 1000 182' fill='none'
stroke='#7FBFFF' stroke-opacity='.25' stroke-width='1' vector-effect='non-scaling-stroke'/>
<path d='M360 800 C480 690 640 628 790 640 C880 647 950 682 1000 716 L1000 800 Z'
fill='url(#b)' stroke='#7FD3FF' stroke-opacity='.85' stroke-width='2'
vector-effect='non-scaling-stroke'/>
<path d='M470 800 C600 705 760 668 900 690 C945 698 975 710 1000 724' fill='none'
stroke='#FFFFFF' stroke-opacity='.25' stroke-width='1' vector-effect='non-scaling-stroke'/>
</svg>
"""

SVG_ART = """
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 380 380'>
<defs>
<linearGradient id='f' x1='0' y1='0' x2='0' y2='1'>
<stop offset='0' stop-color='#6DB8FF' stop-opacity='.95'/>
<stop offset='1' stop-color='#1555E0' stop-opacity='.65'/></linearGradient>
<linearGradient id='s' x1='0' y1='0' x2='0' y2='1'>
<stop offset='0' stop-color='#1D6DEB' stop-opacity='.95'/>
<stop offset='1' stop-color='#0A3CB5' stop-opacity='.85'/></linearGradient>
<linearGradient id='r' x1='0' y1='1' x2='1' y2='0'>
<stop offset='0' stop-color='#2F8CFF'/>
<stop offset='1' stop-color='#C8F6FF'/></linearGradient>
<filter id='b' x='-30%' y='-30%' width='160%' height='160%'>
<feGaussianBlur stdDeviation='5'/></filter>
</defs>

<ellipse cx='190' cy='312' rx='185' ry='24' fill='#3C96FF' fill-opacity='.35' filter='url(#b)'/>

<g transform='rotate(-28 190 270)'>
<path d='M15 270 A175 45 0 0 1 365 270' fill='none' stroke='url(#r)'
stroke-width='3' stroke-opacity='.5'/></g>

<polygon points='40,300 96,300 96,215 40,215' fill='url(#f)' stroke='#BEE6FF' stroke-opacity='.7'/>
<polygon points='96,300 116,290 116,205 96,215' fill='url(#s)' stroke='#BEE6FF' stroke-opacity='.5'/>
<polygon points='40,215 96,215 116,205 60,205' fill='#A5D8FF' stroke='#FFFFFF' stroke-opacity='.7'/>

<polygon points='146,300 202,300 202,160 146,160' fill='url(#f)' stroke='#BEE6FF' stroke-opacity='.7'/>
<polygon points='202,300 222,290 222,150 202,160' fill='url(#s)' stroke='#BEE6FF' stroke-opacity='.5'/>
<polygon points='146,160 202,160 222,150 166,150' fill='#A5D8FF' stroke='#FFFFFF' stroke-opacity='.7'/>

<polygon points='252,300 308,300 308,80 252,80' fill='url(#f)' stroke='#BEE6FF' stroke-opacity='.7'/>
<polygon points='308,300 328,290 328,70 308,80' fill='url(#s)' stroke='#BEE6FF' stroke-opacity='.5'/>
<polygon points='252,80 308,80 328,70 272,70' fill='#C2E6FF' stroke='#FFFFFF' stroke-opacity='.8'/>

<g transform='rotate(-28 190 270)'>
<path d='M15 270 A175 45 0 0 0 365 270' fill='none' stroke='#4FB0FF'
stroke-width='8' stroke-opacity='.7' filter='url(#b)'/>
<path d='M15 270 A175 45 0 0 0 365 270' fill='none' stroke='url(#r)'
stroke-width='3.5' stroke-linecap='round'/></g>
</svg>
"""


# ---------------------------------------------------------
# ASET SVG BARU: efek background panel kanan (beranimasi)
# ---------------------------------------------------------


def build_net_svg():
    """Jaringan node + garis yang berdenyut pelan (animasi ada di dalam SVG)."""
    rnd = random.Random(11)
    pts = [(rnd.uniform(40, 960), rnd.uniform(40, 760)) for _ in range(28)]
    lines, dots = [], []

    for i, (x1, y1) in enumerate(pts):
        for x2, y2 in pts[i + 1:]:
            d = math.hypot(x1 - x2, y1 - y2)
            if d < 230:
                op = 0.38 * (1 - d / 230)
                lines.append(
                    f"<line x1='{x1:.0f}' y1='{y1:.0f}' x2='{x2:.0f}' y2='{y2:.0f}' "
                    f"stroke='#7FC4FF' stroke-opacity='{op:.2f}' stroke-width='1'/>"
                )

    for x, y in pts:
        r = rnd.choice([2.2, 3, 3.8])
        delay = rnd.uniform(0, 5)
        dots.append(
            f"<circle class='n' cx='{x:.0f}' cy='{y:.0f}' r='{r}' fill='#BFE6FF' "
            f"style='animation-delay:-{delay:.1f}s'/>"
        )

    style = (
        "<style>.n{animation:p 4s ease-in-out infinite}"
        "@keyframes p{0%,100%{opacity:.25}50%{opacity:1}}</style>"
    )
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 800'>"
        + style + "".join(lines) + "".join(dots) + "</svg>"
    )


FX_CHART_PATH = (
    "M0 250 C80 240 120 200 180 210 S290 150 350 160 "
    "S470 90 540 110 S680 40 800 20"
)

SVG_FX_CHART = f"""
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 800 300' preserveAspectRatio='none'>
<defs>
<linearGradient id='a' x1='0' y1='0' x2='0' y2='1'>
<stop offset='0' stop-color='#4FD6F2' stop-opacity='.28'/>
<stop offset='1' stop-color='#4FD6F2' stop-opacity='0'/></linearGradient>
<linearGradient id='l' x1='0' y1='0' x2='1' y2='0'>
<stop offset='0' stop-color='#2F8CFF' stop-opacity='.1'/>
<stop offset='.5' stop-color='#5BC8FF'/>
<stop offset='1' stop-color='#C8F6FF'/></linearGradient>
<filter id='g' x='-10%' y='-50%' width='120%' height='200%'>
<feGaussianBlur stdDeviation='5'/></filter>
</defs>
<style>
.d{{stroke-dasharray:1;animation:dr 7s ease-in-out infinite}}
@keyframes dr{{0%{{stroke-dashoffset:1;opacity:1}}55%{{stroke-dashoffset:0;opacity:1}}
85%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}
.f{{animation:fa 7s ease-in-out infinite}}
@keyframes fa{{0%{{opacity:0}}55%{{opacity:1}}85%{{opacity:1}}100%{{opacity:0}}}}
</style>
<g stroke='#7FBFFF' stroke-opacity='.10'>
<line x1='0' y1='75' x2='800' y2='75'/><line x1='0' y1='150' x2='800' y2='150'/>
<line x1='0' y1='225' x2='800' y2='225'/></g>
<path class='f' d='{FX_CHART_PATH} L800 300 L0 300 Z' fill='url(#a)'/>
<path class='d' pathLength='1' d='{FX_CHART_PATH}' fill='none' stroke='#4FD6F2'
stroke-width='9' filter='url(#g)' opacity='.8'/>
<path class='d' pathLength='1' d='{FX_CHART_PATH}' fill='none' stroke='url(#l)'
stroke-width='2.6' stroke-linecap='round'/>
<circle r='6' fill='#FFFFFF'>
<animateMotion dur='7s' repeatCount='indefinite' calcMode='linear'
keyPoints='0;1;1' keyTimes='0;.55;1' path='{FX_CHART_PATH}'/>
</circle>
</svg>
"""


# =========================================================
# 6. CSS GLOBAL
# =========================================================


CSS = """
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --card-h: clamp(620px, calc(100vh - 5rem), 800px);
}

/* ---------- FONT: paksa Inter di semua elemen (kecuali ikon) ---------- */
html, body, .stApp,
.stApp *:not([data-testid="stIconMaterial"]):not([class*="material"]) {
    font-family: 'Inter', sans-serif !important;
}

/* ---------- BACKGROUND HALAMAN ---------- */
.stApp {
    background:
        radial-gradient(900px 560px at 0% 0%, rgba(12,72,200,.60), transparent 62%),
        radial-gradient(1000px 700px at 100% 100%, #0E66FF 0%, transparent 62%),
        linear-gradient(135deg, #021440 0%, #04256B 50%, #0652D4 100%);
    background-attachment: fixed;
    color: #F7FAFF;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stToolbar"],
[data-testid="stDeployButton"],
[data-testid="stDecoration"],
#MainMenu,
footer {
    display: none !important;
    visibility: hidden;
}

.main .block-container,
[data-testid="stMainBlockContainer"] {
    max-width: 1450px;
    padding: 2.2rem 2.4rem 2rem;
}

/* Halaman login: margin disamakan dengan referensi */
.block-container:has(.st-key-landing),
[data-testid="stMainBlockContainer"]:has(.st-key-landing) {
    max-width: 1500px !important;
    padding: 2.5rem 3.5rem 2.5rem !important;
}


/* =====================================================
   CARD KIRI (LOGIN)
===================================================== */

.st-key-auth_card {
    box-sizing: border-box;
    height: var(--card-h) !important;
    min-height: var(--card-h) !important;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 1rem !important;
    padding: clamp(26px, 4.2vh, 40px) clamp(26px, 3vw, 44px);
    background: #FFFFFF;
    color: #0F1F46;
    border-radius: 30px;
    box-shadow: 0 30px 80px rgba(1,10,45,.35);
    overflow-x: hidden;
    overflow-y: auto;
    scrollbar-width: none;
}

.st-key-auth_card::-webkit-scrollbar { display: none; }
.st-key-auth_card > * { flex-shrink: 0; }

.lg-brand {
    display: flex;
    align-items: center;
    gap: 16px;
}

.lg-icon {
    width: 60px;
    height: 60px;
    flex: none;
    border-radius: 18px;
    background:
        __SVG_TERMINAL__ center / 30px 30px no-repeat,
        linear-gradient(145deg, #3A8DFF, #0B3CB0);
    box-shadow: 0 10px 22px rgba(20,80,210,.32),
                inset 0 1px 0 rgba(255,255,255,.35);
}

.lg-name {
    color: #0A2E8F;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: .4px;
    line-height: 1.1;
}

.lg-sub {
    color: #66769A;
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 2.6px;
    margin-top: 7px;
}

.auth-eyebrow {
    color: #5B6B8C;
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 2.6px;
}

.auth-title {
    color: #07122E;
    font-size: clamp(34px, 3.2vw, 44px);
    line-height: 1.1;
    font-weight: 800;
    letter-spacing: -0.025em;
    margin: 8px 0 10px;
}

.auth-desc {
    color: #44547A;
    font-size: 13.5px;
    line-height: 1.5;
}

/* ---------- TAB ---------- */
.st-key-auth_card [role="tablist"] {
    gap: 30px;
}

.st-key-auth_card [role="tab"] {
    position: relative;
    padding-left: 0 !important;
    padding-right: 0 !important;
    background: transparent !important;
    color: #0F1F46 !important;
}

.st-key-auth_card [role="tab"] *,
.st-key-auth_card [role="tab"] p {
    color: #0F1F46 !important;
    font-weight: 700 !important;
    font-size: 13.5px !important;
    letter-spacing: .4px;
}

.st-key-auth_card [role="tab"][aria-selected="true"],
.st-key-auth_card [role="tab"][aria-selected="true"] *,
.st-key-auth_card [role="tab"][aria-selected="true"] p {
    color: #1F6BFF !important;
}

.st-key-auth_card [role="tab"][aria-selected="true"]::after {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 3px;
    border-radius: 2px;
    background: #1F6BFF;
    z-index: 3;
}

.st-key-auth_card [data-baseweb="tab-highlight"] {
    background: transparent !important;
}

.st-key-auth_card [data-baseweb="tab-border"] {
    background: #E3E8F1 !important;
}

.st-key-auth_card [role="tabpanel"] {
    padding-top: 1.1rem;
}

/* ---------- FORM & INPUT ---------- */
.st-key-auth_card [data-testid="stForm"] {
    border: 0;
    padding: 0;
}

.st-key-auth_card [data-testid="stForm"] [data-testid="stVerticalBlock"] {
    gap: .85rem;
}

.st-key-auth_card [data-testid="stWidgetLabel"] p {
    color: #0F1F46 !important;
    font-size: 13.5px !important;
    font-weight: 700 !important;
}

.st-key-auth_card [data-baseweb="input"],
.st-key-auth_card [data-baseweb="base-input"] {
    background: #F4F6FA !important;
    border-radius: 11px !important;
}

.st-key-auth_card [data-baseweb="input"] {
    border: 1px solid #DEE4EF !important;
    min-height: 48px;
}

.st-key-auth_card [data-baseweb="input"]:focus-within {
    border-color: #3D7FF0 !important;
    box-shadow: 0 0 0 3px rgba(61,127,240,.15) !important;
}

.st-key-auth_card input {
    background-color: transparent !important;
    color: #0F1F46 !important;
    min-height: 46px;
    font-size: 13.5px;
    background-repeat: no-repeat !important;
    background-position: 15px center !important;
    background-size: 19px 19px !important;
    padding-left: 46px !important;
}

.st-key-auth_card input::placeholder {
    color: #8794AE !important;
    opacity: 1;
}

.st-key-auth_card [data-baseweb="input"] button {
    background: transparent !important;
    color: #44547A !important;
}

.st-key-login_username input,
.st-key-register_username input {
    background-image: __SVG_USER__ !important;
}

.st-key-login_password input,
.st-key-register_password input,
.st-key-register_confirm input {
    background-image: __SVG_LOCK__ !important;
}

/* ---------- TOMBOL ---------- */
.st-key-auth_card [data-testid="stFormSubmitButton"] button {
    min-height: 54px;
    border-radius: 11px;
    border: 0;
    background: linear-gradient(90deg, #0B3AA8 0%, #1F6BFF 62%, #2F8BFF 100%);
    box-shadow: 0 12px 26px rgba(31,107,255,.30);
    transition: all .2s ease;
}

.st-key-auth_card [data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: .5px;
}

.st-key-auth_card [data-testid="stFormSubmitButton"] button:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 30px rgba(31,107,255,.38);
}

.auth-note {
    display: flex;
    align-items: center;
    gap: 9px;
    color: #5B6B8C;
    font-size: 12.5px;
    margin-top: 1rem;
}

.auth-note:before {
    content: "";
    width: 17px;
    height: 17px;
    flex: none;
    background: __SVG_SHIELD__ no-repeat center / contain;
}


/* =====================================================
   CARD KANAN (VISUAL)
   Ukuran memakai satuan cqw agar proporsional seperti gambar
===================================================== */

.st-key-visual_card {
    container-type: inline-size;
    position: relative;
    box-sizing: border-box;
    height: var(--card-h) !important;
    min-height: var(--card-h) !important;
    overflow: hidden;
    padding: 0;
    gap: 0 !important;
    border-radius: 28px;
    background:
        radial-gradient(circle at 15% 10%, rgba(10,50,140,.55), transparent 45%),
        linear-gradient(135deg, #041B55 0%, #06307D 48%, #0A4CC0 100%);
    border: 1.5px solid rgba(80,160,255,.62);
    box-shadow:
        0 0 0 1px rgba(60,140,255,.18),
        inset 0 0 50px rgba(40,120,255,.12),
        0 30px 80px rgba(0,10,50,.40);
}

.vwrap {
    position: relative;
    box-sizing: border-box;
    height: calc(var(--card-h) - 3px);
    padding: 6.4cqw 6.7cqw 5.2cqw;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
}

.v-bg {
    position: absolute;
    inset: 0;
    pointer-events: none;
    background: __SVG_BG__ no-repeat center / 100% 100%;
}

.v-dots {
    position: absolute;
    top: 3%;
    right: 3%;
    width: 26cqw;
    height: 15cqw;
    pointer-events: none;
    background-image: radial-gradient(rgba(140,195,255,.55) 1.3px, transparent 1.8px);
    background-size: 19px 19px;
    -webkit-mask-image: linear-gradient(225deg, #000 0%, transparent 85%);
    mask-image: linear-gradient(225deg, #000 0%, transparent 85%);
}

.v-top {
    position: relative;
    z-index: 3;
}

.v-kicker {
    display: inline-flex;
    align-items: center;
    gap: 1.5cqw;
    padding: 1.25cqw 2.6cqw 1.25cqw 2.1cqw;
    border-radius: 40px;
    color: #FFFFFF;
    background: rgba(8,40,115,.55);
    border: 1px solid rgba(90,160,255,.34);
    font-size: clamp(10px, 1.5cqw, 13.5px);
    font-weight: 500;
    letter-spacing: .07em;
}

.v-title {
    color: #FFFFFF;
    font-size: clamp(40px, 10.2cqw, 96px);
    line-height: .98;
    font-weight: 700;
    letter-spacing: -0.012em;
    margin: 4.4cqw 0 3.4cqw;
}

.v-title span {
    background: linear-gradient(90deg, #5BF2F6, #33C6F5);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    filter: drop-shadow(0 0 18px rgba(60,230,245,.28));
}

.v-copy {
    color: #E1ECFF;
    font-size: clamp(12.5px, 2cqw, 18px);
    line-height: 1.8;
    max-width: 60%;
}

.v-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 1.3cqw;
    max-width: 64%;
    margin-top: 3.6cqw;
}

.v-pill {
    display: inline-flex;
    align-items: center;
    gap: 1.1cqw;
    height: clamp(36px, 5.6cqw, 48px);
    padding: 0 clamp(13px, 2.1cqw, 20px);
    border-radius: 40px;
    color: #FFFFFF;
    font-size: clamp(11px, 1.6cqw, 14px);
    font-weight: 500;
    background: rgba(255,255,255,.04);
    border: 1px solid rgba(110,170,255,.40);
    transition: .2s ease;
    white-space: nowrap;
}

.v-pill:hover {
    background: rgba(255,255,255,.12);
    transform: translateY(-2px);
}

.ic {
    display: inline-block;
    flex: none;
    width: 1.9cqw;
    min-width: 14px;
    height: 1.9cqw;
    min-height: 14px;
    background-repeat: no-repeat;
    background-position: center;
    background-size: contain;
}

.ic-lg {
    width: 2.7cqw;
    min-width: 18px;
    height: 2.2cqw;
    min-height: 15px;
}

.ic-bars    { background-image: __SVG_BARS__; }
.ic-spark   { background-image: __SVG_SPARK__; }
.ic-diamond { background-image: __SVG_DIAMOND__; }

.v-art {
    position: absolute;
    right: -2.5cqw;
    bottom: 17%;
    width: 34cqw;
    aspect-ratio: 1 / 1;
    z-index: 2;
    pointer-events: none;
    background: __SVG_ART__ no-repeat center / contain;
}

.v-bottom {
    position: relative;
    z-index: 3;
}

.v-progress {
    position: relative;
    width: 36cqw;
    max-width: 55%;
    height: 2px;
    background: rgba(255,255,255,.14);
    margin-bottom: 3cqw;
}

.v-progress:before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    height: 2px;
    width: 8cqw;
    background: #4FD6F2;
    box-shadow: 0 0 10px rgba(79,214,242,.7);
}

.v-tag {
    color: #D2E3FF;
    font-size: clamp(10px, 1.5cqw, 13px);
    font-weight: 500;
    letter-spacing: .24em;
}


/* =====================================================
   SIDEBAR
===================================================== */

.brand-mark {
    display: flex;
    align-items: center;
    gap: 11px;
    color: #1D4380;
    font-weight: 800;
    font-size: 19px;
    letter-spacing: .6px;
}

.brand-icon {
    width: 38px;
    height: 38px;
    border-radius: 12px;
    display: grid;
    place-items: center;
    color: white;
    font-size: 19px;
    background: linear-gradient(145deg, #347DE8, #173A78);
    box-shadow: 0 7px 18px rgba(39,91,171,.25);
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #06194F, #0A3182);
    border-right: 1px solid rgba(255,255,255,.08);
}

section[data-testid="stSidebar"] * {
    color: #E7EFFD;
}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #AFC2E2;
}

.sidebar-brand {
    padding: 12px 4px 25px;
}

.sidebar-brand .sub {
    color: #8FA8D0;
    font-size: 9px;
    letter-spacing: 2px;
    margin-top: 4px;
}


/* =====================================================
   DASHBOARD
===================================================== */

.page-heading {
    color: white;
    font-size: 29px;
    font-weight: 800;
    margin: 3px 0;
}

.page-sub {
    color: #AFC2E2;
    font-size: 13px;
    margin-bottom: 24px;
}

.section-label {
    color: #AFC2E2;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
    margin: 25px 0 12px;
}

.metric-card {
    background: linear-gradient(145deg, rgba(255,255,255,.11), rgba(255,255,255,.055));
    border: 1px solid rgba(255,255,255,.12);
    border-radius: 17px;
    padding: 19px 20px;
    min-height: 125px;
    box-shadow: 0 12px 28px rgba(3,10,28,.10);
}

.metric-label {
    color: #B8C9E4;
    font-size: 11px;
    font-weight: 600;
}

.metric-value {
    color: white;
    font-size: 27px;
    font-weight: 800;
    margin: 7px 0 3px;
}

.metric-foot {
    color: #72D9E5;
    font-size: 10px;
}

.module-card {
    background: #FFFFFF;
    border: 1px solid #E9EEF6;
    border-radius: 17px;
    padding: 19px 20px;
    min-height: 145px;
    box-shadow: 0 10px 25px rgba(3,10,28,.09);
    transition: transform .2s ease, box-shadow .2s ease;
}

.module-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 16px 30px rgba(3,10,28,.15);
}

.module-icon {
    width: 38px;
    height: 38px;
    border-radius: 12px;
    display: grid;
    place-items: center;
    background: #EAF2FF;
    color: #2864B8;
    font-size: 18px;
    margin-bottom: 13px;
}

.module-title {
    color: #1C3154;
    font-size: 14px;
    font-weight: 800;
}

.module-desc {
    color: #8491A6;
    font-size: 11px;
    line-height: 1.6;
    margin-top: 6px;
}

.content-panel {
    background: rgba(255,255,255,.07);
    border: 1px solid rgba(255,255,255,.11);
    border-radius: 18px;
    padding: 21px;
}

.stButton > button {
    border-radius: 10px;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

.footer {
    text-align: center;
    color: #8198BD;
    font-size: 10px;
    letter-spacing: 1.3px;
    padding: 22px 0 5px;
}


/* =====================================================
   RESPONSIVE
===================================================== */

@media (max-height: 760px) {
    .auth-title { font-size: 36px; }
    .lg-icon { width: 54px; height: 54px; }
    .st-key-auth_card [data-testid="stForm"] [data-testid="stVerticalBlock"] { gap: .7rem; }
    .st-key-auth_card [role="tabpanel"] { padding-top: .8rem; }
    .auth-note { margin-top: .7rem; }
}

@media (max-width: 900px) {

    .main .block-container,
    [data-testid="stMainBlockContainer"],
    .block-container:has(.st-key-landing),
    [data-testid="stMainBlockContainer"]:has(.st-key-landing) {
        padding: 1rem !important;
    }

    .st-key-auth_card,
    .st-key-visual_card {
        height: auto !important;
        min-height: auto !important;
    }

    .st-key-auth_card {
        padding: 1.7rem;
        gap: 1.4rem !important;
    }

    .vwrap {
        height: auto;
        padding: 2rem 1.6rem;
        gap: 2rem;
    }

    .v-art { display: none; }
    .v-copy, .v-pills { max-width: 100%; }
}


/* =====================================================
   EFEK BACKGROUND PANEL KANAN (BARU)
   Berada di belakang teks, chip, dan grafik batang 3D
===================================================== */

.v-fx {
    position: absolute;
    inset: 0;
    z-index: 0;
    overflow: hidden;
    pointer-events: none;
}
.v-fx > * { position: absolute; }

/* --- blob cahaya --- */
.fx-blob { border-radius: 50%; filter: blur(40px); mix-blend-mode: screen; will-change: transform; }
.fx-b1 {
    width: 52cqw; height: 52cqw; top: -14cqw; right: -12cqw;
    background: radial-gradient(circle, rgba(40,215,255,.55), transparent 68%);
    animation: fxDrift1 16s ease-in-out infinite;
}
.fx-b2 {
    width: 46cqw; height: 46cqw; bottom: -16cqw; left: -10cqw;
    background: radial-gradient(circle, rgba(125,85,255,.50), transparent 68%);
    animation: fxDrift2 20s ease-in-out infinite;
}
.fx-b3 {
    width: 34cqw; height: 34cqw; top: 30%; left: 34%;
    background: radial-gradient(circle, rgba(30,120,255,.50), transparent 70%);
    animation: fxDrift3 18s ease-in-out infinite;
}

/* --- aurora berputar --- */
.fx-aurora {
    width: 90%; height: 70%; top: -20%; left: -10%;
    background: conic-gradient(from 0deg at 50% 50%,
        rgba(0,200,255,0), rgba(60,140,255,.38), rgba(140,90,255,.28),
        rgba(0,230,220,.32), rgba(0,200,255,0));
    filter: blur(60px);
    mix-blend-mode: screen;
    opacity: .7;
    animation: fxSpin 28s linear infinite;
}

/* --- partikel bintang (2 lapis) --- */
.fx-stars1, .fx-stars2 { inset: 0; }
.fx-stars1 {
    background-image:
        radial-gradient(1.5px 1.5px at 20px 30px, rgba(255,255,255,.9), transparent),
        radial-gradient(1px 1px at 110px 90px, rgba(190,225,255,.8), transparent),
        radial-gradient(1.5px 1.5px at 200px 40px, rgba(255,255,255,.7), transparent),
        radial-gradient(1px 1px at 260px 170px, rgba(190,225,255,.9), transparent),
        radial-gradient(1.5px 1.5px at 70px 220px, rgba(255,255,255,.8), transparent),
        radial-gradient(1px 1px at 170px 260px, rgba(190,225,255,.7), transparent);
    background-size: 300px 300px;
    opacity: .75;
    animation: fxStars1 60s linear infinite;
}
.fx-stars2 {
    background-image:
        radial-gradient(2.2px 2.2px at 60px 80px, #8FEFFF, transparent),
        radial-gradient(2px 2px at 250px 200px, #8FEFFF, transparent),
        radial-gradient(2.4px 2.4px at 360px 330px, #BFE6FF, transparent),
        radial-gradient(2px 2px at 150px 400px, #8FEFFF, transparent);
    background-size: 460px 460px;
    animation: fxStars2 90s linear infinite, fxTwinkle 4s ease-in-out infinite;
}

/* --- jaringan node --- */
.fx-net {
    inset: 0;
    background: __FX_NET__ center / cover no-repeat;
    opacity: .75;
    -webkit-mask-image: linear-gradient(100deg, rgba(0,0,0,.30) 0%, #000 62%);
    mask-image: linear-gradient(100deg, rgba(0,0,0,.30) 0%, #000 62%);
    animation: fxFloat 22s ease-in-out infinite;
}

/* --- lantai grid perspektif --- */
.fx-floor {
    left: 0; right: 0; bottom: 0; height: 48%;
    perspective: 420px;
    overflow: hidden;
    -webkit-mask-image: linear-gradient(to top, #000 10%, transparent 95%);
    mask-image: linear-gradient(to top, #000 10%, transparent 95%);
}
.fx-floor::before {
    content: "";
    position: absolute;
    left: -50%; right: -50%; bottom: -10%; height: 160%;
    transform-origin: 50% 100%;
    transform: rotateX(68deg);
    background-image:
        linear-gradient(rgba(90,190,255,.50) 1px, transparent 1px),
        linear-gradient(90deg, rgba(90,190,255,.38) 1px, transparent 1px);
    background-size: 56px 56px;
    animation: fxGrid 5s linear infinite;
}

/* --- garis grafik bercahaya --- */
.fx-chart {
    left: 0; right: 0; bottom: 12%; height: 40%;
    background: __FX_CHART__ center / 100% 100% no-repeat;
    opacity: .9;
}

/* --- cincin orbit --- */
.fx-ring {
    border-radius: 50%;
    border: 1px dashed rgba(130,205,255,.38);
    width: 40cqw; height: 40cqw;
    right: -6cqw; bottom: 6%;
    animation: fxSpin 50s linear infinite;
}
.fx-ring.r2 {
    width: 54cqw; height: 54cqw;
    right: -13cqw; bottom: -2%;
    border-style: dotted;
    border-color: rgba(100,230,245,.28);
    animation-duration: 80s;
    animation-direction: reverse;
}

/* --- orb cahaya yang naik --- */
.fx-orb {
    width: .7cqw; height: .7cqw; min-width: 6px; min-height: 6px;
    border-radius: 50%;
    bottom: -3%;
    background: #8FEFFF;
    box-shadow: 0 0 14px 4px rgba(90,230,255,.55);
    opacity: 0;
    animation: fxRise linear infinite;
}
.fx-orb.o1 { left: 12%; animation-duration: 11s; animation-delay: 0s; }
.fx-orb.o2 { left: 30%; animation-duration: 14s; animation-delay: -4s; }
.fx-orb.o3 { left: 48%; animation-duration: 10s; animation-delay: -7s; }
.fx-orb.o4 { left: 64%; animation-duration: 15s; animation-delay: -2s; }
.fx-orb.o5 { left: 80%; animation-duration: 12s; animation-delay: -9s; }
.fx-orb.o6 { left: 92%; animation-duration: 13s; animation-delay: -5s; }

/* --- kilau cahaya melintas --- */
.fx-sweep {
    inset: 0;
    background: linear-gradient(115deg, transparent 42%, rgba(160,225,255,.16) 50%, transparent 58%);
    animation: fxSweep 9s ease-in-out infinite;
}

/* --- vignette agar teks tetap terbaca --- */
.fx-vig {
    inset: 0;
    background:
        linear-gradient(90deg, rgba(2,16,60,.55) 0%, rgba(2,16,60,.18) 50%, transparent 80%),
        radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(1,10,40,.45) 100%);
}

/* --- keyframes --- */
@keyframes fxDrift1 { 0%,100% { transform: translate(0,0) scale(1); }
                      50% { transform: translate(-6cqw,5cqw) scale(1.15); } }
@keyframes fxDrift2 { 0%,100% { transform: translate(0,0) scale(1); }
                      50% { transform: translate(7cqw,-5cqw) scale(1.2); } }
@keyframes fxDrift3 { 0%,100% { transform: translate(0,0) scale(1); }
                      33% { transform: translate(5cqw,-3cqw) scale(1.1); }
                      66% { transform: translate(-4cqw,4cqw) scale(.92); } }
@keyframes fxSpin   { to { transform: rotate(360deg); } }
@keyframes fxStars1 { from { background-position: 0 0; } to { background-position: 0 -300px; } }
@keyframes fxStars2 { from { background-position: 0 0; } to { background-position: -460px -460px; } }
@keyframes fxTwinkle { 0%,100% { opacity: .35; } 50% { opacity: 1; } }
@keyframes fxFloat  { 0%,100% { transform: translate(0,0); }
                      50% { transform: translate(-14px,10px); } }
@keyframes fxGrid   { from { background-position: 0 0; } to { background-position: 0 56px; } }
@keyframes fxRise   { 0% { transform: translateY(0); opacity: 0; }
                      10% { opacity: .9; } 90% { opacity: .9; }
                      100% { transform: translateY(-700px); opacity: 0; } }
@keyframes fxSweep  { 0% { transform: translateX(-120%); }
                      55%,100% { transform: translateX(120%); } }

@media (prefers-reduced-motion: reduce) {
    .v-fx, .v-fx * { animation: none !important; }
}

</style>
"""

CSS = (
    CSS
    .replace("__SVG_TERMINAL__", svg_uri(SVG_TERMINAL))
    .replace("__SVG_USER__", svg_uri(SVG_USER))
    .replace("__SVG_LOCK__", svg_uri(SVG_LOCK))
    .replace("__SVG_SHIELD__", svg_uri(SVG_SHIELD))
    .replace("__SVG_BARS__", svg_uri(SVG_BARS))
    .replace("__SVG_SPARK__", svg_uri(SVG_SPARK))
    .replace("__SVG_DIAMOND__", svg_uri(SVG_DIAMOND))
    .replace("__SVG_BG__", svg_uri(SVG_BG))
    .replace("__SVG_ART__", svg_uri(SVG_ART))
    .replace("__FX_NET__", svg_uri(build_net_svg()))
    .replace("__FX_CHART__", svg_uri(SVG_FX_CHART))
)


# ---------------------------------------------------------
# TEMA LOGIN HITAM-EMAS
# ---------------------------------------------------------
import colorsys
import re

_HEX = re.compile(r"(#|%23)([0-9A-Fa-f]{6})(?![0-9A-Fa-f])")
_RGBA = re.compile(r"rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,")


def _to_gold_rgb(r, g, b):
    """Geser hue ke emas. Abu-abu/putih dibiarkan, warna gelap dibuat nyaris netral."""
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if s < 0.12:
        return r, g, b
    k = 0.78 * min(1.0, (l / 0.40) ** 1.4)
    r2, g2, b2 = colorsys.hls_to_rgb(0.125, l, s * k)
    return round(r2 * 255), round(g2 * 255), round(b2 * 255)


def to_gold(css):
    def hex_sub(m):
        v = m.group(2)
        r, g, b = _to_gold_rgb(int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))
        return f"{m.group(1)}{r:02X}{g:02X}{b:02X}"

    def rgba_sub(m):
        r, g, b = _to_gold_rgb(*(int(x) for x in m.groups()))
        return f"rgba({r},{g},{b},"

    return _RGBA.sub(rgba_sub, _HEX.sub(hex_sub, css))


SVG_TERMINAL_DARK = """
<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none'
stroke='#0B0B0D' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'>
<path d='M5 8l5 4-5 4'/><path d='M13 17h6'/></svg>
"""

LOGIN_GOLD_CSS = """
<style>

/* ---------- LATAR HALAMAN ---------- */
.stApp {
    background:
        radial-gradient(900px 520px at 88% -8%, rgba(212,175,55,.12), transparent 60%),
        radial-gradient(800px 560px at 0% 100%, rgba(212,175,55,.07), transparent 60%),
        #09090B;
    background-attachment: fixed;
}

/* ---------- KARTU KIRI ---------- */
.st-key-auth_card {
    background: linear-gradient(160deg, #17171B, #0F0F12);
    color: #F4F1EA;
    border: 1px solid rgba(212,175,55,.28);
    box-shadow: 0 30px 80px rgba(0,0,0,.55), inset 0 1px 0 rgba(255,255,255,.04);
}

.lg-icon {
    background:
        __ICON__ center / 30px 30px no-repeat,
        linear-gradient(145deg, #F0DFA8, #A88421);
    box-shadow: 0 10px 22px rgba(212,175,55,.25),
                inset 0 1px 0 rgba(255,255,255,.4);
}

.lg-name     { color: #FFFFFF; }
.lg-sub      { color: #D4AF37; }
.auth-eyebrow{ color: #9B978D; }
.auth-title  { color: #FFFFFF; }
.auth-desc   { color: #9B978D; }
.auth-note   { color: #9B978D; }

/* ---------- TAB ---------- */
.st-key-auth_card [role="tab"],
.st-key-auth_card [role="tab"] *,
.st-key-auth_card [role="tab"] p {
    color: #CFCABD !important;
}

.st-key-auth_card [role="tab"][aria-selected="true"],
.st-key-auth_card [role="tab"][aria-selected="true"] *,
.st-key-auth_card [role="tab"][aria-selected="true"] p {
    color: #D4AF37 !important;
}

.st-key-auth_card [role="tab"][aria-selected="true"]::after {
    background: #D4AF37;
}

.st-key-auth_card [data-baseweb="tab-border"] {
    background: rgba(255,255,255,.10) !important;
}

/* ---------- FORM & INPUT ---------- */
.st-key-auth_card [data-testid="stWidgetLabel"] p {
    color: #CFCABD !important;
}

.st-key-auth_card [data-baseweb="input"],
.st-key-auth_card [data-baseweb="base-input"] {
    background: #1B1B20 !important;
}

.st-key-auth_card [data-baseweb="input"] {
    border: 1px solid rgba(255,255,255,.12) !important;
}

.st-key-auth_card [data-baseweb="input"]:focus-within {
    border-color: #D4AF37 !important;
    box-shadow: 0 0 0 3px rgba(212,175,55,.16) !important;
}

.st-key-auth_card input {
    color: #F4F1EA !important;
    -webkit-text-fill-color: #F4F1EA !important;
}

.st-key-auth_card input::placeholder {
    color: #7C786E !important;
    -webkit-text-fill-color: #7C786E !important;
}

.st-key-auth_card input:-webkit-autofill {
    -webkit-box-shadow: 0 0 0 1000px #1B1B20 inset !important;
    -webkit-text-fill-color: #F4F1EA !important;
}

.st-key-auth_card [data-baseweb="input"] button {
    color: #9B978D !important;
}

.st-key-auth_card [data-baseweb="input"] button svg {
    fill: #9B978D !important;
}

/* ---------- TOMBOL ---------- */
.st-key-auth_card [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(90deg, #B8921F 0%, #D4AF37 60%, #E8D5A3 100%);
    box-shadow: 0 12px 26px rgba(212,175,55,.25);
}

.st-key-auth_card [data-testid="stFormSubmitButton"] button p {
    color: #0B0B0D !important;
}

.st-key-auth_card [data-testid="stFormSubmitButton"] button:hover {
    box-shadow: 0 16px 30px rgba(212,175,55,.35);
    filter: brightness(1.08);
}

/* ---------- KARTU KANAN ---------- */
.st-key-visual_card {
    background:
        radial-gradient(circle at 15% 10%, rgba(212,175,55,.10), transparent 45%),
        linear-gradient(135deg, #0D0D0F 0%, #131114 55%, #1B1606 100%);
    border: 1.5px solid rgba(212,175,55,.50);
    box-shadow:
        0 0 0 1px rgba(212,175,55,.12),
        inset 0 0 50px rgba(212,175,55,.06),
        0 30px 80px rgba(0,0,0,.55);
}

</style>
"""

CSS = to_gold(CSS) + LOGIN_GOLD_CSS.replace("__ICON__", svg_uri(SVG_TERMINAL_DARK))

st.markdown(CSS, unsafe_allow_html=True)


# =========================================================
# 7. HALAMAN LOGIN DAN REGISTRASI
# =========================================================


def landing_page():

    with st.container(key="landing"):

        left, right = st.columns(
            [0.6, 1],
            gap="small",
            vertical_alignment="top",
        )

        # -------------------------------------------------
        # PANEL KIRI
        # -------------------------------------------------
        with left:

            with st.container(key="auth_card"):

                render_html("""
                    <div class="lg-brand">
                        <div class="lg-icon"></div>
                        <div>
                            <div class="lg-name">DATA MINING</div>
                            <div class="lg-sub">ANALYTICS PLATFORM</div>
                        </div>
                    </div>
                """)

                render_html("""
                    <div>
                        <div class="auth-eyebrow">YOUR WORKSPACE, YOUR INSIGHTS</div>
                        <div class="auth-title">Welcome back.</div>
                        <div class="auth-desc">
                            Masuk untuk melanjutkan eksplorasi dan analisis datamu.
                        </div>
                    </div>
                """)

                tab_login, tab_register = st.tabs(["MASUK", "BUAT AKUN"])

                # ---------- LOGIN ----------
                with tab_login:

                    with st.form("login_form"):

                        username = st.text_input(
                            "Username",
                            placeholder="Masukkan username",
                            key="login_username",
                        )

                        password = st.text_input(
                            "Password",
                            type="password",
                            placeholder="Masukkan password",
                            key="login_password",
                        )

                        submit_login = st.form_submit_button(
                            "MASUK KE DASHBOARD  →",
                            type="primary",
                            use_container_width=True,
                        )

                    if submit_login:

                        if not username.strip() or not password:
                            st.error("Username dan password wajib diisi.")

                        else:
                            try:
                                authenticated = login_user(username, password)
                            except Exception:
                                st.error(
                                    "Login belum dapat diproses karena koneksi database bermasalah. "
                                    "Periksa konfigurasi Supabase lalu coba lagi."
                                )
                                authenticated = None

                            if authenticated is True:
                                st.session_state.logged_in = True
                                st.session_state.username = username.strip()
                                st.session_state.active_page = "Overview"
                                st.session_state.show_welcome = True  # [BARU] 1/3
                                st.rerun()
                            elif authenticated is False:
                                st.error(
                                    "Username atau password salah. "
                                    "Periksa kembali data akunmu."
                                )

                    render_html("""
                        <div class="auth-note">
                            Akses pribadi untuk mengelola aktivitas analisis data.
                        </div>
                    """)

                # ---------- REGISTRASI ----------
                with tab_register:

                    with st.form("register_form"):

                        new_username = st.text_input(
                            "Username baru",
                            placeholder="Buat username",
                            key="register_username",
                        )

                        new_password = st.text_input(
                            "Password",
                            type="password",
                            placeholder="Minimal 8 karakter",
                            key="register_password",
                        )

                        confirm_password = st.text_input(
                            "Konfirmasi password",
                            type="password",
                            placeholder="Ulangi password",
                            key="register_confirm",
                        )

                        submit_register = st.form_submit_button(
                            "BUAT AKUN  →",
                            type="primary",
                            use_container_width=True,
                        )

                    if submit_register:

                        if not new_username.strip() or not new_password:
                            st.error("Username dan password wajib diisi.")

                        elif len(new_password) < 8:
                            st.error("Password minimal 8 karakter.")

                        elif new_password != confirm_password:
                            st.error("Konfirmasi password tidak cocok.")

                        else:
                            success, message = register_user(
                                new_username,
                                new_password,
                            )
                            if success:
                                st.success(message)
                            else:
                                st.error(message)

        # -------------------------------------------------
        # PANEL KANAN
        # -------------------------------------------------
        with right:

            with st.container(key="visual_card"):

                render_html("""
                    <div class="vwrap">

                        <div class="v-fx">
                            <div class="fx-blob fx-b1"></div>
                            <div class="fx-blob fx-b2"></div>
                            <div class="fx-blob fx-b3"></div>
                            <div class="fx-aurora"></div>
                            <div class="fx-stars1"></div>
                            <div class="fx-stars2"></div>
                            <div class="fx-net"></div>
                            <div class="fx-floor"></div>
                            <div class="fx-chart"></div>
                            <div class="fx-ring"></div>
                            <div class="fx-ring r2"></div>
                            <i class="fx-orb o1"></i>
                            <i class="fx-orb o2"></i>
                            <i class="fx-orb o3"></i>
                            <i class="fx-orb o4"></i>
                            <i class="fx-orb o5"></i>
                            <i class="fx-orb o6"></i>
                            <div class="fx-sweep"></div>
                            <div class="fx-vig"></div>
                        </div>

                        <div class="v-bg"></div>
                        <div class="v-dots"></div>
                        <div class="v-art"></div>

                        <div class="v-top">

                            <div class="v-kicker">
                                <span class="ic ic-lg ic-bars"></span>
                                DATA MINING · MACHINE LEARNING · ANALYTICS
                            </div>

                            <div class="v-title">
                                Turn data<br>
                                into <span>insight.</span>
                            </div>

                            <div class="v-copy">
                                Satu ruang kerja untuk memahami data,
                                menemukan pola tersembunyi, membangun model,
                                dan menyampaikan insight dengan lebih bermakna.
                            </div>

                            <div class="v-pills">
                                <span class="v-pill">
                                    <span class="ic ic-spark"></span>
                                    Data Exploration
                                </span>
                                <span class="v-pill">
                                    <span class="ic ic-diamond"></span>
                                    Predictive Modeling
                                </span>
                                <span class="v-pill">
                                    <span class="ic ic-bars"></span>
                                    Visual Analytics
                                </span>
                            </div>

                        </div>

                        <div class="v-bottom">
                            <div class="v-progress"></div>
                            <div class="v-tag">EXPLORE · DISCOVER · ANALYZE</div>
                        </div>

                    </div>
                """)



# =========================================================
# 8. DASHBOARD MODULAR (OVERVIEW + MODUL 1-5)
# =========================================================

from pathlib import Path

from modules import (
    overview,
    module_1,
    module_2,
    module_3,
    module_4,
    module_5,
    module_6,
    module_7,
    module_8,
)

from modules.common import PAGE_NAMES, nav_label, ic, go_to

init_state()


# ---------------------------------------------------------
# PEMETAAN HALAMAN
# ---------------------------------------------------------

PAGE_RENDERERS = {
    PAGE_NAMES[0]: overview.render,
    PAGE_NAMES[1]: module_1.render,
    PAGE_NAMES[2]: module_2.render,
    PAGE_NAMES[3]: module_3.render,
    PAGE_NAMES[4]: module_4.render,
    PAGE_NAMES[5]: module_5.render,
    PAGE_NAMES[6]: module_6.render,
    PAGE_NAMES[7]: module_7.render,
    PAGE_NAMES[8]: module_8.render,
}


def _safe_nav_label(page_name):
    try:
        return nav_label(page_name)
    except (KeyError, TypeError, AttributeError):
        return page_name


# ---------------------------------------------------------
# STATE NAVIGASI
# ---------------------------------------------------------

if "nav_page" not in st.session_state:
    st.session_state.nav_page = PAGE_NAMES[0]


# ---------------------------------------------------------
# LOGOUT
# ---------------------------------------------------------

def do_logout():
    """Callback logout: reset sesi dan kembali ke halaman login."""
    clear_dataset()

    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.active_page = "Overview"
    st.session_state.nav_page = PAGE_NAMES[0]
    st.session_state.show_welcome = False



# ---------------------------------------------------------
# SIDEBAR IKON-SAJA: set ikon + CSS
# ---------------------------------------------------------
# Urutan HARUS sama dengan PAGE_NAMES (Overview, Modul 1 ... Modul 8)
from urllib.parse import quote as _urlquote

SB_ICONS = [
    # 0 Overview : dashboard grid
    '<rect x="3" y="3" width="8" height="10" rx="2"/><rect x="13" y="3" width="8" height="6" rx="2"/>'
    '<rect x="13" y="11" width="8" height="10" rx="2"/><rect x="3" y="15" width="8" height="6" rx="2"/>',
    # 1 Dataset & EDA : database + kaca pembesar
    '<ellipse cx="10" cy="5" rx="7" ry="3"/><path d="M3 5v6c0 1.7 3.1 3 7 3"/><path d="M3 11v6c0 1.7 3.1 3 7 3"/>'
    '<path d="M17 5v6"/><circle cx="17" cy="17" r="3.5"/><path d="M19.6 19.6L22 22"/>',
    # 2 Data Understanding : dokumen + kaca pembesar
    '<path d="M11 21H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7l5 5v2"/><path d="M14 3v5h5"/><path d="M8 12h4M8 16h1.5"/>'
    '<circle cx="16.5" cy="16.5" r="3"/><path d="M18.7 18.7L21 21"/>',
    # 3 Preprocessing : corong filter + percikan
    '<path d="M3 4h18l-7 8.5V19l-4 2v-8.5z"/><path d="M19 15l.7 1.8 1.8.7-1.8.7L19 20l-.7-1.8-1.8-.7 1.8-.7z"/>',
    # 4 EDA : grafik batang
    '<path d="M3 3v18h18"/><rect x="7" y="12" width="3" height="6" rx=".8"/><rect x="12" y="9" width="3" height="9" rx=".8"/>'
    '<rect x="17" y="5" width="3" height="13" rx=".8"/>',
    # 5 Feature Selection & Splitting : slider
    '<path d="M4 6h8M18 6h2M4 12h2M12 12h8M4 18h9M19 18h1"/>'
    '<circle cx="15" cy="6" r="2.2"/><circle cx="9" cy="12" r="2.2"/><circle cx="16" cy="18" r="2.2"/>',
    # 6 Modeling : jaringan saraf
    '<path d="M5 6l7 3-7 3 7 3-7 3"/><path d="M12 9l7 3-7 3"/>'
    '<circle cx="5" cy="6" r="2" fill="#000"/><circle cx="5" cy="12" r="2" fill="#000"/><circle cx="5" cy="18" r="2" fill="#000"/>'
    '<circle cx="12" cy="9" r="2" fill="#000"/><circle cx="12" cy="15" r="2" fill="#000"/><circle cx="19" cy="12" r="2" fill="#000"/>',
    # 7 Evaluation : kurva ROC
    '<path d="M3 3v18h18"/><path d="M7 18L20 5" stroke-dasharray="2 2.6"/><path d="M6.5 17c1.2-7 5-10.3 13.5-11"/>'
    '<circle cx="11.6" cy="10.4" r="1.4" fill="#000"/>',
    # 8 Prediction : bola kristal
    '<circle cx="12" cy="10" r="7"/><path d="M7.5 20h9M8.7 16.6L7.5 20M15.3 16.6L16.5 20"/>'
    '<path d="M12 6.6l.9 2.4 2.4.9-2.4.9-.9 2.4-.9-2.4-2.4-.9 2.4-.9z"/>',
]
SB_ICON_LOGOUT = (
    '<path d="M9 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h3"/><path d="M16 8l4 4-4 4"/><path d="M20 12H9"/>'
)


def _mask_url(paths):
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" '
        'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">' + paths + "</svg>"
    )
    return 'url("data:image/svg+xml,' + _urlquote(svg, safe="") + '")'


# Logo aplikasi: heksagon + simpul data (mining / network)
SB_ICON_LOGO = (
    '<path d="M12 2.5l8.2 4.75v9.5L12 21.5l-8.2-4.75v-9.5z"/>'
    '<path d="M12 12L3.8 7.25M12 12l8.2-4.75M12 12v9.5"/>'
    '<circle cx="12" cy="12" r="2.3" fill="#000"/>'
    '<circle cx="3.8" cy="7.25" r="1.2" fill="#000"/><circle cx="20.2" cy="7.25" r="1.2" fill="#000"/>'
    '<circle cx="12" cy="21.5" r="1.2" fill="#000"/>'
)


def build_sidebar_icon_css():
    rules = []
    for i, p in enumerate(SB_ICONS):
        m = _mask_url(p)
        # sidebar (.st-key-sbnav_i) dan ikon header halaman (.hico-i) memakai ikon yang sama
        rules.append(f".st-key-sbnav_{i}, .hico-{i}{{--m:{m};}}")
    rules.append(f".st-key-sb_logout{{--m:{_mask_url(SB_ICON_LOGOUT)};}}")
    rules.append(f".logo-mark{{--m:{_mask_url(SB_ICON_LOGO)};}}")
    return "\n".join(rules) + "\n" + SIDEBAR_ICON_CSS


SIDEBAR_ICON_CSS = """
/* ========== SIDEBAR IKON-SAJA ========== */
section[data-testid="stSidebar"]{
  width:92px !important; min-width:92px !important; max-width:92px !important;
  background:
    radial-gradient(160px 260px at 50% 0%, rgba(212,175,55,.10), transparent 70%),
    linear-gradient(180deg,#111114,#09090B) !important;
  border-right:1px solid rgba(212,175,55,.16) !important;
  box-shadow:6px 0 36px rgba(0,0,0,.5) !important;
}
section[data-testid="stSidebar"] > div{ width:92px !important; }
[data-testid="stSidebarResizeHandle"]{ display:none !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{ padding:1.1rem 0 1rem !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > [data-testid="stVerticalBlock"]{
  align-items:center; gap:.4rem !important;
}
section[data-testid="stSidebar"] .dx-brand{
  padding:2px 0 8px !important; margin:0 !important; border-bottom:0 !important;
  justify-content:center; gap:0;
}
section[data-testid="stSidebar"] .dx-brand-icon{
  width:48px; height:48px; border-radius:15px;
  box-shadow:0 10px 22px rgba(212,175,55,.30), inset 0 1px 0 rgba(255,255,255,.5), 0 0 0 4px rgba(212,175,55,.08);
}
.dx-nav-sep{ width:34px; height:1px; margin:2px 0;
  background:linear-gradient(90deg,transparent,rgba(212,175,55,.45),transparent); }

/* tombol navigasi */
section[data-testid="stSidebar"] [class*="st-key-sbnav_"],
section[data-testid="stSidebar"] .st-key-sb_logout{ width:100%; display:flex; justify-content:center; }
section[data-testid="stSidebar"] [class*="st-key-sbnav_"] button,
section[data-testid="stSidebar"] .st-key-sb_logout button{
  position:relative; width:50px; height:50px; min-height:50px; padding:0 !important;
  border-radius:15px; border:1px solid transparent !important; background:transparent !important;
  box-shadow:none !important; transition:background .2s, border-color .2s, transform .2s, box-shadow .2s;
}
section[data-testid="stSidebar"] [class*="st-key-sbnav_"] button *,
section[data-testid="stSidebar"] .st-key-sb_logout button *{ display:none !important; }
section[data-testid="stSidebar"] [class*="st-key-sbnav_"] button::before,
section[data-testid="stSidebar"] .st-key-sb_logout button::before{
  content:""; position:absolute; inset:0; margin:auto; width:25px; height:25px;
  background:#8F8B80;
  -webkit-mask-image:var(--m); mask-image:var(--m);
  -webkit-mask-repeat:no-repeat; mask-repeat:no-repeat;
  -webkit-mask-position:center; mask-position:center;
  -webkit-mask-size:contain; mask-size:contain;
  transition:background .2s, transform .2s;
}
section[data-testid="stSidebar"] [class*="st-key-sbnav_"] button:hover{
  background:rgba(212,175,55,.09) !important; border-color:rgba(212,175,55,.28) !important; transform:translateY(-2px);
}
section[data-testid="stSidebar"] [class*="st-key-sbnav_"] button:hover::before{ background:#E8D5A3; transform:scale(1.08); }
section[data-testid="stSidebar"] [class*="st-key-sbnav_"] button:focus,
section[data-testid="stSidebar"] [class*="st-key-sbnav_"] button:focus-visible{ outline:none !important; }

/* halaman aktif */
section[data-testid="stSidebar"] [class*="st-key-sbnav_"] [data-testid="stBaseButton-primary"]{
  background:linear-gradient(145deg,rgba(212,175,55,.30),rgba(212,175,55,.06)) !important;
  border-color:rgba(212,175,55,.65) !important;
  box-shadow:0 0 24px rgba(212,175,55,.28), inset 0 1px 0 rgba(255,255,255,.12) !important;
}
section[data-testid="stSidebar"] [class*="st-key-sbnav_"] [data-testid="stBaseButton-primary"]::before{
  background:linear-gradient(145deg,#F6E7B2,#D4AF37);
}
section[data-testid="stSidebar"] [class*="st-key-sbnav_"] [data-testid="stBaseButton-primary"]::after{
  content:""; position:absolute; left:-21px; top:50%; width:4px; height:26px; transform:translateY(-50%);
  border-radius:0 4px 4px 0; background:linear-gradient(180deg,#F6E7B2,#D4AF37); box-shadow:0 0 12px rgba(212,175,55,.7);
}

/* profil + logout */
.st-key-sb_profile{
  width:64px; padding:10px 0 !important; gap:.55rem !important; border-radius:20px;
  align-items:center; margin-top:auto;
}
.st-key-sb_profile .dx-user{ justify-content:center; }
.st-key-sb_profile .dx-avatar{ width:40px; height:40px; font-size:16px; box-shadow:0 0 0 3px rgba(212,175,55,.15); }
.st-key-sb_logout button{ width:40px !important; height:40px !important; min-height:40px !important; border-radius:12px !important; }
.st-key-sb_logout button::before{ width:20px !important; height:20px !important; background:#C9C5B8; }
.st-key-sb_logout button:hover{ background:rgba(248,113,113,.16) !important; border-color:rgba(248,113,113,.55) !important; }
.st-key-sb_logout button:hover::before{ background:#F87171; }


/* ========== LOGO & IKON HEADER MODUL ========== */
.logo-mark{
  display:block; width:30px; height:30px; background:#0B0B0D;
  -webkit-mask-image:var(--m); mask-image:var(--m);
  -webkit-mask-repeat:no-repeat; mask-repeat:no-repeat;
  -webkit-mask-position:center; mask-position:center;
  -webkit-mask-size:contain; mask-size:contain;
}
.hico{
  display:block; width:32px; height:32px;
  background:linear-gradient(145deg,#F6E7B2,#D4AF37);
  -webkit-mask-image:var(--m); mask-image:var(--m);
  -webkit-mask-repeat:no-repeat; mask-repeat:no-repeat;
  -webkit-mask-position:center; mask-position:center;
  -webkit-mask-size:contain; mask-size:contain;
}
.dx-head-ico{
  width:68px !important; height:68px !important; border-radius:20px !important;
  background:linear-gradient(145deg,rgba(212,175,55,.20),rgba(212,175,55,.04)) !important;
  border:1px solid rgba(212,175,55,.45) !important;
  box-shadow:0 0 26px rgba(212,175,55,.20), inset 0 1px 0 rgba(255,255,255,.10);
}
/* perbaikan tinggi svg.ic lama (tertimpa .ic milik login) */
.dx-brand-icon svg.ic{ height:24px !important; }
.dx-head-ico svg.ic{ height:28px !important; }
.dx-kpi-top i svg.ic{ height:17px !important; }
.mc-ico svg.ic, .dx-fi svg.ic, .dx-ph svg.ic{ height:22px !important; }

@media (max-height:760px){
  section[data-testid="stSidebar"] [class*="st-key-sbnav_"] button{ width:44px; height:44px; min-height:44px; }
  section[data-testid="stSidebar"] [class*="st-key-sbnav_"] [data-testid="stBaseButton-primary"]::after{ left:-24px; }
  section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > [data-testid="stVerticalBlock"]{ gap:.3rem !important; }
}
"""

# ---------------------------------------------------------
# CSS DASHBOARD
# ---------------------------------------------------------

def load_dashboard_css():
    """Tema Dark Gold dipasang hanya setelah login."""
    css_path = Path(__file__).parent / "assets" / "style.css"
    css = css_path.read_text(encoding="utf-8") + "\n" + build_sidebar_icon_css()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

def render_sidebar():

    # Pastikan halaman aktif masih tersedia
    if st.session_state.get("nav_page") not in PAGE_NAMES:
        st.session_state.nav_page = PAGE_NAMES[0]

    import html as _html
    username = str(st.session_state.get("username") or "User")
    initial = _html.escape(username[:1].upper())
    current = st.session_state.nav_page

    with st.sidebar:

        # Logo (ikon saja)
        render_html(f"""
            <div class="dx-brand">
                <div class="dx-brand-icon"><span class="logo-mark"></span></div>
            </div>
        """)

        # Navigasi ikon: nama halaman hanya muncul sebagai tooltip saat hover
        for i, name in enumerate(PAGE_NAMES):
            tip = name if i == 0 else f"Modul {i} \u00b7 {name}"
            st.button(
                "\u200b",
                key=f"sbnav_{i}",
                help=tip,
                type="primary" if name == current else "secondary",
                on_click=go_to,
                args=(name,),
            )
            if i == 0:
                render_html('<div class="dx-nav-sep"></div>')

        # Profil + logout (ikon saja)
        with st.container(key="sb_profile"):

            render_html(f"""
                <div class="dx-user" title="{_html.escape(username)}">
                    <div class="dx-avatar">{initial}</div>
                </div>
            """)

            st.button(
                "\u200b",
                key="sb_logout",
                help="Logout",
                on_click=do_logout,
            )


# ---------------------------------------------------------
# HALAMAN DASHBOARD
# ---------------------------------------------------------

def dashboard_page():

    if st.session_state.nav_page not in PAGE_NAMES:
        st.session_state.nav_page = PAGE_NAMES[0]

    load_dashboard_css()
    render_sidebar()

    PAGE_RENDERERS[st.session_state.nav_page]()

    ai_guide.render(st.session_state.nav_page)

# =========================================================
# 10b. LAYAR SAMBUTAN SETELAH LOGIN  [BARU] 3/3
# TEMPEL BLOK INI UTUH. Hapus semua isi section 10b yang lama
# (dari "import time" sampai akhir fungsi welcome_page()).
# =========================================================

import time

WELCOME_NAME_DELAY = 2.0     # detik sebelum teks nama muncul (robot muncul duluan)
WELCOME_TOTAL = 14.0         # detik total sebelum masuk dashboard


# ---------- CSS layar welcome ----------
WELCOME_CSS = """
<style>
[data-testid="stSidebar"],
[data-testid="stStatusWidget"],
header[data-testid="stHeader"] { display: none !important; }

.wl {
    position: fixed;
    inset: 0;
    z-index: 99999;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    background:
        radial-gradient(1000px 600px at 30% 50%, rgba(212,175,55,.16), transparent 62%),
        radial-gradient(800px 500px at 88% 8%, rgba(212,175,55,.07), transparent 60%),
        #09090B;
    animation: wlIn .5s ease both, wlOut .5s ease __OUT__s forwards;
}

/* ---------- latar: lantai grid + partikel ---------- */
.wl-floor {
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 42%;
    perspective: 420px;
    overflow: hidden;
    pointer-events: none;
    -webkit-mask-image: linear-gradient(to top, #000 5%, transparent 95%);
    mask-image: linear-gradient(to top, #000 5%, transparent 95%);
}
.wl-floor::before {
    content: "";
    position: absolute;
    left: -50%; right: -50%; bottom: -10%;
    height: 160%;
    transform-origin: 50% 100%;
    transform: rotateX(68deg);
    background-image:
        linear-gradient(rgba(212,175,55,.30) 1px, transparent 1px),
        linear-gradient(90deg, rgba(212,175,55,.22) 1px, transparent 1px);
    background-size: 56px 56px;
    animation: wlGrid 5s linear infinite;
}
.wl-particles {
    position: absolute;
    inset: 0;
    pointer-events: none;
}
.wl-particles i {
    position: absolute;
    bottom: -12px;
    border-radius: 50%;
    background: #F0DFA8;
    box-shadow: 0 0 10px 2px rgba(212,175,55,.55);
    opacity: 0;
    animation: wlRise linear infinite;
}

/* ---------- susunan utama ---------- */
.wl-content {
    position: relative;
    z-index: 2;
    display: grid;
    grid-template-columns: auto minmax(0, 1fr);
    align-items: center;
    gap: clamp(20px, 4vw, 64px);
    width: min(1040px, 92vw);
    padding: 16px;
}

.wl-robot {
    position: relative;
    display: grid;
    place-items: center;
    opacity: 0;
    animation: wlRobotIn 1s cubic-bezier(.2, .9, .3, 1.15) .15s forwards;
}
.wl-robot .rb { position: relative; z-index: 1; }

.wl-halo {
    position: absolute;
    left: 50%; top: 46%;
    width: 90%;
    aspect-ratio: 1;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(212,175,55,.32), transparent 68%);
    filter: blur(18px);
    animation: wlHalo 3.6s ease-in-out infinite;
}
.wl-ring {
    position: absolute;
    left: 50%; top: 48%;
    width: 120%;
    aspect-ratio: 1;
    border-radius: 50%;
    border: 1px solid rgba(212,175,55,.22);
    animation: wlPulse 4s ease-in-out infinite;
}
.wl-ring.r2 {
    width: 94%;
    border-style: dashed;
    border-color: rgba(212,175,55,.18);
    animation-duration: 6s;
    animation-direction: reverse;
}

/* ---------- kolom teks ---------- */
.wl-name {
    text-align: left;
    opacity: 0;
    animation: wlName .9s ease __NAME_DELAY__s forwards;
}
.wl-kicker {
    display: flex;
    align-items: center;
    gap: 14px;
    color: #D4AF37;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: .45em;
}
.wl-kicker::before {
    content: "";
    width: 38px;
    height: 1px;
    background: linear-gradient(90deg, transparent, #D4AF37);
}
.wl-user {
    color: #FFFFFF;
    font-size: clamp(32px, 4.8vw, 64px);
    font-weight: 800;
    letter-spacing: -.02em;
    margin: 14px 0 8px;
    line-height: 1.08;
    word-break: break-word;
}
.wl-user span {
    background: linear-gradient(90deg, #F0DFA8, #D4AF37);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}
.wl-sub {
    color: #9B978D;
    font-size: 14px;
    letter-spacing: .04em;
}

/* ---------- langkah pemuatan ---------- */
.wl-steps {
    list-style: none;
    margin: 24px 0 0;
    padding: 0;
    display: grid;
    gap: 11px;
}
.wl-steps li {
    --d: calc(__NAME_DELAY__s + .5s + var(--i) * .9s);
    display: flex;
    align-items: center;
    gap: 12px;
    color: #CFCABD;
    font-size: 13.5px;
    opacity: 0;
    transform: translateX(-10px);
    animation: wlStep .5s ease var(--d) forwards;
}
.wl-steps .st { position: relative; flex: none; width: 18px; height: 18px; }
.wl-steps .sp {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    border: 2px solid rgba(212,175,55,.25);
    border-top-color: #D4AF37;
    animation: wlSpin .7s linear infinite,
               wlHide .2s linear calc(var(--d) + .9s) forwards;
}
.wl-steps .ok {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    background: #D4AF37;
    box-shadow: 0 0 10px rgba(212,175,55,.55);
    opacity: 0;
    animation: wlShow .3s ease calc(var(--d) + .9s) forwards;
}
.wl-steps .ok::after {
    content: "";
    position: absolute;
    left: 6px; top: 2.5px;
    width: 4px; height: 8px;
    border: solid #0B0B0D;
    border-width: 0 2px 2px 0;
    transform: rotate(45deg);
}

.wl-bar {
    width: min(360px, 100%);
    height: 3px;
    margin: 28px 0 0;
    border-radius: 3px;
    background: rgba(255,255,255,.10);
    overflow: hidden;
}
.wl-bar i {
    display: block;
    height: 100%;
    width: 0;
    border-radius: 3px;
    background: linear-gradient(90deg, #B8921F, #E8D5A3);
    box-shadow: 0 0 12px rgba(212,175,55,.6);
    animation: wlBar __BAR__s linear __NAME_DELAY__s forwards;
}

/* ---------- keyframes ---------- */
@keyframes wlIn   { from { opacity: 0; } to { opacity: 1; } }
@keyframes wlOut  { from { opacity: 1; transform: none; }
                    to   { opacity: 0; transform: scale(1.03); } }
@keyframes wlName {
    from { opacity: 0; transform: translateY(18px); filter: blur(8px); }
    to   { opacity: 1; transform: none; filter: none; }
}
@keyframes wlBar  { from { width: 0; } to { width: 100%; } }
@keyframes wlPulse {
    0%,100% { transform: translate(-50%, -50%) scale(.94); opacity: .5; }
    50%     { transform: translate(-50%, -50%) scale(1.04); opacity: 1; }
}
@keyframes wlHalo {
    0%,100% { transform: translate(-50%, -50%) scale(.92); opacity: .7; }
    50%     { transform: translate(-50%, -50%) scale(1.08); opacity: 1; }
}
@keyframes wlRobotIn {
    0%   { opacity: 0; transform: translateY(-46px) scale(.8); }
    60%  { opacity: 1; transform: translateY(8px) scale(1.03); }
    100% { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes wlStep  { to { opacity: 1; transform: none; } }
@keyframes wlSpin  { to { transform: rotate(360deg); } }
@keyframes wlHide  { to { opacity: 0; } }
@keyframes wlShow  { from { opacity: 0; transform: scale(.4); }
                     to   { opacity: 1; transform: scale(1); } }
@keyframes wlRise  {
    0%   { transform: translateY(0); opacity: 0; }
    10%  { opacity: .9; }
    90%  { opacity: .9; }
    100% { transform: translateY(-105vh); opacity: 0; }
}
@keyframes wlGrid  { from { background-position: 0 0; } to { background-position: 0 56px; } }

/* ---------- responsif ---------- */
@media (max-width: 700px) {
    .wl-content {
        grid-template-columns: 1fr;
        justify-items: center;
        gap: 10px;
    }
    .wl-name   { text-align: center; }
    .wl-kicker { justify-content: center; }
    .wl-kicker::before { display: none; }
    .wl-steps  { justify-items: start; width: max-content; margin-left: auto; margin-right: auto; }
    .wl-bar    { margin-left: auto; margin-right: auto; }
}

@media (prefers-reduced-motion: reduce) {
    .wl-robot, .wl-name, .wl-steps li { animation: none; opacity: 1; transform: none; }
    .wl-steps .sp { display: none; }
    .wl-steps .ok { animation: none; opacity: 1; }
    .wl-ring, .wl-halo, .wl-floor::before { animation: none; }
    .wl-particles { display: none; }
}
</style>
"""


# ---------- SVG robot ----------
WELCOME_ROBOT_SVG = """
<svg class="rb" viewBox="0 0 360 360" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="rbWhite" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#FFFFFF"/>
      <stop offset="1" stop-color="#D9D3C3"/>
    </linearGradient>
    <linearGradient id="rbGold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#F0DFA8"/>
      <stop offset="0.6" stop-color="#D4AF37"/>
      <stop offset="1" stop-color="#A88421"/>
    </linearGradient>
    <linearGradient id="rbBeam" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="#D4AF37" stop-opacity=".55"/>
      <stop offset="1" stop-color="#D4AF37" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="rbGlow" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#FFD86B" stop-opacity=".9"/>
      <stop offset="1" stop-color="#FFD86B" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <g class="rb-panel p1">
    <rect x="6" y="46" width="82" height="58" rx="9" fill="rgba(255,255,255,.04)" stroke="#D4AF37" stroke-opacity=".35"/>
    <rect class="rb-bar b1" x="18" y="72" width="9" height="22" rx="2" fill="url(#rbGold)"/>
    <rect class="rb-bar b2" x="33" y="62" width="9" height="32" rx="2" fill="url(#rbGold)"/>
    <rect class="rb-bar b3" x="48" y="68" width="9" height="26" rx="2" fill="url(#rbGold)"/>
    <rect class="rb-bar b4" x="63" y="56" width="9" height="38" rx="2" fill="url(#rbGold)"/>
  </g>

  <g class="rb-panel p2">
    <rect x="272" y="30" width="84" height="60" rx="9" fill="rgba(255,255,255,.04)" stroke="#D4AF37" stroke-opacity=".35"/>
    <polyline class="rb-line" points="282,78 298,60 312,70 330,48 346,40"
              fill="none" stroke="#F0DFA8" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="298" cy="60" r="3" fill="#FFD86B"/>
    <circle cx="330" cy="48" r="3" fill="#FFD86B"/>
    <circle cx="346" cy="40" r="3" fill="#FFD86B"/>
  </g>

  <g class="rb-panel p3">
    <circle cx="48" cy="178" r="20" fill="none" stroke="rgba(255,255,255,.12)" stroke-width="8"/>
    <circle class="rb-donut" cx="48" cy="178" r="20" fill="none" stroke="#D4AF37" stroke-width="8"
            stroke-dasharray="78 126" stroke-linecap="round"/>
  </g>

  <ellipse class="rb-orbit" cx="180" cy="236" rx="150" ry="34" fill="none"
           stroke="#F0DFA8" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="300 120"/>
  <ellipse class="rb-orbit o2" cx="180" cy="236" rx="128" ry="26" fill="none"
           stroke="#D4AF37" stroke-width="1.2" stroke-opacity=".55" stroke-dasharray="6 10"/>

  <polygon class="rb-beam" points="128,318 232,318 214,244 146,244" fill="url(#rbBeam)"/>
  <ellipse cx="180" cy="322" rx="118" ry="18" fill="#0E0E10" stroke="#D4AF37" stroke-opacity=".7"/>
  <ellipse class="rb-pad" cx="180" cy="320" rx="86" ry="12" fill="none" stroke="#F0DFA8" stroke-width="2"/>
  <ellipse cx="180" cy="319" rx="52" ry="7" fill="url(#rbGlow)"/>

  <g class="rb-float">
    <line x1="180" y1="72" x2="192" y2="42" stroke="#D4AF37" stroke-width="3" stroke-linecap="round"/>
    <circle class="rb-ant-glow" cx="192" cy="38" r="16" fill="url(#rbGlow)"/>
    <circle cx="192" cy="38" r="8" fill="#FFD86B"/>

    <circle cx="114" cy="122" r="17" fill="url(#rbGold)"/>
    <circle cx="114" cy="122" r="8" fill="#111"/>
    <circle cx="246" cy="122" r="17" fill="url(#rbGold)"/>
    <circle cx="246" cy="122" r="8" fill="#111"/>
    <rect x="118" y="70" width="124" height="100" rx="42" fill="url(#rbWhite)" stroke="#E9E1CF"/>
    <rect x="130" y="88" width="100" height="64" rx="28" fill="#0A0A0C"/>
    <path d="M146 104 Q160 98 170 104" stroke="rgba(255,255,255,.18)" stroke-width="2" fill="none" stroke-linecap="round"/>

    <g class="rb-eyes">
      <path d="M146 124 Q158 108 170 124" stroke="#F7D874" stroke-width="6" fill="none" stroke-linecap="round"/>
      <path d="M190 124 Q202 108 214 124" stroke="#F7D874" stroke-width="6" fill="none" stroke-linecap="round"/>
    </g>
    <path d="M168 138 Q180 148 192 138" stroke="#F7D874" stroke-width="4.5" fill="none" stroke-linecap="round"/>

    <rect x="166" y="168" width="28" height="12" rx="4" fill="#1B1B1E"/>
    <rect x="132" y="176" width="96" height="90" rx="40" fill="url(#rbWhite)" stroke="#E9E1CF"/>
    <path d="M140 244 Q180 262 220 244" stroke="url(#rbGold)" stroke-width="3" fill="none" stroke-linecap="round"/>

    <rect x="156" y="202" width="48" height="38" rx="10" fill="#0A0A0C" stroke="#D4AF37" stroke-width="2"/>
    <rect class="rb-chest c1" x="166" y="220" width="7" height="10" rx="1.5" fill="#F7D874"/>
    <rect class="rb-chest c2" x="176.5" y="214" width="7" height="16" rx="1.5" fill="#F7D874"/>
    <rect class="rb-chest c3" x="187" y="208" width="7" height="22" rx="1.5" fill="#F7D874"/>

    <g class="rb-arm-r">
      <line x1="224" y1="204" x2="262" y2="228" stroke="#CFC6AE" stroke-width="18" stroke-linecap="round"/>
      <line x1="224" y1="204" x2="262" y2="228" stroke="url(#rbWhite)" stroke-width="14" stroke-linecap="round"/>
      <circle cx="270" cy="232" r="11" fill="url(#rbWhite)" stroke="#E9E1CF"/>
    </g>

    <path class="rb-mot" d="M62 104 Q50 128 62 152" stroke="#F0DFA8" stroke-width="3" fill="none" stroke-linecap="round"/>
    <path class="rb-mot m2" d="M50 96 Q34 128 50 160" stroke="#D4AF37" stroke-width="2.5" fill="none" stroke-linecap="round"/>

    <line x1="138" y1="204" x2="100" y2="176" stroke="#CFC6AE" stroke-width="18" stroke-linecap="round"/>
    <line x1="138" y1="204" x2="100" y2="176" stroke="url(#rbWhite)" stroke-width="14" stroke-linecap="round"/>
    <g class="rb-wave">
      <line x1="100" y1="176" x2="86" y2="134" stroke="#CFC6AE" stroke-width="18" stroke-linecap="round"/>
      <line x1="100" y1="176" x2="86" y2="134" stroke="url(#rbWhite)" stroke-width="14" stroke-linecap="round"/>
      <rect x="66" y="104" width="9" height="22" rx="4.5" fill="url(#rbWhite)" stroke="#E9E1CF" transform="rotate(-18 70 124)"/>
      <rect x="77" y="98" width="9" height="26" rx="4.5" fill="url(#rbWhite)" stroke="#E9E1CF"/>
      <rect x="88" y="100" width="9" height="24" rx="4.5" fill="url(#rbWhite)" stroke="#E9E1CF" transform="rotate(14 92 122)"/>
      <circle cx="84" cy="130" r="12" fill="url(#rbWhite)" stroke="#E9E1CF"/>
    </g>
  </g>

  <path class="rb-sp s1" d="M300 150 l3 9 9 3 -9 3 -3 9 -3 -9 -9 -3 9 -3z" fill="#FFD86B"/>
  <path class="rb-sp s2" d="M40 112 l2 6 6 2 -6 2 -2 6 -2 -6 -6 -2 6 -2z" fill="#F0DFA8"/>
  <path class="rb-sp s3" d="M318 232 l2 6 6 2 -6 2 -2 6 -2 -6 -6 -2 6 -2z" fill="#F0DFA8"/>
  <path class="rb-sp s4" d="M248 24 l2 5 5 2 -5 2 -2 5 -2 -5 -5 -2 5 -2z" fill="#FFD86B"/>
</svg>
"""


# ---------- CSS animasi robot (ditaruh DI DALAM svg) ----------
WELCOME_ROBOT_ANIM = """
.rb-float   { animation: rbFloat 3.6s ease-in-out infinite; }
.rb-wave    { transform-origin: 100px 176px; animation: rbWave .85s ease-in-out infinite alternate; }
.rb-arm-r   { transform-origin: 224px 204px; animation: rbArmR 3.6s ease-in-out infinite; }
.rb-eyes    { transform-origin: 180px 120px; animation: rbBlink 4.2s infinite; }
.rb-ant-glow{ transform-origin: 192px 38px;  animation: rbPulse 1.6s ease-in-out infinite; }

.rb-orbit   { transform-origin: 180px 236px; transform: rotate(-12deg); animation: rbDash 5s linear infinite; }
.rb-orbit.o2{ animation-duration: 9s; animation-direction: reverse; }
.rb-pad     { animation: rbPad 2.4s ease-in-out infinite; transform-origin: 180px 320px; }
.rb-beam    { animation: rbBeam 2.4s ease-in-out infinite; }

.rb-panel   { animation: rbFloat 4.4s ease-in-out infinite; }
.rb-panel.p2{ animation-delay: -1.4s; }
.rb-panel.p3{ animation-delay: -2.6s; }

.rb-bar     { transform-box: fill-box; transform-origin: bottom; animation: rbBar 2.6s ease-in-out infinite; }
.rb-bar.b2  { animation-delay: .2s; }
.rb-bar.b3  { animation-delay: .4s; }
.rb-bar.b4  { animation-delay: .6s; }
.rb-chest   { transform-box: fill-box; transform-origin: bottom; animation: rbBar 1.8s ease-in-out infinite; }
.rb-chest.c2{ animation-delay: .25s; }
.rb-chest.c3{ animation-delay: .5s; }

.rb-line    { stroke-dasharray: 120; animation: rbDraw 3.2s ease-in-out infinite; }
.rb-donut   { transform-origin: 48px 178px; animation: rbSpin 6s linear infinite; }

.rb-sp      { transform-box: fill-box; transform-origin: center; animation: rbTwinkle 2.2s ease-in-out infinite; }
.rb-sp.s2   { animation-delay: .5s; }
.rb-sp.s3   { animation-delay: 1s; }
.rb-sp.s4   { animation-delay: 1.5s; }

.rb-mot     { opacity: 0; animation: rbMot .85s ease-in-out infinite alternate; }
.rb-mot.m2  { animation-delay: .18s; }
@keyframes rbMot { from { opacity: 0; } to { opacity: .85; } }

@keyframes rbFloat  { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-9px); } }
@keyframes rbWave   { from { transform: rotate(-20deg); } to { transform: rotate(16deg); } }
@keyframes rbArmR   { 0%,100% { transform: rotate(0deg); } 50% { transform: rotate(6deg); } }
@keyframes rbBlink  { 0%,92%,100% { transform: scaleY(1); } 95% { transform: scaleY(.08); } }
@keyframes rbPulse  { 0%,100% { transform: scale(.8); opacity: .6; } 50% { transform: scale(1.25); opacity: 1; } }
@keyframes rbDash   { to { stroke-dashoffset: -840; } }
@keyframes rbPad    { 0%,100% { transform: scale(.94); opacity: .6; } 50% { transform: scale(1.04); opacity: 1; } }
@keyframes rbBeam   { 0%,100% { opacity: .55; } 50% { opacity: 1; } }
@keyframes rbBar    { 0%,100% { transform: scaleY(1); } 50% { transform: scaleY(.55); } }
@keyframes rbDraw   { 0% { stroke-dashoffset: 120; } 50%,100% { stroke-dashoffset: 0; } }
@keyframes rbSpin   { to { transform: rotate(360deg); } }
@keyframes rbTwinkle{ 0%,100% { transform: scale(.4); opacity: .2; } 50% { transform: scale(1.15); opacity: 1; } }
@media (prefers-reduced-motion: reduce) {
    * { animation: none !important; }
}
"""

# ---------- CSS ukuran robot (di luar svg) ----------
WELCOME_ROBOT_CSS = """
<style>
.rb {
    width: min(40vw, 400px, 62vh);
    height: auto;
    display: block;
    filter: drop-shadow(0 0 26px rgba(212,175,55,.22));
}
@media (max-width: 700px) {
    .rb { width: min(66vw, 280px, 38vh); }
}
</style>
"""


def robot_img():
    """SVG robot dibungkus <img> data-URI karena st.html membuang tag <svg>."""
    import base64
    svg = WELCOME_ROBOT_SVG.replace('<svg class="rb" ', '<svg ', 1)
    svg = svg.replace("<defs>", "<defs><style>" + WELCOME_ROBOT_ANIM + "</style>", 1)
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="rb" alt="Robot AI" src="data:image/svg+xml;base64,{b64}">'


# ---------- fungsi halaman welcome ----------
def welcome_page():
    """Layar sambutan: robot AI melambai + nama pengguna + langkah pemuatan."""

    bar_dur = WELCOME_TOTAL - WELCOME_NAME_DELAY - 0.5
    out_delay = WELCOME_TOTAL - 0.5

    css = (
        (WELCOME_CSS + WELCOME_ROBOT_CSS)
        .replace("__NAME_DELAY__", f"{WELCOME_NAME_DELAY:.2f}")
        .replace("__BAR__", f"{bar_dur:.2f}")
        .replace("__OUT__", f"{out_delay:.2f}")
    )

    st.markdown(css, unsafe_allow_html=True)

    safe_name = html.escape(st.session_state.username)

    # partikel emas yang naik pelan (posisi acak tetap)
    rnd = random.Random(7)
    particles = "".join(
        f'<i style="left:{rnd.uniform(3, 97):.0f}%;'
        f'width:{(s := rnd.choice([3, 4, 5]))}px;height:{s}px;'
        f'animation-duration:{rnd.uniform(7, 13):.1f}s;'
        f'animation-delay:-{rnd.uniform(0, 10):.1f}s"></i>'
        for _ in range(16)
    )

    steps = [
        "Memuat engine data mining",
        "Menyiapkan modul analisis",
        "Mengaktifkan AI Guide",
    ]
    steps_html = "".join(
        f'<li style="--i:{i}"><span class="st"><b class="sp"></b>'
        f'<b class="ok"></b></span>{html.escape(t)}</li>'
        for i, t in enumerate(steps)
    )

    render_html(f"""
        <div class="wl">
            <div class="wl-floor"></div>
            <div class="wl-particles">{particles}</div>

            <div class="wl-content">

                <div class="wl-robot">
                    <div class="wl-halo"></div>
                    <div class="wl-ring"></div>
                    <div class="wl-ring r2"></div>
                    {robot_img()}
                </div>

                <div class="wl-name">
                    <div class="wl-kicker">SELAMAT DATANG</div>

                    <div class="wl-user">
                        <span>{safe_name}</span>
                    </div>

                    <div class="wl-sub">Menyiapkan workspace analisismu…</div>

                    <ul class="wl-steps">{steps_html}</ul>

                    <div class="wl-bar"><i></i></div>
                </div>

            </div>
        </div>
    """)

    time.sleep(WELCOME_TOTAL)

    st.session_state.show_welcome = False
    st.rerun()

# =========================================================
# 11. MENJALANKAN APLIKASI
# =========================================================


if st.session_state.logged_in:

    if st.session_state.get("show_welcome", False):  # [BARU]
        welcome_page()
    else:
        dashboard_page()

        render_html("""
            <div class="footer">
                DATA MINING ANALYTICS PLATFORM
                &nbsp;&nbsp; · &nbsp;&nbsp;
                ACADEMIC DATA ANALYSIS WORKSPACE
            </div>
        """)

else:
    landing_page()