"""Grafik SVG murni (tanpa dependensi tambahan) untuk tema Dark Gold."""
import math
import random

GOLD, GOLD2 = "#D4AF37", "#E8D5A3"
BLUE, GREEN, RED, VIOLET, AMBER = "#60A5FA", "#4ADE80", "#F87171", "#A78BFA", "#FBBF24"
PAL = [GOLD, BLUE, GREEN, RED, VIOLET, AMBER]
BASE = "#17171B"


def _n(v):
    return f"{round(v, 2):g}"


def _svg(w, h, inner):
    return (
        f'<svg class="ch" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid meet" '
        f'xmlns="http://www.w3.org/2000/svg">{inner}</svg>'
    )


def _mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3))


def blobs(centers, n=45, sd=0.65, seed=3):
    r = random.Random(seed)
    return {
        f"Cluster {i + 1}": [(r.gauss(cx, sd), r.gauss(cy, sd)) for _ in range(n)]
        for i, (cx, cy) in enumerate(centers)
    }


def normal(mu, sd, a, b, n=70):
    out = []
    for i in range(n + 1):
        x = a + (b - a) * i / n
        out.append((x, math.exp(-0.5 * ((x - mu) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))))
    return out


def plot(series, xt=None, xr=None, yr=None, w=640, h=320, kind="line", area=False,
         markers=False, hl=(), vl=(), segs=(), xlabel="", ylabel="", colors=None):
    """series: {nama: [(x, y), ...]} | kind: 'line' atau 'dot'.
    hl: [(y, label, warna)] | vl: [(x, label, warna)] | segs: [((x1,y1),(x2,y2),warna,dash)]"""
    multi = len(series) > 1
    L, R, T, B = 58, 18, (34 if multi else 18), 48
    pts = [p for s in series.values() for p in s]
    x0, x1 = xr or (min(p[0] for p in pts), max(p[0] for p in pts))
    if yr:
        y0, y1 = yr
    else:
        lo, hi = min(p[1] for p in pts), max(p[1] for p in pts)
        pad = (hi - lo) * 0.08 or 1
        y0, y1 = lo - pad, hi + pad

    def sx(x):
        return L + (x - x0) / ((x1 - x0) or 1) * (w - L - R)

    def sy(y):
        return h - B - (y - y0) / ((y1 - y0) or 1) * (h - T - B)

    cols = colors or PAL
    o = []
    for i in range(5):
        v = y0 + (y1 - y0) * i / 4
        o.append(
            f'<line class="ch-g" x1="{L}" x2="{w - R}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>'
            f'<text class="ch-t" x="{L - 9}" y="{sy(v) + 4:.1f}" text-anchor="end">{_n(v)}</text>'
        )
    ticks = xt or [(x0 + (x1 - x0) * i / 4, _n(x0 + (x1 - x0) * i / 4)) for i in range(5)]
    for x, lab in ticks:
        o.append(f'<text class="ch-t" x="{sx(x):.1f}" y="{h - B + 18}" text-anchor="middle">{lab}</text>')
    o.append(f'<line class="ch-ax" x1="{L}" x2="{w - R}" y1="{h - B}" y2="{h - B}"/>')

    for i, (name, s) in enumerate(series.items()):
        c = cols[i % len(cols)]
        big = name.lower().startswith(("medoid", "centroid"))
        if kind == "dot":
            for x, y in s:
                if big:
                    o.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="8" fill="{c}" stroke="#fff" stroke-width="2"/>')
                else:
                    o.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="3.4" fill="{c}" fill-opacity=".72"/>')
        else:
            path = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in s)
            if area:
                o.append(
                    f'<polygon points="{sx(s[0][0]):.1f},{sy(y0):.1f} {path} '
                    f'{sx(s[-1][0]):.1f},{sy(y0):.1f}" fill="{c}" fill-opacity=".13"/>'
                )
            o.append(
                f'<polyline points="{path}" fill="none" stroke="{c}" stroke-width="2.4" '
                f'stroke-linejoin="round" stroke-linecap="round"/>'
            )
            if markers:
                for x, y in s:
                    o.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4" fill="#0B0B0D" stroke="{c}" stroke-width="2"/>')

    for y, lab, c in hl:
        o.append(
            f'<line x1="{L}" x2="{w - R}" y1="{sy(y):.1f}" y2="{sy(y):.1f}" stroke="{c}" '
            f'stroke-dasharray="6 5" stroke-width="1.6"/>'
            f'<text class="ch-l" x="{w - R - 4}" y="{sy(y) - 6:.1f}" text-anchor="end" fill="{c}">{lab}</text>'
        )
    for x, lab, c in vl:
        o.append(
            f'<line x1="{sx(x):.1f}" x2="{sx(x):.1f}" y1="{T}" y2="{h - B}" stroke="{c}" '
            f'stroke-dasharray="6 5" stroke-width="1.6"/>'
            f'<text class="ch-l" x="{sx(x) + 6:.1f}" y="{T + 14}" fill="{c}">{lab}</text>'
        )
    for a, b, c, d in segs:
        o.append(
            f'<line x1="{sx(a[0]):.1f}" y1="{sy(a[1]):.1f}" x2="{sx(b[0]):.1f}" y2="{sy(b[1]):.1f}" '
            f'stroke="{c}" stroke-width="2" stroke-dasharray="{d}"/>'
        )
    if multi:
        lx = L
        for i, name in enumerate(series):
            c = cols[i % len(cols)]
            o.append(
                f'<rect x="{lx}" y="10" width="10" height="10" rx="3" fill="{c}"/>'
                f'<text class="ch-l" x="{lx + 15}" y="19">{name}</text>'
            )
            lx += 28 + len(name) * 6.6
    if xlabel:
        o.append(f'<text class="ch-l" x="{(L + w - R) / 2:.0f}" y="{h - 6}" text-anchor="middle">{xlabel}</text>')
    if ylabel:
        o.append(f'<text class="ch-l" transform="translate(14 {(T + h - B) / 2:.0f}) rotate(-90)" text-anchor="middle">{ylabel}</text>')
    return _svg(w, h, "".join(o))


def bars(labels, series, names=None, w=640, h=320, horizontal=False, colors=None, vmax=None):
    """series: list of list (satu list per seri)."""
    cols = colors or PAL
    n, m = len(labels), len(series)
    vmax = vmax or max(max(s) for s in series) * 1.12
    o = []
    if not horizontal:
        L, R, T, B = 52, 14, (34 if names else 16), 60
        gw = (w - L - R) / n
        bw = gw * 0.7 / m
        for i in range(5):
            v = vmax * i / 4
            y = h - B - v / vmax * (h - T - B)
            o.append(
                f'<line class="ch-g" x1="{L}" x2="{w - R}" y1="{y:.1f}" y2="{y:.1f}"/>'
                f'<text class="ch-t" x="{L - 9}" y="{y + 4:.1f}" text-anchor="end">{_n(v)}</text>'
            )
        for i, lab in enumerate(labels):
            for j, s in enumerate(series):
                bh = s[i] / vmax * (h - T - B)
                x = L + gw * i + gw * 0.15 + bw * j
                o.append(
                    f'<rect x="{x:.1f}" y="{h - B - bh:.1f}" width="{bw - 2:.1f}" height="{bh:.1f}" '
                    f'rx="3" fill="{cols[j % len(cols)]}" fill-opacity=".9"/>'
                )
            cx = L + gw * i + gw / 2
            txt = str(lab)[:14]
            if n > 7:
                o.append(f'<text class="ch-t" transform="translate({cx:.1f} {h - B + 16}) rotate(-32)" text-anchor="end">{txt}</text>')
            else:
                o.append(f'<text class="ch-t" x="{cx:.1f}" y="{h - B + 18}" text-anchor="middle">{txt}</text>')
        o.append(f'<line class="ch-ax" x1="{L}" x2="{w - R}" y1="{h - B}" y2="{h - B}"/>')
    else:
        L, R, T, B = 160, 56, 10, 14
        rh = 36
        h = int(T + B + rh * n)
        bh = rh * 0.62 / m
        for i, lab in enumerate(labels):
            y = T + rh * i
            o.append(f'<text class="ch-t" x="{L - 12}" y="{y + rh / 2 + 4:.1f}" text-anchor="end">{str(lab)[:24]}</text>')
            for j, s in enumerate(series):
                bw = s[i] / vmax * (w - L - R)
                yy = y + (rh - bh * m) / 2 + bh * j
                o.append(
                    f'<rect x="{L}" y="{yy:.1f}" width="{bw:.1f}" height="{bh - 2:.1f}" rx="4" '
                    f'fill="{cols[j % len(cols)]}" fill-opacity=".9"/>'
                    f'<text class="ch-l" x="{L + bw + 8:.1f}" y="{yy + bh / 2 + 3:.1f}">{_n(s[i])}</text>'
                )
        o.append(f'<line class="ch-ax" x1="{L}" x2="{L}" y1="{T}" y2="{h - B}"/>')
    if names:
        lx = 52
        for j, nm in enumerate(names):
            o.append(
                f'<rect x="{lx}" y="10" width="10" height="10" rx="3" fill="{cols[j % len(cols)]}"/>'
                f'<text class="ch-l" x="{lx + 15}" y="19">{nm}</text>'
            )
            lx += 30 + len(nm) * 6.6
    return _svg(w, h, "".join(o))


def heatmap(xl, yl, m, w=620, mode="div", vmin=0.0, vmax=1.0, fmt="{:.2f}", cap=56):
    Lw = min(160, 16 + 7 * max(len(s) for s in yl))
    rot = max(len(s) for s in xl) > 6
    B, T = (86 if rot else 30), 10
    cw = (w - Lw - 10) / len(xl)
    chh = min(cw * 0.78, cap)
    h = int(T + chh * len(yl) + B)
    o = []
    for i, row in enumerate(m):
        y = T + i * chh
        o.append(f'<text class="ch-t" x="{Lw - 8}" y="{y + chh / 2 + 4:.1f}" text-anchor="end">{yl[i]}</text>')
        for j, v in enumerate(row):
            x = Lw + j * cw
            if mode == "div":
                t = abs(v)
                fill = _mix(BASE, GOLD if v >= 0 else "#4F86E8", t)
            else:
                t = (v - vmin) / ((vmax - vmin) or 1)
                fill = _mix(BASE, GOLD, t)
            tc = "#111" if t > 0.6 else "#E9E5DA"
            o.append(
                f'<rect x="{x + 1:.1f}" y="{y + 1:.1f}" width="{cw - 2:.1f}" height="{chh - 2:.1f}" rx="5" fill="{fill}"/>'
                f'<text x="{x + cw / 2:.1f}" y="{y + chh / 2 + 4:.1f}" text-anchor="middle" '
                f'font-size="11.5" font-weight="600" fill="{tc}">{fmt.format(v)}</text>'
            )
    for j, lab in enumerate(xl):
        x = Lw + j * cw + cw / 2
        y = T + chh * len(yl) + 16
        if rot:
            o.append(f'<text class="ch-t" transform="translate({x:.1f} {y}) rotate(-35)" text-anchor="end">{lab}</text>')
        else:
            o.append(f'<text class="ch-t" x="{x:.1f}" y="{y}" text-anchor="middle">{lab}</text>')
    return _svg(w, h, "".join(o))


def box(labels, stats, w=640, h=320, hl=()):
    """stats: [(lo, q1, med, q3, hi, [outlier,...]), ...]"""
    L, R, T, B = 52, 16, 16, 44
    ymax = max(max([s[4]] + list(s[5])) for s in stats) * 1.1
    gw = (w - L - R) / len(labels)

    def sy(v):
        return h - B - v / ymax * (h - T - B)

    o = []
    for i in range(5):
        v = ymax * i / 4
        o.append(
            f'<line class="ch-g" x1="{L}" x2="{w - R}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>'
            f'<text class="ch-t" x="{L - 9}" y="{sy(v) + 4:.1f}" text-anchor="end">{_n(v)}</text>'
        )
    for i, (lab, (lo, q1, med, q3, hi, outs)) in enumerate(zip(labels, stats)):
        cx = L + gw * i + gw / 2
        bw = min(gw * 0.42, 54)
        o.append(
            f'<line x1="{cx}" x2="{cx}" y1="{sy(lo):.1f}" y2="{sy(hi):.1f}" stroke="{GOLD2}" stroke-width="1.6"/>'
            f'<line x1="{cx - bw / 3}" x2="{cx + bw / 3}" y1="{sy(lo):.1f}" y2="{sy(lo):.1f}" stroke="{GOLD2}" stroke-width="1.6"/>'
            f'<line x1="{cx - bw / 3}" x2="{cx + bw / 3}" y1="{sy(hi):.1f}" y2="{sy(hi):.1f}" stroke="{GOLD2}" stroke-width="1.6"/>'
            f'<rect x="{cx - bw / 2:.1f}" y="{sy(q3):.1f}" width="{bw:.1f}" height="{sy(q1) - sy(q3):.1f}" rx="4" '
            f'fill="{GOLD}" fill-opacity=".20" stroke="{GOLD}" stroke-width="1.8"/>'
            f'<line x1="{cx - bw / 2:.1f}" x2="{cx + bw / 2:.1f}" y1="{sy(med):.1f}" y2="{sy(med):.1f}" stroke="#fff" stroke-width="2.2"/>'
        )
        for v in outs:
            o.append(f'<circle cx="{cx}" cy="{sy(v):.1f}" r="4" fill="none" stroke="{RED}" stroke-width="1.8"/>')
        o.append(f'<text class="ch-t" x="{cx:.1f}" y="{h - B + 18}" text-anchor="middle">{lab}</text>')
    for y, lab, c in hl:
        o.append(
            f'<line x1="{L}" x2="{w - R}" y1="{sy(y):.1f}" y2="{sy(y):.1f}" stroke="{c}" stroke-dasharray="6 5"/>'
            f'<text class="ch-l" x="{w - R - 4}" y="{sy(y) - 6:.1f}" text-anchor="end" fill="{c}">{lab}</text>'
        )
    o.append(f'<line class="ch-ax" x1="{L}" x2="{w - R}" y1="{h - B}" y2="{h - B}"/>')
    return _svg(w, h, "".join(o))


_A1 = ((0, 1, 0.9), (2, 3, 1.1), 2.4)
_A2 = ((4, 5, 0.8), 6, 1.6)
_B1 = ((7, 8, 0.7), 9, 1.3)
_B2 = ((10, 11, 0.9), (12, 13, 1.2), 2.2)
_TREE = ((_A1, _A2, 4.2), (_B1, _B2, 3.6), 7.0)


def dendro(w=820, h=380, cut=5.0):
    n, L, R, T, B = 14, 50, 16, 16, 36
    dx = (w - L - R) / n

    def sy(v):
        return h - B - v / 7.6 * (h - T - B)

    o = []
    for i in range(5):
        v = 7.6 * i / 4
        o.append(
            f'<line class="ch-g" x1="{L}" x2="{w - R}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>'
            f'<text class="ch-t" x="{L - 9}" y="{sy(v) + 4:.1f}" text-anchor="end">{_n(v)}</text>'
        )

    def walk(t, c):
        if isinstance(t, int):
            return (L + (t + 0.5) * dx, 0)
        a, b, ht = t
        xa, ya = walk(a, c)
        xb, yb = walk(b, c)
        o.append(f'<path d="M{xa:.1f} {sy(ya):.1f}V{sy(ht):.1f}H{xb:.1f}V{sy(yb):.1f}" fill="none" stroke="{c}" stroke-width="1.9"/>')
        return ((xa + xb) / 2, ht)

    xa, ya = walk(_TREE[0], GOLD)
    xb, yb = walk(_TREE[1], BLUE)
    o.append(f'<path d="M{xa:.1f} {sy(ya):.1f}V{sy(_TREE[2]):.1f}H{xb:.1f}V{sy(yb):.1f}" fill="none" stroke="{GOLD2}" stroke-width="1.9"/>')
    o.append(
        f'<line x1="{L}" x2="{w - R}" y1="{sy(cut):.1f}" y2="{sy(cut):.1f}" stroke="{RED}" stroke-dasharray="6 5"/>'
        f'<text class="ch-l" x="{w - R - 4}" y="{sy(cut) - 6:.1f}" text-anchor="end" fill="{RED}">cut height (DEMO)</text>'
    )
    for i in range(n):
        o.append(f'<text class="ch-t" x="{L + (i + 0.5) * dx:.1f}" y="{h - B + 18}" text-anchor="middle">{i + 1}</text>')
    o.append(f'<text class="ch-l" x="{w / 2:.0f}" y="{h - 4}" text-anchor="middle">Observasi (indeks)</text>')
    return _svg(w, h, "".join(o))


def tree(w=680, h=330):
    o = []

    def node(cx, cy, l1, l2, leaf=0):
        c = GOLD if leaf == 0 else (GREEN if leaf == 1 else RED)
        o.append(
            f'<rect x="{cx - 78}" y="{cy - 26}" width="156" height="52" rx="10" fill="{BASE}" stroke="{c}" stroke-width="1.6"/>'
            f'<text x="{cx}" y="{cy - 4}" text-anchor="middle" font-size="12" font-weight="700" fill="#F4F1EA">{l1}</text>'
            f'<text x="{cx}" y="{cy + 14}" text-anchor="middle" font-size="10.5" fill="#9B978D">{l2}</text>'
        )

    def edge(x1, y1, x2, y2, lab):
        o.append(
            f'<path d="M{x1} {y1 + 26}C{x1} {(y1 + y2) / 2} {x2} {(y1 + y2) / 2} {x2} {y2 - 26}" fill="none" stroke="#6D6A62" stroke-width="1.5"/>'
            f'<text class="ch-t" x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 + 2}" text-anchor="middle">{lab}</text>'
        )

    edge(340, 44, 180, 160, "Ya")
    edge(340, 44, 500, 160, "Tidak")
    edge(180, 160, 90, 276, "Ya")
    edge(180, 160, 270, 276, "Tidak")
    edge(500, 160, 410, 276, "Ya")
    edge(500, 160, 590, 276, "Tidak")
    node(340, 44, "Fitur_3 ≤ 0.42", "gini = 0.48")
    node(180, 160, "Fitur_7 ≤ 1.10", "gini = 0.31")
    node(500, 160, "Fitur_1 ≤ -0.30", "gini = 0.39")
    node(90, 276, "Kelas A", "gini = 0.05", 1)
    node(270, 276, "Kelas B", "gini = 0.22", 2)
    node(410, 276, "Kelas B", "gini = 0.10", 2)
    node(590, 276, "Kelas A", "gini = 0.18", 1)
    return _svg(w, h, "".join(o))
