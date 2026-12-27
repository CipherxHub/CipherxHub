"""The climb so far: dated milestones on a real contour map of the Everest region.
Usage: python trail.py <dem.npz> <font dir> <art dir>"""
import sys
import numpy as np
from contourpy import contour_generator
from scipy.ndimage import gaussian_filter, zoom
from content import TRAIL as STOPS
from lettering import Face

DEM, FONTS, OUT = sys.argv[1:4]
big, hand, handb = (Face(f"{FONTS}/{n}.woff2") for n in ("big-shoulders-display", "kalam400", "kalam700"))
d = np.load(DEM); Z = max((d[k] for k in d.files if d[k].ndim == 2), key=lambda a: a.size).astype(float)
INK, RED, PAPER = "#26305C", "#D7263D", "#F7EBCB"
LAYOUT = {
    "wide": (850, 520, [(92, 432), (262, 380), (446, 436), (640, 392), (748, 262), (556, 216), (350, 262), (206, 150)], (408, 108)),
    "tall": (420, 860, [(74, 772), (250, 700), (92, 610), (262, 524), (100, 436), (262, 352), (104, 264), (232, 166)], None),
}


def spline(p, n=14):
    q = [p[0], *p, p[-1]]; out = []
    for i in range(1, len(q) - 2):
        a, b, c, e = map(np.array, q[i - 1:i + 3])
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array([*out, p[-1]])


if len(STOPS) != 8:
    sys.exit(f"The trail map needs exactly 8 stops, but content.py has {len(STOPS)}.")
for shape, (W, H, P, title_at) in LAYOUT.items():
    gh, gw = H // 5, W // 5
    y0, x0 = Z.shape[0] // 3, Z.shape[1] // 3
    step = 3
    g = gaussian_filter(Z[y0:y0 + gh * step, x0:x0 + gw * step], 7)[::step, ::step]
    g = zoom(g, (H / g.shape[0] / 5, W / g.shape[1] / 5), order=1)
    kx, ky = W / (g.shape[1] - 1), H / (g.shape[0] - 1)
    cg = contour_generator(z=g)
    lo, hi = g.min(), g.max()
    lev = np.linspace(lo, hi, 20)[1:-1]
    minor, major = [], []
    for i, l in enumerate(lev):
        for c in cg.lines(l):
            if len(c) > 9:
                (major if i % 5 == 2 else minor).append("M" + "L".join(f"{a * kx:.0f} {b * ky:.0f}" for a, b in c[::3]))
    grid = "".join(f"M{x} 0V{H}" for x in range(85, W, 85)) + "".join(f"M0 {y}H{W}" for y in range(85, H, 85))
    T = spline(P); path = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in T)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(T, axis=0).T))]; L = seg[-1]
    fs, hs = (25, 17) if shape == "wide" else (25, 18)
    dur, pts, boxes = 16, [], []
    css = [f".tr{{stroke-dasharray:{L:.0f};animation:tr {dur}s linear -10.5s infinite}}@keyframes tr{{0%{{stroke-dashoffset:{L:.0f}}}62%,96%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}",
           f".me{{offset-path:path('{path}');offset-rotate:0deg;offset-distance:100%;animation:me {dur}s linear -10.5s infinite}}@keyframes me{{0%{{offset-distance:0%}}62%,100%{{offset-distance:100%}}}}"]
    for i, ((x, y), (when, name, what)) in enumerate(zip(P, STOPS)):
        at = seg[min(i * 14, len(seg) - 1)] / L * 62
        css.append(f".f{i}{{transform-box:fill-box;transform-origin:0 100%;animation:f{i} {dur}s ease-out -10.5s infinite}}@keyframes f{i}{{0%,{max(at - .1, 0):.1f}%{{transform:scale(0)}}{at + 1.6:.1f}%{{transform:scale(1.18)}}{at + 2.8:.1f}%,97%{{transform:none}}100%{{transform:scale(0)}}}}")
        last = i == len(P) - 1
        w = max(big.width(name.upper(), fs, .5), hand.width(what, hs)) + 8
        lx = min(x - 6, W - w - 10); ly = y + 34
        box = (lx, ly - fs * .8, lx + w - 8, ly + 24)
        for other, b in boxes:
            if box[0] < b[2] and b[0] < box[2] and box[1] < b[3] and b[1] < box[3]:
                sys.exit(f"Trail labels overlap: {name!r} and {other!r} ({shape}). Shorten one in content.py.")
        boxes.append((name, box))
        for (ox, oy), (_, other, _w) in zip(P, STOPS):
            if other != name and box[0] < ox + 88 and ox - 3 < box[2] and box[1] < oy - 24 and oy - 47 < box[3]:
                sys.exit(f"Trail label {name!r} covers the flag of {other!r} ({shape}). Shorten it in content.py.")
        flag = f'<g transform="translate({x} {y})"><g class="f{i}"><path d="M0 0V-46" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/><path d="M1 -46h86l-9 11l9 11H1z" fill="{"#7A3FE0" if last else RED}"/><path fill="#fff" d="{big.path(when.upper(), 7, -29, 16, .4)}"/></g></g>'
        text = f'{big.path(name.upper(), lx, ly, fs, .5)}'
        sub = hand.path(what, lx, ly + 20, hs)
        pts.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/><g stroke="{PAPER}" stroke-width="7" stroke-linejoin="round" paint-order="stroke"><path fill="{INK}" d="{text}"/><path fill="#4A5078" d="{sub}"/></g>{flag}')
    nx, ny = (W - 62, 74)
    compass = f'<g transform="translate({nx} {ny})"><circle r="34" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/><path d="M0 -27L8 0H-8z" fill="{RED}"/><path d="M0 27L8 0H-8z" fill="{INK}"/><path fill="{INK}" d="{big.path("N", 0, -40, 20, 0, "middle")}"/></g>'
    head = ""
    if title_at:
        head = f'<path fill="{INK}" d="{big.path("NEXT SUMMIT: YOURS?", title_at[0], title_at[1] - 34, 30, 1)}"/><path fill="#5A5F86" d="{hand.path("Open to internships and freelance work", title_at[0], title_at[1] - 8, 19)}"/>'
    else:
        head = f'<path fill="{INK}" d="{big.path("NEXT SUMMIT: YOURS?", 28, 62, 33, .5)}"/><path fill="#5A5F86" d="{hand.path("Open to internships and freelance", 28, 90, 19)}"/>'
    # a dotted line from the last stop towards the next summit
    ex, ey = P[-1]; tx, ty = (title_at[0] - 16, title_at[1] - 40) if title_at else (150, 104)
    ahead = f'<path d="M{ex} {ey}Q{(ex + tx) / 2:.0f} {min(ey, ty) - (46 if title_at else -30)} {tx} {ty}" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="1 9" stroke-linecap="round"/>'
    folds = "".join(f'<path d="M{W * k / 4:.0f} 0h{W / 4:.0f}v{H}h-{W / 4:.0f}z" fill="#8A6B2E" opacity="{.07 if k % 2 else 0}"/>' for k in range(4))
    label = "Trail map of my projects. " + " ".join(f"{a}: {b}, {c}." for a, b, c in STOPS) + " Next summit: yours? Open to internships and freelance work."
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}"><style>{"".join(css)}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
           f'<clipPath id="b"><rect width="{W}" height="{H}" rx="14"/></clipPath><g clip-path="url(#b)"><path d="M0 0h{W}v{H}H0z" fill="{PAPER}"/><path d="{grid}" stroke="#6BA7C9" stroke-width="1" opacity=".35"/>'
           f'<path d="{"".join(minor)}" fill="none" stroke="#B9854A" stroke-width="1" opacity=".5"/><path d="{"".join(major)}" fill="none" stroke="#A56B2D" stroke-width="2" opacity=".55"/>{folds}'
           f'{ahead}<path d="{path}" fill="none" stroke="{RED}" stroke-width="3" opacity=".25"/><path class="tr" d="{path}" fill="none" stroke="{RED}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>{"".join(pts)}{compass}{head}'
           f'<g class="me"><circle cy="-6" r="13" fill="#FFC21A" stroke="{INK}" stroke-width="3"/><path d="M-5 -1l5 -11l5 11" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/></g></g></svg>')
    open(f"{OUT}/trail-{shape}.svg", "w", encoding="utf-8").write(svg + "\n"); print(shape, len(svg) // 1024, "KB")
