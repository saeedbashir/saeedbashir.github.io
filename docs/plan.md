# Plan: GitHub profile and portfolio

Two public repos, built in `~/Desktop/Work/others/`. Source of truth for facts: the CV (Dec 2026), the LinkedIn profile, the public GitHub repos and the CCAF certificate. Nothing is invented: every link is fetched and checked before it ships.

Decisions taken (7 Dec 2026): real photo (user supplies), no email on public pages (LinkedIn and GitHub only), client work named as on the CV, look "calm and editorial".

## 1. `saeedbashir/saeedbashir`: the GitHub profile README

What shows at the top of github.com/saeedbashir. Short, scannable, no third-party stats cards.

- **Headline:** Senior Mobile Engineer and Mobile Architect · iOS and React Native · 14+ years.
- **Intro (2 lines):** led the edX iOS app for 9+ years at Arbisoft; ships own apps (ASL Study, App of the Day; DMV Ace).
- **Now:** Quill Meetings (AI meeting notes: on-device Whisper, LLM analysis); Claude Certified Architect – Foundations (badge, Credly link).
- **Open source** (pinned-style table, one line each, from each repo's own README):
  - mobile-pr-reviewer: AI reviewer for Swift and React Native PRs, with an evaluation harness that publishes its own accuracy
  - ccaf-exam-prep: 200 exam traps and a 132-question mock exam
  - onesignal-kmp: OneSignal as an injectable Kotlin Multiplatform interface
  - signed-track-manifest + closed-signing-firetv: an open format and a Fire TV player for closed signing
  - edx-app-segment-analytics-ios: pluggable analytics prototype for the Open edX iOS app
- **Products:** ASL Study, DMV Ace, Add One Thing (store links once verified).
- **Stack line:** Swift/SwiftUI, React Native/Expo, TypeScript, Kotlin Multiplatform, on-device ML, LLMs, Claude Code.
- **Links:** portfolio, LinkedIn, Credly.
- Also: set the profile bio and website fields to match (user runs the command; one line).

## 2. `saeedbashir/saeedbashir.github.io`: the portfolio

Live at https://saeedbashir.github.io/. The exam site keeps working at /ccaf-exam-prep/.

### Sections (in page order)
1. **Hero:** photo, name, role, one-line pitch, buttons: LinkedIn, GitHub, CV (PDF, optional: see open items).
2. **About:** 3 short paragraphs from the CV summary, in plain first person.
3. **Experience:** timeline. Arbisoft, Mobile Architect, 2014 to now; GameView Studios (DeNA), Senior Software Engineer, 2011 to 2014. 2–3 outcome bullets each.
4. **Client work:** cards for Quill Meetings, Alfred, Jobcase, edX (9+ years), Moonbeam, plus a short "earlier projects" line. Each: what it is, what I did, stack, dates, a link only if verified.
5. **My products:** ASL Study (App of the Day), DMV Ace (51 states, 1,000+ questions), Add One Thing (KMP). App icon, one line, store buttons.
6. **Open source:** the same repos as the profile, with a one-line "why it matters".
7. **Certifications:** CCAF badge, issued Dec 2026, Credly link. Room for more.
8. **Skills:** grouped as on the CV (languages, iOS, cross-platform, practice, AI/ML).
9. **Education:** NUST SEECS, BIT.
10. **Contact:** LinkedIn and GitHub. No email.

### How it's built
- Plain HTML, CSS and vanilla JS, no build step, no framework. Works on GitHub Pages as is.
- **All content in one file, `content.json`.** `index.html` holds the page shell, `app.js` renders the content, `styles.css` holds the design tokens. Adding a project only touches `content.json` (plus an icon file).
- **Server-rendered fallback:** a small `tools/build.py` writes the content into `index.html` too, so the page reads well without JavaScript and search engines see the text.
- **Look:** white and charcoal, one accent colour, a strong serif or grotesque heading face, lots of space, real app icons, light and dark themes, works at phone width, WCAG AA contrast.
- **Discoverability:** title and description, Open Graph share image, Person JSON-LD (name, jobTitle, sameAs links, the CCAF credential), `sitemap.xml`, `robots.txt`, `llms.txt` (a plain summary for AI tools).
- **Privacy:** no analytics or trackers to start with. Easy to add later if you want visitor counts.

### Working with Claude on it (the "best practices" part)
- **`CLAUDE.md`, short:** what the repo is, a file map, the rules (no invented links, content only in `content.json`, no email, check before done), and the commands. It points to `docs/` for anything longer instead of growing.
- **`.claude/skills/add-project/SKILL.md`:** the one job you'll repeat. It asks for name, one line, stack, links and icon, verifies each link, edits `content.json`, then runs the checks.
- **`.claude/skills/refresh-from-cv/SKILL.md`:** given a new CV, it lists what changed and updates the content, keeping the wording rules.
- **`tools/check.py`, the definition of done:**
  - content matches the schema;
  - every link returns 200 (run in CI weekly, so dead store links get caught);
  - no email address in public files;
  - every image exists and is small;
  - colour contrast passes in both themes;
  - the built `index.html` matches `content.json`.
- **`tools/smoke.py`:** Playwright loads the page at desktop and phone width, fails on console errors, and saves screenshots.
- **CI (GitHub Actions):** check on every push and weekly.

## 3. Order of work
1. Verify links and fetch app icons (running now).
2. Profile README (small; done first so the GitHub page improves at once).
3. Portfolio: content.json from the CV → page shell and design → render and build → checks and smoke test → CLAUDE.md and skills → share image.
4. Review together (screenshots of desktop, phone, light, dark).
5. You create and push both repos from the VS Code terminal (the safety check blocks me from creating public repos). I give the exact commands, then verify the live site.

## 4. Open items for you
- **Photo:** the file path on your Mac.
- **CV download on the site?** Your CV includes your email, so offering it as a PDF would put the email back on the public site. Default: no PDF; link to LinkedIn instead.
- **Store links:** I'll show you the verified list before using any.
- **Anything to leave out:** the private repos (Tradeloom, client code) are never mentioned unless you say so.
