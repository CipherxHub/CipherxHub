"""Turns text into SVG outlines so the artwork needs no fonts."""
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


class Face:
    def __init__(self, path):
        self.f = TTFont(path)
        self.cmap, self.hm, self.gs = self.f.getBestCmap(), self.f["hmtx"], self.f.getGlyphSet()
        self.upm = self.f["head"].unitsPerEm

    def width(self, s, size, track=0):
        return sum(self.hm[self.cmap[ord(c)]][0] * size / self.upm + track for c in s) - track

    def path(self, s, x, y, size, track=0, anchor="start", sy=1.0):
        w = self.width(s, size, track)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        k, pen = size / self.upm, SVGPathPen(self.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in s:
            g = self.cmap[ord(c)]
            self.gs[g].draw(TransformPen(pen, (k, 0, 0, -k * sy, x, y)))
            x += self.hm[g][0] * k + track
        return pen.getCommands()
