"""Render the site from content.json.

content.json + templates/index.html -> index.html, sitemap.xml, llms.txt
Run: python3 tools/build.py   (no dependencies; Python 3.9+)
"""
import datetime
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def e(text):
    return html.escape(str(text), quote=True)


def month(value):
    if not value:
        return "Present"
    year, mon = value.split("-")
    return f"{MONTHS[int(mon) - 1]} {year}"


def span(start, end):
    return f'<time datetime="{e(start)}">{month(start)}</time> – ' + (
        f'<time datetime="{e(end)}">{month(end)}</time>' if end else "Present")


def years(start, end):
    a = datetime.date(int(start[:4]), int(start[5:7]), 1)
    b = datetime.date(int(end[:4]), int(end[5:7]), 1) if end else datetime.date.today()
    n = (b.year - a.year) + (b.month - a.month) / 12
    return f"{int(n)}+ years" if n >= 2 else ""


def link_buttons(links, cls="btn"):
    return "".join(f'<a class="{cls}" href="{e(l["url"])}" rel="noopener">{e(l["label"])}</a>' for l in links)


def chips(items):
    return '<ul class="chips">' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def section(sid, title, body, eyebrow=""):
    if not body:
        return ""
    eb = f'<p class="eyebrow">{e(eyebrow)}</p>' if eyebrow else ""
    return f'<section id="{sid}" aria-labelledby="{sid}-h">{eb}<h2 id="{sid}-h">{e(title)}</h2>{body}</section>'


def render(c):
    p = c["person"]
    nav = [("about", "About"), ("experience", "Experience"), ("work", "Client work"), ("products", "Products"),
           ("open-source", "Open source"), ("certifications", "Certifications"), ("skills", "Skills")]
    out = {}
    out["nav"] = "".join(f'<a href="#{sid}">{e(t)}</a>' for sid, t in nav)
    has_photo = (ROOT / p["photo"]).is_file()
    photo = (f'<img class="photo" src="{e(p["photo"])}" alt="{e(p["photoAlt"])}" width="168" height="168">' if has_photo
             else '<span class="photo mono" aria-hidden="true">SB</span>')  # until the real photo is added
    out["hero"] = (
        photo +
        f'<div><p class="eyebrow">{e(p["role"])} · {e(p["focus"])}</p>'
        f'<h1>{e(p["name"])}</h1><p class="pitch">{e(p["pitch"])}</p>'
        f'<p class="where">{e(p["location"])}</p>'
        f'<div class="actions">{link_buttons(p["links"])}</div></div>')
    out["about"] = section("about", "About", "".join(f"<p>{e(x)}</p>" for x in c["about"]))

    exp = ""
    for x in c["experience"]:
        exp += (f'<article class="job"><div class="when">{span(x["start"], x["end"])}</div>'
                f'<div><h3>{e(x["role"])} <span class="at">· {e(x["org"])}</span></h3>'
                f'<p class="muted">{e(x["summary"])}</p><ul>' + "".join(f"<li>{e(pt)}</li>" for pt in x["points"]) + "</ul></div></article>")
    out["experience"] = section("experience", "Experience", f'<div class="timeline">{exp}</div>')

    cards = ""
    for x in c["clients"]:
        dur = years(x["start"], x["end"])
        cards += (f'<article class="card"><p class="meta">{e(x["platform"])} · {span(x["start"], x["end"])}'
                  + (f' · {e(dur)}' if dur else "") + "</p>"
                  f'<h3>{e(x["name"])}</h3><p class="kind">{e(x["kind"])}</p><p>{e(x["what"])}</p>'
                  f'{chips(x["stack"])}<div class="actions">{link_buttons(x["links"], "btn small")}</div></article>')
    body = f'<div class="grid">{cards}</div>' + (f'<p class="muted earlier">{e(c["earlier"])}</p>' if c.get("earlier") else "")
    out["work"] = section("work", "Client work", body, "At Arbisoft")

    cards = ""
    for x in c["products"]:
        icon = f'<img class="icon" src="{e(x["icon"])}" alt="" width="64" height="64">' if x["icon"] else f'<span class="icon mono" aria-hidden="true">{e(x["name"][:1])}</span>'
        badge = f'<p class="badge">{e(x["badge"])}</p>' if x["badge"] else ""
        cards += (f'<article class="card product">{icon}<div><h3>{e(x["name"])}</h3><p class="kind">{e(x["kind"])}</p>{badge}'
                  f'<p>{e(x["what"])}</p><div class="actions">{link_buttons(x["links"], "btn small")}</div></div></article>')
    out["products"] = section("products", "My products", f'<div class="grid">{cards}</div>', "Founder and developer")

    rows = ""
    for x in c["openSource"]:
        site = f' · <a href="{e(x["site"])}">site</a>' if x.get("site") else ""
        rows += (f'<li><a class="repo" href="{e(x["url"])}">{e(x["name"])}</a> <span class="lang">{e(x["lang"])}</span>{site}'
                 f'<p>{e(x["what"])}</p></li>')
    out["open-source"] = section("open-source", "Open source", f'<ul class="repos">{rows}</ul>')

    certs = ""
    for x in c["certifications"]:
        score = f' · Score {e(x["score"])}' if x.get("score") else ""
        certs += (f'<a class="cert" href="{e(x["url"])}" rel="noopener"><img src="{e(x["image"])}" alt="" width="88" height="88">'
                  f'<span><strong>{e(x["name"])}</strong><span class="muted">{e(x["issuer"])} · Issued {month(x["issued"])}'
                  f' · Valid to {month(x["expires"])}{score}</span><span class="verify">Verify on Credly →</span></span></a>')
    out["certifications"] = section("certifications", "Certifications", certs)

    sk = "".join(f'<div class="skill"><h3>{e(g["group"])}</h3>{chips(g["items"])}</div>' for g in c["skills"])
    ed = "".join(f'<p class="edu"><strong>{e(x["school"])}</strong><br>{e(x["degree"])}</p>' for x in c["education"])
    out["skills"] = section("skills", "Skills", f'<div class="skills">{sk}</div><h3 class="edu-h">Education</h3>{ed}')
    out["contact"] = (f'<h2 id="contact-h">Get in touch</h2><p>The best way to reach me is LinkedIn.</p>'
                      f'<div class="actions">{link_buttons(p["links"])}</div>')
    return out


def json_ld(c):
    p = c["person"]
    data = {
        "@context": "https://schema.org", "@type": "Person", "name": p["name"], "alternateName": p["shortName"],
        "jobTitle": "Mobile Architect", "url": c["site"]["url"], "image": c["site"]["url"] + (p["photo"] if (ROOT / p["photo"]).is_file() else "assets/og.png"),
        "address": {"@type": "PostalAddress", "addressLocality": "Lahore", "addressCountry": "PK"},
        "worksFor": {"@type": "Organization", "name": "Arbisoft"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "National University of Sciences and Technology (NUST)"},
        "sameAs": [l["url"] for l in p["links"]],
        "knowsAbout": ["iOS development", "React Native", "Swift", "SwiftUI", "Kotlin Multiplatform", "Mobile architecture", "LLM integration"],
        "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": x["name"],
                           "credentialCategory": "certification", "url": x["url"],
                           "recognizedBy": {"@type": "Organization", "name": x["issuer"]}} for x in c["certifications"]],
    }
    return json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")


def llms(c):
    p = c["person"]
    lines = [f"# {p['name']}", "", f"> {p['role']} ({p['focus']}), {p['location']}. {p['pitch']}", "",
             "## About", ""] + c["about"] + ["", "## Experience", ""]
    lines += [f"- {x['role']}, {x['org']} ({month(x['start'])} – {month(x['end'])})" for x in c["experience"]]
    lines += ["", "## Client work", ""] + [f"- {x['name']} ({x['platform']}, {month(x['start'])} – {month(x['end'])}): {x['what']}" for x in c["clients"]]
    lines += ["", "## Products", ""] + [f"- {x['name']}: {x['what']}" for x in c["products"]]
    lines += ["", "## Open source", ""] + [f"- [{x['name']}]({x['url']}): {x['what']}" for x in c["openSource"]]
    lines += ["", "## Certifications", ""] + [f"- [{x['name']}]({x['url']}), {x['issuer']}, {month(x['issued'])}" for x in c["certifications"]]
    lines += ["", "## Links", ""] + [f"- [{l['label']}]({l['url']})" for l in p["links"]] + [""]
    return "\n".join(lines)


def outputs():
    """Every generated file as {name: text}. check.py compares these with the files on disk."""
    c = json.loads((ROOT / "content.json").read_text())
    page = (ROOT / "templates/index.html").read_text()
    for key, value in render(c).items():
        page = page.replace("{{" + key + "}}", value)
    s = c["site"]
    page = (page.replace("{{title}}", e(s["title"])).replace("{{description}}", e(s["description"]))
            .replace("{{url}}", e(s["url"])).replace("{{jsonld}}", json_ld(c)).replace("{{year}}", s["updated"][:4])
            .replace("{{updated}}", e(s["updated"])))
    left = re.findall(r"\{\{[^}]+\}\}", page)
    if left:
        raise SystemExit(f"unfilled placeholders: {left}")
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               f'  <url><loc>{s["url"]}</loc><lastmod>{s["updated"]}</lastmod></url>\n</urlset>\n')
    return {"index.html": page, "sitemap.xml": sitemap, "llms.txt": llms(c)}


def build():
    for name, text in outputs().items():
        (ROOT / name).write_text(text)


if __name__ == "__main__":
    build()
    print("built index.html, sitemap.xml, llms.txt")
