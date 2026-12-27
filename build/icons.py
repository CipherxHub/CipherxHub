"""Expedition patches, trail signs, medals and store buttons.
Usage: python icons.py <font dir> <out dir>"""
import math, sys
from lettering import Face

FONTS, OUT = sys.argv[1:3]
lab, bold, big = Face(f"{FONTS}/hind600.woff2"), Face(f"{FONTS}/hind700.woff2"), Face(f"{FONTS}/big-shoulders-display.woff2")
CREAM, INK = "#FFF3DC", "#141A3A"


def save(name, w, h, label, body):
    open(f"{OUT}/{name}.svg", "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
        f'<style>@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n')


def patch(name, label, bg, rim, art):
    """Round embroidered badge: merrowed edge, stitch line, ridge along the bottom."""
    n = 60
    edge = "".join(f"M{64 + 56 * math.cos(a):.1f} {64 + 56 * math.sin(a):.1f}L{64 + 62.5 * math.cos(a + .07):.1f} {64 + 62.5 * math.sin(a + .07):.1f}" for a in (i * 2 * math.pi / n for i in range(n)))
    save("patch-" + name, 128, 128, label,
         f'<circle cx="64" cy="64" r="60" fill="{rim}"/><path d="{edge}" stroke="#fff" stroke-opacity=".28" stroke-width="2.4"/><clipPath id="c"><circle cx="64" cy="64" r="53"/></clipPath>'
         f'<g clip-path="url(#c)"><path d="M0 0h128v128H0z" fill="{bg}"/><path d="M0 112l20 -16l13 9l19 -19l16 14l15 -10l22 18l23 -13v40H0z" fill="#000" opacity=".2"/>{art}</g>'
         f'<circle cx="64" cy="64" r="49" fill="none" stroke="{CREAM}" stroke-opacity=".7" stroke-width="1.8" stroke-dasharray="5 4"/>')


L = f'stroke-linecap="round" stroke-linejoin="round" fill="none"'
patch("usbkey-guard", "usbkey-guard", "#B3262E", "#6E1220",
      f'<g transform="rotate(-38 64 64)"><rect x="30" y="47" width="48" height="34" rx="8" fill="{CREAM}"/><path d="M78 53h22v22h-22z" fill="#AEB8CC"/><path d="M87 58h6v5h-6zM87 66h6v5h-6z" fill="{INK}"/>'
      f'<path d="M45 63v-5a7 7 0 0 1 14 0v5" stroke="{INK}" stroke-width="4" {L}/><rect x="41" y="62" width="22" height="14" rx="3" fill="{INK}"/></g>')
patch("portal-mcp", "College assistant", "#5B2BB5", "#321270",
      f'<path d="M34 38h60q9 0 9 9v28q0 9 -9 9H66l-16 14v-14H34q-9 0 -9 -9V47q0 -9 9 -9z" fill="{CREAM}"/>'
      f'<g fill="#5B2BB5"><circle cx="46" cy="61" r="5.5"><animate attributeName="cy" values="61;55;61;61" dur="1.6s" repeatCount="indefinite"/></circle><circle cx="64" cy="61" r="5.5"><animate attributeName="cy" values="61;55;61;61" dur="1.6s" begin=".2s" repeatCount="indefinite"/></circle><circle cx="82" cy="61" r="5.5"><animate attributeName="cy" values="61;55;61;61" dur="1.6s" begin=".4s" repeatCount="indefinite"/></circle></g>')
patch("captchx", "CaptchX", "#E8A400", "#8A5A00",
      "".join(f'<g transform="translate({x} {y}) rotate({r})"><path fill="{INK}" d="{big.path(c, 0, 0, 46, 0, "middle", 1)}"/></g>' for c, x, y, r in (("6", 38, 76, -14), ("F", 64, 82, 9), ("W", 91, 72, -7)))
      + f'<path d="M18 60q12 -14 24 0t24 0t24 0t24 0" stroke="#D7263D" stroke-width="4.5" {L}/>')
patch("vpn", "ikev2-vpn", "#1495A8", "#07505E",
      f'<path d="M14 98l34 -56l13 18l12 -14l42 52z" fill="{CREAM}"/><path d="M46 98V80a18 18 0 0 1 36 0v18z" fill="{INK}"/><path d="M53 98V81a11 11 0 0 1 22 0v17z" fill="#1F4F63"/><path d="M64 98v-5M64 88v-4" stroke="#FFC21A" stroke-width="4" {L}/>'
      f'<path d="M58 72v-4a6 6 0 0 1 12 0v4" stroke="#FFC21A" stroke-width="3.5" {L}/><rect x="55" y="71" width="18" height="11" rx="2.5" fill="#FFC21A"/>')
patch("road-study", "uav-road-damage-study", "#2F855A", "#14482E",
      f'<path d="M46 60h36l20 60H26z" fill="#3A4152"/><path d="M64 64v9M64 82v12M64 102v14" stroke="{CREAM}" stroke-width="4.500" {L}/><path d="M42 82l12 7l-5 9l13 8" stroke="#11151F" stroke-width="4.500" {L}/>'
      f'<path d="M52 48L30 92h68L76 48z" fill="#FFE08A" opacity=".28"/><path d="M38 34h52M38 34v-7M90 34v-7" stroke="{INK}" stroke-width="5" {L}/><path d="M26 26h24M78 26h24" stroke="{CREAM}" stroke-width="5" {L}/>'
      f'<rect x="51" y="28" width="26" height="17" rx="6" fill="{CREAM}"/><circle cx="64" cy="44" r="6.500" fill="{INK}"/><circle cx="64" cy="44" r="2.500" fill="#FF6B4A"/>')
patch("secureface", "SecureFace Unlock", "#1F4FBF", "#0E2768",
      f'<path d="M34 48V37q0 -5 5 -5h11M78 32h11q5 0 5 5v11M94 80v11q0 5 -5 5H78M50 96H39q-5 0 -5 -5V80" stroke="#FFC21A" stroke-width="5.5" {L}/><circle cx="64" cy="64" r="23" fill="{CREAM}"/><circle cx="56" cy="60" r="3.4" fill="{INK}"/><circle cx="72" cy="60" r="3.4" fill="{INK}"/><path d="M55 71q9 8 18 0" stroke="{INK}" stroke-width="3.6" {L}/>'
      f'<path d="M38 50h52" stroke="#22D3EE" stroke-width="3.5" {L}><animate attributeName="d" values="M38 44h52;M38 86h52;M38 44h52" dur="3.2s" repeatCount="indefinite"/></path>')
# apps
patch("fitkatori", "FitKatori", "#1F5E43", "#0C3323",
      f'<path d="M62 46q-16 -3 -16 -20q16 2 16 20zM66 46q-1 -17 18 -23q1 21 -18 23z" fill="#F0B429"/><g fill="{CREAM}"><path d="M37 53h54v7H37z"/><rect x="29" y="43" width="10" height="27" rx="4"/><rect x="89" y="43" width="10" height="27" rx="4"/><path d="M42 66h44q0 25 -16 33H58q-16 -8 -16 -33z"/></g>')
patch("flipnook", "Flipnook", "#F08A24", "#8A4306",
      f'<rect x="27" y="36" width="74" height="56" rx="11" fill="#16161A"/><path fill="#F5F5F5" d="{bold.path("12", 64, 80, 50, 0, "middle")}"/><path d="M27 64h74" stroke="#F08A24" stroke-width="3"/>')
patch("campus", "Campus app", "#0F766E", "#063F3A",
      f'<path d="M64 36l42 18l-42 18l-42 -18z" fill="{CREAM}"/><path d="M42 65v15q0 11 22 11t22 -11V65L64 74z" fill="{CREAM}" opacity=".8"/><path d="M100 57v21" stroke="#FFC21A" stroke-width="4" {L}/><circle cx="100" cy="82" r="5" fill="#FFC21A"/>')
keys = lambda cs: "".join(f'<rect x="{x}" y="{y + 5}" width="29" height="26" rx="8" fill="{d}"/><rect x="{x}" y="{y}" width="29" height="26" rx="8" fill="{c}"/>' for (x, y), (c, d) in cs)
patch("clackdeck", "Clackdeck", "#CDD4DC", "#5C6773", keys([((32, 32), ("#3A424D", "#20262E")), ((67, 32), ("#3A424D", "#20262E")), ((32, 67), ("#3A424D", "#20262E")), ((67, 67), ("#F0B429", "#A97606"))]))
patch("lapdeck", "Lapdeck", "#2F6BFF", "#123A9E", keys([((32, 32), ("#FFFFFF", "#AFC5FF")), ((32, 67), ("#FFFFFF", "#AFC5FF")), ((67, 67), ("#F0B429", "#A97606"))])
      + f'<path d="M72 36l14 13l-7 7V31l7 7l-14 13" stroke="{CREAM}" stroke-width="3.6" {L}/>')
patch("repairs", "Campus repairs app", "#12296B", "#3D5CC4",
      f'<path d="M64 28l31 11v25q0 21 -31 34q-31 -13 -31 -34V39z" fill="{CREAM}"/><g transform="rotate(42 64 63)" fill="#1D4ED8"><path d="M59 58h10v30q0 5 -5 5t-5 -5z"/><path d="M53 38v12l6 9h10l6 -9V38l-7 6v7h-8v-7z"/></g>')


def sign(name, text, icon, c, dark, tilt):
    """Trail signpost board with its own post, so three in a row read as one signpost line."""
    w = 270
    save("sign-" + name, w, 92, text,
         f'<rect x="126" y="0" width="13" height="92" fill="#6B4527"/><path d="M126 0h4v92h-4z" fill="#8A5C36"/><g transform="rotate({tilt} 135 44)"><path d="M12 18q-6 0 -6 6v44q0 6 6 6h218l32 -28l-32 -28z" fill="{dark}"/><path d="M12 13q-6 0 -6 6v44q0 6 6 6h218l32 -28l-32 -28z" fill="{c}"/>'
         f'<path d="M22 24q60 5 120 0t84 1M18 59q50 -5 104 0t108 -2" stroke="{dark}" stroke-width="2" opacity=".45" fill="none"/><circle cx="121" cy="21" r="2.6" fill="{dark}"/><circle cx="144" cy="62" r="2.6" fill="{dark}"/>'
         f'<g transform="translate(24 24)">{icon}</g><path fill="{INK}" d="{bold.path(text, 74, 51, 29)}"/></g>')


sign("linkedin", "LinkedIn", f'<rect width="34" height="34" rx="6" fill="{INK}"/><g fill="#FFC21A"><circle cx="9.5" cy="9" r="3"/><path d="M7 14h5v13H7zM15.500 14h4.700v2q1.600 -2.400 4.700 -2.400q5 0 5 6V27h-5v-6.500q0 -2.800 -2.200 -2.800t-2.300 2.800V27h-4.900z"/></g>', "#FFC21A", "#A66F00", -1.5)
sign("email", "Email", f'<rect y="4" width="34" height="26" rx="5" fill="{INK}"/><path d="M4 9l13 11l13 -11" stroke="#FF8B5E" stroke-width="3.4" {L}/>', "#FF8B5E", "#A8431E", 1)
sign("portfolio", "Portfolio", f'<circle cx="17" cy="17" r="17" fill="{INK}"/><path d="M25 9l-5 11l-11 5l5 -11z" fill="#5FD3DD"/><circle cx="17" cy="17" r="2.6" fill="{INK}"/>', "#5FD3DD", "#1B7C88", -1)

sign("articles", "My articles", f'<rect width="34" height="34" rx="6" fill="{INK}"/><path d="M9 25l2 -7L23 6l5 5L16 23z" fill="#B79CFF"/><path d="M8 29h18" stroke="#B79CFF" stroke-width="2.6" {L}/>', "#B79CFF", "#5F3FB8", 1)


def medal(name, label, c, d, glyph):
    save("medal-" + name, 48, 60, label, f'<path d="M12 0h10l8 26h-10zM36 0H26l-8 26h10z" fill="#D7263D"/><path d="M26 0h10l-4 13l-7 -9z" fill="#A5162B"/><circle cx="24" cy="40" r="19" fill="{d}"/><circle cx="24" cy="40" r="15.500" fill="{c}"/><path fill="{INK}" d="{big.path(glyph, 24, 49, 23, 0, "middle")}"/>')


medal("educator", "Cybersecurity Educator", "#FFD45C", "#C48A00", "E")
medal("google", "Google IT Support", "#E3E8F0", "#8D99AE", "G")
medal("iot", "Industrial IoT Security", "#F2B08A", "#B4643A", "I")

for live, text, sub in ((True, "Google Play", "GET IT ON"), (False, "Google Play", "COMING TO")):
    c1 = "#FFC21A" if live else "#3B4270"
    ink, dim = (INK, INK) if live else ("#FFFFFF", "#C6CBEA")
    save("store-" + ("live" if live else "soon"), 210, 60, f"{sub.title()} {text}",
         f'<rect width="210" height="60" rx="14" fill="{c1}"/><path d="M18 15.500q0 -4 3.600 -2l24 14.300q3 2 0 4l-24 14.300q-3.600 2 -3.600 -2z" fill="{ink}"/><path fill="{dim}" d="{bold.path(sub, 62, 23, 13, .8)}"/><path fill="{ink}" d="{bold.path(text, 62, 46, 25)}"/>')
print("icons done")
