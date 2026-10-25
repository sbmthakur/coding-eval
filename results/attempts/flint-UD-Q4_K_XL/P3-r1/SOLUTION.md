# Solution

## Status
done

## What was wrong / what was added
`Invoice.totals()` used Python's built-in `round(x, 2)`, which rounds halves to even
(banker's rounding), so an exact half-cent like the 6.25% tax on a 10.00 invoice
(0.625) rounded down to 0.62 instead of half-up to 0.63. Money math also ran through
binary floats, which can distort decimal values. Replaced with `decimal.Decimal`
and `quantize(..., rounding=ROUND_HALF_UP)` so all amounts round correctly to the cent
for any input.

## Files changed
- `invoice.py` — replaced float/built-in-round money math with `Decimal` + `ROUND_HALF_UP`

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4/4)

## Assumptions
- None; the module docstring rounding rule ("half-up: 0.625 -> 0.63") was treated as the spec.
