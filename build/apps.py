"""Six Android apps as giant phones standing in the range, each with a live screen.
Usage: python apps.py <dem.npz> <font dir> <out dir> <night|dawn> <wide|tall>"""
import base64, io, random, sys
import numpy as np
from PIL import Image
from terrain import *
from lettering import Face
from app_list import screen

DEM, FONTS, OUT, THEME, SHAPE = sys.argv[1:6]
lab, bold = Face(f"{FONTS}/hind600.woff2"), Face(f"{FONTS}/hind700.woff2")
T = Terrain(DEM)
wide = SHAPE == "wide"
W, H = (1400, 640) if wide else (760, 1160)
P = {
 "night": dict(sky=["#070B24", "#1B1B55", "#5A2A78", "#C2476F"], far=["#1D1B50", "#34307A", "#5B55A6", "#9A93D2", "#E4DDF7", "#FFF6F0"],
    near=["#080A20", "#0F1236", "#1B2054", "#343C80", "#6D78B8", "#B9C2EA"], mist="#8A4A8C", sun=(262, 16), rim="#3B3F63"),
 "dawn": dict(sky=["#2E8FB8", "#7CC4CF", "#F7D9A8", "#FFB38A"], far=["#5B6FA8", "#7F8CC0", "#B79DBF", "#F2A999", "#FFD9BE", "#FFFFFF"],
    near=["#14305C", "#1F4676", "#3A6794", "#6F92B4", "#F0A98F", "#FFEBDD"], mist="#FFD3B8", sun=(105, 20), rim="#14264A"),
}[THEME]
mist = hexc(P["mist"])


def layer(cam, az, fov, horizon, near_side, split=36000, exag=2.5):
    v = View(T, *cam, az, fov, W, H, horizon, exag=exag)
    L, h, sl, n = v.light(*P["sun"]), v.sample(T.H), v.sample(T.slope), blue_noise((H, W))
    snow = np.clip((h - 4900) / 1100, 0, 1) * np.clip((1.9 - sl) / .7, 0, 1)
    val = np.clip(L * .95 + .08, 0, 1) * (.55 + .45 * snow) + .1 * snow
    val = np.clip(val - np.clip((v.edges() - .05) * 3, 0, .22), 0, 1)
    img = ramp(val, P["near" if near_side else "far"], n, .55)
    hz = np.clip((v.dist - 30000) / 90000, 0, .42) + np.clip((5200 - h) / 2600, 0, .75) * np.clip((v.dist - 12000) / 26000, 0, 1)
    hq = np.clip(np.rint((np.clip(hz, 0, .85) + (n - .5) * .08) * 10) / 10, 0, 1)[..., None]
    img = img * (1 - hq) + mist * hq
    mask = v.mask & ((v.dist < split) if near_side else (v.dist >= split))
    a = np.dstack([img, np.where(mask, 255, 0)]).astype(np.uint8); a[~mask] = 0
    b = io.BytesIO()
    Image.fromarray(a, "RGBA").quantize(40, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(b, "PNG", optimize=True)
    return f'<image width="{W}" height="{H}" href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"/>'


def tx(s, x, y, size, fill, face=lab, anchor="start"):
    return f'<path fill="{fill}" d="{face.path(s, x, y, size, 0, anchor)}"/>'


# ---- screens, drawn on a 180 x 380 canvas ----
def fitkatori():
    o = ['<rect width="180" height="380" fill="#F3F8F4"/><rect width="180" height="62" fill="#1F5E43"/>', tx(screen("fitkatori"), 90, 46, 25, "#fff", bold, "middle")]
    r, c = 48, 2 * math.pi * 48
    start = 0
    for i, (frac, col) in enumerate([(.42, "#B8860B"), (.33, "#A93A32"), (.17, "#6D5BB5")]):
        o.append(f'<circle class="ring" style="--l:{frac * c:.0f};animation-delay:{i * .35}s" cx="90" cy="134" r="{r}" fill="none" stroke="{col}" stroke-width="20" '
                 f'stroke-dasharray="{frac * c:.0f} {c:.0f}" transform="rotate({-90 + start * 360:.0f} 90 134)"/>')
        start += frac
    o += [tx("68", 90, 141, 29, "#17382A", bold, "middle"), tx("kcal left", 90, 157, 13, "#17382A", lab, "middle")]
    for i, (n, w, col) in enumerate([("Carbs", 86, "#B8860B"), ("Protein", 100, "#A93A32"), ("Fat", 78, "#6D5BB5")]):
        y = 216 + i * 32
        o.append(tx(n, 14, y, 16, "#17382A") + f'<rect x="78" y="{y - 9}" width="88" height="7" rx="3.5" fill="#D6E3DA"/><rect class="grow" style="animation-delay:{i * .3}s" x="78" y="{y - 9}" width="{w * .88:.0f}" height="7" rx="3.5" fill="{col}"/>')
    return "".join(o)


def flapcard(uid, x, y, w, h, size, seq, T):
    """Split-flap card. The old top half falls to the hinge, then the new bottom half lands."""
    n, hw, hh = len(seq), w / 2, h / 2
    num = lambda v: tx(v, 0, size * .335, size, "#F5F5F5", bold, "middle")
    rnd_top = f"M{-hw} 0V{-hh + 14}q0 -14 14 -14H{hw - 14}q14 0 14 14V0z"
    rnd_bot = f"M{-hw} 0V{hh - 14}q0 14 14 14H{hw - 14}q14 0 14 -14V0z"
    half = lambda v, top, c: f'<g clip-path="url(#{uid}{"t" if top else "b"})"><path d="{rnd_top if top else rnd_bot}" fill="{c}"/>{num(v)}</g>'
    o = [f'<g transform="translate({x + hw} {y + hh})"><clipPath id="{uid}t"><path d="{rnd_top}"/></clipPath><clipPath id="{uid}b"><path d="{rnd_bot}"/></clipPath>']
    runs = [i for i in range(n) if seq[i] != seq[i - 1]] or [0]
    fall, land = 2.6, 5.2                                 # percent of the loop
    tops, bots, flaps, css = [], [], [], []
    for k, i in enumerate(runs):
        nxt = runs[(k + 1) % len(runs)]
        span = ((nxt - i) % n or n) / n * 100
        d = f'style="animation-delay:{(i / n - 1) * T:.2f}s"'
        css.append(f"@keyframes {uid}T{k}{{0%{{opacity:1}}{min(span, 100):.2f}%{{opacity:0}}100%{{opacity:0}}}}@keyframes {uid}B{k}{{0%{{opacity:0}}{land}%{{opacity:1}}{min(span + land, 100):.2f}%{{opacity:0}}100%{{opacity:0}}}}"
                   f".{uid}T{k}{{animation:{uid}T{k} {T}s step-end infinite}}.{uid}B{k}{{animation:{uid}B{k} {T}s step-end infinite}}")
        tops.append(f'<g class="{uid}T{k}" {d}>{half(seq[i], True, "#212126")}</g>')
        bots.append(f'<g class="{uid}B{k}" {d}>{half(seq[i], False, "#212126")}</g>')
        flaps.append(f'<g class="{uid}fa" {d}>{half(seq[i - 1], True, "#34343C")}</g><g class="{uid}fb" {d}>{half(seq[i], False, "#34343C")}</g>')
    css.append(f"@keyframes {uid}fa{{0%{{opacity:1;transform:scaleY(1);animation-timing-function:ease-in}}{fall}%{{opacity:1;transform:scaleY(0)}}{fall + .01}%,100%{{opacity:0;transform:scaleY(0)}}}}"
               f"@keyframes {uid}fb{{0%,{fall - .01}%{{opacity:0;transform:scaleY(0)}}{fall}%{{opacity:1;transform:scaleY(0);animation-timing-function:ease-out}}{land}%{{opacity:1;transform:scaleY(1)}}{land + .4}%,100%{{opacity:0;transform:scaleY(1)}}}}"
               f".{uid}fa{{animation:{uid}fa {T}s infinite}}.{uid}fb{{animation:{uid}fb {T}s infinite}}")
    return f'<style>{"".join(css)}</style>' + "".join(o + bots + tops + flaps) + f'<path d="M{-hw} 0H{hw}" stroke="#0A0A0C" stroke-width="3"/></g>'


def flipnook():
    secs, mins = ["57", "58", "59", "00", "01", "02"], ["48"] * 3 + ["49"] * 3
    hour = '<rect x="20" y="62" width="140" height="92" rx="14" fill="#212126"/>' + tx("18", 90, 140, 94, "#F5F5F5", bold, "middle") + '<path d="M20 108h140" stroke="#0A0A0C" stroke-width="3"/>'
    return ('<rect width="180" height="380" fill="#0B0B0D"/>' + tx(screen("flipnook"), 90, 46, 25, "#F2A33A", bold, "middle") + hour
            + flapcard("fm", 20, 162, 140, 92, 94, mins, 7.2) + flapcard("fs", 42, 262, 96, 70, 64, secs, 7.2))


def keys(bg, title, ink, cells):
    o = [f'<rect width="180" height="380" fill="{bg}"/>', tx(title, 90, 46, 25, ink, bold, "middle")]
    for i, (c, d, ic) in enumerate(cells):
        x, y = 18 + (i % 2) * 76, 66 + (i // 2) * 78
        fg = "#1D232B" if c in ("#FFFFFF", "#F0B429") else "#FFFFFF"
        o.append(f'<rect x="{x}" y="{y + 8}" width="68" height="62" rx="15" fill="{d}"/><g class="key" style="animation-delay:-{(i * 1.7) % 5:.1f}s"><rect x="{x}" y="{y}" width="68" height="62" rx="15" fill="{c}"/>'
                 f'<path transform="translate({x + 34} {y + 31})" d="{ic}" fill="none" stroke="{fg}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return "".join(o)


PLAY, VOL, MOON, BOLT = "M-7 -11v22l18 -11z", "M-13 -5h6l8 -7v24l-8 -7h-6zM8 -6q6 6 0 12", "M6 -12a13 13 0 1 0 7 17a11 11 0 0 1 -7 -17z", "M3 -13l-12 15h9l-3 11l12 -15h-9z"
TIME, CHAT, COPY, TAB = "M0 -11a12 12 0 1 0 .1 0zM0 -4v6l5 3M-4 -16h8", "M-13 -10h26v17h-15l-7 7v-7h-4z", "M-10 -4h14v16h-14zM-4 -4v-8h14v16h-6", "M-13 -10h26v20h-26zM-13 -3h26"


def campus():
    o = ['<rect width="180" height="380" fill="#12100F"/><rect width="180" height="62" fill="#0F766E"/>', tx(screen("campus"), 90, 45, 24, "#fff", bold, "middle")]
    for i, (n, p) in enumerate([("Databases", 85), ("OS", 70), ("Networks", 73), ("Management", 83)]):
        y, col = 76 + i * 60, "#4ADE80" if p >= 75 else "#F87171"
        o.append(f'<rect x="10" y="{y}" width="160" height="52" rx="9" fill="#23201E"/>' + tx(n, 20, y + 23, 16, "#F3F0EE") + tx(f"{p}%", 162, y + 23, 17, col, bold, "end")
                 + f'<rect x="20" y="{y + 34}" width="140" height="7" rx="3.5" fill="#3B3734"/><rect class="grow" style="animation-delay:{i * .25}s" x="20" y="{y + 34}" width="{1.4 * p:.0f}" height="7" rx="3.5" fill="{col}"/>')
    return "".join(o)


def repairs():
    teeth = "".join(f'<rect x="-6" y="-33" width="12" height="14" rx="3" transform="rotate({a})"/>' for a in range(0, 360, 45))
    return ('<rect width="180" height="380" fill="#0A1B4D"/>' + tx(screen("repairs"), 90, 46, 25, "#fff", bold, "middle") +
            '<path d="M90 80l56 20v44c0 36 -24 60 -56 74c-32 -14 -56 -38 -56 -74v-44z" fill="#fff"/><g fill="#1D4ED8"><rect x="66" y="136" width="48" height="38" rx="7"/></g>'
            '<path class="lock" d="M75 137v-13a15 15 0 0 1 30 0v13" fill="none" stroke="#1D4ED8" stroke-width="8"/><circle cx="90" cy="153" r="5" fill="#fff"/>'
            f'<g transform="translate(138 236)"><g class="spin" fill="#5B8DEF">{teeth}<circle r="24"/><circle r="9" fill="#0A1B4D"/></g></g>')


CLACK = keys("#DDE1E5", screen("clackdeck"), "#1D232B", [("#3A424D", "#20262E", PLAY), ("#F0B429", "#B8860B", TIME), ("#FFFFFF", "#AEB6BF", VOL), ("#2F66B0", "#1E4680", MOON), ("#2E7D55", "#1C5538", BOLT), ("#3A424D", "#20262E", CHAT)])
LAP = keys("#2F6BFF", screen("lapdeck"), "#FFFFFF", [("#FFFFFF", "#B7CAFF", PLAY), ("#FFFFFF", "#B7CAFF", COPY), ("#FFFFFF", "#B7CAFF", TAB), ("#F0B429", "#B8860B", BOLT), ("#FFFFFF", "#B7CAFF", VOL), ("#FFFFFF", "#B7CAFF", CHAT)])
APPS = [fitkatori(), flipnook(), campus(), CLACK, LAP, repairs()]


def phone(face, x, y, k, tilt, i):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({tilt} {90 * k:.0f} {380 * k:.0f}) scale({k})"><g class="bob" style="animation-delay:-{i * 1.3:.1f}s">'
            f'<rect x="-9" y="-9" width="198" height="398" rx="30" fill="{P["rim"]}"/><rect x="-6" y="-6" width="192" height="392" rx="27" fill="#050508"/>'
            f'<g clip-path="url(#scr)">{face}</g><rect x="72" y="7" width="36" height="8" rx="4" fill="#050508"/></g></g>')


rnd = random.Random(8)
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Six Android apps standing in the Himalaya">',
     '<style>.bob{animation:bob 5s ease-in-out infinite alternate}@keyframes bob{to{transform:translateY(-7px)}}.key{animation:key 5s infinite}@keyframes key{0%,86%,100%{transform:none}91%,95%{transform:translateY(7px)}}'
     '.grow{transform-box:fill-box;transform-origin:left;animation:grow 8s ease-out infinite}@keyframes grow{0%{transform:scaleX(0)}18%,100%{transform:none}}'
     '.ring{animation:ring 8s ease-out infinite}@keyframes ring{0%{stroke-dashoffset:var(--l)}18%,100%{stroke-dashoffset:0}}.spin{animation:spin 14s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}'
     '.lock{animation:lock 6s infinite}@keyframes lock{0%,70%,100%{transform:none}78%,90%{transform:translateY(-9px)}}.m{animation:m 60s linear infinite alternate}@keyframes m{from{transform:translateX(-90px)}to{transform:translateX(120px)}}'
     '@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>',
     '<defs><linearGradient id="s" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .3, .6, .8) if wide else (0, .2, .38, .5), P["sky"])) +
     '</linearGradient><clipPath id="scr"><rect width="180" height="380" rx="21"/></clipPath><filter id="b" x="-30%" y="-100%" width="160%" height="300%"><feGaussianBlur stdDeviation="26 9"/></filter></defs>',
     f'<rect width="{W}" height="{H}" fill="url(#s)"/>']
if THEME == "night":
    s += [f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, 420):.0f}" r="{rnd.choice([.9, 1.2, 1.8])}" fill="#fff" opacity="{rnd.uniform(.4, 1):.2f}"/>' for _ in range(120)]


def fog(y):
    return "".join(f'<ellipse class="m" style="animation-delay:-{i * 13}s" cx="{(i + .4) * W / 4:.0f}" cy="{y + (i % 2) * 24}" rx="{rnd.uniform(130, 220):.0f}" ry="18" fill="{P["mist"]}" opacity=".6" filter="url(#b)"/>' for i in range(4))


CAM_A, CAM_B = (27.50, 86.83, 7600), (27.62, 86.72, 7200)
if wide:
    s.append(layer(CAM_A, 10, 58, 285, False))
    k = 1.08
    for i, (scr, y, t) in enumerate(zip(APPS, [92, 50, 84, 58, 92, 54], [-3, 1, -1.5, 1.5, -1, 2.5])):
        s.append(phone(scr, 32 + i * 229, y, k, t, i))
    s += [fog(440), layer(CAM_A, 10, 58, 285, True)]
else:
    s.append(layer(CAM_A, 10, 34, 330, False))
    k = 1.14
    for i, (scr, y, t) in enumerate(zip(APPS[:3], [96, 54, 90], [-2.5, .5, 2.5])):
        s.append(phone(scr, 26 + i * 250, y, k, t, i))
    s += [fog(440), layer(CAM_A, 10, 34, 330, True, exag=2.0)]
    for i, (scr, y, t) in enumerate(zip(APPS[3:], [610, 570, 618], [-2, .5, 2.5])):
        s.append(phone(scr, 26 + i * 250, y, k, t, i + 3))
    s += [fog(960), layer(CAM_B, 28, 34, 850, True, exag=2.0)]
s.append("</svg>")
o = "".join(s); open(f"{OUT}/apps-{THEME}-{SHAPE}.svg", "w", encoding="utf-8").write(o); print("apps", THEME, SHAPE, len(o) // 1024, "KB")
