#!/usr/bin/env python3
"""Checks site/data/*.json and writes the pages into site/. Run: python3 tools/build.py ; the output is committed."""
import html, json, os, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import charts
ROOT = pathlib.Path(__file__).resolve().parent.parent / 'site'
DATA = ROOT / 'data'
MAP = json.loads((DATA / '_map.json').read_text())
FILMS = json.loads((DATA / '_films.json').read_text()) if (DATA / '_films.json').is_file() else []
SISTERS = [('sounddesign', 'Sound design', 'building the sounds'), ('arrangement', 'Arrangement', 'what comes when, and for how long'), ('mastering', 'Mastering', 'from the finished mix to the release')]
BASIS = {'several': 'taught in several lessons', 'once': 'taught in one lesson or article', 'published': 'stated by a standard, a service, a manual or a study', 'worked': 'follows from arithmetic', 'measured': 'measured on our own test audio', 'estimate': 'our estimate'}
WHERE = {s: sec for sec, slugs in MAP['pages'].items() for s in slugs}
SECT = {x: y for x, y, _ in MAP['sections']}
MUST = ['slug', 'title', 'section', 'summary', 'choose', 'why', 'steps', 'settings', 'right', 'faults', 'related', 'terms']
WORDS = os.environ.get('GUIDE_WORDS', '')
BANNED = re.compile(pathlib.Path(WORDS).read_text().strip(), re.I) if WORDS and pathlib.Path(WORDS).is_file() else re.compile(r'https?://')
e = lambda s: html.escape(str(s), quote=True)
TITLES = {}
PLAIN = {'lo-fi'}  # slugs that are also everyday words: they become links only after "see"
SLUG = re.compile(r'(?<![\w-])(' + '|'.join(sorted((s for s in WHERE if '-' in s and s not in PLAIN), key=len, reverse=True)) + r')(?![\w-])')

ONE = re.compile(r'(\b(?:[Ss]ee(?: also)?|[Gg]o to|[Ss]tart from|[Tt]ake) )(' + '|'.join(s for s in WHERE if '-' not in s or s in PLAIN) + r')(?= (?:for|page|or|and)\b|[.,;:)]|$)')

def t(s):
    """Prose: a slug named in it becomes a link with the page's title."""
    def link(m):
        name = TITLES.get(m.group(1))
        return f'<a href="../{WHERE[m.group(1)]}/{m.group(1)}.html">{e(name)}</a>' if name else m.group(1).replace('-', ' ')
    return ONE.sub(lambda m: m.group(1) + link(re.match('(.*)', m.group(2))), SLUG.sub(link, e(s)))

def clock(bars, tempo):
    s = round(bars * 240 / tempo)
    return f'{s // 60}:{s % 60:02d}'

def load():
    pages, bad = {}, []
    for f in sorted(DATA.glob('[!_]*.json')):
        if f.name == 'index.json': continue
        try: p = json.loads(f.read_text())
        except Exception as x: bad.append(f'{f.name}: {x}'); continue
        say = lambda t: bad.append(f'{f.name}: {t}')
        for k in MUST:
            if not p.get(k): say(f'{k} is missing or empty')
        if p.get('slug') != f.stem: say('slug is not the file name')
        if WHERE.get(f.stem) != p.get('section'): say('not in _map.json under its section')
        for s in p.get('settings', []):
            for k in ('name', 'sweet', 'range', 'below', 'above', 'basis'):
                if not s.get(k): say(f'setting {s.get("name")}: {k} is missing')
            if s.get('basis') not in BASIS: say(f'setting {s.get("name")}: basis {s.get("basis")}')
        for c in p.get('charts', []):
            if c.get('basis') not in BASIS or not c.get('name') or not c.get('text'): say(f'chart {c.get("name")}: name, basis or text is missing')
            for x in charts.faults(c): say(f'chart {c.get("name")}: {x}')
        if p.get('section') == 'styles' and not {'levels', 'field'} <= {c.get('kind') for c in p.get('charts', [])}: say('a style page needs a levels and a field chart')
        for r in p.get('refs', []):
            if not r.get('name') or not r.get('url', '').startswith('https://') or not r.get('read'): say(f'ref {r.get("name")}: name, https url or read is missing')
        if any(s.get('basis') == 'published' for s in p.get('settings', []) + p.get('charts', [])) and not p.get('refs'): say('basis published needs refs')
        for r in p.get('related', []):
            if r not in WHERE: say(f'related {r} is no page')
        for m in BANNED.finditer(json.dumps({k: v for k, v in p.items() if k != 'refs'}, ensure_ascii=False)): say(f'word not wanted: {m.group(0)}')
        pages[f.stem] = p
    return pages, bad

def shell(title, body, up, desc='', script=False):
    nav = ''.join(f'<a href="{up}index.html#{s}">{e(n)}</a>' for s, n, _ in MAP['sections'])
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="{up}icon.svg">
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<header><a class="home" href="{up}index.html">mixing</a><nav>{nav}{f'<a href="{up}videos.html">Videos</a>' if FILMS else ''}</nav></header>
<main>
{body}
</main>
<footer>A working guide to mixing. Values are what we expect to hold; each one is marked with what it rests on.</footer>
{f'<script type="module" src="{up}main.js"></script>' if script else ''}
</body>
</html>
'''

def listed(items, tag='ul'): return f'<{tag}>' + ''.join(f'<li>{t(i)}</li>' for i in items) + f'</{tag}>'
def basis(b): return f'<span class="b {b}" title="{BASIS[b]}">{b}</span>'

def chart(c):
    return f'<figure class="fig"><figcaption><b>{e(c["name"])}</b> {basis(c["basis"])}<br>{t(c["text"])}</figcaption>{charts.draw(c, t)}</figure>'

def page(p, pages):
    b = [f'<p class="crumb"><a href="../index.html#{p["section"]}">{e(SECT[p["section"]])}</a></p>', f'<h1>{e(p["title"])}</h1>', f'<p class="lead">{e(p["summary"])}</p>', f'<h2 id="choose">When to use it</h2><p>{t(p["choose"])}</p>']
    fig = '<h2 id="charts">In numbers</h2>' + ''.join(chart(c) for c in p['charts']) if p.get('charts') else ''
    if p['section'] == 'styles': b.append(fig)
    b.append(f'<h2 id="steps">Do it</h2>{listed(p["steps"], "ol")}')
    if p['section'] != 'styles': b.append(fig)
    b.append('<h2 id="settings">Sweet spots and ranges</h2><div class="wide"><table class="set"><thead><tr><th>What</th><th>Sweet spot</th><th>Furthest usable</th><th>Below that</th><th>Past that</th><th>Moves with</th><th>Basis</th></tr></thead><tbody>')
    for s in p['settings']:
        b.append(f'<tr><th scope="row">{e(s["name"])}</th><td class="sweet">{t(s["sweet"])}</td><td>{t(s["range"])}</td><td>{t(s["below"])}</td><td>{t(s["above"])}</td><td>{t(s.get("moves") or "")}</td><td>{basis(s["basis"])}</td></tr>')
    b.append(f'</tbody></table></div><h2 id="why">Why it works</h2><p>{t(p["why"])}</p><h2 id="right">How to tell it is right</h2>{listed(p["right"])}')
    b.append('<h2 id="faults">Faults and fixes</h2><div class="wide"><table class="set"><thead><tr><th>You hear</th><th>Cause</th><th>Fix</th></tr></thead><tbody>' + ''.join(f'<tr><td>{t(f["hear"])}</td><td>{t(f["cause"])}</td><td>{t(f["fix"])}</td></tr>' for f in p['faults']) + '</tbody></table></div>')
    if p.get('variants'): b.append('<h2 id="variants">Other ways</h2><dl>' + ''.join(f'<dt>{e(v["name"])}</dt><dd>{t(v["change"])}</dd>' for v in p['variants']) + '</dl>')
    if p.get('notes'): b.append(f'<h2 id="notes">Further notes</h2>{listed(p["notes"])}')
    if p.get('refs'): b.append('<h2 id="refs">Facts from</h2><ul>' + ''.join(f'<li><a href="{e(r["url"])}" rel="noopener">{e(r["name"])}</a>, read {e(r["read"])}</li>' for r in p['refs']) + '</ul>')
    rel = [r for r in p['related'] if r in pages and r != p['slug']]
    if rel: b.append('<h2 id="related">Related</h2><p class="rel">' + ' '.join(f'<a href="../{WHERE[r]}/{r}.html">{e(pages[r]["title"])}</a>' for r in rel) + '</p>')
    b.append(f'<p class="raw"><a href="../data/{p["slug"]}.json">This page as JSON</a></p>')
    return shell(p['title'] + ' | mixing', '\n'.join(b), '../', p['summary'])

def films():
    out = []
    for i, f in enumerate(FILMS, 1):
        for end in ('mp4', 'vtt', 'webp'):
            if not (ROOT / 'films' / f'{f["file"]}.{end}').is_file(): print('FAIL films/' + f'{f["file"]}.{end}', 'is missing'); sys.exit(1)
        out.append(f'<li class="film" id="lesson-{i}"><h2>{i}. {e(f["title"])}</h2><p>{e(f["says"])} {f["seconds"] // 60}:{f["seconds"] % 60:02d}</p><video controls preload="none" width="1920" height="1080" poster="films/{f["file"]}.webp" src="films/{f["file"]}.mp4" aria-label="{e(f["title"])}"><track kind="captions" srclang="en" label="English" src="films/{f["file"]}.vtt"></video></li>')
    return '<h1>Videos</h1><p class="lead">Twelve short lessons, in order. Each one changes one thing at a time, so that you hear what it does.</p><p class="key">The words are in the picture too. For small text, use the full-screen button.</p><ol class="films">' + ''.join(out) + '</ol><script src="films.js" defer></script>'

def main():
    pages, bad = load()
    TITLES.update({k: p['title'] for k, p in pages.items()})
    for b in bad: print('FAIL', b)
    if '--check' in sys.argv: sys.exit(bool(bad))
    if bad and '--draft' not in sys.argv: sys.exit(1)
    for sec in MAP['pages']:
        d = ROOT / sec
        for old in d.glob('*.html'): old.unlink()
        if any(x in pages for x in MAP['pages'][sec]): d.mkdir(exist_ok=True)
    for s, p in pages.items(): (ROOT / p['section'] / f'{s}.html').write_text(page(p, pages))
    start = [(q, [s for s in l if s in pages]) for q, l in MAP.get('start', [])]
    body = ['<h1>Mixing</h1><p class="lead">How to turn finished parts into one clear, strong mix: what to do and in which order, the sweet spot of each setting, how far it can go, and what breaks past the ends.</p>' + ('<p>New to this? <a href="videos.html">Twelve short videos</a> let you hear each step first.</p>' if FILMS else ''),
            '<h2 id="start">Start from what you need</h2><dl class="start">' + ''.join(f'<dt>{e(q)}</dt><dd>' + ', '.join(f'<a href="{WHERE[s]}/{s}.html">{e(pages[s]["title"])}</a>' for s in l) + '</dd>' for q, l in start if l) + '</dl>' if any(l for _, l in start) else '',
            '<p><label for="q">Find a part, technique or fault</label><input id="q" type="search" autocomplete="off" placeholder="kick, sibilance, 250 Hz, attack, mono"></p>',
            '<p class="key">Each value says what it rests on: ' + ' '.join(f'{basis(k)} {v}.' for k, v in BASIS.items()) + ' It counts for the sweet spot. The furthest usable ends are our estimate unless a text says otherwise. Nothing here has been judged by ear for you: your ears, at a matched level, have the last word.</p>']
    index = []
    for sec, title, what in MAP['sections']:
        have = [s for s in MAP['pages'][sec] if s in pages]
        if not have: continue
        body.append(f'<section id="{sec}"><h2>{e(title)}</h2><p>{e(what)}</p><ul class="list">')
        for s in have:
            p = pages[s]
            words = ' '.join([p['title'], p['summary'], ' '.join(p['terms']), ' '.join(x['name'] + ' ' + x['sweet'] for x in p['settings']), ' '.join(f['hear'] for f in p['faults'])]).lower()
            body.append(f'<li data-w="{e(words)}"><a href="{sec}/{s}.html">{e(p["title"])}</a> <span>{e(p["summary"])}</span></li>')
            index.append({'slug': s, 'title': p['title'], 'section': sec, 'page': f'{sec}/{s}.html', 'data': f'data/{s}.json', 'summary': p['summary'], 'charts': [c['kind'] for c in p.get('charts', [])], 'terms': p['terms']})
        body.append('</ul></section>')
    body.append('<p id="none" hidden>Nothing here holds all of these words. Try one word.</p><h2>The other guides</h2><ul>' + ''.join(f'<li><a href="../{d}/">{n}</a>: {w}</li>' for d, n, w in SISTERS) + '</ul><h2>For programs</h2><p><a href="data/index.json">data/index.json</a> lists every page with its search words, <a href="llms.txt">llms.txt</a> says how to read them, and each page has a JSON file of the same content.</p>')
    (ROOT / 'index.html').write_text(shell('Mixing', '\n'.join(body), '', 'How to mix: steps, sweet spots, ranges, faults, worked curves and balances by style.', True))
    if FILMS: (ROOT / 'videos.html').write_text(shell('Videos | mixing', films(), '', 'Twelve short lessons, in order. Each one changes one thing at a time, so that you hear what it does.'))
    (DATA / 'index.json').write_text(json.dumps({'basis': BASIS, 'pages': index}, ensure_ascii=False, indent=1) + '\n')
    (ROOT / 'llms.txt').write_text('# mixing\n\nGuide to mixing music and speech. Fetch data/index.json, pick pages by title and terms, then read data/<slug>.json.\nIn `settings`, `sweet` is the value to start from, `range` the furthest usable ends (our estimate unless a text says otherwise), `below` and `above` what goes wrong past them, `basis` what the sweet spot rests on (' + ', '.join(f'{k}: {v}' for k, v in BASIS.items()) + ').\nIn `charts`, `kind` is eq (bands), level (compressor curves), time (points of ms and dB), bands (frequency ranges), levels (balance), chain (blocks in order), table or field (pan, width, depth in percent). data/_SCHEMA.md explains every field.\nSister guides: ' + ', '.join(f'../{d}/llms.txt ({w})' for d, _, w in SISTERS) + '.\n\n' + '\n'.join(f'- [{i["title"]}]({i["page"]}): {i["summary"]}' for i in index) + '\n')
    todo = [s for s in WHERE if s not in pages]
    n = {k: sum(s['basis'] == k for p in pages.values() for s in p['settings']) for k in BASIS}
    print(len(pages), 'pages,', sum(len(p.get('charts', [])) for p in pages.values()), 'charts, basis', n, '| still to write', len(todo), ' '.join(todo))

if __name__ == '__main__': main()
