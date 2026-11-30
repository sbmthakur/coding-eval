# Solution

## Status
done

## What was wrong / what was added
The module computed money in binary floats and rounded with Python's built-in `round()`, which uses banker's rounding (round-half-even) and is also subject to float representation error. So e.g. tax on a 10.00 line at 6.25% produced 0.62 instead of the half-up 0.63. Fixed by doing all arithmetic in `decimal.Decimal` (parsed from the input strings) and rounding the discount and tax with `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`. Line amounts, subtotal and total remain exact (unrounded) `Decimal` values, matching the docstring: line amount = unit price x quantity, subtotal = sum of line amounts, total = subtotal - discount + tax.

## Files changed
- `invoice.py` — replaced float arithmetic with Decimal; discount/tax rounded half-up to the cent; render unchanged (Decimal formats with `.2f`).

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests OK)

## Assumptions
- Prices/quantities/percentages arrive as strings as the docstring states; floats are accepted too via `Decimal(str(...))`.
- The subtotal and total are not rounded to the cent — the spec only rounds the discount and tax, and total is derived from those.
