# Solution

## Status
done

## What was wrong / what was added
Added a `--json` flag to `logsum.py`. With `--json`, the tool prints a single JSON object (and nothing else) with keys `entries`, `span` (`{"first": ..., "last": ...}`, or `null` when there are no entries), `levels` (all four levels, `0` for missing ones), `top_services` (`[{"service": ..., "count": ...}]` in the same order and with the same `--top` limit as the text report), and `malformed`. `--min-level` and `--top` are applied exactly as they are to the text output (shared `summarise`/`most_common(top)` code path). Without `--json`, the text output is unchanged.

## Files changed
- `logsum.py` — added `render_json()`, a `--json` argument, and a branch in `main()`; text rendering untouched

## Tests run
- `python3 -m unittest discover -s tests` — passed (3 tests)
- Manual checks: `--json` on the sample log (valid JSON, correct keys/order/values), `--min-level WARN --top 1 --json` (entries/span/levels/top_services all reflect the filters), empty input and all-filtered input (`span: null`, all-zero `levels`, `malformed: 0`), `--top 2` limit, and text output byte-identical to before

## Assumptions
- The example in the task is illustrative; actual values come from the log, and `top_services` follows the same `most_common(top)` ordering as the text report.
- JSON is pretty-printed with 2-space indentation; key order follows the example (`entries`, `span`, `levels`, `top_services`, `malformed`).
