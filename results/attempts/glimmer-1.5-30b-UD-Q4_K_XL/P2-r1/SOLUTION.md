# Solution

## Status
done

## What was wrong / what was added
`logsum.py` only had text output. Added a `--json` flag that prints a single JSON object built from the existing `summarise()` result, so `--min-level` filtering (including `span`, `levels`, and service counts) and `--top` ordering/limiting via `Counter.most_common()` match the text report exactly. `levels` always includes all four levels in order with 0 defaults, `span` is `null` when there are no entries, and `malformed` is reported as a count. Text output is unchanged.

## Files changed
- `logsum.py` — added `render_json()` and a `--json` argparse flag; `main()` prints JSON instead of text when the flag is set.
- `tests/test_logsum.py` — added `JsonOutputTest` covering the sample summary, all-four-levels/`span: null` on empty input, and `--min-level`/`--top` handling.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (6 tests)
- `python3 logsum.py tests/sample.log --json` — verified output matches the specified shape (with `--top 2`, `top_services` is exactly `billing: 4`, `auth: 2`)

## Assumptions
- A trailing newline after the single-line JSON object is acceptable ("one JSON object and nothing else" means no other output).
- The example in the task corresponds to `--top 2`; the default `--top 5` includes all services, as in the text report.
