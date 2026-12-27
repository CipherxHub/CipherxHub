"""Renders real Himalaya elevation data as flat, screen-print style artwork."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

R_EARTH = 6371000.0


class Terrain:
    def __init__(self, npz, smooth=0.8):
        d = np.load(npz)
        self.H = gaussian_filter(d["H"], smooth)
        self.x0, self.y0, self.n = int(d["x0"]), int(d["y0"]), 2 ** int(d["Z"])
        self.mpp = 156543.03 * math.cos(math.radians(27.9)) / self.n   # metres per pixel
        gy, gx = np.gradient(self.H, self.mpp)
        self.gx, self.gy = gx, gy
        self.slope = np.hypot(gx, gy)
        self.curv = gaussian_filter(self.H, 2) - gaussian_filter(self.H, 9)

    def px(self, lat, lon):
        x = (lon + 180) / 360 * self.n
        y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * self.n
        return (x - self.x0) * 256, (y - self.y0) * 256

    def summit(self, lat, lon, r=30):
        c, w = self.px(lat, lon)
        c, w = int(c), int(w)
        win = self.H[w - r:w + r, c - r:c + r]
        i, j = np.unravel_index(win.argmax(), win.shape)
        return c - r + j, w - r + i, float(win.max())


class View:
    def __init__(self, T, lat, lon, alt, az, fov, W, H, horizon, exag=1.6, dmin=1500, dmax=95000):
        self.T, self.W, self.Hh, self.az, self.fov = T, W, H, math.radians(az), math.radians(fov)
        self.cx, self.cy = T.px(lat, lon)
        self.alt, self.hy, self.ex = alt, horizon, exag
        self.f = W / self.fov
        n = 2600
        d = dmin * (dmax / dmin) ** np.linspace(0, 1, n)
        a = self.az + (np.arange(W) + 0.5 - W / 2) / self.f
        self.X = (self.cx + np.outer(d / T.mpp, np.sin(a))).astype(np.float32)
        self.Y = (self.cy - np.outer(d / T.mpp, np.cos(a))).astype(np.float32)
        z = map_coordinates(T.H, [self.Y, self.X], order=1, cval=0.0)
        up = self.f * exag * (z - alt - (d ** 2 / (2 * R_EARTH))[:, None]) / d[:, None]
        cm = np.maximum.accumulate(horizon - up, axis=0) if False else np.minimum.accumulate(horizon - up, axis=0)
        idx = np.full((H, W), -1, np.int32)
        rows = np.arange(H) + 0.5
        for c in range(W):                                   # first distance whose silhouette reaches this row
            k = np.searchsorted(-cm[:, c], -rows, side="left")
            idx[:, c] = np.where(k < n, k, -1)
        self.idx, self.d, self.mask = idx, d, idx >= 0
        cols = np.broadcast_to(np.arange(W), (H, W))
        i = np.clip(idx, 0, n - 1)
        self.sx, self.sy, self.dist = self.X[i, cols], self.Y[i, cols], d[i]

    def sample(self, field, order=1):
        return map_coordinates(field, [self.sy, self.sx], order=order, mode="nearest")

    def point(self, mx, my, h):
        dx, dy = (mx - self.cx) * self.T.mpp, -(my - self.cy) * self.T.mpp
        d = math.hypot(dx, dy)
        a = (math.atan2(dx, dy) - self.az + math.pi) % (2 * math.pi) - math.pi
        return self.W / 2 + a * self.f, self.hy - self.f * self.ex * (h - self.alt - d * d / (2 * R_EARTH)) / d, d

    def light(self, sun_az, sun_el, relief=1.0):
        T = self.T
        a, e = math.radians(sun_az), math.radians(sun_el)
        lx, ly, lz = math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)
        gx, gy = self.sample(T.gx) * relief, self.sample(T.gy) * relief
        return (-gx * lx - gy * ly + lz) / np.sqrt(gx ** 2 + gy ** 2 + 1)

    def edges(self):
        ld = np.log(np.where(self.mask, self.dist, 4e5))
        e = np.zeros_like(ld)
        e[1:] = np.maximum(e[1:], ld[:-1] - ld[1:])
        return e


def blue_noise(shape, seed=3):
    rng = np.random.default_rng(seed)
    n = rng.random((256, 256))
    for _ in range(4):
        n = n - gaussian_filter(n, 1.6, mode="wrap")
        n = np.argsort(np.argsort(n.ravel())).reshape(n.shape) / n.size
    return np.tile(n, (shape[0] // 256 + 1, shape[1] // 256 + 1))[:shape[0], :shape[1]]


def hexc(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)


def ramp(v, colors, dither=None, amount=0.9):
    """Posterise v (0..1) into flat inks, using grain where two inks meet."""
    C = np.array([hexc(c) for c in colors])
    x = np.clip(v, 0, 1) * (len(C) - 1)
    if dither is not None:
        x = x + (dither - 0.5) * amount
    return C[np.clip(np.rint(x), 0, len(C) - 1).astype(int)]
