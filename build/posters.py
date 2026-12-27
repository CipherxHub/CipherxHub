"""Four expedition posters, one per field.
Usage: python posters.py <dem.npz> <font dir> <out dir> <security|devops|ml|genai>"""
import base64, io, random, sys
import numpy as np
from PIL import Image
from terrain import *
from lettering import Face
import ice

DEM, FONTS, OUT, KEY = sys.argv[1:5]
# each field gets lettering that behaves like its subject
STYLE = {"security": "black-ops-one", "devops": "bungee", "ml": "squada-one", "genai": "big-shoulders-display"}[KEY]
big, lab = Face(f"{FONTS}/{STYLE}.woff2"), Face(f"{FONTS}/hind600.woff2")
T = Terrain(DEM)
W, H = 640, 800
C = {
 "security": dict(title=["CYBER", "SECURITY"], peak="Cho Oyu", alt="8,188 m", at=(28.0942, 86.6608), cam=(27.93, 86.60, 6300), sun=(84, 24),
    sky=["#12060F", "#5A0F26", "#D8322E", "#FF7A45"], inks=["#0B0710", "#2A0E22", "#5E1830", "#A82C38", "#F26B4E", "#FFE3C2"], text="#FFE3C2", mist="#7A1A30"),
 "devops": dict(title=["DEVOPS"], peak="Gyachung Kang", alt="7,952 m", at=(28.098, 86.742), cam=(27.96, 86.70, 6100), sun=(250, 30),
    sky=["#0A6E8C", "#1FA7B8", "#8ADBD0", "#F4F1C6"], inks=["#07303F", "#0F5266", "#2A8291", "#79BDB8", "#DDEBD3", "#FFFFFF"], text="#FFFFFF", mist="#A9E0D3"),
 "ml": dict(title=["AI / ML"], peak="Everest", alt="8,849 m", at=(27.9881, 86.925), cam=(27.80, 86.86, 7000), sun=(265, 18),
    sky=["#F2A900", "#FFC52E", "#FFE07A", "#FFF3C4"], inks=["#1B1A2E", "#3A3350", "#7A5468", "#C98A5E", "#FFD98A", "#FFFBEA"], text="#1B1A2E", mist="#FFE29A"),
 "genai": dict(title=["GENERATIVE", "AI"], peak="Makalu", alt="8,485 m", at=(27.8897, 87.0886), cam=(27.95, 87.02, 7300), sun=(236, 24),
    sky=["#24104F", "#5B1FA6", "#C13BC4", "#FF9BD2"], inks=["#160A33", "#3A1670", "#6B32B0", "#B565DA", "#F3B4E6", "#FFF4FF"], text="#FFF4FF", mist="#D77AD8"),
}[KEY]
SC = 2 if KEY == "genai" else 1                         # chunkier grain for the denoising poster
w, h0 = W // SC, H // SC
mx, my, mz = T.summit(*C["at"])
cx, cy = T.px(*C["cam"][:2])
az = math.degrees(math.atan2(mx - cx, -(my - cy)))
v = View(T, *C["cam"], az + (-3 if KEY == "ml" else 0), 40, w, h0, int(h0 * .60), exag=1.75, dmin=700)
X, Y, D = v.point(mx, my, mz)
shift = Y - h0 * .43                                     # put every summit at the same height
v = View(T, *C["cam"], az + (-3 if KEY == "ml" else 0), 40, w, h0, int(h0 * .60 - shift), exag=1.75, dmin=700)
X, Y, D = v.point(mx, my, mz)
L, h, sl, n = v.light(*C["sun"]), v.sample(T.H), v.sample(T.slope), blue_noise((h0, w))
snow = np.clip((h - 5000) / 1200, 0, 1) * np.clip((2 - sl) / .8, 0, 1)
depth = np.clip((v.dist - D * .25) / (D * .75), 0, 1)
val = np.clip(L * .95 + .05, 0, 1) * (.42 + .58 * snow) * (.45 + .55 * depth) + .06 * snow
val -= np.clip((v.edges() - .05) * 3, 0, .22)
img = ramp(val, C["inks"], n, .5)
hz = np.clip((v.dist - D * 1.25) / 50000, 0, .6)[..., None]
img = img * (1 - hz) + hexc(C["mist"]) * hz
X, Y = X * SC, Y * SC


def embed(a, mask, colors=20):
    a = np.dstack([a, np.where(mask, 255, 0)]).astype(np.uint8); a[~mask] = 0
    b = io.BytesIO()
    Image.fromarray(a, "RGBA").quantize(colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(b, "PNG", optimize=True)
    return f'width="{W}" height="{H}" style="image-rendering:pixelated" href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"'


rnd = random.Random(4)
css, back, front = "", [], []
if KEY == "security":
    css = ".bm{transform-origin:%.0fpx %.0fpx;animation:bm 9s ease-in-out infinite alternate}@keyframes bm{from{transform:rotate(-62deg)}to{transform:rotate(58deg)}}.lk{animation:lk 1.5s infinite alternate}@keyframes lk{to{opacity:.35}}" % (X, Y - 14)
    back = [f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, 420):.0f}" r="{rnd.choice([.9, 1.2, 1.7])}" fill="#FFE3C2" opacity="{rnd.uniform(.3, .9):.2f}"/>' for _ in range(70)]
    back.append(f'<defs><linearGradient id="bg" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#FFE9B8" stop-opacity=".95"/><stop offset="1" stop-color="#FFE9B8" stop-opacity="0"/></linearGradient></defs>'
                f'<g class="bm"><path d="M{X - 4:.0f} {Y - 14:.0f}L{X - 95:.0f} {Y - 620:.0f}H{X + 95:.0f}L{X + 4:.0f} {Y - 14:.0f}z" fill="url(#bg)"/></g>')
    front.append(f'<path d="M{X - 11:.0f} {Y + 8:.0f}l3 -20h16l3 20z" fill="#0B0710"/><path d="M{X - 12:.0f} {Y - 12:.0f}l12 -10l12 10z" fill="#0B0710"/><circle class="lk" cx="{X:.0f}" cy="{Y - 9:.0f}" r="4.5" fill="#FFE9B8"/>')
if KEY == "devops":
    back.append(f'<circle cx="{W * .77:.0f}" cy="250" r="64" fill="#FFF7D0"/>')
    # cable route: valley to summit and over
    pts = [(-30, 742), (150, 585), (X - 8, Y - 30), (W + 40, Y + 120)]
    line = f"M{pts[0][0]} {pts[0][1]}Q70 {690} {pts[1][0]} {pts[1][1]}Q{(150 + X) / 2 + 12:.0f} {(585 + Y) / 2 + 38:.0f} {pts[2][0]:.0f} {pts[2][1]:.0f}Q{(X + W) / 2:.0f} {Y + 70:.0f} {pts[3][0]} {pts[3][1]:.0f}"
    front.append(f'<path d="M150 583v78M{X - 8:.0f} {Y - 32:.0f}v42" stroke="#07303F" stroke-width="7"/><path d="M136 588h28M{X - 22:.0f} {Y - 28:.0f}h28" stroke="#07303F" stroke-width="6"/>')
    front.append(f'<path d="{line}" fill="none" stroke="#07303F" stroke-width="3"/>')
    for i in range(6):
        front.append(f'<g><g><path d="M0 0v13" stroke="#07303F" stroke-width="3"/><rect x="-15" y="12" width="30" height="23" rx="6" fill="{["#FF5A36", "#FFC21A"][i % 2]}"/><path d="M-10 17h8v8h-8zM2 17h8v8h-8z" fill="#07303F"/></g>'
                     f'<animateMotion dur="30s" begin="-{i * 5}s" repeatCount="indefinite" path="{line}"/></g>')
if KEY == "ml":
    back.append(f'<circle cx="{W * .24:.0f}" cy="300" r="78" fill="#F4511E"/>')
    css = ".bx{stroke-dasharray:900;animation:bx 7s ease-out infinite}@keyframes bx{0%{stroke-dashoffset:900}28%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:-900}}.lb{animation:lb 7s infinite}@keyframes lb{0%,20%{opacity:0}28%,92%{opacity:1}100%{opacity:0}}"
    yx, yy = 452, 668                                    # yeti, mid-stride on the foreground ridge
    front.append(f'<g transform="translate({yx} {yy})" fill="#FFFBEA" stroke="#1B1A2E" stroke-width="2.5" stroke-linejoin="round"><path d="M-6 -62c10 -5 21 1 21 12c10 5 14 16 13 28l5 17l-9 2l-6 -14c0 8 1 12 5 20l6 18h-14l-9 -20l-9 20h-15l9 -26c-3 -9 -3 -17 -1 -25l-10 13l-8 -5l13 -24c1 -8 5 -13 9 -16z"/><path d="M1 -51h9v5h-9z" fill="#1B1A2E" stroke="none"/></g>')
    for i, (x, y, bw, bh, name, c) in enumerate([(X - 78, Y - 26, 168, 150, "summit  0.98", "#1B1A2E"), (yx - 42, yy - 78, 88, 104, "yeti  0.66", "#D7263D"), (W * .24 - 90, 210, 180, 180, "sun  0.99", "#1B1A2E")]):
        tw = lab.width(name, 21) + 18
        front.append(f'<rect class="bx" style="animation-delay:{i * .5}s" x="{x:.0f}" y="{y:.0f}" width="{bw}" height="{bh}" fill="none" stroke="{c}" stroke-width="4"/>'
                     f'<g class="lb" style="animation-delay:{i * .5}s"><path d="M{x - 2:.0f} {y - 28:.0f}h{tw:.0f}v28h-{tw:.0f}z" fill="{c}"/><path d="{lab.path(name, x + 7, y - 7, 21)}" fill="#FFF3C4"/></g>')

s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{" ".join(C["title"]).title()} poster">',
     f'<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>',
     '<defs><linearGradient id="s" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .25, .46, .62), C["sky"])) + '</linearGradient><clipPath id="r"><rect width="640" height="800" rx="18"/></clipPath></defs><g clip-path="url(#r)">',
     f'<rect width="{W}" height="{H}" fill="url(#s)"/>', *back]
if KEY == "genai":
    sky = np.array([hexc(c) for c in C["sky"]])
    yy = np.clip(np.linspace(0, 1, h0) / .62, 0, 1) * 3
    full = np.where(v.mask[..., None], img, sky[np.clip(np.rint(yy[:, None] + (n - .5) * .9), 0, 3).astype(int)])
    rng = np.random.default_rng(5)
    noise = np.array([hexc(c) for c in C["inks"] + C["sky"]])[rng.integers(0, 10, (h0, w))]
    order = rng.random((h0, w))
    steps = [0.0, .22, .5, .8, 1.0]
    N, total = len(steps), 9.0
    # each frame covers the last; the finished picture holds longest
    marks = [0, .08, .17, .26, .35]
    s.append("<style>" + "".join(f".n{i}{{animation:n{i} {total}s step-end infinite}}@keyframes n{i}{{0%{{opacity:0}}{marks[i] * 100:.0f}%{{opacity:1}}}}" for i in range(1, N)) + "</style>")
    for i, p in enumerate(steps):
        s.append(f'<image class="n{i}" {embed(np.where((order < p)[..., None], full, noise), np.ones((h0, w), bool), 16)}/>')
else:
    s.append(f'<image {embed(img, v.mask)}/>')
s += front
CAPS = {"security": .72, "devops": .72, "ml": .66, "genai": .8}[KEY]
fit = lambda t, cap: min(cap, cap * (W - 70) / big.width(t, cap))
base = 46
if KEY == "security":                                    # stencilled like a crate; the beam lights it from behind
    for t in C["title"]:
        size = fit(t, 128); sy = 1.2
        base += size * CAPS * sy + (14 if t == 'SECURITY' else 0)
        d = big.path(t, W / 2, base, size, 0, "middle", sy)
        s.append(f'<path fill="#0B0710" opacity=".6" d="{d}" transform="translate(5 6)"/><path fill="{C["text"]}" d="{d}"/>')
if KEY == "devops":                                      # signboard letters hung from the cable, swaying
    size = fit("DEVOPS", 150); x = (W - big.width("DEVOPS", size)) / 2; base = 172
    s.append('<style>.sw{animation:sw 3.4s ease-in-out infinite alternate}@keyframes sw{from{transform:rotate(-3deg)}to{transform:rotate(3deg)}}</style><path d="M-10 26Q320 74 650 26" fill="none" stroke="#07303F" stroke-width="4"/>')
    for i, c in enumerate("DEVOPS"):
        cw = big.width(c, size); mid = x + cw / 2; cy = 26 + 48 * (1 - ((mid - 320) / 330) ** 2)
        d = big.path(c, 0, 118, size, 0, "middle", 1.12)
        s.append(f'<g transform="translate({mid:.1f} {cy:.1f})"><g class="sw" style="animation-delay:-{i * .55:.2f}s"><path d="M-16 0V36M16 0V36" stroke="#07303F" stroke-width="3.5"/><path d="{d}" fill="#07303F" transform="translate(5 6)"/><path d="{d}" fill="{["#FFFFFF", "#FFC21A"][i % 2]}"/></g></g>')
        x += cw
if KEY == "ml":                                          # letters with their own keypoints
    t = C["title"][0]; size = fit(t, 170); base = 152
    d = big.path(t, W / 2, base, size, 0, "middle", 1.1)
    s.append(f'<path fill="{C["text"]}" d="{d}"/>')
    x = W / 2 - big.width(t, size) / 2
    dots, links = [], []
    for c in t:
        if c not in " /":
            pts = [min(q, key=lambda p: (p[0] - tx) ** 2 + (p[1] - ty) ** 2) for q in ice.glyph_polys(big, c, x, base, size, 1.1)[:1]
                   for tx, ty in ((x, base - 200), (x + 200, base - 200), (x + 200, base), (x, base))]
            links.append("M" + "L".join(f"{a:.0f} {b:.0f}" for a, b in pts) + "z"); dots += pts
        x += big.width(c, size)
    s.append(f'<path d="{"".join(links)}" fill="none" stroke="#F4511E" stroke-width="2.5" stroke-dasharray="7 5"/>' + "".join(f'<circle cx="{a:.0f}" cy="{b:.0f}" r="7" fill="#F4511E" stroke="#FFF3C4" stroke-width="2.5"/>' for a, b in dots))
if KEY == "genai":                                       # pixels still settling into place
    P, rng2, px = 6, np.random.default_rng(11), []
    for t in C["title"]:
        size = fit(t, 142); base += size * CAPS + (16 if t == 'AI' else 0)
        x, m = W / 2 - big.width(t, size) / 2, np.zeros((H, W), bool)
        for c in t:
            m |= ice.mask_of(ice.glyph_polys(big, c, x, base, size), W, H); x += big.width(c, size)
        g = m[:H // P * P, :W // P * P].reshape(H // P, P, W // P, P).mean((1, 3)) > .5
        top = base - size * CAPS
        for j, i in zip(*np.nonzero(g)):
            px.append((i, j, (j * P - top) / (size * CAPS)))
    solid, loose = [], [[], [], [], []]
    for i, j, f in px:
        if rng2.random() < .10 + .22 * max(0, f - .35):
            loose[int(rng2.integers(4))].append(f"M{i * P} {j * P}h{P}v{P}h-{P}z")
        else:
            solid.append(f"M{i * P} {j * P}h{P}v{P}h-{P}z")
    s.append("<style>" + "".join(f".q{k}{{animation:q{k} 9s cubic-bezier(.2,.8,.3,1) infinite}}@keyframes q{k}{{0%{{opacity:0;transform:translate({dx}px,{dy}px)}}{34 + k * 4}%,94%{{opacity:1;transform:none}}100%{{opacity:0;transform:translate({dx}px,{dy}px)}}}}" for k, (dx, dy) in enumerate([(-60, 90), (70, 130), (-24, 170), (96, 60)])) + "</style>")
    s.append(f'<g shape-rendering="crispEdges"><path d="{"".join(solid)}" fill="#160A33" transform="translate(6 6)" opacity=".7"/><path d="{"".join(solid)}" fill="{C["text"]}"/>' + "".join(f'<path class="q{k}" d="{"".join(v)}" fill="{["#FFFFFF", "#FF9BD2", "#FFE08A", "#9BE8FF"][k]}"/>' for k, v in enumerate(loose)) + "</g>")
s.append(f'<defs><linearGradient id="ft" x2="0" y2="1"><stop stop-color="{C["inks"][0]}" stop-opacity="0"/><stop offset="1" stop-color="{C["inks"][0]}" stop-opacity=".88"/></linearGradient></defs><rect y="{H - 170}" width="{W}" height="170" fill="url(#ft)"/>')
foot = "#FFFFFF" if KEY != "ml" else "#FFF3C4"
s.append(f'<path d="{lab.path(C["peak"], 34, H - 34, 30)}" fill="{foot}"/><path d="{lab.path(C["alt"], W - 34, H - 34, 30, 0, "end")}" fill="{foot}"/></g></svg>')
o = "".join(s); open(f"{OUT}/poster-{KEY}.svg", "w", encoding="utf-8").write(o)
print(KEY, len(o) // 1024, "KB summit", round(X), round(Y))
