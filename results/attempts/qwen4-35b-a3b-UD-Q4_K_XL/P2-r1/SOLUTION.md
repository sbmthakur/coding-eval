# Solution

## Status
done

## What was wrong / what was added
Added a `--json` flag to `logsum.py` so the summary can be consumed by other
tools. With `--json` the script prints exactly one JSON object (and nothing
else) with the keys `entries`, `span`, `levels`, `top_services`, and
`malformed`. `levels` always contains all four levels (0 for ones that did not
occur), `span` is `null` when there are no entries, and `top_services` uses the
same ordering as the text report and is limited by `--top`. `--min-level` and
`--top` apply exactly as they do to the text output because both render paths
share the same `summarise()` result and `Counter.most_common(top)` call. Without
`--json`, the text output is unchanged.

## Files changed
- `logsum.py` — added `import json`, a new `render_json(summary, top)` function,
  a `--json` command-line flag, and a branch in `main()` that prints the JSON
  object when the flag is set (otherwise the original text path runs unchanged).
- `tests/test_logsum.py` — added a `JsonOutputTest` class covering the full
  summary, levels always present, empty input (null span), `--min-level`/`--top`,
  and that no non-JSON text leaks into the output. Added `import json`.

## Tests run
- `python3 -m unittest discover -s tests` — passed (8 tests, OK)
- Manual byte-comparison of text output (original vs. modified script) across
  several `--min-level`/`--top` combinations — identical (MATCH on all).

## Assumptions
- The prompt's example shows `top_services` with only two entries, but that is
  illustrative of the shape. With the default `--top 5` the sample log yields
  three services, so the full-summary test expects all three; the list is
  limited by `--top` exactly as the text report is.
- "Print one JSON object and nothing else" is satisfied by `print(json.dumps(...))`,
  i.e. a single JSON object followed by a trailing newline (mirroring how the
  text path also ends with a newline); the object parses cleanly on its own.
