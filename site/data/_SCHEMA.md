# One page = one file `site/data/<slug>.json`

```json
{
 "slug": "parallel-compression", "title": "Parallel compression", "section": "dynamics",
 "summary": "One or two sentences: what it is and what it does in a mix.",
 "choose": "When this is the right tool. When it is not, and what to take instead.",
 "why": "Why it works, in the signal and on the ear.",
 "steps": ["One act each, in order, with values, so that someone new can do it from this page alone, in any program."],
 "charts": [{"kind": "eq", "name": "Curve on the return", "basis": "estimate", "text": "One or two sentences on how to read it.", "curves": [{"name": "Return", "bands": [{"shape": "bell", "hz": 300, "db": -3, "q": 1}]}]}],
 "settings": [
  {"name": "Blend", "sweet": "-10 to -6 dB under the dry", "range": "-20 to 0 dB", "below": "nothing to hear", "above": "the copy takes over", "moves": "lower on full groups", "basis": "several"}
 ],
 "right": ["How to tell that it is right: something to hear, or to read on a meter."],
 "faults": [{"hear": "what is wrong", "cause": "", "fix": ""}],
 "variants": [{"name": "", "change": "another way to do it, with values, and when it wins"}],
 "notes": ["Anything else learned that fits no field above."],
 "refs": [{"name": "Title, publisher, date", "url": "https://...", "read": "31 Dec 2026"}],
 "related": ["group-compression"],
 "terms": ["New York compression", "upward compression"]
}
```

`charts` (0 to 5 a page) are calculated from their numbers. Each has `kind`, `name`, `basis`, `text`, and:
- `eq`: `curves` (1 to 3), each `name` and `bands`: `shape` high-pass or low-pass (`hz`, `slope` 6, 12, 18, 24, 36 or 48 dB an octave), bell (`hz`, `db`, `q`), low-shelf or high-shelf (`hz`, `db`), notch or band-pass (`hz`, `q`).
- `level`: input against output. `lines` (1 to 3): `name`, `kind` down, up, expand, clip, limit or parallel, `threshold` in dB, `ratio` (8 means 8:1; for expand 1:8), `knee`, `makeup`; parallel also `blend` (dB of the compressed copy). Optional `from` (lowest level shown, default -60).
- `time`: `lines` (1 to 3): `name`, `points` [[ms, dB], ...] in rising time, optional `text`. Optional `x` and `y` name other units.
- `bands`: `rows` of `name`, `from`, `to` in Hz, optional `core` [low, high] for the main weight, `note`.
- `levels`: `rows` of `name`, `db`, `note`, loudest first, and `unit`, which says what 0 means and how it is measured, e.g. "dB peak, kick = 0".
- `chain`: `blocks` in signal order: `name`, `set` (settings with values), `why`.
- `field`: the stereo picture from above. `items` of `name`, `pan` (-100 left to 100 right), `width` (0 to 100 % of the picture), `depth` (0 front to 100 back), `note` (how it is done).
- `table`: `head` and `rows`.
Every page under `styles` has at least a `levels` and a `field` chart, normally a `chain` too.

`basis` (for the sweet spot, or for a whole chart):
- `several` = taught in more than one tutorial or engineer's article we gathered; `once` = in one.
- `published` = stated by a standard, a service, a manual or a study; the page's `refs` name it.
- `worked` = follows from arithmetic or physics (delay from tempo, comb notches, sums of levels).
- `measured` = measured on our own test audio.
- `estimate` = our own judgement. Never raise a basis: a value worked out by taste is `estimate`, also when the technique is taught.
The furthest ends are our estimate unless a text says otherwise.

- `sweet` = what we expect to be acceptable without further thought. `range` = the furthest usable low and high. Units always: Hz, dB, ms, ratio, percent of what, LUFS, degrees. `below` / `above` = what one hears past each end. `moves` = what shifts the range (tempo, style, source, density), or "".
- Levels: `dBFS` is the peak meter, `dBTP` true peak, `LUFS` loudness; "gain reduction" is what the compressor's meter shows. Say which one is meant.
- For any program. No product, preset, artist, track, channel or video names, no credit line, no quotes. Standards and services are named where the fact is theirs. Don't claim that we invented or listened to something.
- The only outside links stand in `refs`. A slug written in a text becomes a link; links to the sister guides are not written in texts: name the subject ("the mastering guide covers this").
- Slugs, sections and the list of pages stand in `_map.json`. `related` may only name slugs from there.
