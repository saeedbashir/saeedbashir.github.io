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


ARROW = '<svg aria-hidden="true" viewBox="0 0 16 16" width="14" height="14"><path d="M5 11 11 5M6 5h5v5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
GITHUB = '<svg aria-hidden="true" viewBox="0 0 16 16" width="18" height="18"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8"/></svg>'


def link_buttons(links, cls="btn"):
    return "".join(f'<a class="{cls}" href="{e(l["url"])}" rel="noopener">{e(l["label"])}{ARROW}</a>' for l in links)


def chips(items):
    return '<ul class="chips">' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def section(sid, num, title, body, lede="", wide=False):
    if not body:
        return ""
    ld = f'<p class="lede">{e(lede)}</p>' if lede else ""
    return (f'<section id="{sid}" class="sec{" wide" if wide else ""} reveal" aria-labelledby="{sid}-h"><header class="sec-head">'
            f'<p class="num">{num}</p><h2 id="{sid}-h">{e(title)}</h2>{ld}</header><div class="sec-body">{body}</div></section>')


def tint(x):
    return f' style="--tint:{e(x["tint"])}"' if x.get("tint") else ""


def render(c):
    p = c["person"]
    nav = [("about", "About"), ("focus", "What I do"), ("experience", "Experience"), ("work", "Work"), ("products", "Apps"),
           ("open-source", "Open source"), ("skills", "Skills")]
    out = {}
    out["nav"] = "".join(f'<a href="#{sid}">{e(t)}</a>' for sid, t in nav)
    has_photo = (ROOT / p["photo"]).is_file()
    photo = (f'<img src="{e(p["photo"])}" alt="{e(p["photoAlt"])}" width="320" height="400">' if has_photo
             else '<span class="mono" aria-hidden="true">SB</span>')  # until the real photo is added
    cert = c["certifications"][0]
    stats = "".join(f'<li><strong>{e(x["value"])}</strong><span>{e(x["label"])}</span></li>' for x in c.get("stats", []))
    out["hero"] = (
        f'<div class="hero-text"><a class="pill" href="{e(cert["url"])}" rel="noopener"><img src="{e(cert["image"])}" alt="" width="22" height="22">'
        f'{e(cert["name"])}{ARROW}</a>'
        f'<p class="eyebrow">{e(p["role"])}</p>'
        f'<h1>{e(p["name"])}</h1><p class="pitch">{e(p["pitch"])}</p>'
        f'<p class="where"><span class="dot" aria-hidden="true"></span>{e(p["location"])} · {e(p["focus"])}</p>'
        f'<div class="actions">{link_buttons(p["links"])}</div></div>'
        f'<div class="portrait">{photo}</div>'
        f'<ul class="stats">{stats}</ul>')
    out["about"] = section("about", "01", "About", "".join(f"<p>{e(x)}</p>" for x in c["about"]))
    focus = "".join(f'<li><span class="f-num">{i:02d}</span><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></li>'
                    for i, x in enumerate(c.get("focus", []), 1))
    out["about"] += section("focus", "02", "What I do", f'<ul class="focus">{focus}</ul>' if focus else "")

    exp = ""
    for x in c["experience"]:
        exp += (f'<li class="job"><p class="when">{span(x["start"], x["end"])}</p>'
                f'<h3>{e(x["role"])}</h3><p class="org">{e(x["org"])}</p>'
                f'<p class="muted">{e(x["summary"])}</p><ul>' + "".join(f"<li>{e(pt)}</li>" for pt in x["points"]) + "</ul></li>")
    out["experience"] = section("experience", "03", "Experience", f'<ol class="timeline">{exp}</ol>')

    feature, cards = "", ""
    for x in c["clients"]:
        dur = years(x["start"], x["end"])
        when = f'{e(x["platform"])} · {span(x["start"], x["end"])}' + (f' · {e(dur)}' if dur else "")
        logo = (f'<img class="tile logo" src="{e(x["icon"])}" alt="" width="46" height="46">' if x.get("icon")
                else f'<span class="tile" aria-hidden="true">{e(x["name"][:1])}</span>')
        if x.get("featured"):
            hl = "".join(f'<li><strong>{e(h["value"])}</strong><span>{e(h["label"])}</span></li>' for h in x.get("highlights", []))
            feature += (f'<article class="card client feature"{tint(x)}><div class="feature-main"><div class="card-top">{logo}'
                        f'<p class="meta"><span class="flag">Featured</span><br>{when}</p></div>'
                        f'<h3>{e(x["name"])}</h3><p class="kind">{e(x["kind"])}</p><p>{e(x["what"])}</p>{chips(x["stack"])}'
                        f'<div class="links">{link_buttons(x["links"], "link")}</div></div><ul class="highlights">{hl}</ul></article>')
            continue
        cards += (f'<article class="card client"{tint(x)}><div class="card-top">{logo}<p class="meta">{e(x["platform"])}<br>{span(x["start"], x["end"])}'
                  + (f' · {e(dur)}' if dur else "") + "</p></div>"
                  f'<h3>{e(x["name"])}</h3><p class="kind">{e(x["kind"])}</p><p>{e(x["what"])}</p>'
                  f'{chips(x["stack"])}<div class="links">{link_buttons(x["links"], "link")}</div></article>')
    body = feature + f'<div class="grid two">{cards}</div>' + (f'<p class="earlier">{e(c["earlier"])}</p>' if c.get("earlier") else "")
    out["work"] = section("work", "04", "Client work", body, "Products I built and led at Arbisoft, for clients in the US and UK.", wide=True)

    cards = ""
    for x in c["products"]:
        icon = f'<img class="icon" src="{e(x["icon"])}" alt="" width="72" height="72">' if x["icon"] else f'<span class="icon tile" aria-hidden="true">{e(x["name"][:1])}</span>'
        badge = f'<p class="badge">★ {e(x["badge"])}</p>' if x["badge"] else ""
        cards += (f'<article class="card product"{tint(x)}>{icon}<h3>{e(x["name"])}</h3><p class="kind">{e(x["kind"])}</p>{badge}'
                  f'<p>{e(x["what"])}</p><div class="links">{link_buttons(x["links"], "link")}</div></article>')
    out["products"] = section("products", "05", "My apps", f'<div class="grid products">{cards}</div>',
                              "Designed, built, shipped and run by me, end to end.", wide=True)

    rows = ""
    for x in c["openSource"]:
        site = f'<a class="link" href="{e(x["site"])}" rel="noopener">Live site{ARROW}</a>' if x.get("site") else ""
        rows += (f'<article class="card repo">{GITHUB}<h3><a href="{e(x["url"])}" rel="noopener">{e(x["name"])}</a></h3>'
                 f'<p>{e(x["what"])}</p><p class="lang"><span class="lang-dot" data-lang="{e(x["lang"])}"></span>{e(x["lang"])}{site}</p></article>')
    out["open-source"] = section("open-source", "06", "Open source", f'<div class="grid repos">{rows}</div>',
                                  "Tools and prototypes I've published.", wide=True)

    certs = ""
    for x in c["certifications"]:
        score = x.get("score", "")
        certs += (f'<a class="cert" href="{e(x["url"])}" rel="noopener"><img src="{e(x["image"])}" alt="" width="112" height="112">'
                  f'<span class="cert-text"><strong>{e(x["name"])}</strong><span class="muted">{e(x["issuer"])} · Issued {month(x["issued"])}'
                  f' · Valid to {month(x["expires"])}</span><span class="verify">Verify on Credly{ARROW}</span></span>'
                  + (f'<span class="score"><b>{e(score.split("/")[0])}</b>/{e(score.split("/")[1])}</span>' if "/" in score else "") + "</a>")
    out["certifications"] = section("certifications", "07", "Certification", certs)

    sk = "".join(f'<div class="skill"><h3>{e(g["group"])}</h3>{chips(g["items"])}</div>' for g in c["skills"])
    ed = "".join(f'<div class="skill edu"><h3>Education</h3><p><strong>{e(x["school"])}</strong><br>{e(x["degree"])}</p></div>' for x in c["education"])
    out["skills"] = section("skills", "08", "Skills", f'<div class="skills">{sk}{ed}</div>')
    out["contact"] = (f'<p class="eyebrow">Get in touch</p><h2 id="contact-h">Building a mobile app that has to last?</h2>'
                      f'<p>I\'m happy to talk about architecture, React Native or iOS. LinkedIn is the best way to reach me.</p>'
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
