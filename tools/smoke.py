"""Open the built page in a real browser at desktop and phone widths, in light and dark.
Fails on console errors, broken images, sideways scrolling or a theme switch that does nothing.

Run: python3 tools/smoke.py [screenshot-folder]   (needs: pip install playwright && playwright install chromium)
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIZES = {"desktop": (1280, 900), "phone": (390, 844)}
shots = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
problems = []

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for name, (w, h) in SIZES.items():
        for scheme in ("light", "dark"):
            page = browser.new_page(viewport={"width": w, "height": h}, color_scheme=scheme)
            errors = []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto((ROOT / "index.html").as_uri())
            page.wait_for_load_state("networkidle")
            tag = f"{name}/{scheme}"
            problems += [f"{tag}: console error {x}" for x in errors if "fonts.g" not in x]
            page.eval_on_selector_all("img[loading=lazy]", "els => els.forEach(i => i.loading = 'eager')")  # load below-the-fold images too
            page.wait_for_load_state("networkidle")
            page.wait_for_function("[...document.images].every(i => i.complete)")
            broken = page.eval_on_selector_all("img", "els => els.filter(i => !i.naturalWidth).map(i => i.src)")
            problems += [f"{tag}: image did not load {src}" for src in broken]
            if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
                problems.append(f"{tag}: page scrolls sideways")
            if not page.locator("h1").inner_text().strip():
                problems.append(f"{tag}: no heading")
            before = page.evaluate("getComputedStyle(document.body).backgroundColor")
            page.click("#theme")
            if page.evaluate("getComputedStyle(document.body).backgroundColor") == before:
                problems.append(f"{tag}: theme switch did not change the page")
            page.click("#theme")
            page.evaluate("document.querySelectorAll('.reveal').forEach(el => el.classList.add('in'))")
            page.wait_for_timeout(900)
            if page.evaluate("[...document.querySelectorAll('.reveal')].some(el => getComputedStyle(el).opacity < 0.99)"):
                problems.append(f"{tag}: some sections stay hidden after the fade-in")
            if shots:
                shots.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(shots / f"{name}-{scheme}.png"), full_page=True)
            page.close()
    browser.close()

for p in problems:
    print("FAIL", p)
print(f"{len(problems)} problem(s)" if problems else "smoke passed: desktop and phone, light and dark")
sys.exit(1 if problems else 0)
