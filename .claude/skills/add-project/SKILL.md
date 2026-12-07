---
name: add-project
description: Add a client project, own product or open-source repo to the portfolio. Use when asked to "add a project", "add this app", "add my new repo" or "put X on the site".
---

# Add a project

1. Decide the list: `clients` (work at Arbisoft), `products` (his own apps) or `openSource` (public repos).
2. Gather facts from what he gives you and public pages only: name, one-line kind, dates (`YYYY-MM`,
   `end` empty if ongoing), platform, stack, and two or three sentences on what *he* did.
   For a repo, read its README with `gh repo view saeedbashir/<name>`. Never guess numbers.
3. Links: open each URL (curl with a browser User-Agent) and keep only those that return 200.
   App Store icons: take `artworkUrl512` from `https://itunes.apple.com/lookup?id=<id>`, resize to
   128×128 into `assets/icons/`. Google Play's og:image is the icon.
4. Add the entry to `content.json`, newest first; set `site.updated` to today.
5. `python3 tools/build.py && python3 tools/check.py --links && python3 tools/smoke.py /tmp/shots`,
   then look at the phone screenshot.
6. If it is a headline item, also update the profile README in the `saeedbashir/saeedbashir` repo.
