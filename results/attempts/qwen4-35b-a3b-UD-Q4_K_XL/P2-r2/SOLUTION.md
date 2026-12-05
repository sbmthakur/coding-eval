# Solution

## Status
done

## What was wrong / what was added
Added a `--json` flag to `logsum.py`. When set, the script prints exactly one
JSON object (and nothing else) via a new `render_json()` function:
`entries` (total counted lines), `span` (`first`/`last` timestamps in
`%Y-%m-%dT%H:%M:%SZ` format, or `null` when there are no entries), `levels`
(always all four levels with 0 for ones that didn't occur), `top_services`
(list of `{"service", "count"}` objects, ordered identically to the text
report via `Counter.most_common` and limited by `--top`), and `malformed`.
`--min-level` and `--top` apply exactly as they do to the text output because
both paths consume the same `summarise()` result. The text output is
untouched when `--json` is not given. Added tests covering the full JSON
summary, `--min-level`/`--top` interaction, and empty input (null span, zero
levels).

## Files changed
- `logsum.py` — added `import json`, a `render_json(summary, top)` builder,
  the `--json` CLI flag, and branching in `main()` to print JSON or text.
- `tests/test_logsum.py` — added `JsonOutputTest` with tests for the full
  summary, `--min-level`/`--top`, and empty input.

## Tests run
- `python3 -m unittest discover -s tests` — passed (6 tests, OK)

## Assumptions
- JSON is printed as a single-line object (`json.dumps` + `print`); the
  example in the task shows the object's shape, not required whitespace.
- Timestamps are serialised with the same `%Y-%m-%dT%H:%M:%SZ` format used by
  the text report.
- `malformed` in JSON counts the same way as in `summarise()` (all unparseable
  non-blank/non-comment lines, regardless of `--min-level`), matching the
  text report's behaviour.
