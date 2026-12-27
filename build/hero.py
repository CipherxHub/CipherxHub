"""Hero panorama: the real Himalaya seen from the south, night and dawn.
Usage: python hero.py <dem.npz> <font dir> <out dir> <night|dawn> <wide|tall>"""
import base64, io, random, sys
import numpy as np
from PIL import Image
from terrain import *
from lettering import Face
import ice

DEM, FONTS, OUT, THEME, SHAPE = sys.argv[1:6]
big = Face(f"{FONTS}/big-shoulders-display.woff2"); lab = Face(f"{FONTS}/hind600.woff2")
T = Terrain(DEM)
PEAKS = [("Cyber Security", "Cho Oyu", 28.0942, 86.6608, "8,188 m"), ("DevOps", "Gyachung Kang", 28.098, 86.742, "7,952 m"),
         ("AI / ML", "Everest", 27.9881, 86.925, "8,849 m"), ("Generative AI", "Makalu", 27.8897, 87.0886, "8,485 m")]
P = {
 "night": dict(sky=[("0", "#070B24"), (".34", "#1B1B55"), (".56", "#5A2A78"), (".72", "#C2476F"), (".84", "#FF9A5C")],
    far=["#1D1B50", "#34307A", "#5B55A6", "#9A93D2", "#E4DDF7", "#FFF6F0"], near=["#080A20", "#0F1236", "#1B2054", "#343C80", "#6D78B8", "#B9C2EA"],
    mist="#8A4A8C", name="#FFE9CF", front="#FFC04D", label="#FFFFFF", sun=(262, 16), lamp="#FFD36B"),
 "dawn": dict(sky=[("0", "#2E8FB8"), (".3", "#7CC4CF"), (".55", "#F7D9A8"), (".72", "#FFB38A"), (".86", "#FF8E7A")],
    far=["#5B6FA8", "#7F8CC0", "#B79DBF", "#F2A999", "#FFD9BE", "#FFFFFF"], near=["#14305C", "#1F4676", "#3A6794", "#6F92B4", "#F0A98F", "#FFEBDD"],
    mist="#FFD3B8", name="#FFFFFF", front="#FFFFFF", label="#14264A", sun=(105, 20), lamp="#D7263D"),
}[THEME]
W, H = (1400, 820) if SHAPE == "wide" else (760, 940)
wide = SHAPE == "wide"
TOP = 84 if wide else 190                                # crop empty sky
v = View(T, 27.50, 86.83, 7600, 10 if wide else 9.5, 58 if wide else 55, W, H, 470 if wide else 560, exag=2.5 if wide else 4.4)
L, h, sl = v.light(*P["sun"]), v.sample(T.H), v.sample(T.slope)
n = blue_noise((H, W))
snow = np.clip((h - 4900) / 1100, 0, 1) * np.clip((1.9 - sl) / .7, 0, 1)
val = np.clip(L * .95 + .08, 0, 1) * (.55 + .45 * snow) + .10 * snow
val = np.clip(val - np.clip((v.edges() - .05) * 3, 0, .22), 0, 1)
far = ramp(val, P["far"], n, .55); near = ramp(val, P["near"], n, .55)
SPLIT = 36000
mist = hexc(P["mist"])
haze = np.clip((v.dist - 30000) / 90000, 0, .42) + np.clip((5200 - h) / 2600, 0, .75) * np.clip((v.dist - 12000) / 26000, 0, 1)
hq = np.clip(np.rint((np.clip(haze, 0, .85) + (n - .5) * .08) * 10) / 10, 0, 1)[..., None]
img = np.where((v.dist < SPLIT)[..., None], near, far) * (1 - hq) + mist * hq


def png(mask):
    a = np.dstack([img, np.where(mask, 255, 0)]).astype(np.uint8)
    a[~mask] = 0
    im = Image.fromarray(a, "RGBA").quantize(48, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    b = io.BytesIO(); im.save(b, "PNG", optimize=True)
    return f'<image width="{W}" height="{H}" href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"/>'


rnd = random.Random(8)
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {TOP} {W} {H - TOP}" width="{W}" height="{H - TOP}" role="img" aria-label="CipherxHub, Himalaya Yadav">',
     '<style>.t{animation:t 4s ease-in-out infinite alternate}@keyframes t{to{opacity:.15}}.m{animation:m 60s linear infinite alternate}'
     '@keyframes m{from{transform:translateX(-90px)}to{transform:translateX(120px)}}.f{transform-box:fill-box;transform-origin:left;animation:f 1.6s ease-in-out infinite alternate}'
     '.g{transform-box:fill-box;transform-origin:right;animation:f 1.6s ease-in-out infinite alternate}@keyframes f{from{transform:skewY(-3deg)}to{transform:skewY(3.5deg) scaleX(.96)}}@media(prefers-reduced-motion:reduce){*{animation:none!important}.go{display:none}}</style>',
     '<defs><linearGradient id="s" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in P["sky"]) + '</linearGradient>'
     f'<filter id="b" x="-30%" y="-100%" width="160%" height="300%"><feGaussianBlur stdDeviation="26 9"/></filter></defs>',
     f'<rect width="{W}" height="{H}" fill="url(#s)"/>']
if THEME == "night":
    for i in range(190 if wide else 130):
        x, y = rnd.uniform(0, W), H * .56 * rnd.random() ** 1.5
        r = rnd.choice([.8, .9, 1.1, 1.3, 1.9])
        s.append(f'<circle{" class=t style=animation-delay:-%.1fs" % rnd.uniform(0, 8) if i % 4 == 0 else ""} cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{rnd.uniform(.45, 1):.2f}"/>'.replace("class=t", 'class="t"').replace("style=animation-delay:", 'style="animation-delay:').replace('s cx', 's" cx'))
else:
    cx, cy = (W * .30, 330) if wide else (W * .3, 400)
    s.append(f'<circle cx="{cx:.0f}" cy="{cy}" r="{150 if wide else 120}" fill="#FFF3D6"/>')
capy, SY = (468, 1.16) if wide else (560, 1.75)          # baseline, and a slight lift in height
CAP = .8
TONES = ["#FFFFFF", "#EEF6FF", "#D3E6FF", "#B3CDFA", "#93AEF0", "#7C93E0"] if THEME == "night" else ["#FFFFFF", "#F6FBFF", "#E2F1FC", "#C6E3F6", "#A5D0EC", "#86BBDF"]
ROCK = "#23185C" if THEME == "night" else "#173A66"


def layout(word):
    size = 10
    while big.width(word, size) < W - (84 if wide else 34):
        size += 1
    x, xs = W / 2 - big.width(word, size) / 2 - 5, []
    for c in word:
        xs.append(x); x += big.width(c, size)
    return size, xs


def frame(word, shown, fake):
    """One step of the decryption: the first `shown` letters are real, the rest are cipher."""
    size, xs = layout(word)
    d = []
    for i, c in enumerate(word):
        w = big.width(c, size)
        g = c if i < shown else fake.choice("ABCDEFGHKLMNPQRSTUVXYZ2345789#%&")
        fit = min(1.0, w / big.width(g, size))
        d.append(big.path(g, xs[i] + (w - big.width(g, size) * fit) / 2, capy, size * fit, 0, "start", SY / fit))
    return " ".join(d)


def carved(uid, d):
    """Ice body: extrusion, crystal faces and a bright chiselled rim."""
    size, _ = layout("CIPHERXHUB")
    top = capy - size * CAP * SY - 10
    return (f'<defs><path id="{uid}" d="{d}"/><clipPath id="{uid}c"><use href="#{uid}"/></clipPath></defs>'
            + f'<g fill="{ROCK}">' + "".join(f'<use href="#{uid}" x="{k}" y="{k * .8:.1f}"/>' for k in range(2, 13, 2)) + "</g>"
            + f'<g clip-path="url(#{uid}c)"><g>{FACETS}</g><use href="#{uid}" fill="none" stroke="#fff" stroke-width="5" opacity=".75"/><use href="#{uid}" x="-3" y="-3" fill="none" stroke="{TONES[-1]}" stroke-width="3" opacity=".55"/></g>')


def snowcap(word, seed):
    size, xs = layout(word)
    polys = [q for c, x in zip(word, xs) for q in ice.glyph_polys(big, c, x, capy, size, SY)]
    cap, drips = ice.snow(ice.mask_of(polys, W, H), seed, 17 if wide else 14, 12 if wide else 9)
    shade = "#A9BEF2" if THEME == "night" else "#9CC6E4"
    return f'<path d="{drips}" fill="#DDEBFF" opacity=".92"/><path d="{cap}" fill="{shade}" transform="translate(1 4)"/><path d="{cap}" fill="#fff"/>'


FACETS = ice.facets(0, capy - 300 if wide else capy - 260, W, capy, TONES, 2, 46 if wide else 34)
fake, STEP, HOLD = random.Random(5), .11, (6.5, 4.5)
seq = []
for word, hold in (("CIPHERXHUB", HOLD[0]), ("HIMALAYA", HOLD[1])):
    seq.append((frame(word, len(word), fake), hold))
    nxt = "HIMALAYA" if word == "CIPHERXHUB" else "CIPHERXHUB"
    for j in range(8):
        seq.append((frame(nxt, max(0, round((j - 1) / 7 * len(nxt))), fake), STEP))
total, t = sum(h for _, h in seq), 0
css, body, lead = [], [], 2.2                           # start the loop with the snow already settled
for i, (d, hold) in enumerate(seq):
    a0, a1 = t / total * 100, (t + hold) / total * 100
    css.append(f"@keyframes w{i}{{0%{{opacity:{1 if i == 0 else 0}}}{a0:.3f}%{{opacity:1}}{a1:.3f}%{{opacity:0}}100%{{opacity:0}}}}.w{i}{{opacity:{1 if i == 0 else 0};animation:w{i} {total:.2f}s -{lead}s step-end infinite}}")
    if hold > 1:
        uid, pc = f"L{i}", 100 / total
        body.append(f'<g class="w{i}">{carved(uid, d)}</g>')
        css.append(f"@keyframes n{i}{{0%,{a0 + .2 * pc:.2f}%{{opacity:0;transform:translateY(-22px)}}{a0 + 1.7 * pc:.2f}%,{a1:.2f}%{{opacity:1;transform:none}}{a1 + .7 * pc:.2f}%{{opacity:0;transform:translateY(90px)}}100%{{opacity:0;transform:translateY(90px)}}}}"
                   f".n{i}{{opacity:{1 if i == 0 else 0};animation:n{i} {total:.2f}s -{lead}s ease-in-out infinite}}")
        body.append(f'<g class="n{i}">{snowcap("CIPHERXHUB" if i == 0 else "HIMALAYA", 3 + i)}</g>')
    else:
        body.append(f'<g class="w{i}"><path fill="{ROCK}" d="{d}" transform="translate(8 6)"/><path fill="{TONES[2]}" d="{d}"/></g>')
    t += hold
s.append("<style>" + "".join(css) + "</style>")
s += body
if THEME == "night":
    s.append(f'<style>.sh{{opacity:0;animation:sh 13s 3s linear infinite}}@keyframes sh{{0%{{opacity:0;transform:none}}1%{{opacity:1}}6%{{opacity:0;transform:translate(-420px,190px)}}100%{{opacity:0;transform:translate(-420px,190px)}}}}</style>'
             f'<path class="sh" d="M{W * .82:.0f} {TOP + 30}l110 -50" stroke="#fff" stroke-width="3" stroke-linecap="round"/>')
else:
    s.append('<style>.fl{animation:fl 46s linear infinite}@keyframes fl{from{transform:translateX(-160px)}to{transform:translateX(%dpx)}}.wg{transform-box:fill-box;transform-origin:center;animation:wg 1.1s ease-in-out infinite alternate}@keyframes wg{to{transform:scaleY(.35)}}</style><g class="fl" fill="none" stroke="#14264A" stroke-width="3.5" stroke-linecap="round">' % (W + 120)
             + "".join(f'<path class="wg" style="animation-delay:-{i * .4}s" d="M{x} {TOP + y}q9 -11 17 0q9 -11 17 0"/>' for i, (x, y) in enumerate([(0, 52), (44, 34), (70, 66)])) + "</g>")
s.append(png(v.mask & (v.dist >= SPLIT)))
for i in range(5):
    s.append(f'<ellipse class="m" style="animation-delay:-{i * 13}s" cx="{(i + .3) * W / 4.6:.0f}" cy="{(600 if wide else 690) + (i % 3) * 26}" rx="{rnd.uniform(130, 230):.0f}" ry="18" fill="{P["mist"]}" opacity=".6" filter="url(#b)"/>')
s.append(png(v.mask & (v.dist < SPLIT)))
for i, (job, peak, la, lo, alt) in enumerate(PEAKS):
    X, Y, _ = v.point(*T.summit(la, lo))
    # climbers' lamps
    path = f"M{X + (-70 if i % 2 else 80):.0f} {Y + 175:.0f}q{40 if i % 2 else -60} -40 {20 if i % 2 else -25} -80t{25 if i % 2 else -30} -50L{X:.0f} {Y + 4:.0f}"
    for k in range(4):
        s.append(f'<circle class="go" r="{2.6 if wide else 3}" fill="{P["lamp"]}"><animateMotion dur="38s" begin="-{i * 8 + k * 1.5:.1f}s" repeatCount="indefinite" path="{path}"/></circle>')
    pole = [122, 62, 84, 74][i] if wide else [150, 74, 84, 158][i]
    fs = 25 if wide else 27
    bw, flip = lab.width(job, fs) + 40, (not wide and i == 3)
    ink = ["#FFFFFF", "#04222B", "#2B1B00", "#FFFFFF"][i]
    y0, col = Y - pole, ["#E0332B", "#22C3DB", "#FFC21A", "#7A3BE0"][i]
    shape = f"M{X:.1f} {y0:.1f}h{'-' if flip else ''}{bw:.0f}l{10 if flip else -10} 19l{-10 if flip else 10} 19H{X:.1f}z"
    tx = X - bw + 24 if flip else X + 14
    s.append(f'<path d="M{X:.1f} {Y + 3:.1f}V{y0 - 5:.1f}" stroke="{P["label"]}" stroke-width="3" stroke-linecap="round"/>'
             f'<g class="{'g' if flip else 'f'}" style="animation-delay:-{i * .5}s"><path d="{shape}" fill="{col}"/><path d="{lab.path(job, tx, y0 + 27.5, fs)}" fill="{ink}"/></g>')
base = "#05071A" if THEME == "night" else "#0F2A55"
s.append(f'<defs><linearGradient id="gr" x2="0" y2="1"><stop stop-color="{base}" stop-opacity="0"/><stop offset=".6" stop-color="{base}" stop-opacity=".72"/><stop offset="1" stop-color="{base}" stop-opacity=".9"/></linearGradient></defs><rect y="{H - 230}" width="{W}" height="230" fill="url(#gr)"/>')
tr = 58 if wide else 26
s.append('<style>.sf{animation:sf linear infinite}@keyframes sf{from{transform:translate(0,-40px)}to{transform:translate(-70px,%dpx)}}</style>' % (H + 40))
s += [f'<circle class="sf" style="animation-duration:{rnd.uniform(11, 24):.1f}s;animation-delay:-{rnd.uniform(0, 24):.1f}s" cx="{rnd.uniform(0, W + 60):.0f}" cy="0" r="{rnd.choice([1.6, 2.2, 3])}" fill="#fff" opacity="{rnd.uniform(.5, .95):.2f}"/>' for _ in range(34 if wide else 24)]
ns = 66 if wide else 72
s.append(f'<path fill="{P["front"]}" d="{big.path("HIMALAYA YADAV", W / 2, H - 42, ns, 17 if wide else 8, "middle", 1.0)}"/>')
s.append('</svg>')
name = f"{OUT}/hero-{THEME}-{SHAPE}.svg"
open(name, "w", encoding="utf-8").write("".join(s))
print(name, len("".join(s)) // 1024, "KB", [tuple(round(q) for q in v.point(*T.summit(p[2], p[3]))[:2]) for p in PEAKS])
