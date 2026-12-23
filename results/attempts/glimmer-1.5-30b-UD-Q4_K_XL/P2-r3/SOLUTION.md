# Solution

## Status
done

## What was wrong / what was added
`logsum.py` only printed a text report. Added a `--json` flag that prints a single JSON object built from the existing `summarise()` result, so `--min-level` filtering, span calculation, and service ordering (via `Counter.most_common`) behave exactly as in the text output. The JSON always includes all four levels (defaulting to 0), uses `null` for `span` when there are no entries, and limits `top_services` by `--top`. Without `--json`, output is unchanged.

## Files changed
- `logsum.py` — added `json` import, `render_json()` helper, and `--json` CLI flag dispatching to it instead of `render_text()`.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (3 tests)
- `python3 logsum.py tests/sample.log --json` — manually verified against the example shape; also checked `--min-level WARN --top 1`, empty input, filtered-out-only input, `--top 0`, and unchanged text output.

## Assumptions
- `entries` counts entries after `--min-level` filtering, matching the text report's `entries:` line.
