# saeedbashir.github.io

Personal portfolio of Muhammad Saeed Bashir: one static page, no framework, served by GitHub Pages.
The plan and the reasons behind it are in `docs/plan.md`.

## How it fits together

| Path | What |
|---|---|
| `content.json` | Every word and link on the site. Edit this, never `index.html` |
| `templates/index.html` | Page shell with `{{placeholders}}` |
| `tools/build.py` | content.json + template → `index.html`, `sitemap.xml`, `llms.txt` |
| `tools/check.py` | Definition of done: schema, build is fresh, no email, files exist, image sizes, colour contrast; `--links` fetches every outside link |
| `tools/smoke.py` | Real browser at desktop and phone widths, light and dark |
| `tools/make_images.py` | Redraws `assets/og.png` and the touch icon (Pillow) |
| `styles.css` | Colour tokens at the top; nothing below uses raw colours |

## Commands

`python3 tools/build.py && python3 tools/check.py` after every change. Before pushing, also
`python3 tools/check.py --links` and `python3 tools/smoke.py <folder>` (look at the screenshots).

## Rules

- Facts come from his CV, LinkedIn or a public page. Never invent a client, number, date or URL;
  open every new link before adding it.
- No email address or phone number on any public file. Contact is LinkedIn and GitHub only.
- Never mention private repos or unreleased client work.
- Plain, short English. Dates are `YYYY-MM` in content.json; the build formats them.
- Keep the page fast: no frameworks, images under 300 KB, one small script (the theme switch).
- Bump `site.updated` when content changes.

## Skills

- `/add-project`: add an app, client or open-source repo.
- `/refresh-from-cv`: bring the site in line with a new CV.
