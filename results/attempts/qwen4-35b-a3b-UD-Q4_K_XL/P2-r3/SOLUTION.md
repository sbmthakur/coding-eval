# Solution

## Status
done

## What was wrong / what was added
Added a `--json` flag to `logsum.py` so the summary can be consumed by other
tools. With `--json` the program prints exactly one JSON object (and nothing
else) containing `entries`, `span`, `levels`, `top_services` and `malformed`,
matching the shape given in the task. `levels` always contains all four levels
(0 for ones that did not occur); `span` is `null` when there are no entries;
`top_services` is ordered exactly like the text report and limited by `--top`.
`--min-level` and `--top` behave identically to the text output because both
render paths read the same `summarise(...)` result and reuse the same
`most_common(top)` call. Without `--json` the text output is unchanged.

## Files changed
- `logsum.py` — added `import json`; added a `render_json(summary, top)`
  builder; added the `--json` flag to the argument parser; `main` now prints
  the JSON object when `--json` is set and otherwise the original text report.
- `tests/test_logsum.py` — added a `run_json` helper and a `JsonOutputTest`
  class covering the full summary, the four-always-present levels, null span on
  empty input, `--top` limiting/ordering, `--min-level` + `--top` together, and
  that exactly one JSON object is printed.

## Tests run
- `python3 -m unittest discover -s tests` — passed (10 tests, all OK).

## Assumptions
- The JSON is emitted with a single compact `json.dumps(...)` call (one line,
  default separators). The example in the task is hand-formatted to illustrate
  the *shape*, not exact bytes, so any valid JSON object is acceptable; the
  key order is kept as `entries, span, levels, top_services, malformed` to
  match the example.
- `top_services` reuses the text report's `Counter.most_common(top)` so ordering
  and tie-breaking are identical between the two outputs by construction.
