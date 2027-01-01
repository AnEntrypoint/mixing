# mixing

An in-depth guide to mixing: what to do and in which order, the sweet spot of each setting, how far it can go, and what breaks past the ends. With calculated curves, chains, and worked balances by style.

Site: https://anentrypoint.github.io/mixing/

- `site/data/<slug>.json` holds one page each. `site/data/_SCHEMA.md` says how a page is written, `site/data/_map.json` lists sections and pages.
- `python3 tools/build.py` checks every page and writes the HTML, `site/index.html`, `site/data/index.json` and `site/llms.txt`. Commit what it writes. `python3 tools/check_links.py` checks the links. Both need Python 3 and nothing else.
- `site/films/` holds the films of `site/videos.html` with captions and pictures; `site/data/_films.json` lists them in order. The music in them is made by a program, so is the voice.
- Programs start at `site/data/index.json` or `site/llms.txt`.

Static files in `site/`, no build step on the server. Every push to `main` deploys them through `.github/workflows/pages.yml`.

Preview locally:

    python3 -m http.server -d site 8000

Sister guides: [sounddesign](https://anentrypoint.github.io/sounddesign/), [arrangement](https://anentrypoint.github.io/arrangement/), [mastering](https://anentrypoint.github.io/mastering/).
