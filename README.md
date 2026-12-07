# saeedbashir.github.io

Source of my portfolio: **https://saeedbashir.github.io/**

One static page with no framework. Every word lives in [`content.json`](content.json);
[`tools/build.py`](tools/build.py) renders the HTML, sitemap and [`llms.txt`](llms.txt).
[`tools/check.py`](tools/check.py) is the definition of done, and CI runs it on every push and weekly.

```sh
python3 tools/build.py && python3 tools/check.py   # build and check
python3 tools/smoke.py shots                       # browser test with screenshots (needs Playwright)
```

Built with [Claude Code](https://claude.com/claude-code): see [`CLAUDE.md`](CLAUDE.md) and the
skills in [`.claude/skills/`](.claude/skills/).

Code: MIT ([LICENSE](LICENSE)). Words, photo and app icons: © Muhammad Saeed Bashir, all rights reserved.
