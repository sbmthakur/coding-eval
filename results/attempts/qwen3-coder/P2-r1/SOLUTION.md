# Solution

## Status
done

## What was wrong / what was added
Added a `--json` flag to logsum.py that outputs structured JSON instead of text format while maintaining the existing text output behavior, with proper formatting as specified in the requirements.

## Files changed
- `logsum.py` - Added --json flag and JSON output functionality

## Tests run
- `python3 -m unittest discover -s tests` — passed

## Assumptions
- None