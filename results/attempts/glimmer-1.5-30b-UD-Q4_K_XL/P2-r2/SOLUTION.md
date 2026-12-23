# Solution

## Status
done

## What was wrong / what was added
`logsum.py` had no machine-readable output. Added a `--json` flag that prints a single JSON object (and nothing else) built from the same `summarise()` result as the text report, so `--min-level` filtering and malformed handling are identical. `levels` always includes all four levels in `LEVELS` order (0 when absent), `span` is `null` when there are no entries after filtering, and `top_services` uses `Counter.most_common(--top)`, preserving the text report's ordering and tie-breaking. Text output is unchanged when `--json` is not given.

## Files changed
- `logsum.py` — added `json` import, `render_json()` helper, `--json` argparse flag, and JSON printing branch in `main()`.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (3 existing text-output tests)
- Manual CLI checks with `python3 logsum.py --json tests/sample.log`, `--min-level WARN --top 1`, `--top 0`/`--top 2`, empty/all-malformed/filtered-all stdin, and stdin input — all produced valid single-object JSON matching the expected shape and values; text output verified unchanged.

## Assumptions
- None. The example's `top_services` list is taken as an illustration limited by `--top` (default `--top 5` on the sample therefore also includes `search`, exactly as the text report does).
