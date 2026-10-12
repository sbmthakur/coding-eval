# Solution

## Status
done

## What was wrong / what was added
Fixed invoice tax calculation to use half-up rounding (0.625 → 0.63) instead of Python's default banker's rounding, which was causing cent-level discrepancies in financial calculations.

## Files changed
- `invoice.py` - Implemented proper half-up rounding for financial calculations

## Tests run
- `python3 -m unittest discover -s tests` — passed

## Assumptions
- None