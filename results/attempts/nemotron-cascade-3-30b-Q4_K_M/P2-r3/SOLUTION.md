# Solution

## Status
done

## What was wrong / what was added
Added a `--json` flag to `logsum.py`. With `--json`, the tool prints a single
JSON object (and nothing else) with the shape `{"entries", "span", "levels",
"top_services", "malformed"}` so other tools can consume the summary. The
existing text report is untouched: with `--json` the new `render_json()` builds
the object from the same `summarise()` result used by the text report, so
`--min-level` (filtering + entries/span/services counting) and `--top` (order
and limit via `Counter.most_common`) apply identically to both output modes.
`levels` always contains all four levels (0 when absent); `span` is `null`
when there are no entries.

## Files changed
- `logsum.py` — added `render_json()` and the `--json` flag (purely additive;
  `render_text()` and its call site unchanged).

## Tests run
- `python3 -m unittest discover -s tests -v` — 3 tests, all passed.
- Manually verified `logsum.py tests/sample.log --json` output matches the
  required shape exactly, plus edge cases: empty stdin and only-malformed input
  (`span: null`, all level counts 0), `--top 0`, `--top 2`, and
  `--min-level WARN --top 1` (entries/span/services filtered, `malformed`
  still counted) — each consistent with the text report.
