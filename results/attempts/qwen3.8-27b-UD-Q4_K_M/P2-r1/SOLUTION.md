# Solution

## Status
done

## What was wrong / what was added
Added a `--json` flag to `logsum.py` so the summary can be consumed by other tools.
With `--json`, the program prints a single JSON object and nothing else:
`entries` (total of counted levels), `span` (`{"first","last"}` as ISO-8601 UTC, or
`null` when there are no entries), `levels` (always all four levels, 0 for ones that
didn't occur), `top_services` (list of `{"service","count"}`, ordered and limited
exactly like the text report's `most_common(top)`), and `malformed`. `--min-level`
and `--top` apply to the JSON output exactly as they do to the text output. Without
`--json`, the text output is unchanged.

## Files changed
- `logsum.py` — added `import json`; added `render_json(summary, top)`; added the
  `--json` argparse flag; in `main`, print `json.dumps(render_json(...))` when
  `--json` is set, otherwise the existing text output.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (3 tests: text output,
  min-level/top, stdin)
- Manual: `python3 logsum.py tests/sample.log --json` (valid JSON, correct shape),
  `--json --min-level WARN --top 1`, and empty stdin (`span: null`, all-zero levels)

## Assumptions
- `top_services` mirrors the text report exactly, so with the default `--top 5` it
  includes every service (e.g. `search` with count 1) even though the example in the
  prompt only showed two. This follows the explicit rule "ordered like the text
  report and limited by `--top`".
- JSON is emitted as a single compact line via `json.dumps` (one JSON object,
  nothing else); key order matches the example.
