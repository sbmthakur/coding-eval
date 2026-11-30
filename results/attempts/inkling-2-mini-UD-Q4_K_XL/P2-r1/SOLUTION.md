# Solution

## Status
done

## What was wrong / what was added
`logsum.py` had no machine-readable output. Added a `--json` flag (`action="store_true"`) that, when set, prints a single JSON object (nothing else) built by a new `render_json()` function using the same `summarise()` results and `most_common(top)` ordering as the text report, so `--min-level` and `--top` apply identically. It emits `entries` (sum of counted levels), `span` (`{"first", "last"}` in `%Y-%m-%dT%H:%M:%SZ` form, or `null` when there are no entries), `levels` with all four levels always present (0 when absent), `top_services` as `[{"service", "count"}]`, and `malformed`. Without `--json` the text output is unchanged (verified by the existing tests).

## Files changed
- `logsum.py` — added `import json`, `render_json()`, `--json` flag, and dispatch in `main()` between JSON and text output.
- `tests/test_logsum.py` — added `JsonOutputTest` (full summary, `--min-level`/`--top`, and empty-log span-null case); moved the `unittest.main()` guard to the end of the file.

## Tests run
- `python3 -m unittest discover -s tests` — passed (6 tests)

## Assumptions
- The JSON object is pretty-printed with 2-space indent; `json.loads` compatibility is what matters, not byte-for-byte formatting against the example.
- Malformed lines are counted before `--min-level` filtering, exactly as in the text output.
