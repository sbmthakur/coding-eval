# Solution

## Status
done

## What was wrong / what was added
Root cause: `invoice.py` did all arithmetic in binary `float` and used Python's built-in `round()`. `round()` does banker's rounding (round-half-even), so e.g. 10.00 x 6.25% = 0.625 rounds to 0.62 instead of the spec's half-up 0.63. Floats also carry binary representation error (e.g. 0.855-style values can land just under the midpoint), so some invoices came out a cent short. Fixed by doing every calculation with `decimal.Decimal` parsed from the input strings, and rounding discount/tax to the cent with `quantize(Decimal("0.01"), ROUND_HALF_UP)`. Line amounts, subtotal and total remain exact decimals per the spec; no other behavior changed.

## Files changed
- `invoice.py` — replaced float arithmetic with Decimal; added `round_cents()` helper using ROUND_HALF_UP; discount and tax quantized at the cent.

## Tests run
- `python3 -m unittest discover -s tests` — passed (4 tests, OK)

## Assumptions
- Only the discount and tax amounts are rounded to the cent, as the docstring specifies; line amounts, subtotal and total are computed exactly (line price x quantity, sum of lines, subtotal - discount + tax).
