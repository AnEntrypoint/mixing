# mixing

- The site is served under `/mixing/`, so asset and link URLs in `site/` must be relative.
- Never edit the generated HTML, `site/data/index.json` or `site/llms.txt` by hand: change `site/data/*.json`, run `python3 tools/build.py` and `python3 tools/check_links.py`, commit the result.
- How a page is written, and what `sweet`, `range`, `basis` and `charts` mean: `site/data/_SCHEMA.md`. `tools/charts.py` calculates every curve from the numbers on the page.
