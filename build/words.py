"""The README's text as artwork: ice headings, a postcard, trek tickets and field notes.
Usage: python words.py <font dir> <art dir>"""
import re, sys
import numpy as np
import ice
from lettering import Face
from app_list import title as app_title
from content import APP_TICKETS, CERTS, HEADINGS, NOTES, PROJECTS

FONTS, OUT = sys.argv[1:3]
big, hand, handb, stampf = (Face(f"{FONTS}/{n}.woff2") for n in ("big-shoulders-display", "kalam400", "kalam700", "black-ops-one"))
NAVY, CREAM, INK = "#1A2050", "#FFF3DC", "#1B2350"
TONES, ROCK = ["#FFFFFF", "#EEF6FF", "#D3E6FF", "#B3CDFA", "#93AEF0", "#7C93E0"], "#2B2170"


def save(name, w, h, label, body, css=""):
    label = label.replace("&", "&amp;").replace('"', "&quot;")
    open(f"{OUT}/{name}.svg", "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" role="img" aria-label="{label}">'
        f'<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n')


def write(text, x, y, width, size, fill, accent, lead=1.42):
    """Handwriting with wrapping; *starred* words are bold and coloured. Returns svg and the next baseline."""
    d = {False: [], True: []}
    cx, strong = x, False
    space = hand.width("n", size) * .52
    for line in text.split("\n"):
        for word in line.split():
            on = strong or word.startswith("*")
            off = word.rstrip(".,!?:").endswith("*")
            w = word.replace("*", "")
            f = handb if on else hand
            ww = f.width(w, size)
            if cx + ww > x + width and cx > x:
                cx, y = x, y + size * lead
            d[on].append(f.path(w, cx, y, size)); cx += ww + space
            strong = on and not off
        cx, y = x, y + size * lead
    return f'<path fill="{fill}" d="{"".join(d[False])}"/><path fill="{accent}" d="{"".join(d[True])}"/>', y


def heading(name, words, size=78, seed=4):
    """Small sibling of the hero lettering."""
    cap, sy = .8, 1.0
    w = int(big.width(words, size, 2) + 34); h = int(size * cap + 43); base = h - 14
    if w > 850:
        sys.exit(f"Heading too long: {words!r}. Shorten it in content.py.")
    x, polys, d = 8, [], []
    for c in words:
        if c != " ":
            polys += ice.glyph_polys(big, c, x, base, size, sy); d.append(big.path(c, x, base, size))
        x += big.width(c, size) + 2
    snow, _ = ice.snow(ice.mask_of(polys, w, h), seed, 7, 6)
    d = "".join(d)
    save("title-" + name, w, h, words.title(),
         f'<path d="{snow}" fill="{ROCK}" stroke="{ROCK}" stroke-width="5" stroke-linejoin="round"/><defs><path id="l" d="{d}"/><clipPath id="k"><use href="#l"/></clipPath></defs><use href="#l" fill="{ROCK}" stroke="{ROCK}" stroke-width="5" stroke-linejoin="round"/>'
         + f'<g fill="{ROCK}">' + "".join(f'<use href="#l" x="{k}" y="{k}"/>' for k in (2, 4, 6)) + f'</g><g clip-path="url(#k)">{ice.facets(0, base - size * cap, w, base, TONES, seed, 24)}</g>'
         f'<path d="{snow}" fill="#9DB2EE" transform="translate(0 2.500)"/><path d="{snow}" fill="#fff"/>')


def patch_art(name):
    s = open(f"{OUT}/patch-{name}.svg", encoding="utf-8").read()
    return re.sub(r"<style>.*?</style>", "", s[s.index(">") + 1:s.rindex("</svg>")], flags=re.S).replace('id="c"', 'id="pc"').replace("url(#c)", "url(#pc)")


def rubber(text, x, y, size, color, tilt):
    w = stampf.width(text, size, 1) + 24
    return f'<g transform="translate({x} {y}) rotate({tilt})" opacity=".92"><rect x="{-w / 2:.0f}" y="{-size * .95:.0f}" width="{w:.0f}" height="{size * 1.7:.0f}" rx="5" fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="46 2 70 3"/><path fill="{color}" d="{stampf.path(text, 0, size * .26, size, 1, "middle")}"/></g>'


def ticket(name, title, text, stamp, color, light):
    """Trek ticket with a tear-off stub. Notches are real holes, so it sits on any background."""
    stw = stampf.width(stamp, 1, 0)
    for shape, w in (("wide", 850), ("tall", 420)):
        wide = shape == "wide"
        sx, r, ps, ss = (138, 11, 104, 19) if wide else (110, 10, 88, 16)
        box = stw * ss + len(stamp) + 24
        tx0 = sx + 26 if wide else sx + 18
        fs = 21 if wide else 19.5
        txt, end = write(text, tx0, 80, (w - tx0 - box - 50) if wide else w - tx0 - 14, fs, "#DDE4FF", light, 1.34)
        last = end - fs * 1.34
        room = w - tx0 - (box + 40 if wide else 12)
        ts = 36 if wide else 33
        while big.width(title.upper(), ts, 1) > room:     # long names shrink a little, but stay readable
            ts -= 1
        if ts < 25:
            sys.exit(f"Ticket title too long: {title!r}. Shorten it in content.py or app_list.py.")
        if len(text) > 230 or len(stamp) > 12:
            sys.exit(f"Ticket {title!r}: keep the text under 230 characters and the stamp under 13.")
        h = round(max(128, last + 24) if wide else max(150, last + 62))
        body = f"M16 0H{sx - r}a{r} {r} 0 0 0 {2 * r} 0H{w - 16}q16 0 16 16V{h - 16}q0 16 -16 16H{sx + r}a{r} {r} 0 0 0 {-2 * r} 0H16q-16 0 -16 -16V16q0 -16 16 -16z"
        ridge = f"M{sx} {h}l70 -46l40 26l60 -52l52 40l44 -24l76 56z" if wide else f"M{sx} {h}l60 -40l34 20l52 -44l60 64z"
        save(f"ticket-{name}-{shape}", w, h, f"{title}. {text.replace('*', '')} {stamp.title()}.",
             f'<clipPath id="b"><path d="{body}"/></clipPath><g clip-path="url(#b)"><path d="M0 0h{w}v{h}H0z" fill="{NAVY}"/><path d="{ridge}" transform="translate({w - sx - 380 if wide else 70} 0)" fill="#fff" opacity=".05"/><path d="M0 0h{sx}v{h}H0z" fill="{color}"/></g>'
             f'<path d="M{sx} {r + 8}V{h - r - 6}" stroke="{CREAM}" stroke-width="3" stroke-dasharray="1 9" stroke-linecap="round"/><g transform="translate({(sx - ps) / 2:.0f} {(h - ps) / 2:.0f}) scale({ps / 128:.3f})">{patch_art(name)}</g>'
             f'<path fill="{CREAM}" d="{big.path(title.upper(), tx0, 46, ts, 1)}"/>{txt}' + rubber(stamp, round(w - box / 2 - 22), h // 2 if wide else h - 27, ss, light, -8 if wide else -5))


def postcard():
    text = "Namaste! Online I'm *CipherxHub.*\nOffline I'm *Himalaya Yadav,* named after a mountain range. So I picked four summits, and I'm climbing them all."
    for shape, w, h in (("wide", 850, 300), ("tall", 420, 384)):
        wide = shape == "wide"
        t, _ = write(text, 40 if wide else 34, 76 if wide else 206, 450 if wide else 356, 26.5 if wide else 25, INK, "#C62839", 1.4)
        stripes = "".join(f'<path d="M{x} 0h22l-14 14h-22zM{x} {h}h22l14 -14h-22z" fill="{["#D7263D", "#2563EB"][i % 2]}"/>' for i, x in enumerate(range(8, w, 40)))
        sx, sy = (704, 34) if wide else (290, 32)
        stamp = (f'<g transform="translate({sx} {sy}) rotate(3)"><rect x="-5" y="-5" width="112" height="132" fill="#fff" stroke="#C9CFE4" stroke-width="7" stroke-dasharray="0 11" stroke-linecap="round"/><rect width="102" height="122" fill="#F9A03F"/><circle cx="72" cy="34" r="15" fill="#FFF3C4"/>'
                 '<path d="M0 122V84l28 -36l14 16l16 -26l44 58v26z" fill="#4C3A9E"/><path d="M28 48l-11 14l8 -3l5 6l6 -8zM58 38l-10 16l8 -4l5 8l7 -7l7 6z" fill="#fff"/>'
                 f'<path fill="#fff" d="{big.path("EVEREST", 51, 114, 19, 1, "middle")}"/></g>')
        mx, my = (640, 86) if wide else (232, 88)
        mark = (f'<g fill="none" stroke="{INK}" stroke-width="2.600" opacity=".6"><circle cx="{mx}" cy="{my}" r="42"/><circle cx="{mx}" cy="{my}" r="33"/>' + "".join(f'<path d="M{mx + 44} {my - 22 + k * 14}q14 -8 28 0t28 0t28 0"/>' for k in range(4))
                + f'</g><path fill="{INK}" opacity=".6" d="{big.path("BASE CAMP", mx, my - 1, 12, .3, "middle")}{big.path("2026", mx, my + 16, 15, 1, "middle")}"/>')
        if wide:
            to = ("To", "Recruiters,", "collaborators and", "curious climbers")
            addr = "".join(f'<path d="M560 {186 + i * 32}h252" stroke="#B9C0DA" stroke-width="2"/><path fill="{INK}" d="{(handb if i == 0 else hand).path(s, 566, 180 + i * 32, 22)}"/>' for i, s in enumerate(to))
            addr += '<path d="M526 40v222" stroke="#D3D8EA" stroke-width="2.500"/>'
        else:
            addr = f'<path fill="{INK}" d="{big.path("POSTCARD", 34, 72, 35, .5)}"/>'
        save("postcard-" + shape, w, h, text.replace("*", "").replace("\n", " "),
             f'<clipPath id="b"><rect width="{w}" height="{h}" rx="12"/></clipPath><g clip-path="url(#b)"><path d="M0 0h{w}v{h}H0z" fill="#FDFDFF"/>{stripes}<path d="M13 13h{w - 26}v{h - 26}h-{w - 26}z" fill="#FDFDFF"/></g>{t}{addr}{stamp}{mark}')


def note(name, text, color, light, tape="#FFC21A", size=(25, 23)):
    for shape, w in (("wide", 850), ("tall", 420)):
        wide = shape == "wide"
        fs = size[0] if wide else size[1]
        t, end = write(text, 38 if wide else 28, 62 if wide else 58, w - (76 if wide else 54), fs, CREAM, light, 1.42)
        h = end - fs * 1.42 + 34
        save(f"note-{name}-{shape}", w, h, text.replace("*", ""),
             f'<path d="M10 14l{w - 22} -4l6 {h - 18:.0f}l-{w - 14} 3z" fill="{color}"/><path d="M{w / 2 - 62:.0f} 4l122 -3l2 24l-124 3z" fill="{tape}" opacity=".9"/>{t}')


def cert(name, title, issuer):
    s = open(f"{OUT}/medal-{name}.svg", encoding="utf-8").read()
    art = re.sub(r"<style>.*?</style>", "", s[s.index(">") + 1:s.rindex("</svg>")], flags=re.S)
    save("cert-" + name, 420, 96, f"{title}, {issuer}",
         f'<rect width="420" height="96" rx="14" fill="{NAVY}"/><rect x="6" y="6" width="408" height="84" rx="10" fill="none" stroke="#FFD45C" stroke-opacity=".55" stroke-width="2"/><g transform="translate(20 10) scale(1.280)">{art}</g>'
         f'<path fill="{CREAM}" d="{big.path(title.upper(), 98, 47, 27, .6)}"/><path fill="#C9D3FF" d="{hand.path(issuer, 98, 75, 20)}"/>')


for n, t in HEADINGS.items():
    heading(n, t)
postcard()
for p in PROJECTS:
    ticket(p["key"], p["title"], p["text"], p["stamp"], p["color"], p["light"])
for p in APP_TICKETS:
    ticket(p["key"], app_title(p["key"]), p["text"], p["stamp"], p["color"], p["light"])
for n, p in NOTES.items():
    note(n, p["text"], p["color"], p["light"], p["tape"])
for p in CERTS:
    cert(p["key"], p["title"], p["issuer"])
print("words done")
