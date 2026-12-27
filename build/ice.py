"""Letters carved from ice: faceted faces, a rock-dark extrusion, settled snow and icicles."""
import math
import numpy as np
from contourpy import contour_generator
from fontTools.pens.recordingPen import DecomposingRecordingPen
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import Delaunay


def glyph_polys(face, ch, x, y, size, sy=1.0):
    pen, k = DecomposingRecordingPen(face.gs), size / face.upm
    face.gs[face.cmap[ord(ch)]].draw(pen)
    out, cur, p0 = [], [], (0, 0)
    for op, a in pen.value:
        if op == "moveTo":
            cur = [a[0]]
        elif op == "lineTo":
            cur.append(a[0])
        elif op == "qCurveTo":
            pts, on = list(a), cur[-1]
            for i, c in enumerate(pts[:-1]):
                end = pts[-1] if i == len(pts) - 2 else ((c[0] + pts[i + 1][0]) / 2, (c[1] + pts[i + 1][1]) / 2)
                cur += [((1 - t) ** 2 * on[0] + 2 * t * (1 - t) * c[0] + t * t * end[0], (1 - t) ** 2 * on[1] + 2 * t * (1 - t) * c[1] + t * t * end[1]) for t in (.2, .4, .6, .8, 1)]
                on = end
        elif op == "curveTo":
            q, (b, c, d) = cur[-1], a
            cur += [tuple((1 - t) ** 3 * q[j] + 3 * t * (1 - t) ** 2 * b[j] + 3 * t * t * (1 - t) * c[j] + t ** 3 * d[j] for j in (0, 1)) for t in (.17, .33, .5, .67, .83, 1)]
        elif op == "closePath":
            out.append([(x + px * k, y - py * k * sy) for px, py in cur])
    return out


def mask_of(polys, W, H):
    m = np.zeros((H, W), np.int16)
    for p in polys:
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))
        im = Image.new("1", (W, H)); ImageDraw.Draw(im).polygon(p, fill=1)
        m += np.asarray(im).astype(np.int16) * (1 if area > 0 else -1)
    return m != 0


def trace(mask, blur=1.6, tol=1.0):
    g = contour_generator(z=gaussian_filter(np.pad(mask.astype(float), 2), blur))
    d = []
    for c in g.lines(.5):
        keep = [c[0]]
        for p in c[1:]:
            if math.hypot(*(p - keep[-1])) > 2.6 * tol:
                keep.append(p)
        if len(keep) > 5:
            d.append("M" + "L".join(f"{a - 2:.1f} {b - 2:.1f}" for a, b in keep) + "z")
    return "".join(d)


def snow(mask, seed=1, depth=15, lift=10):
    """Snow settles on every ledge that is open to the sky and not too steep."""
    H, W = mask.shape
    rng = np.random.default_rng(seed)
    lumps = gaussian_filter1d(rng.random(W), 9); lumps = (lumps - lumps.min()) / np.ptp(lumps)
    fine = gaussian_filter1d(rng.random(W), 4); fine = (fine - fine.min()) / np.ptp(fine)
    top = mask & ~np.roll(mask, 1, axis=0)
    out, ice = np.zeros_like(mask), []
    ys, xs = np.nonzero(top)
    edge = {}
    for y, x in zip(ys, xs):
        if not mask[max(0, y - 26):y, x].any():
            edge.setdefault(x, []).append(y)
    runs, live = [], []
    for x in range(W):                                    # join ledge pixels of neighbouring columns
        nxt = []
        for y in edge.get(x, []):
            r = next((r for r in live if abs(r[-1][1] - y) <= 1), None)
            if r is None:
                r = []; runs.append(r)
            r.append((x, y)); nxt.append(r)
        live = nxt
    for r in runs:
        n = len(r)
        if n < 12:
            continue
        for i, (x, y) in enumerate(r):
            e = math.sqrt(min(1, (min(i, n - 1 - i) + 1) / 15))
            a = int(lift * (.45 + .75 * lumps[x]) * e); b = int(depth * (.35 + 1.1 * fine[x]) * e)
            out[max(0, y - a):y + b, max(0, x - (2 if i == 0 else 0)):x + (3 if i == n - 1 else 1)] = True
        for _ in range(max(1, n // 42)):
            x, y = r[int(rng.integers(n // 5, max(n // 5 + 1, n - n // 5)))]
            w, l = rng.uniform(3, 5.5), rng.uniform(20, 46)
            ice.append(f"M{x - w:.1f} {y + 7}h{2 * w:.1f}L{x + rng.uniform(-1, 1):.1f} {y + 7 + l:.0f}z")
    return trace(out), "".join(ice)


def facets(x0, y0, x1, y1, tones, seed=2, cell=46):
    """Low-poly crystal faces, lit from the upper left."""
    rng = np.random.default_rng(seed)
    gx, gy = np.meshgrid(np.arange(x0 - cell, x1 + cell * 2, cell), np.arange(y0 - cell, y1 + cell * 2, cell * 1.25))
    P = np.c_[gx.ravel(), gy.ravel()] + rng.uniform(-.42, .42, (gx.size, 2)) * cell
    z = rng.random(len(P))
    groups = {}
    for t in Delaunay(P).simplices:
        a, b, c = P[t]; u, v = np.append(b - a, (z[t[1]] - z[t[0]]) * 60), np.append(c - a, (z[t[2]] - z[t[0]]) * 60)
        n = np.cross(u, v); n = n / np.linalg.norm(n) * (1 if n[2] > 0 else -1)
        lit = float(n @ np.array([-.62, -.55, .56])) + .16 * (1 - ((a + b + c)[1] / 3 - y0) / (y1 - y0))
        k = int(np.clip((1 - lit) * .84 * len(tones), 0, len(tones) - 1))
        groups.setdefault(k, []).append("M" + "L".join(f"{p[0]:.0f} {p[1]:.0f}" for p in (a, b, c)) + "z")
    return "".join(f'<path fill="{tones[k]}" stroke="{tones[k]}" d="{"".join(v)}"/>' for k, v in sorted(groups.items()))
