"""Base camp footer: tools on a line of flags, tents, and someone coding by laptop light.
Usage: python camp.py <dem.npz> <font dir> <out dir> <night|dawn> <wide|tall>"""
import base64, io, random, sys
import numpy as np
from PIL import Image
from terrain import *
from lettering import Face

DEM, FONTS, OUT, THEME, SHAPE = sys.argv[1:6]
lab = Face(f"{FONTS}/hind600.woff2"); T = Terrain(DEM)
TOOLS = ["Python", "TypeScript", "JavaScript", "Bash", "C++", "Kotlin", "Docker", "Linux", "ONNX", "MCP"]
wide = SHAPE == "wide"
W, H = (1400, 520) if wide else (760, 720)
P = {"night": dict(sky=["#070B24", "#1B1B55", "#5A2A78", "#C2476F"], inks=["#0C0E2A", "#1D1B50", "#3D3888", "#7F78C4", "#C9C3EE", "#FFF6F0"], sun=(205, 22), rope="#FFE9CF",
                   g1="#0A0C24", g2="#05071A", tent=["#FF9A3C", "#FFC04D", "#FF7A5C"], shade="#C2476F", body="#05071A", mist="#6A3A86"),
     "dawn": dict(sky=["#2E8FB8", "#7CC4CF", "#F7D9A8", "#FFB38A"], inks=["#3E5490", "#6B7CB6", "#A794BE", "#F2A999", "#FFD9BE", "#FFFFFF"], sun=(208, 26), rope="#14264A",
                  g1="#1F4676", g2="#14305C", tent=["#FF7A3C", "#FFC21A", "#E0332B"], shade="#14305C", body="#0B1C3A", mist="#FFD3B8")}[THEME]
hy = 330 if wide else 520
v = View(T, 27.995, 86.828, 5750, 112 if wide else 104, 74 if wide else 46, W, H, hy, exag=1.0 if wide else 1.0, dmin=900)
L, h, sl, n = v.light(*P["sun"]), v.sample(T.H), v.sample(T.slope), blue_noise((H, W))
snow = np.clip((h - 5300) / 900, 0, 1) * np.clip((2 - sl) / .8, 0, 1)
val = np.clip(L * .95 + .05, 0, 1) * (.5 + .5 * snow) + .08 * snow - np.clip((v.edges() - .05) * 3, 0, .2)
img = ramp(val, P["inks"], n, .5)
hz = np.clip((v.dist - 6000) / 60000, 0, .4)[..., None]
img = img * (1 - hz) + hexc(P["mist"]) * hz
a = np.dstack([img, np.where(v.mask, 255, 0)]).astype(np.uint8); a[~v.mask] = 0
b = io.BytesIO(); Image.fromarray(a, "RGBA").quantize(24, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(b, "PNG", optimize=True)
rnd = random.Random(2)
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Base camp. Tools: {", ".join(TOOLS)}">',
     '<style>.w{transform-box:fill-box;transform-origin:top;animation:w 1.9s ease-in-out infinite alternate}@keyframes w{from{transform:skewX(-5deg)}to{transform:skewX(6deg) scaleY(.96)}}.l{animation:l 2.6s infinite alternate}@keyframes l{to{opacity:.7}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>',
     '<defs><linearGradient id="s" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .3, .6, .8), P["sky"])) + f'</linearGradient><radialGradient id="g"><stop stop-color="{P["tent"][1]}" stop-opacity=".55"/><stop offset="1" stop-color="{P["tent"][1]}" stop-opacity="0"/></radialGradient></defs>',
     f'<rect width="{W}" height="{H}" fill="url(#s)"/>']
if THEME == "night":
    s += [f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, hy * .8):.0f}" r="{rnd.choice([.9, 1.2, 1.7])}" fill="#fff" opacity="{rnd.uniform(.4, 1):.2f}"/>' for _ in range(110)]
s.append(f'<image width="{W}" height="{H}" href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"/>')
G = H - (92 if wide else 110)
yx = W * (.50 if wide else .27)                         # the yeti checks on camp now and then
s.append('<style>.yt{transform:translateY(96px);animation:yt 14s 2s ease-in-out infinite}@keyframes yt{0%,8%,46%,100%{transform:translateY(96px)}14%,40%{transform:none}}.hi{transform-box:fill-box;transform-origin:50% 100%;animation:hi .5s ease-in-out infinite alternate}@keyframes hi{from{transform:rotate(-14deg)}to{transform:rotate(18deg)}}</style>'
         f'<g transform="translate({yx:.0f} {G + 4})"><g class="yt" fill="#F4F7FF" stroke="#1B1A2E" stroke-width="3" stroke-linejoin="round"><path class="hi" d="M30 -30l14 -40q8 -10 15 0q3 6 -1 12l-14 38z"/><path d="M-36 20q-4 -84 36 -86q40 2 36 86z"/><path d="M-19 -36q0 -15 19 -15t19 15q0 15 -19 15t-19 -15z" fill="#8FB4E8"/></g>'
         '<g class="yt" fill="#1B1A2E"><circle cx="-8" cy="-38" r="3.4"/><circle cx="8" cy="-38" r="3.4"/><path d="M-6 -29q6 5 12 0" stroke="#1B1A2E" stroke-width="2.6" fill="none" stroke-linecap="round"/></g></g>')
s.append(f'<path d="M0 {G}C{W * .2:.0f} {G - 34} {W * .35:.0f} {G + 12} {W * .52:.0f} {G - 4}S{W * .85:.0f} {G - 40} {W} {G - 10}V{H}H0z" fill="{P["g1"]}"/>')


def tent(x, y, k, c, i):
    glow = f'<ellipse class="l" style="animation-delay:-{i}s" cx="{x}" cy="{y}" rx="{120 * k:.0f}" ry="{52 * k:.0f}" fill="url(#g)"/>' if THEME == "night" else ""
    q = lambda u: f"{u * k:.1f}"
    return (glow + f'<g transform="translate({x} {y})"><path d="M{q(-62)} 0Q{q(-46)} {q(-58)} 0 {q(-62)}Q{q(46)} {q(-58)} {q(62)} 0z" fill="{c}"/>'
            f'<path d="M0 {q(-62)}Q{q(46)} {q(-58)} {q(62)} 0H{q(22)}Q{q(20)} {q(-40)} 0 {q(-62)}z" fill="{P["shade"]}" opacity=".45"/>'
            f'<path d="M{q(-20)} 0Q{q(-14)} {q(-34)} 0 {q(-40)}Q{q(12)} {q(-30)} {q(14)} 0z" fill="{P["body"]}" opacity=".8"/></g>')


for i, (fx, k) in enumerate([(.09, 1.0), (.2, .72), (.86, 1.05)] if wide else [(.16, .95), (.38, .68), (.87, .85)]):
    s.append(tent(round(W * fx), G + 14 + (i % 2) * 6, k, P["tent"][i], i))
s.append(f'<path d="M0 {H - 34}C{W * .3:.0f} {H - 62} {W * .6:.0f} {H - 18} {W} {H - 46}V{H}H0z" fill="{P["g2"]}"/>')
# the coder
x, y = round(W * (.70 if wide else .63)), G + 26
s.append((f'<circle class="l" cx="{x + 34}" cy="{y - 24}" r="74" fill="url(#g)"/>' if THEME == "night" else "") +
         f'<g transform="translate({x} {y})"><path d="M-15 0c-6 -26 -1 -42 13 -46c12 2 17 12 18 24l16 9l-3 6l-20 -6l1 5l22 4v5z" fill="{P["tent"][2]}"/><circle cx="3" cy="-56" r="11" fill="{P["body"]}"/><path d="M-9 -58a12 12 0 0 1 24 -1z" fill="#22C3DB"/>'
         f'<path d="M26 -7h26l7 -24" fill="none" stroke="#DCE6F5" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>')
# flags, in the traditional order: blue, white, red, green, yellow
FL = [("#2563EB", "#fff"), ("#FFFFFF", "#14264A"), ("#DC2F2F", "#fff"), ("#138A4E", "#fff"), ("#FFC21A", "#2B1B00")]


def rope(x0, y0, x1, y1, sag, names, fs, fw, fh):
    f = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 4 * sag * t * (1 - t))
    s.append(f'<path d="M{x0} {y0}Q{(x0 + x1) / 2} {(y0 + y1) / 2 + 2 * sag} {x1} {y1}" fill="none" stroke="{P["rope"]}" stroke-width="2.5"/>')
    gap = (1 - .02) / len(names)
    for i, nme in enumerate(names):
        t0 = .01 + gap * i + (gap - fw / (x1 - x0)) / 2
        (ax, ay), (bx, by) = f(t0), f(t0 + fw / (x1 - x0))
        c, ink = FL[i % 5]
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        s.append(f'<g transform="translate({ax:.1f} {ay:.1f}) rotate({ang:.1f})"><g class="w" style="animation-delay:-{i * .37:.2f}s"><path d="M0 0h{fw}v{fh}h-{fw}z" fill="{c}"/><path d="{lab.path(nme, fw / 2, fh / 2 + fs * .34, fs, 0, "middle")}" fill="{ink}"/></g></g>')


if wide:
    rope(-10, 34, W + 10, 26, 58, TOOLS, 23, 124, 74)
else:
    rope(-10, 40, W + 10, 24, 40, TOOLS[:5], 26, 140, 84)
    rope(-10, 180, W + 10, 200, 40, TOOLS[5:], 26, 140, 84)
s.append('</svg>')
o = "".join(s); open(f"{OUT}/camp-{THEME}-{SHAPE}.svg", "w", encoding="utf-8").write(o); print("camp", THEME, SHAPE, len(o) // 1024, "KB")
