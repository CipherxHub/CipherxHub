"""One command for every update. Run from anywhere:

  python build/build.py text      words changed (content.py): headings, tickets, notes, map, pages. Takes seconds.
  python build/build.py apps      an app name or store link changed (app_list.py): the phones scene, then text
  python build/build.py all       everything, including the mountain scenes
  python build/build.py check     look for broken or missing pieces without changing anything
  python build/build.py links     open every outside link and report the ones that fail
  python build/build.py preview   build preview/*.html the way GitHub renders it (needs the gh command, signed in)

text, apps and all finish with check. Fix what check reports before publishing."""
import concurrent.futures as cf
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import xml.dom.minidom
from pathlib import Path

B = Path(__file__).resolve().parent
R, ART, FONTS, DEM = B.parent, B.parent / "art", B / "fonts", B / "cache" / "dem.npz"
PAGES = [R / "README.md", *sorted((R / "tracks").glob("*.md"))]


def run(*args):
    p = subprocess.run([sys.executable, str(B / args[0]), *map(str, args[1:])], capture_output=True, text=True, encoding="utf-8",
                       env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"})
    if p.returncode:
        sys.exit(f"\n{args[0]} stopped:\n{(p.stderr or p.stdout).strip()[-1500:]}")
    return p.stdout


def together(jobs, workers=4):
    with cf.ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda j: run(*j), jobs))


def elevation():
    if not DEM.exists():
        DEM.parent.mkdir(exist_ok=True)
        print("downloading open elevation data, once ...")
        run("fetch_elevation.py", DEM)


def scenes(kinds):
    elevation()
    together([(f"{k}.py", DEM, FONTS, ART, t, s) for k in kinds for t in ("night", "dawn") for s in ("wide", "tall")])


def text():
    elevation()
    run("icons.py", FONTS, ART)                         # tickets reuse the patches and medals
    together([("words.py", FONTS, ART), ("trail.py", DEM, FONTS, ART)])
    run("make_pages.py")


def check():
    bad, used = [], set()
    for page in PAGES:
        t = page.read_text(encoding="utf-8")
        name = page.relative_to(R).as_posix()
        for ref in re.findall(r'(?:src|srcset|href)="([^"#:]+)[^"]*"', t) + re.findall(r"\]\(([^)#:]+)[^):]*\)", t):
            if ref in ("https", "http", "mailto"):
                continue
            f = (page.parent / ref).resolve()
            if not f.exists():
                bad.append(f"{name}: missing {ref}")
            elif f.suffix == ".svg":
                used.add(f.name)
        if re.search(r"\[\[|\{GH\}|@@", t):
            bad.append(f"{name}: an unfilled placeholder is showing")
        if re.search(r'<img(?![^>]*\balt=)', t):
            bad.append(f"{name}: an image has no alt text")
        if not t.startswith("<!-- Generated"):
            bad.append(f"{name}: edited by hand? Run: python build/build.py text")
    for f in sorted(ART.glob("*.svg")):
        s = f.read_text(encoding="utf-8")
        try:
            xml.dom.minidom.parseString(s.encode())
        except Exception as e:
            bad.append(f"art/{f.name}: broken SVG ({e})")
        if re.search(r'<script|(?:href|src)="https?:|url\(["\']?https?:|@import', s):
            bad.append(f"art/{f.name}: GitHub blocks scripts and outside files in images")
        if len(s) > 500_000:
            bad.append(f"art/{f.name}: {len(s) // 1000} KB, keep it under 500")
        pair = re.sub(r"-(wide|tall)\.svg$", lambda m: f"-{'tall' if m[1] == 'wide' else 'wide'}.svg", f.name)
        if not (ART / pair).exists():
            bad.append(f"art/{pair}: missing partner of {f.name}")
    code = re.search(r"```text\n(.*?)```", PAGES[0].read_text(encoding="utf-8"), re.S)
    if code:                                             # the cipher's answer must never be stored in the repo
        i, plain = 0, ""
        for c in code[1]:
            if c.isalpha():
                c = chr((ord(c) - ord("HIMALAYA"[i % 8])) % 26 + 65); i += 1
            plain += c
        answer = re.findall(r"[A-Z]+", plain)[-1]
        for f in [*PAGES, *R.glob("*.md"), *B.glob("*.py")]:
            if re.search(rf"\b{answer}\b", f.read_text(encoding="utf-8"), re.I):
                bad.append(f"{f.name}: contains the cipher's secret word")
    words = B / "private-words.txt"                      # kept out of git: names that must never be published
    if words.exists():
        banned = re.compile("|".join(w for w in words.read_text(encoding="utf-8").split() if w), re.I)
        for f in [*R.glob("*.md"), *(R / "tracks").glob("*"), *ART.glob("*"), *B.glob("*.py")]:
            hit = banned.search(f.name) or banned.search(re.sub(r"base64,[A-Za-z0-9+/=]+", "", f.read_text(encoding="utf-8")))
            if hit:
                bad.append(f"{f.relative_to(R).as_posix()}: contains a private name ({hit[0]})")
    else:
        print("note: build/private-words.txt is missing, so private names were not checked")
    spare = sorted(f.name for f in ART.glob("*.svg") if f.name not in used and not re.match(r"patch-|medal-|store-|note-(security|devops|ml|genai)-wide", f.name))
    if spare:
        print("not used on any page:", ", ".join(spare))
    if bad:
        sys.exit("CHECK FAILED\n  " + "\n  ".join(dict.fromkeys(bad)))
    print(f"check passed: {len(PAGES)} pages, {len(list(ART.glob('*.svg')))} images")


def links():
    urls = sorted({u for p in PAGES for u in re.findall(r'https://[^")> ]+', p.read_text(encoding="utf-8"))})

    def status(u):
        try:
            return u, urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).status
        except urllib.error.HTTPError as e:
            return u, e.code
        except Exception as e:
            return u, type(e).__name__
    with cf.ThreadPoolExecutor(8) as ex:
        fails = [(u, s) for u, s in ex.map(status, urls) if s != 200]
    for u, s in fails:
        print(s, u, "(blocks automated checks, open it yourself)" if s in (403, 429, 999) else "")
    print(f"{len(urls) - len(fails)} of {len(urls)} links answered")


CSS = """pre{background:#818b981f;padding:16px;border-radius:6px;overflow:auto;font-size:85%;margin:0 0 16px}body{margin:0;font:16px/1.5 -apple-system,'Segoe UI',Helvetica,Arial,sans-serif;background:#fff;color:#1f2328}main{max-width:846px;margin:24px auto;padding:0 16px}a{color:#0969da;text-decoration:none}img{max-width:100%;box-sizing:content-box}table{border-collapse:collapse;display:block;width:max-content;max-width:100%;overflow:auto;margin:0 0 16px}td,th{border:1px solid #d1d9e0;padding:6px 13px}h3{font-size:1.25em;margin:24px 0 16px}p,ul,blockquote{margin:0 0 16px}ul{padding-left:2em}blockquote{border-left:.25em solid #d1d9e0;padding:0 1em;color:#59636e}code{background:#818b981f;padding:.2em .4em;border-radius:6px;font-size:85%}pre code,pre *{background:none!important;padding:0}
@media(prefers-color-scheme:dark){body{background:#0d1117;color:#f0f6fc}a{color:#4493f8}td,th{border-color:#3d444d}blockquote{border-color:#3d444d;color:#9198a1}}"""


def preview():
    out = R / "preview"; out.mkdir(exist_ok=True)
    for md in PAGES:
        h = subprocess.run(["gh", "api", "markdown", "-F", f"text=@{md}", "-f", "mode=markdown"], capture_output=True, encoding="utf-8", check=True).stdout
        # the API wraps images in links that real README pages don't have
        h = re.sub(r'(<source[^>]*>)<a [^>]*>(<img[^>]*>)</a></picture>', r'\1\2</picture>', h)
        h = re.sub(r'<a target="_blank"[^>]*>(<img[^>]*>)(?:</a>)?', r'\1', h)
        h = re.sub(r'(</picture></themed-picture></a>)(<img[^>]*>)', r'\2\1', h)
        h = h.replace('="../art', '="art').replace('"art/', '"../art/')
        h = re.sub(r'href="(?:tracks/)?([a-z-]+)\.md(#[a-z-]+)?"', r'href="\1.html\2"', h)
        name = "index" if md.name == "README.md" else md.stem
        (out / f"{name}.html").write_text(f'<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><meta name=color-scheme content="light dark"><title>{md.stem}</title><style>{CSS}</style><main>{h}</main>', encoding="utf-8")
    print("preview built. Run: python -m http.server 8973   then open http://localhost:8973/preview/index.html")


def everything():
    scenes(("hero", "apps", "camp"))
    together([("posters.py", DEM, FONTS, ART, k) for k in ("security", "devops", "ml", "genai")])
    text(); check()


TASKS = {"text": lambda: (text(), check()), "apps": lambda: (scenes(("apps",)), text(), check()), "all": everything, "check": check, "links": links, "preview": preview}
if len(sys.argv) != 2 or sys.argv[1] not in TASKS:
    sys.exit(__doc__)
TASKS[sys.argv[1]]()
