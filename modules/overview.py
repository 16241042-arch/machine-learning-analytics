import math
from urllib.parse import quote

import streamlit as st

from .common import (
    MODULES,
    chips,
    esc,
    go_to,
    ui,
    table,
)

# =============================================================
# 0. CSS KHUSUS OVERVIEW - FUTURISTIC DARK GOLD
# =============================================================

OVERVIEW_CSS = """
<style>
/* ---------- BANNER ---------- */
.ov-banner{
  position:relative; overflow:hidden; text-align:center;
  padding:30px 30px 28px; margin-bottom:18px; border-radius:22px;
  background:
    radial-gradient(560px 200px at 50% 0%, rgba(212,175,55,.22), transparent 70%),
    radial-gradient(400px 160px at 100% 100%, rgba(212,175,55,.08), transparent 70%),
    linear-gradient(135deg,#1A1A1F,#0E0E11);
  border:1px solid var(--ln);
  box-shadow:0 24px 60px rgba(0,0,0,.45);
}
.ov-banner::after{
  content:""; position:absolute; left:50%; bottom:0; width:52%; height:2px;
  transform:translateX(-50%);
  background:linear-gradient(90deg,transparent,var(--gold),transparent);
  box-shadow:0 0 22px rgba(212,175,55,.8);
}
.ov-banner > i{ position:absolute; width:20px; height:20px; border:2px solid var(--gold); opacity:.7; }
.ov-banner > i.tl{ top:12px; left:12px; border-right:0; border-bottom:0; border-top-left-radius:8px; }
.ov-banner > i.tr{ top:12px; right:12px; border-left:0; border-bottom:0; border-top-right-radius:8px; }
.ov-banner > i.bl{ bottom:12px; left:12px; border-right:0; border-top:0; border-bottom-left-radius:8px; }
.ov-banner > i.br{ bottom:12px; right:12px; border-left:0; border-top:0; border-bottom-right-radius:8px; }
.ov-banner-title{
  color:#fff; font-size:30px; font-weight:800; letter-spacing:3px;
  text-transform:uppercase; margin:10px 0;
  text-shadow:0 0 28px rgba(212,175,55,.25);
}
.ov-banner-title span{
  background:linear-gradient(90deg,#F0DFA8,#D4AF37);
  -webkit-background-clip:text; background-clip:text; color:transparent;
}
.ov-banner .dx-desc{ margin:0 auto; text-align:center; max-width:760px; }
.ov-banner .dx-chips{ justify-content:center; }

/* ---------- STRIP STATUS ---------- */
.ov-strip{
  display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:0;
  margin-bottom:18px; border-radius:18px; overflow:hidden;
  background:linear-gradient(160deg,#16161A,#111113);
  border:1px solid var(--ln); box-shadow:0 14px 34px rgba(0,0,0,.30);
}
.ov-cell{ padding:18px 16px; text-align:center; border-right:1px solid var(--ln2); min-width:0; }
.ov-cell:last-child{ border-right:0; }
.ov-cell small{ display:block; color:var(--mu); font-size:9.5px; font-weight:700; letter-spacing:1.2px; text-transform:uppercase; }
.ov-cell b{
  display:block; color:#fff; font-size:22px; font-weight:800; margin:8px 0 4px; line-height:1.2;
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
}
.ov-cell span{ display:block; color:var(--dim); font-size:10.5px; }
.ov-cell.ok b{ color:var(--ok); } .ov-cell.warn b{ color:var(--warn); }
.ov-cell.gold b{ background:linear-gradient(90deg,#F0DFA8,#D4AF37); -webkit-background-clip:text; background-clip:text; color:transparent; }

/* ---------- PANEL ---------- */
.ov-pn{ padding:0 22px 22px !important; overflow:hidden; margin-bottom:16px; position:relative; }
.ov-ph{
  display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:6px 12px;
  margin:0 -22px 16px; padding:13px 22px;
  background:linear-gradient(90deg,rgba(212,175,55,.20),transparent 85%);
  border-bottom:1px solid var(--ln);
}
.ov-ph-l{ display:flex; align-items:center; gap:10px; flex:1 1 auto; min-width:0; }
.ov-ph-l::before{
  content:""; flex:none; width:0; height:0;
  border-left:7px solid var(--gold);
  border-top:5px solid transparent; border-bottom:5px solid transparent;
  filter:drop-shadow(0 0 5px rgba(212,175,55,.8));
}
.ov-pt{ color:#fff; font-size:13.5px; font-weight:800; letter-spacing:.9px; text-transform:uppercase; }
.ov-ps{ color:var(--mu); font-size:11px; margin-top:2px; }
.ov-ph .dx-demo{ flex:none; font-size:8.5px; padding:2px 9px; }

/* ---------- BAR ---------- */
.ov-row{ display:flex; align-items:center; gap:10px; margin:13px 0; }
.ov-row label{ flex:0 0 88px; color:#CFCABD; font-size:12px; font-weight:600; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.ov-track{ flex:1; min-width:30px; height:8px; border-radius:6px; background:rgba(255,255,255,.07); overflow:hidden; }
.ov-track i{
  display:block; height:100%; border-radius:6px;
  background:linear-gradient(90deg,#B8921F,#D4AF37 60%,#E8D5A3);
  box-shadow:0 0 12px rgba(212,175,55,.5);
}
.ov-track i.dim{ background:rgba(255,255,255,.14); box-shadow:none; }
.ov-track i.bad{ background:linear-gradient(90deg,#B45309,#F87171); box-shadow:0 0 12px rgba(248,113,113,.4); }
.ov-val{ flex:0 0 50px; text-align:right; color:var(--gold2); font-size:11.5px; font-weight:700; white-space:nowrap; }
.ov-val.off{ color:var(--dim); }
.ov-ghost{ opacity:.55; }
.ov-empty{ color:var(--mu); font-size:12.5px; line-height:1.7; padding:8px 0; }
.ov-empty b{ color:var(--ok); }

/* ---------- DONUT ---------- */
.ov-donut{ display:flex; align-items:center; justify-content:center; flex-wrap:wrap; gap:16px; }
.ov-donut svg{ width:118px; height:118px; flex:none; filter:drop-shadow(0 0 14px rgba(212,175,55,.25)); }
.ov-donut .t1{ fill:#fff; font-size:19px; font-weight:800; }
.ov-donut .t2{ fill:#8C897F; font-size:7.5px; font-weight:700; letter-spacing:1px; }
.ov-leg{ display:flex; flex-direction:column; gap:12px; min-width:110px; }
.ov-leg div{ display:flex; align-items:center; gap:9px; color:#CFCABD; font-size:12px; }
.ov-leg i{ width:10px; height:10px; border-radius:3px; flex:none; }
.ov-leg b{ color:#fff; margin-left:auto; padding-left:10px; }

/* ---------- COMMAND CENTER ---------- */
.ov-cc{ display:grid; grid-template-columns:minmax(240px,300px) minmax(0,1fr); gap:34px; align-items:center; padding:6px 0 2px; }
.ov-cc-orb{
  display:flex; flex-direction:column; align-items:center; gap:18px;
  background:radial-gradient(240px 240px at 50% 45%, rgba(212,175,55,.12), transparent 70%);
}
.ov-orb{ position:relative; width:240px; height:240px; display:grid; place-items:center; }
.ov-ring{ position:absolute; inset:0; border-radius:50%; }
.ov-ring.r1{ border:1px dashed rgba(212,175,55,.38); animation:ovspin 40s linear infinite; }
.ov-ring.r1 i{ position:absolute; width:8px; height:8px; border-radius:50%; background:var(--gold); box-shadow:0 0 12px var(--gold); }
.ov-ring.r1 i:nth-child(1){ top:-4px; left:calc(50% - 4px); }
.ov-ring.r1 i:nth-child(2){ bottom:-4px; left:calc(50% - 4px); opacity:.55; }
.ov-ring.r2{
  inset:15px;
  background:conic-gradient(var(--gold) calc(var(--pct) * 1%), rgba(255,255,255,.07) 0);
  -webkit-mask:radial-gradient(farthest-side, transparent calc(100% - 8px), #000 calc(100% - 7px));
          mask:radial-gradient(farthest-side, transparent calc(100% - 8px), #000 calc(100% - 7px));
  filter:drop-shadow(0 0 10px rgba(212,175,55,.6));
}
.ov-ring.r3{ inset:32px; border:1px dotted var(--ln); animation:ovspin 26s linear infinite reverse; }
.ov-core{
  position:relative; width:148px; height:148px; border-radius:50%;
  display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center;
  background:radial-gradient(circle at 34% 28%, #51451F 0%, #1C1A13 55%, #0B0B0D 100%);
  border:1px solid rgba(212,175,55,.6);
  box-shadow:0 0 50px rgba(212,175,55,.32), inset 0 2px 16px rgba(255,255,255,.14);
}
.ov-core-k{ color:var(--gold); font-size:8.5px; font-weight:800; letter-spacing:2.4px; }
.ov-core-t{ color:#fff; font-size:20px; font-weight:800; margin:4px 0 2px; }
.ov-core-p{
  font-size:26px; font-weight:800; line-height:1.1;
  background:linear-gradient(90deg,#F0DFA8,#D4AF37);
  -webkit-background-clip:text; background-clip:text; color:transparent;
}
.ov-core-s{ color:var(--mu); font-size:9px; letter-spacing:1.6px; margin-top:2px; }
.ov-hubname{
  max-width:260px; text-align:center; color:var(--gold2); font-size:11.5px; font-weight:700;
  padding:6px 16px; border-radius:30px; background:rgba(212,175,55,.08); border:1px solid rgba(212,175,55,.28);
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
}

/* ---------- STEPPER ---------- */
.ov-st{ position:relative; display:flex; gap:16px; padding-bottom:22px; align-items:flex-start; }
.ov-st:last-child{ padding-bottom:0; }
.ov-st::before{ content:""; position:absolute; left:15px; top:34px; bottom:4px; width:2px; background:rgba(255,255,255,.08); }
.ov-st:last-child::before{ display:none; }
.ov-st.done::before{ background:linear-gradient(var(--gold),rgba(212,175,55,.25)); box-shadow:0 0 8px rgba(212,175,55,.4); }
.ov-sn{
  width:32px; height:32px; border-radius:50%; flex:none; display:grid; place-items:center;
  font-size:12px; font-weight:800; color:var(--dim); background:#141417; border:1px solid var(--ln2);
}
.ov-st.done .ov-sn{ background:linear-gradient(135deg,#F0DFA8,#D4AF37); color:#0B0B0D; border-color:transparent; box-shadow:0 0 16px rgba(212,175,55,.55); }
.ov-st.now .ov-sn{ border-color:var(--gold); color:var(--gold2); animation:ovpulse 1.8s ease-in-out infinite; }
.ov-sb{ flex:1 1 auto; min-width:0; }
.ov-sb b{ display:block; color:#fff; font-size:14px; }
.ov-sb span{ display:block; color:var(--mu); font-size:12px; margin-top:3px; line-height:1.5; }
.ov-stag{ flex:none; margin-left:auto; padding-left:8px; font-size:9.5px; font-weight:800; letter-spacing:1px; color:var(--dim); white-space:nowrap; padding-top:4px; }
.ov-st.done .ov-stag{ color:var(--ok); }
.ov-st.now .ov-stag{ color:var(--gold); }

/* ---------- KARTU MODUL ---------- */
[class*="st-key-ov_node_"]{
  position:relative; min-height:210px; padding:16px 14px 14px; gap:.5rem !important;
  border-radius:16px; border:1px solid var(--ln2);
  background:linear-gradient(160deg,#18181C,#101012);
  transition:border-color .2s, transform .2s, box-shadow .2s;
}
[class*="st-key-ov_node_"]:hover{
  border-color:rgba(212,175,55,.6); transform:translateY(-3px);
  box-shadow:0 14px 34px rgba(212,175,55,.16);
}
.ov-n-top{ display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; }
.ov-n-num{ color:var(--gold); font-size:9.5px; font-weight:800; letter-spacing:1.8px; }
.ov-ic{
  width:40px; height:40px; border-radius:12px; flex:none;
  background-color:rgba(212,175,55,.12); border:1px solid var(--ln);
  background-repeat:no-repeat; background-position:center; background-size:21px 21px;
  box-shadow:0 0 16px rgba(212,175,55,.15);
}
.ov-n-name{ color:#fff; font-size:13px; font-weight:800; line-height:1.4; min-height:54px; }
.ov-n-sub{ color:var(--mu); font-size:11px; line-height:1.55; margin:2px 0 6px; min-height:52px; }

/* ---------- LAPORAN ---------- */
.ov-rep{
  display:flex; align-items:center; gap:16px; padding:15px 18px; margin-bottom:10px;
  border-radius:12px; background:rgba(255,255,255,.03); border:1px solid var(--ln2);
  transition:border-color .2s, transform .2s;
}
.ov-rep:hover{ border-color:var(--ln); transform:translateX(3px); }
.ov-rep:last-child{ margin-bottom:0; }
.ov-rep-no{
  flex:none; width:46px; height:36px; display:grid; place-items:center;
  color:var(--gold2); font-size:13px; font-weight:800;
  background:rgba(212,175,55,.12);
  clip-path:polygon(14% 0,100% 0,86% 100%,0 100%);
}
.ov-rep.ok .ov-rep-no{ color:#0B0B0D; background:linear-gradient(135deg,#F0DFA8,#D4AF37); }
.ov-rep b{ display:block; color:#fff; font-size:13.5px; }
.ov-rep span{ display:block; color:var(--mu); font-size:12px; margin-top:3px; line-height:1.6; }

@keyframes ovspin{ to{ transform:rotate(360deg); } }
@keyframes ovpulse{
  0%,100%{ box-shadow:0 0 0 0 rgba(212,175,55,.45); }
  50%{ box-shadow:0 0 0 7px rgba(212,175,55,0); }
}
@media (max-width:900px){
  .ov-banner-title{ font-size:21px; letter-spacing:1.4px; }
  .ov-strip{ grid-template-columns:repeat(2,minmax(0,1fr)); }
  .ov-cell{ border-bottom:1px solid var(--ln2); }
}
@media (max-width:760px){
  .ov-cc{ grid-template-columns:1fr; gap:24px; }
}
@media (prefers-reduced-motion:reduce){
  .ov-ring, .ov-st.now .ov-sn{ animation:none !important; }
}
</style>
"""


# =============================================================
# 1. IKON MODUL (CSS background-image, tidak lewat tag <svg>)
# =============================================================

_ICON_PATHS = [
    # 0 - Dataset & EDA (database)
    "<ellipse cx='12' cy='5' rx='8' ry='3'/>"
    "<path d='M4 5v6c0 1.7 3.6 3 8 3s8-1.3 8-3V5'/>"
    "<path d='M4 11v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6'/>",
    # 1 - Preprocessing (filter)
    "<path d='M3 5h18l-7 8v6l-4-2v-4z'/>",
    # 2 - Feature selection & splitting (sliders)
    "<path d='M4 6h8M18 6h2M4 12h2M12 12h8M4 18h10M20 18h0'/>"
    "<circle cx='15' cy='6' r='2'/><circle cx='9' cy='12' r='2'/>"
    "<circle cx='17' cy='18' r='2'/>",
    # 3 - Modeling & evaluation (cpu)
    "<rect x='6' y='6' width='12' height='12' rx='2'/>"
    "<rect x='9.5' y='9.5' width='5' height='5'/>"
    "<path d='M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3'/>",
    # 4 - Final analysis & prediction (target)
    "<circle cx='12' cy='12' r='9'/><circle cx='12' cy='12' r='5'/>"
    "<circle cx='12' cy='12' r='1.3'/>",
]


def _icon_css():
    """Membangun CSS ikon modul dari data URI SVG (warna emas)."""

    rules = []

    for n, path in enumerate(_ICON_PATHS):
        svg = (
            "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' "
            "fill='none' stroke='#D4AF37' stroke-width='1.8' "
            "stroke-linecap='round' stroke-linejoin='round'>"
            f"{path}</svg>"
        )
        rules.append(
            f'.ov-ic.i{n}{{background-image:url("data:image/svg+xml,{quote(svg)}");}}'
        )

    return "<style>" + "".join(rules) + "</style>"


# =============================================================
# 2. HELPERS
# =============================================================

def _count_items(value):
    if isinstance(value, (dict, list, tuple, set)):
        return len(value)
    return 0


def _has_content(value):
    if value is None:
        return False
    if hasattr(value, "empty"):
        return not value.empty
    if isinstance(value, (dict, list, tuple, set, str)):
        return len(value) > 0
    return True


def _get_analysis_status(has_dataset, model_count, has_evaluation):

    if not has_dataset:
        return ("Idle", "Mulai dengan mengunggah dataset di Modul 01", "warn")

    if has_evaluation:
        return ("Evaluated", "Hasil evaluasi tersedia di workspace", "ok")

    if model_count > 0:
        return ("Model Trained", "Model tersedia dan menunggu evaluasi", "ok")

    return ("Ready", "Dataset tersedia dan siap dianalisis", "ok")


def _panel(title, subtitle, body, tag=""):
    ui(
        f'<div class="dx-card ov-pn">'
        f'<div class="ov-ph">'
        f'<div class="ov-ph-l"><div>'
        f'<div class="ov-pt">{esc(title)}</div>'
        f'<div class="ov-ps">{esc(subtitle)}</div>'
        f'</div></div>'
        f'{tag}'
        f'</div>'
        f'{body}'
        f'</div>'
    )


def _bar_row(label, percent, text, active=True, tone=""):
    try:
        percent = float(percent)
    except (TypeError, ValueError):
        percent = 0

    percent = max(0, min(100, percent))
    cls = tone if active else "dim"

    return (
        f'<div class="ov-row">'
        f'<label title="{esc(label)}">{esc(label)}</label>'
        f'<div class="ov-track">'
        f'<i class="{cls}" style="width:{percent:.2f}%"></i>'
        f'</div>'
        f'<div class="ov-val {"" if active else "off"}">{esc(text)}</div>'
        f'</div>'
    )


def _donut(pct_a, center_top, center_sub):
    """Donut SVG: bagian A (emas) di atas bagian B (biru)."""

    r = 42
    c = 2 * math.pi * r
    a = c * max(0, min(100, pct_a)) / 100

    return (
        '<svg viewBox="0 0 120 120">'
        f'<circle cx="60" cy="60" r="{r}" fill="none" '
        'stroke="#60A5FA" stroke-width="12" opacity=".85"/>'
        f'<circle cx="60" cy="60" r="{r}" fill="none" stroke="#D4AF37" '
        f'stroke-width="12" stroke-dasharray="{a:.2f} {c - a:.2f}" '
        'transform="rotate(-90 60 60)"/>'
        f'<text x="60" y="58" text-anchor="middle" class="t1">'
        f'{esc(center_top)}</text>'
        f'<text x="60" y="72" text-anchor="middle" class="t2">'
        f'{esc(center_sub)}</text>'
        '</svg>'
    )


# =============================================================
# 3. DATA WORKSPACE
# =============================================================

def _get_workspace_data():

    username = st.session_state.get("username", "User")
    df = st.session_state.get("df_work")
    ds_name = st.session_state.get("ds_name")

    split = st.session_state.get("split")
    split_info = st.session_state.get("m3_split_info", {})

    models = st.session_state.get("models", {})
    results = st.session_state.get("results", {})

    target = st.session_state.get("target")

    has_dataset = (
        df is not None
        and hasattr(df, "shape")
        and len(df.shape) == 2
        and df.shape[0] > 0
        and df.shape[1] > 0
    )

    has_split = (
        isinstance(split, dict)
        and all(
            key in split
            for key in (
                "X_train", "X_test", "y_train",
                "y_test", "features", "target",
            )
        )
    )

    model_count = _count_items(models)
    has_evaluation = _has_content(results)

    if not target and has_split:
        target = split.get("target")

    steps_done = [
        has_dataset,
        has_split,
        model_count > 0,
        has_evaluation,
    ]

    progress = int(sum(steps_done) / len(steps_done) * 100)

    return {
        "username": username,
        "df": df,
        "ds_name": ds_name,
        "target": target,
        "has_dataset": has_dataset,
        "has_split": has_split,
        "split_info": split_info,
        "model_count": model_count,
        "has_evaluation": has_evaluation,
        "steps_done": steps_done,
        "progress": progress,
    }


# =============================================================
# 4. BANNER + STRIP STATUS
# =============================================================

def _render_banner(data):

    user = esc(data["username"])

    welcome_status = (
        "Dataset tersedia"
        if data["has_dataset"]
        else "Menunggu dataset"
    )

    ui(f"""
    <div class="ov-banner">
        <i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i>

        <div class="dx-eyebrow">MACHINE LEARNING ANALYTICS</div>

        <div class="ov-banner-title">
            Data Mining <span>Overview Dashboard</span>
        </div>

        <div class="dx-desc">
            Selamat datang, <b style="color:#fff">{user}</b>.
            Pantau kondisi dataset, model, dan hasil evaluasi
            dalam satu layar, lalu lanjutkan ke modul analisis
            yang kamu butuhkan.
        </div>

        {chips([
            "5 modul terintegrasi",
            "End-to-End Data Mining",
            f"Status: {welcome_status}",
        ])}
    </div>
    """)


def _render_strip(data):

    status, status_desc, status_color = _get_analysis_status(
        data["has_dataset"],
        data["model_count"],
        data["has_evaluation"],
    )

    df = data["df"]

    ds_name = (
        str(data["ds_name"])
        if data["has_dataset"] and data["ds_name"]
        else "Belum ada"
    )

    n_rows = f"{df.shape[0]:,}" if data["has_dataset"] else "—"
    n_cols = f"{df.shape[1]:,}" if data["has_dataset"] else "—"

    cells = [
        ("Active Dataset", ds_name, "Dataset aktif", ""),
        ("Observasi", n_rows, "Jumlah baris data", ""),
        ("Variabel", n_cols, "Jumlah kolom data", ""),
        ("Trained Models", str(data["model_count"]), "Model tersimpan", "gold"),
        ("Analysis Status", status, status_desc, status_color),
    ]

    html = "".join(
        f'<div class="ov-cell {cls}">'
        f'<small>{esc(label)}</small>'
        f'<b title="{esc(value)}">{esc(value)}</b>'
        f'<span>{esc(foot)}</span>'
        f'</div>'
        for label, value, foot, cls in cells
    )

    ui(f'<div class="ov-strip">{html}</div>')


# =============================================================
# 5. COMMAND CENTER (ORB + PIPELINE)
# =============================================================

def _stepper_html(data):

    steps = [
        ("Dataset", "Unggah dan pahami dataset (Modul 01)"),
        ("Data splitting", "Bagi data latih dan uji (Modul 03)"),
        ("Model training", "Latih model klasifikasi (Modul 04)"),
        ("Evaluasi model", "Bandingkan performa model (Modul 04)"),
    ]

    current_found = False
    html = ""

    for n, ((title, desc), done) in enumerate(
        zip(steps, data["steps_done"]), start=1
    ):
        if done:
            cls, label, mark = "done", "SELESAI", "✓"
        elif not current_found:
            cls, label, mark = "now", "BERIKUTNYA", str(n)
            current_found = True
        else:
            cls, label, mark = "", "MENUNGGU", str(n)

        html += (
            f'<div class="ov-st {cls}">'
            f'<div class="ov-sn">{mark}</div>'
            f'<div class="ov-sb"><b>{esc(title)}</b>'
            f'<span>{esc(desc)}</span></div>'
            f'<div class="ov-stag">{label}</div>'
            f'</div>'
        )

    return html


def _render_command_center(data):

    status, _, _ = _get_analysis_status(
        data["has_dataset"],
        data["model_count"],
        data["has_evaluation"],
    )

    ds_label = (
        str(data["ds_name"])
        if data["has_dataset"] and data["ds_name"]
        else "Belum ada dataset aktif"
    )

    body = (
        '<div class="ov-cc">'

        '<div class="ov-cc-orb">'
        f'<div class="ov-orb" style="--pct:{data["progress"]}">'
        '<div class="ov-ring r1"><i></i><i></i></div>'
        '<div class="ov-ring r2"></div>'
        '<div class="ov-ring r3"></div>'
        '<div class="ov-core">'
        '<span class="ov-core-k">DATA MINING</span>'
        '<span class="ov-core-t">Workspace</span>'
        f'<span class="ov-core-p">{data["progress"]}%</span>'
        f'<span class="ov-core-s">{esc(status.upper())}</span>'
        '</div>'
        '</div>'
        f'<div class="ov-hubname">{esc(ds_label)}</div>'
        '</div>'

        f'<div class="ov-cc-steps">{_stepper_html(data)}</div>'

        '</div>'
    )

    _panel(
        "Workspace Command Center",
        "Progres pipeline Data Mining dari dataset hingga evaluasi",
        body,
    )


# =============================================================
# 6. KARTU MODUL
# =============================================================

def _module_node(i, mod):

    name, icon, desc, subs = mod

    description = (
        str(desc)
        if desc
        else "Lanjutkan tahapan analisis pada modul ini."
    )

    with st.container(key=f"ov_node_{i}"):

        ui(f"""
        <div class="ov-n-top">
            <span class="ov-n-num">MODUL {i + 1:02d}</span>
            <span class="ov-ic i{i % len(_ICON_PATHS)}"></span>
        </div>

        <div class="ov-n-name">{esc(name)}</div>

        <div class="ov-n-sub">{esc(description)}</div>
        """)

        st.button(
            "Buka  →",
            key=f"overview_btnmod_{i}",
            on_click=go_to,
            args=(name,),
            use_container_width=True,
        )


def _render_modules():

    _panel(
        "Analysis Modules",
        "Pilih modul sesuai tahapan analisis yang ingin dikerjakan",
        "",
    )

    cols = st.columns(len(MODULES), gap="small")

    for i, col in enumerate(cols):
        with col:
            _module_node(i, MODULES[i])

    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)


# =============================================================
# 7. PANEL INSIGHT
# =============================================================

def _render_composition(data):

    df = data["df"]

    if data["has_dataset"]:
        try:
            n_cols = df.shape[1]
            n_num = int(df.select_dtypes(include="number").shape[1])
            n_non = n_cols - n_num
            pct = n_num / max(n_cols, 1) * 100

            top, sub = str(n_cols), "VARIABEL"
            n_num_txt, n_non_txt = str(n_num), str(n_non)

            body = (
                '<div class="ov-donut">'
                f'{_donut(pct, top, sub)}'
                '<div class="ov-leg">'
                f'<div><i style="background:#D4AF37"></i>Numerik<b>{n_num_txt}</b></div>'
                f'<div><i style="background:#60A5FA"></i>Non-numerik<b>{n_non_txt}</b></div>'
                '</div></div>'
            )

        except Exception:
            body = '<div class="ov-empty">Komposisi variabel belum dapat dihitung.</div>'

    else:
        body = '<div class="ov-empty">Belum ada dataset untuk ditampilkan.</div>'

    _panel(
        "Dataset Composition",
        "Komposisi tipe variabel",
        body,
    )

def _render_target_distribution(data):

    df = data["df"]
    target = data["target"]

    if (
        data["has_dataset"]
        and target is not None
        and str(target) in df.columns
    ):
        try:
            vc = df[target].value_counts(dropna=False).head(6)
            total = max(int(len(df)), 1)

            body = "".join(
                _bar_row(
                    str(label)[:14],
                    count / total * 100,
                    f"{count / total * 100:.0f}%",
                )
                for label, count in vc.items()
            )

        except Exception:
            body = '<div class="ov-empty">Distribusi target belum dapat dihitung.</div>'

    elif data["has_dataset"]:
        body = (
            '<div class="ov-empty">'
            'Variabel target belum ditentukan. '
            'Tentukan target pada Modul 02 untuk melihat distribusinya.'
            '</div>'
        )

    else:
        body = '<div class="ov-empty">Belum ada dataset untuk ditampilkan.</div>'

    _panel(
        "Target Distribution",
        "Sebaran kelas variabel target",
        body,
    )

def _render_quality(data):

    df = data["df"]

    if data["has_dataset"]:
        try:
            miss = (df.isna().mean() * 100).sort_values(ascending=False)
            miss = miss[miss > 0].head(5)

            if miss.empty:
                body = (
                    '<div class="ov-empty"><b>✓ Data lengkap.</b> '
                    'Tidak ditemukan missing value pada dataset aktif.</div>'
                )
            else:
                body = "".join(
                    _bar_row(
                        str(col)[:14],
                        pct,
                        f"{pct:.1f}%",
                        tone="bad",
                    )
                    for col, pct in miss.items()
                )

        except Exception:
            body = '<div class="ov-empty">Kualitas data belum dapat dihitung.</div>'

    else:
        body = '<div class="ov-empty">Belum ada dataset untuk diperiksa.</div>'

    _panel(
        "Data Quality",
        "Missing value tertinggi",
        body,
    )

# =============================================================
# 8. DATASET, LAPORAN, AKTIVITAS
# =============================================================

def _render_active_dataset(data):

    df = data["df"]
    ds_name = data["ds_name"]
    target = data["target"]

    if data["has_dataset"]:

        extension = (
            str(ds_name).rsplit(".", 1)[-1].upper()
            if ds_name and "." in str(ds_name)
            else "Tidak diketahui"
        )

        target_value = (
            str(target)
            if target is not None and str(target).strip()
            else "Belum ditentukan"
        )

        split_status = (
            "Sudah dilakukan" if data["has_split"] else "Belum dilakukan"
        )

        split_ratio = (
            data["split_info"].get("ratio", "—")
            if isinstance(data["split_info"], dict)
            else "—"
        )

        rows = [
            ("Nama dataset", ds_name or "Tanpa nama"),
            ("Format", extension),
            ("Observasi", f"{df.shape[0]:,}"),
            ("Variabel", f"{df.shape[1]:,}"),
            ("Target", target_value),
            ("Data splitting", split_status),
            ("Rasio training : testing", split_ratio if data["has_split"] else "—"),
        ]

    else:

        rows = [
            ("Nama dataset", "Belum tersedia"),
            ("Format", "—"),
            ("Observasi", "—"),
            ("Variabel", "—"),
            ("Target", "Belum ditentukan"),
            ("Data splitting", "Belum dilakukan"),
            ("Rasio training : testing", "—"),
        ]

    body = table(
        ["Atribut", "Nilai"],
        [(esc(key), esc(value)) for key, value in rows],
    )

    _panel("Active Dataset", "Dataset yang sedang digunakan", body)

def _render_activities():

    activity = st.session_state.get("activity", [])

    if isinstance(activity, (list, tuple)) and activity:
        items = [
            (str(message), "Aktivitas terbaru", "ok")
            for message in activity[:5]
        ]
    else:
        items = [
            (
                "Belum ada aktivitas",
                "Aktivitas pengguna akan muncul di sini",
                "",
            )
        ]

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

    _panel(
        "Recent Activities",
        "Aktivitas terbaru pengguna",
        f'<div class="dx-tlwrap">{timeline}</div>',
    )
    
# =============================================================
# 9. MAIN OVERVIEW
# =============================================================

def render():

    st.markdown(OVERVIEW_CSS + _icon_css(), unsafe_allow_html=True)

    data = _get_workspace_data()

    # 1. Banner
    _render_banner(data)

    # 2. Strip status
    _render_strip(data)

    # 3. Command center (orb + pipeline)
    _render_command_center(data)

    # 4. Modul
    _render_modules()

    # 5. Insight data
    c1, c2, c3 = st.columns(3, gap="medium")

    with c1:
        _render_composition(data)

    with c2:
        _render_target_distribution(data)

    with c3:
        _render_quality(data)

    # 6. Dataset dan aktivitas
    left, right = st.columns([1, 1.15], gap="medium")

    with left:
        _render_active_dataset(data)

    with right:
        _render_activities()

    # Ruang kosong agar tidak tertutup tombol AI Guide
    st.markdown('<div style="height:90px"></div>', unsafe_allow_html=True)


main = render