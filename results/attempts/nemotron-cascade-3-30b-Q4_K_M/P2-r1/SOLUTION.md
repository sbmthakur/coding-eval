# Solution

## Status
done

## What was wrong / what was added
`logsum.py` had only a human-readable text renderer. I added a `--json` flag that
prints one JSON object and nothing else, reusing the existing `summarise`
results so the JSON summary matches the text report exactly. Text output is
untouched (verified byte-for-byte by the existing tests).

## Files changed
- `logsum.py` — added `import json`, a `render_json(summary, top)` helper, a
  `--json` argparse flag, and a branch in `main` that prints the JSON object
  instead of the text report. New `render_json` emits: `entries` (same total
  the text report prints, i.e. entries passing `--min-level`), `span` with
  `first`/`last` formatted `YYYY-MM-DDTHH:MM:SSZ` and `null` when there are no
  counted entries, `levels` always containing all four levels (0 when absent),
  `top_services` as `[{"service": ..., "count": ...}]` ordered and limited by
  `--top` exactly like the text report, and `malformed`.

## Tests run
- `python3 -m unittest discover -s tests` — 3 tests, 3 passed (text output
  unchanged).
- Manual checks of `--json` with the sample log, `--min-level WARN --top 1`,
  `--top 0`, empty file/stdin with no entries, and a single entry via stdin;
  each result parsed with `json.loads`, `span` was `null` only when `entries`
  was 0, and stderr stayed empty.

## Assumptions
- `entries` mirrors the text report's `entries:` value (the count of entries
  that pass `--min-level`), not raw parseable lines.
- `span` is `null` exactly when no entry passed the `--min-level` filter, so
  it is `null` when `entries` is 0.
- JSON is emitted as a single line via `json.dumps` (whitespace is irrelevant
  to `json.loads`, which is how the output is consumed).
