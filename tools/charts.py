"""Draws the charts of a page from its numbers. Every curve is calculated, none is drawn by hand."""
import cmath, html, math
FS = 192000
e = lambda s: html.escape(str(s), quote=True)
g = lambda v: f'{v:g}'
SHAPES = ('high-pass', 'low-pass', 'bell', 'low-shelf', 'high-shelf', 'notch', 'band-pass')

def hz(v): return f'{v / 1000:g} kHz' if v >= 1000 else f'{v:g} Hz'

def biquad(shape, f, db, q):
    """Coefficients from the well-known audio EQ formulas."""
    w = 2 * math.pi * f / FS; c, s = math.cos(w), math.sin(w); a = 10 ** (db / 40); al = s / (2 * q); r = 2 * math.sqrt(a) * al
    return {'high-pass': ((1 + c) / 2, -(1 + c), (1 + c) / 2, 1 + al, -2 * c, 1 - al),
            'low-pass': ((1 - c) / 2, 1 - c, (1 - c) / 2, 1 + al, -2 * c, 1 - al),
            'notch': (1, -2 * c, 1, 1 + al, -2 * c, 1 - al),
            'band-pass': (al, 0, -al, 1 + al, -2 * c, 1 - al),
            'bell': (1 + al * a, -2 * c, 1 - al * a, 1 + al / a, -2 * c, 1 - al / a),
            'low-shelf': (a * ((a + 1) - (a - 1) * c + r), 2 * a * ((a - 1) - (a + 1) * c), a * ((a + 1) - (a - 1) * c - r), (a + 1) + (a - 1) * c + r, -2 * ((a - 1) + (a + 1) * c), (a + 1) + (a - 1) * c - r),
            'high-shelf': (a * ((a + 1) + (a - 1) * c + r), -2 * a * ((a - 1) + (a + 1) * c), a * ((a + 1) + (a - 1) * c - r), (a + 1) - (a - 1) * c + r, 2 * ((a - 1) - (a + 1) * c), (a + 1) - (a - 1) * c - r)}[shape]

def stages(b):
    """A band as a list of biquads. Passes of 12, 24, 36 or 48 dB an octave are Butterworth, 6 is one pole."""
    if b['shape'] in ('high-pass', 'low-pass'):
        n = round(b.get('slope', 12) / 6)
        if n == 1: return [(b['shape'], b['hz'], 0, None)]
        out = [(b['shape'], b['hz'], 0, 1 / (2 * math.cos(math.pi * (2 * k + 1) / (2 * n)))) for k in range(n // 2)]
        return out + ([(b['shape'], b['hz'], 0, None)] if n % 2 else [])
    return [(b['shape'], b['hz'], b.get('db', 0), b.get('q', .7))]

def gain(bands, f):
    z = cmath.exp(-2j * math.pi * f / FS); total = 0
    for b in bands:
        for shape, fc, db, q in stages(b):
            if q is None:
                r = f / fc; m = (r if shape == 'high-pass' else 1) / math.sqrt(1 + r * r)
            else:
                b0, b1, b2, a0, a1, a2 = biquad(shape, fc, db, q); m = abs((b0 + b1 * z + b2 * z * z) / (a0 + a1 * z + a2 * z * z))
            total += 20 * math.log10(max(m, 1e-6))
    return total

def band_text(b):
    s, f = b['shape'], hz(b['hz'])
    if s in ('high-pass', 'low-pass'): return f'{s} at {f}, {b.get("slope", 12)} dB an octave'
    if s in ('notch', 'band-pass'): return f'{s} at {f}, Q {g(b.get("q", .7))}'
    return f'{s.replace("-", " ")} at {f}, {b["db"]:+g} dB' + (f', Q {g(b.get("q", .7))}' if s == 'bell' else '')

X0, X1, Y0, Y1 = 46, 706, 14, 246
def frame(xt, yt, xl, yl, label, body, h=286):
    o = [f'<svg class="plot" viewBox="0 0 736 {h + 8}" role="img" aria-label="{e(label)}">']
    for y, s, strong in yt: o.append(f'<path class="{"ax" if strong else "gr"}" d="M{X0} {y:.1f}H{X1}"/><text x="{X0 - 6}" y="{y + 4:.1f}" text-anchor="end">{e(s)}</text>')
    for x, s in xt: o.append(f'<path class="gr" d="M{x:.1f} {Y0}V{h - 40}"/>' + (f'<text x="{x:.1f}" y="{h - 18}" text-anchor="middle">{e(s)}</text>' if s else ''))
    o.append(f'<text class="dimt" x="{X1}" y="{h + 2}" text-anchor="end">{e(xl)}</text><text class="dimt" x="{X0}" y="{h + 2}">{e(yl)}</text>')
    return ''.join(o) + body + '</svg>'

LO, HI = math.log10(20), math.log10(20000)
fx = lambda f: X0 + (math.log10(min(max(f, 20), 20000)) - LO) / (HI - LO) * (X1 - X0)
FT = [(20, '20'), (50, '50'), (100, '100'), (200, '200'), (500, '500'), (1000, '1k'), (2000, '2k'), (5000, '5k'), (10000, '10k'), (20000, '20k')]
def key(names, extra=None): return '<ul class="legend">' + ''.join(f'<li><i class="s{i % 3 + 1}"></i><span><b>{e(n)}</b>{": " + e(extra[i]) if extra else ""}</span></li>' for i, n in enumerate(names)) + '</ul>'
def poly(pts, i): return f'<path class="ln s{i % 3 + 1}" d="M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + '"/>'

def eq(c):
    fs = [20 * 10 ** (3 * i / 330) for i in range(331)]; ys = [[gain(k['bands'], f) for f in fs] for k in c['curves']]
    top = max(3, max(max(y) for y in ys)); ps = [b for k in c['curves'] for b in k['bands']]
    low = min([-12 if any(b['shape'] in ('high-pass', 'low-pass', 'notch', 'band-pass') for b in ps) else -3] + [max(-24, min(y)) for y, k in zip(ys, c['curves']) if not any('pass' in b['shape'] or b['shape'] == 'notch' for b in k['bands'])] + [max(-24, b.get('db', 0)) for b in ps])
    r = next(x for x in (6, 12, 18, 24) if x >= max(top, min(-low, 24)) - .01); step = r / 2
    fy = lambda v: Y0 + (r - max(min(v, r), -r)) / (2 * r) * (Y1 - Y0)
    body = ''.join(poly([(fx(f), fy(v)) for f, v in zip(fs, y) if v >= -r - .5], i) for i, y in enumerate(ys))
    yt = [(fy(v), f'{v:+g}' if v else '0', v == 0) for v in (r, step, 0, -step, -r)]
    return frame([(fx(f), s) for f, s in FT], yt, 'Hz', 'dB', c['name'], body) + key([k['name'] for k in c['curves']], ['; '.join(band_text(b) for b in k['bands']) for k in c['curves']])

def through(l, x):
    """Output level in dB for input level x."""
    k = l.get('kind', 'down'); th, r, kn = l['threshold'], l.get('ratio', 1), l.get('knee', 0); d = x - th; mk = l.get('makeup', 0)
    if k in ('clip', 'limit'): r = 1e9
    if k == 'expand': y = x if d >= kn / 2 else (x - (r - 1) * (kn / 2 - d) ** 2 / (2 * kn) if kn and d > -kn / 2 else th + d * r)
    elif k == 'up': y = x if d >= kn / 2 else (x + (1 - 1 / r) * (kn / 2 - d) ** 2 / (2 * kn) if kn and d > -kn / 2 else th + d / r)
    elif k == 'parallel':
        z = through({**l, 'kind': 'down', 'makeup': 0}, x); return 20 * math.log10(10 ** (x / 20) + 10 ** ((z + l.get('blend', 0)) / 20)) + mk
    else: y = x if d <= -kn / 2 else (x + (1 / r - 1) * (d + kn / 2) ** 2 / (2 * kn) if kn and d < kn / 2 else th + d / r)
    return y + mk

def line_text(l):
    k = l.get('kind', 'down'); s = f'threshold {g(l["threshold"])} dB'
    if k in ('down', 'up', 'expand', 'parallel'): s += f', ratio {"1:" + g(l["ratio"]) if k == "expand" else g(l["ratio"]) + ":1"}'
    if l.get('knee'): s += f', knee {g(l["knee"])} dB'
    if k == 'parallel': s += f', compressed copy at {g(l.get("blend", 0))} dB'
    if l.get('makeup'): s += f', output {l["makeup"]:+g} dB'
    return {'down': 'compression', 'up': 'upward compression', 'expand': 'expansion', 'clip': 'clipping', 'limit': 'limiting', 'parallel': 'parallel compression'}[k] + ', ' + s

def level(c):
    lo = c.get('from', -60); hi = 0 if all(through(l, 0) <= .5 for l in c['lines']) else 12
    px = lambda v: X0 + (v - lo) / -lo * (X1 - X0); py = lambda v: Y1 - (max(min(v, hi), lo) - lo) / (hi - lo) * (Y1 - Y0); st = 12 if lo <= -48 else 6
    body = f'<path class="ref" d="M{px(lo):.1f} {py(lo):.1f}L{px(0):.1f} {py(0):.1f}"/>' + ''.join(poly([(px(x), py(y)) for x, y in ((lo - lo * i / 240, through(l, lo - lo * i / 240)) for i in range(241)) if y >= lo], i) for i, l in enumerate(c['lines']))
    t = [v for v in range(-96, 13, st) if lo <= v]
    return frame([(px(v), g(v)) for v in t if v <= 0], [(py(v), g(v), v == 0) for v in t if v <= hi], 'level in, dB', 'level out, dB', c['name'], body) + key([l['name'] for l in c['lines']], [line_text(l) for l in c['lines']]) + '<p class="key">The thin straight line is no processing.</p>'

def time(c):
    ps = [p for l in c['lines'] for p in l['points']]; a, b = min(p[0] for p in ps), max(p[0] for p in ps); vs = [p[1] for p in ps]
    lo, hi = c.get('low', min(vs)), c.get('high', max(max(vs), 0)); lo = lo if lo < hi else hi - 1
    px = lambda v: X0 + (v - a) / (b - a) * (X1 - X0); py = lambda v: Y0 + (hi - v) / (hi - lo) * (Y1 - Y0)
    nice = lambda span: next(m * 10 ** k for k in range(-2, 6) for m in (1, 2, 5) if span / (m * 10 ** k) <= 8)
    sx, sy = nice(b - a), nice((hi - lo) * 1.4)
    body = ''.join(poly([(px(x), py(y)) for x, y in l['points']], i) for i, l in enumerate(c['lines']))
    return frame([(px(k * sx), g(round(k * sx, 6))) for k in range(math.ceil(a / sx), math.floor(b / sx + 1e-9) + 1)], [(py(k * sy), g(round(k * sy, 6)), k == 0) for k in range(math.ceil(lo / sy), math.floor(hi / sy + 1e-9) + 1)], c.get('x', 'ms'), c.get('y', 'dB'), c['name'], body) + key([l['name'] for l in c['lines']], [l.get('text', '') or f'{g(l["points"][0][1])} to {g(min(p[1] for p in l["points"]))} {c.get("y", "dB")}' for l in c['lines']])

def bands(c):
    n = len(c['rows']); h = 40 + 26 * n + 14; o = []
    for i, r in enumerate(c['rows']):
        y = Y0 + 26 * i + 5; o.append(f'<g><title>{e(r["name"])}: {hz(r["from"])} to {hz(r["to"])}</title><rect class="bar1" x="{fx(r["from"]):.1f}" y="{y}" width="{max(3, fx(r["to"]) - fx(r["from"])):.1f}" height="16" rx="3"/>')
        if r.get('core'): o.append(f'<rect class="bar2" x="{fx(r["core"][0]):.1f}" y="{y}" width="{max(3, fx(r["core"][1]) - fx(r["core"][0])):.1f}" height="16" rx="3"/>')
        w = len(r['name']) * 7.3 + 8; right = fx(r['to']) + 6
        x, an = (right, 'start') if right + w < X1 else (fx(r['from']) - 6, 'end') if fx(r['from']) - 6 - w > X0 else (fx(r['from']) + 6, 'start')
        o.append(f'<text class="{"in" if an == "start" and x < right - 1 else ""}" x="{x:.1f}" y="{y + 12.5}" text-anchor="{an}">{e(r["name"])}</text></g>')
    svg = frame([(fx(f), s) for f, s in FT], [], 'Hz', '', c['name'], ''.join(o), h + 26)
    head = '<table class="set"><thead><tr><th>What</th><th>From</th><th>To</th>' + ('<th>Main weight</th>' if any(r.get('core') for r in c['rows']) else '') + '<th>What it does</th></tr></thead><tbody>'
    return svg + '<div class="wide">' + head + ''.join(f'<tr><th scope="row">{e(r["name"])}</th><td>{hz(r["from"])}</td><td>{hz(r["to"])}</td>' + (f'<td>{hz(r["core"][0]) + " to " + hz(r["core"][1]) if r.get("core") else ""}</td>' if any(q.get('core') for q in c['rows']) else '') + f'<td>{c["t"](r.get("note", ""))}</td></tr>' for r in c['rows']) + '</tbody></table></div>'

def levels(c):
    lo = min(r['db'] for r in c['rows']); hi = max(0, max(r['db'] for r in c['rows'])); base = lo - max(3, (hi - lo) * .12)
    o = [f'<div class="lev" role="table" aria-label="{e(c["name"])}">']
    for r in c['rows']: o.append(f'<div role="row"><span role="rowheader">{e(r["name"])}</span><span role="cell" class="bw"><i style="width:{(r["db"] - base) / (hi - base) * 100:.1f}%"></i></span><b role="cell">{r["db"]:+g}</b><span role="cell" class="nt">{c["t"](r.get("note", ""))}</span></div>'.replace('>+0<', '>0<'))
    return ''.join(o) + f'</div><p class="key">Figures in {e(c.get("unit", "dB"))}.</p>'

def chain(c):
    return '<ol class="chain">' + ''.join(f'<li><b>{e(b["name"])}</b><span>{c["t"](b["set"])}</span>' + (f'<em>{c["t"](b["why"])}</em>' if b.get('why') else '') + '</li>' for b in c['blocks']) + '</ol>'

def table(c):
    return '<div class="wide"><table class="set"><thead><tr>' + ''.join(f'<th>{e(h)}</th>' for h in c['head']) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<th scope="row">{e(v)}</th>' if i == 0 else f'<td>{c["t"](v)}</td>' for i, v in enumerate(r)) + '</tr>' for r in c['rows']) + '</tbody></table></div>'

def field(c):
    """Stereo picture from above: left to right is panning, bottom to top is front to back."""
    px = lambda p: X0 + 20 + (p + 100) / 200 * (X1 - X0 - 40); py = lambda d: 342 - d / 100 * 306
    items = sorted(c['items'], key=lambda r: -r['depth']); half = [len(r['name']) * 4.1 + 3 for r in items]; cx = [min(max(px(r['pan']), h), 720 - h) for r, h in zip(items, half)]
    # names that would lie on each other move apart up and down; the table below keeps the exact depth
    ys = [py(r['depth']) for r in items]; home = ys[:]
    for _ in range(400):
        ys = [y + (q - y) * .02 for y, q in zip(ys, home)]; still = True
        for i in range(len(ys)):
            for j in range(i + 1, len(ys)):
                gap = 17 - (ys[j] - ys[i])
                if abs(cx[i] - cx[j]) < half[i] + half[j] and gap > .01: ys[i] -= gap / 2; ys[j] += gap / 2; still = False
        ys = [min(max(y, 30), 348) for y in ys]
        if still: break
    o = [f'<svg class="plot" viewBox="0 0 720 396" role="img" aria-label="{e(c["name"])}"><path class="gr" d="M{px(-100)} 20V356M{px(-50)} 20V356M{px(50)} 20V356M{px(100)} 20V356"/><path class="ax" d="M{px(0)} 20V356"/>']
    for p, s in ((-100, 'left'), (0, 'middle'), (100, 'right')): o.append(f'<text x="{px(p)}" y="376" text-anchor="{"start" if p < 0 else "end" if p else "middle"}">{s}</text>')
    o.append(f'<text class="dimt" x="8" y="346">front</text><text class="dimt" x="8" y="26">back</text>')
    for i, r in enumerate(items):
        w = max(9, r.get('width', 0) / 200 * (X1 - X0 - 40)); x, y = px(r['pan']), ys[i]
        o.append(f'<g><title>{e(r["name"])}</title><rect class="spot" x="{x - w:.1f}" y="{y - 9:.1f}" width="{2 * w:.1f}" height="18" rx="9"/><text class="sp" x="{cx[i]:.1f}" y="{y + 4:.1f}" text-anchor="middle">{e(r["name"])}</text></g>')
    o.append('</svg>')
    side = lambda v: 'middle' if not v else f'{abs(v)} % {"left" if v < 0 else "right"}'
    rows = ''.join(f'<tr><th scope="row">{e(r["name"])}</th><td>{side(r["pan"])}</td><td>{r.get("width", 0)} %</td><td>{r["depth"]} %</td><td>{c["t"](r.get("note", ""))}</td></tr>' for r in c['items'])
    return ''.join(o) + f'<div class="wide"><table class="set"><thead><tr><th>Part</th><th>Place</th><th>Width</th><th>Depth</th><th>How</th></tr></thead><tbody>{rows}</tbody></table></div>'

KINDS = {'eq': eq, 'level': level, 'time': time, 'bands': bands, 'levels': levels, 'chain': chain, 'table': table, 'field': field}

def faults(c):
    """What is missing or impossible in a chart, as a list of texts."""
    k, bad = c.get('kind'), []
    if k not in KINDS: return [f'kind {k} is unknown']
    need = {'eq': 'curves', 'level': 'lines', 'time': 'lines', 'bands': 'rows', 'levels': 'rows', 'chain': 'blocks', 'table': 'rows', 'field': 'items'}[k]
    if not c.get(need): return [f'{need} is missing']
    if k in ('eq', 'level', 'time') and len(c[need]) > 3: bad.append('more than 3 lines in one plot')
    if k == 'eq':
        for q in c['curves']:
            if not q.get('name') or not q.get('bands'): bad.append('a curve needs name and bands'); continue
            for b in q['bands']:
                if b.get('shape') not in SHAPES or not 10 <= b.get('hz', 0) <= 24000: bad.append(f'band {b}')
                elif b['shape'] in ('high-pass', 'low-pass') and b.get('slope', 12) not in (6, 12, 18, 24, 36, 48): bad.append(f'slope of {b}')
                elif b['shape'] in ('bell', 'low-shelf', 'high-shelf') and 'db' not in b: bad.append(f'no db in {b}')
    if k == 'level':
        for l in c['lines']:
            if not l.get('name') or 'threshold' not in l or l.get('kind', 'down') not in ('down', 'up', 'expand', 'clip', 'limit', 'parallel'): bad.append(f'line {l}')
            elif l.get('kind', 'down') in ('down', 'up', 'expand', 'parallel') and not l.get('ratio', 0) >= 1: bad.append(f'ratio of {l}')
    if k == 'time':
        for l in c['lines']:
            if not l.get('name') or len(l.get('points', [])) < 2 or any(p[0] > q[0] for p, q in zip(l['points'], l['points'][1:])): bad.append(f'points of {l.get("name")}')
    if k == 'bands' and any(not r.get('name') or not 0 < r.get('from', 0) < r.get('to', 0) for r in c['rows']): bad.append('a row needs name, from, to')
    if k == 'levels' and any(not r.get('name') or not isinstance(r.get('db'), (int, float)) for r in c['rows']): bad.append('a row needs name and db')
    if k == 'chain' and any(not b.get('name') or not b.get('set') for b in c['blocks']): bad.append('a block needs name and set')
    if k == 'table' and (not c.get('head') or any(len(r) != len(c['head']) for r in c['rows'])): bad.append('rows and head differ in length')
    if k == 'field' and any(not r.get('name') or not -100 <= r.get('pan', 999) <= 100 or not 0 <= r.get('depth', -1) <= 100 for r in c['items']): bad.append('an item needs name, pan, depth')
    return bad

def draw(c, t):
    return KINDS[c['kind']]({**c, 't': t})
