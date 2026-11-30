# Solution

## Status
done

## What was wrong / what was added
`logsum.py` had only a text renderer. Added a `--json` flag (argparse `store_true`) that
prints one JSON object and nothing else, built by a new `render_json()` function:
`entries` (total of the four levels), `span` (`{"first", "last"}` in `%Y-%m-%dT%H:%M:%SZ`,
or `null` when no entries), `levels` (all four levels always present, 0 for
unoccurring ones), `top_services` (same `most_common(--top)` ordering as the text
report), and `malformed` (count of unparseable lines). It reuses the existing
`summarise()` output, so `--min-level` and `--top` behave exactly as for text.
Without `--json` the text rendering path is unchanged.

## Files changed
- `logsum.py` — added `import json`, `render_json()`, `--json` CLI flag, and the branch in `main()`.
- `tests/test_logsum.py` — added `JsonOutputTest` with three tests (full summary, min-level/top, empty input with null span).

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (6 tests)

## Assumptions
- `top_services` ties are ordered the same way the text report orders them (same `Counter.most_common` call); JSON output is pretty-printed with indent 2 but is a single JSON object.
- `malformed` is unaffected by `--min-level`, matching the text output.
