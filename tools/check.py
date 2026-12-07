"""The definition of done. Exit 0 means the site is safe to push.

Run: python3 tools/check.py            (offline checks)
     python3 tools/check.py --links    (also fetch every outside link; CI runs this weekly)
"""
import json
import pathlib
import re
import struct
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402

ROOT = build.ROOT
PUBLIC = ["index.html", "llms.txt", "sitemap.xml", "robots.txt", "content.json", "README.md"]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}")
REQUIRED = {
    "site": ["url", "title", "description", "updated"],
    "person": ["name", "role", "focus", "location", "photo", "photoAlt", "pitch", "links"],
    "experience": ["role", "org", "start", "end", "points"],
    "clients": ["name", "kind", "platform", "start", "end", "what", "stack", "links"],
    "products": ["name", "kind", "badge", "what", "icon", "links"],
    "openSource": ["name", "url", "lang", "what"],
    "certifications": ["name", "issuer", "issued", "url", "image"],
}
# (foreground, background) token pairs that carry text; WCAG AA needs 4.5:1.
PAIRS = [("ink", "paper"), ("muted", "paper"), ("muted", "surface"), ("accent", "paper"), ("accent", "surface"),
         ("ink", "chip"), ("badge", "badge-bg"), ("accent-ink", "accent"), ("paper", "ink"),
         ("band-ink", "band"), ("band-muted", "band"), ("accent", "chip"),
         ("ink", "wash"), ("muted", "wash"), ("accent", "wash")]
# Sites that refuse automated requests; a wrong URL there is caught by review, not by this check.
NO_BOTS = ("linkedin.com", "jobcase.com")

problems = []


def fail(msg):
    problems.append(msg)


def schema(c):
    for key, fields in REQUIRED.items():
        items = c.get(key)
        if items is None:
            fail(f"content.json: missing '{key}'")
            continue
        for i, item in enumerate(items if isinstance(items, list) else [items]):
            for f in fields:
                if f not in item:
                    fail(f"content.json: {key}[{i}] missing '{f}'")
            for f in ("start", "end", "issued"):
                if item.get(f) and not re.fullmatch(r"\d{4}-\d{2}", item[f]):
                    fail(f"content.json: {key}[{i}].{f} should be YYYY-MM, got {item[f]!r}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", c["site"].get("updated", "")):
        fail("content.json: site.updated should be YYYY-MM-DD")


def fresh():
    for name, text in build.outputs().items():
        path = ROOT / name
        if not path.is_file() or path.read_text() != text:
            fail(f"{name} is out of date: run python3 tools/build.py")


def no_email():
    for name in PUBLIC:
        path = ROOT / name
        if path.is_file():
            for m in EMAIL.findall(path.read_text()):
                fail(f"{name}: email address on a public page ({m[:3]}…); the site lists LinkedIn and GitHub only")


def local_files(c):
    page = (ROOT / "index.html").read_text()
    for ref in re.findall(r'(?:src|href)="((?!https?:|#|mailto:)[^"]+)"', page):
        if not (ROOT / ref).is_file():
            fail(f"index.html points at missing file {ref}")
    for path in sorted((ROOT / "assets").rglob("*")):
        if path.is_file() and path.stat().st_size > 300_000:
            fail(f"{path.relative_to(ROOT)} is {path.stat().st_size // 1000} KB; keep images under 300 KB")
    og = ROOT / "assets/og.png"
    if og.is_file():
        w, h = struct.unpack(">II", og.read_bytes()[16:24])
        if (w, h) != (1200, 630):
            fail(f"assets/og.png is {w}x{h}; share images should be 1200x630")


def tokens(block):
    return dict(re.findall(r"--([a-z-]+):\s*(#[0-9a-fA-F]{6})", block))


def luminance(hex_):
    rgb = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast():
    css = (ROOT / "styles.css").read_text()
    light = tokens(css[css.index(":root {"):css.index("}", css.index(":root {"))])
    dark_at = css.index(':root[data-theme="dark"]')
    dark = {**light, **tokens(css[dark_at:css.index("}", dark_at)])}
    for theme, t in (("light", light), ("dark", dark)):
        for fg, bg in PAIRS:
            a, b = sorted((luminance(t[fg]), luminance(t[bg])), reverse=True)
            ratio = (a + 0.05) / (b + 0.05)
            if ratio < 4.5:
                fail(f"styles.css {theme}: --{fg} on --{bg} is {ratio:.2f}:1, needs 4.5:1")


def links(c):
    urls = set(re.findall(r'href="(https?://[^"]+)"', (ROOT / "index.html").read_text()))
    for url in sorted(urls):
        if any(host in url for host in NO_BOTS) or "fonts.g" in url:
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (site link check)"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status >= 400:
                    fail(f"link {url} returned {r.status}")
        except Exception as err:  # report every broken link, then fail once at the end
            fail(f"link {url} failed: {err}")


if __name__ == "__main__":
    content = json.loads((ROOT / "content.json").read_text())
    schema(content)
    fresh()
    no_email()
    local_files(content)
    contrast()
    if "--links" in sys.argv:
        links(content)
    for p in problems:
        print("FAIL", p)
    print(f"{len(problems)} problem(s)" if problems else "all checks passed")
    sys.exit(1 if problems else 0)
