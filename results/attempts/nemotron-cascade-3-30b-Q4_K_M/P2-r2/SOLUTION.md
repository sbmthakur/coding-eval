# Solution

## Status
done

## What was wrong / what was added
Added a `--json` flag to `logsum.py`. With it, the tool prints a single JSON object (and nothing else) instead of the text report. `levels` always contains all four levels (0 when absent or filtered out by `--min-level`), `span` is `null` when there are no entries, `top_services` uses the same `most_common(top)` call as the text report so ordering/limiting match exactly, and `--min-level`/`--top` apply to the JSON summary the same way they do to the text output. The text output path is untouched.

## Files changed
- `logsum.py` — added `import json`, a `render_json()` helper building the required shape, a `--json` argparse flag, and a branch in `main()` that prints the JSON instead of the text report.

## Tests run
- `python3 -m unittest discover -s tests -v` — 3 passed (existing text tests still pass, so text output is unchanged).
- Extra checks (all passing): JSON parses as exactly one object line with stderr empty; `--min-level WARN --top 1` yields entries 3, levels `{DEBUG:0,INFO:0,WARN:1,ERROR:2}`, top_services `[{"service":"billing","count":3}]`, span over filtered entries only; `--top 0` yields an empty top_services list; empty/malformed-only input yields `entries: 0`, `span: null`, all levels 0, malformed counted; default text output is byte-identical to the original expected string.

## Assumptions
- `entries` is the count of lines passing `--min-level` (sum of the level counts), matching the text report's `entries:` line.
- `span` covers only entries that pass `--min-level` (same timestamps the text `span:` line shows), and is `null` whenever no entries passed the threshold.
- `malformed` counts all malformed lines regardless of `--min-level`, matching the text report's `malformed lines:` count.
