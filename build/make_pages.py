"""Writes README.md and the four track pages."""
import re
from pathlib import Path
from app_list import APPS, store, title
from content import CERTS, FIELDS, GH, PROJECTS
R = Path(__file__).resolve().parent.parent

T = [("cyber-security", "security", "Cyber Security"), ("devops", "devops", "DevOps"),
     ("machine-learning", "machine-learning", "AI / Machine Learning"), ("generative-ai", "generative-ai", "Generative AI")]

PK = {"cyber-security": ("security", "Cho Oyu"), "devops": ("devops", "Gyachung Kang"), "machine-learning": ("ml", "Everest"), "generative-ai": ("genai", "Makalu")}


def scene(kind, alt, base="art"):
    s = "".join(f'<source media="(max-width: 600px){d}" srcset="{base}/{kind}-{t}-tall.svg">' for d, t in ((" and (prefers-color-scheme: dark)", "night"), ("", "dawn")))
    return (f'<picture>{s}<source media="(prefers-color-scheme: dark)" srcset="{base}/{kind}-night-wide.svg">'
            f'<img alt="{alt}" src="{base}/{kind}-dawn-wide.svg" width="100%"></picture>')


APPS_ALT = "Six giant phones standing among the mountains, each running one of my apps: " + ", ".join(title(k) for k in APPS) + "."
posters = " ".join(f'<a href="tracks/{f}.md"><img alt="{n} poster: open this field" src="art/poster-{PK[f][0]}.svg" width="400"></a>' for f, _s, n in T)

def signs(base="art", w=230):
    return " ".join(f'<a href="{u}"><img alt="{n}" src="{base}/sign-{k}.svg" width="{w}"></a>' for k, n, u in (
        ("linkedin", "LinkedIn", "https://linkedin.com/in/himalayaydv"), ("email", "Email", "mailto:cipherxhub@proton.me"), ("portfolio", "Portfolio", "https://cipherxhub.tech")))


ARTICLES = "https://www.witwaves.in/blog/profile/@cipherxhub"


def art_size(file):
    head = (R / "art" / file).read_text(encoding="utf-8")[:4000]
    return int(re.search(r' width="(\d+)"', head).group(1)), re.search(r'aria-label="([^"]*)"', head).group(1)


def heading(key, base="art", tag="h3", scale=.62):
    w, label = art_size(f"title-{key}.svg")
    return f'<{tag}><img alt="{label}" src="{base}/title-{key}.svg" width="{round(w * scale)}"></{tag}>'


def words(kind, base="art"):
    """Lettered text. The full wording is the alt text, so screen readers and search still get it."""
    return (f'<picture><source media="(max-width: 600px)" srcset="{base}/{kind}-tall.svg">'
            f'<img alt="{art_size(kind + "-wide.svg")[1]}" src="{base}/{kind}-wide.svg" width="100%"></picture>')


def link(url, art):
    return f'<a href="{url}">{art}</a>'


def button(key, base="../art"):
    if APPS[key]["live"]:
        if not APPS[key]["package"]:
            raise SystemExit(f"{title(key)} is marked live but has no package name in app_list.py.")
        return f'<a href="{store(key)}"><img alt="Get {title(key)} on Google Play" src="{base}/store-live.svg" width="170"></a>'
    return f'<img alt="{title(key)} is coming to Google Play" src="{base}/store-soon.svg" width="170">'


ANCHOR = {k: title(k).lower().replace(" ", "-") for k in APPS}
app_row = " ".join(f'<a href="tracks/android.md#{ANCHOR[k]}"><img alt="{title(k)}" title="{title(k)}" src="art/patch-{k}.svg" width="96"></a>' for k in APPS)
certs = " ".join(link(c["link"], f'<img alt="{c["full"]}" src="art/cert-{c["key"]}.svg" width="270">') for c in CERTS)
work = "\n\n".join(link(p["link"], words(f"ticket-{p['key']}")) for p in PROJECTS)
MADE = "<!-- Generated. Edit build/content.py, then run: python build/build.py text. -->\n"

# A Vigenere message for curious visitors. The answer is deliberately not in this repo.
CIPHERTEXT = """FWG FZULD APQ HTDBEU KMMA. ALYVVQ CFRGOBA QNZUEH
AW PENOBE APUS TS QOTMANP I UAUB FO MUGLK EUTS.
TFE ZMORPT UOYL US DNMWIWAT."""

(R / "README.md").write_text(MADE + f"""{scene("hero", "CIPHERXHUB in giant ice letters behind the real Himalayan skyline, decrypting into HIMALAYA. Flags on four summits read Cyber Security, DevOps, AI / ML and Generative AI.")}

<p align="center">
{signs()}
</p>

{words("postcard")}

{heading("summit")}

<p align="center">
{posters}
</p>

{heading("apps")}

<a href="tracks/android.md">{scene("apps", APPS_ALT)}</a>

{words("note-apps")}

<p align="center">
{app_row}
</p>

{heading("patches")}

{work}

{heading("trail")}

{link("https://github.com/CipherxHub?tab=repositories", words("trail"))}

{heading("camp")}

{words("note-camp")}

<p align="center">
{link(ARTICLES, '<img alt="My articles on WitWaves" src="art/sign-articles.svg" width="230">')}
</p>

<p align="center">
{certs}
</p>

{scene("camp", "Base camp under the peaks. Flags carry the tools Python, TypeScript, JavaScript, Bash, C++, Kotlin, Docker, Linux, ONNX and MCP. A yeti peeks over the ridge.")}

{heading("cipher")}

{words("note-cipher")}

```text
{CIPHERTEXT}
```

<details>
<summary>Hint 1: the method</summary>
<br>

It's a [Vigenère cipher](https://en.wikipedia.org/wiki/Vigen%C3%A8re_cipher). Each letter of the key shifts one letter of the message, and spaces don't count.
</details>

<details>
<summary>Hint 2: the key</summary>
<br>

Watch the ice letters at the top of this page. They spell **CIPHERXHUB** first. What do they turn into?
</details>

<details>
<summary>Cracked it?</summary>
<br>

[Email me the secret word](mailto:cipherxhub@proton.me?subject=I%20cracked%20the%20cipher). Written your own solver? Send that too.
</details>

<br>

<sub>These are the real mountains, [drawn in Python](build) from [open elevation data](https://registry.opendata.aws/terrain-tiles/). Switch GitHub's theme to change night to dawn, and wait for the yeti.</sub>
""", encoding="utf-8")

SECTIONS = {"## Projects": "projects", "## Tools": "tools", "## Credentials and writing": "proof", "## Credentials": "credentials", "## Writing": "writing"}
PROJECT = {p["key"]: p for p in PROJECTS}


def ticket(m):
    p = PROJECT[m.group(1)]
    pic = words(f"ticket-{p['key']}", "../art")
    return link(p["link"], pic) if p["link"].startswith("http") else pic


for f, body in FIELDS.items():
    name = next(n for g, _s, n in T if g == f)
    others = " ".join(link(f"{g}.md", f'<img alt="{n}" src="../art/title-{PK[g][0]}.svg" height="34">') for g, _s, n in T if g != f)
    key, peak = PK[f]
    body = re.sub(r"\[\[ticket ([a-z-]+)\]\]", ticket, body)
    body = body.replace("[[apps]]", link("android.md", scene("apps", APPS_ALT, "../art")))
    if "[[tools]]" in body:
        body = body.replace("[[tools]]", "\n" + words(f"note-tools-{key}", "../art"))
    body = "\n".join("\n" + heading(SECTIONS[ln], "../art", "h3", .5) + "\n" if ln in SECTIONS else ln for ln in body.split("\n"))
    intro = f'<img alt="{art_size(f"note-{key}-tall.svg")[1]}" src="../art/note-{key}-tall.svg" width="420">'
    (R / "tracks" / f"{f}.md").write_text(
        MADE + f'<img align="right" alt="{name} poster, showing {peak}" src="../art/poster-{key}.svg" width="320">\n\n{heading(key, "../art", "h3", min(.8, 460 / art_size(f"title-{key}.svg")[0]))}\n\n{intro}\n\n{signs("../art", 150)}\n\n{body}\n<br clear="all">\n\n{others}\n\n[Back to CipherxHub](https://github.com/CipherxHub)\n', encoding="utf-8")

renaming = "" if all(a["name"] for a in APPS.values()) else "<sub>Two of these apps are getting new names, so they go by plain descriptions for now.</sub>\n\n"
sections = "\n\n".join(f'<a name="{ANCHOR[k]}"></a>{words("ticket-" + k, "../art")}\n\n<p align="right">{button(k)}</p>' for k in APPS)
fields = " ".join(link(f"{g}.md", f'<img alt="{n}" src="../art/title-{PK[g][0]}.svg" height="34">') for g, _s, n in T)
(R / "tracks" / "android.md").write_text(MADE + f"""{scene("apps", APPS_ALT, "../art")}

{heading("android", "../art", "h3", .9)}

{words("note-android", "../art")}

<p align="center">
{signs("../art", 230)}
</p>

{sections}

{renaming}{fields}

[Back to CipherxHub](https://github.com/CipherxHub)
""", encoding="utf-8")
print("pages written")
