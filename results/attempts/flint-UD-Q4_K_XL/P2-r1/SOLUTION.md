# Solution

## Status
done

## What was wrong / what was added
The task was to add a `--json` flag to `logsum.py` so other tools can consume the
summary as a single JSON object. `logsum.py` only had a text renderer
(`render_text`) and no JSON support.

Added a `render_json(summary, top)` function that builds the required object
(`entries`, `span`, `levels`, `top_services`, `malformed`) and wired a new
`--json` argparse flag to it. Without the flag, the existing text output is
printed unchanged.

## Files changed
- `/work/logsum.py` — added `json` import, `render_json()`, and the `--json` flag.

## Tests run
- `python3 -m unittest discover -s tests` — passed (3 tests).

## Assumptions
- JSON is emitted as a single line via `json.dumps` and parsed with a standard
  JSON parser by consumers.
- `span` is `null` when there are no entries; otherwise both `first` and `last`
  are emitted as `%Y-%m-%dT%H:%M:%SZ` strings.
- `top_services` follows the same ordering as the text report (`most_common`,
  by count descending) and is limited by `--top`.
