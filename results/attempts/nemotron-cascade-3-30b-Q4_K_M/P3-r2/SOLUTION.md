# Solution

## Status
done

## What was wrong / what was added
Root cause: `Invoice.totals()` used Python's built-in `round()`, which rounds to even (banker's rounding), so a tax of exactly 0.625 cents came out as 0.62 instead of the finance-specified half-up 0.63. It also used binary floats throughout, so half-cent ties could shift either way depending on representation. Fix: parse prices, percentages, line amounts, discount and tax with `decimal.Decimal` (exact decimal arithmetic straight from the order-form strings) and apply `ROUND_HALF_UP` quantization to the cent everywhere an amount is produced, so the half-up rule holds for any input, not just the failing case.

## Files changed
- `invoice.py` — replaced float arithmetic + `round()` with `Decimal` + `ROUND_HALF_UP` (line amounts are half-up rounded to the cent; subtotal is the sum of line amounts; discount and tax are half-up rounded per the docstring; total is subtotal - discount + tax). Docstring rules unchanged; public API unchanged.

## Tests run
- `python3 -m unittest discover -s tests -v` — 4 tests, all passed (including `test_tax_rounds_half_up`).
- Extra edge checks (half-up ties 0.625→0.63, 1.005→1.01, 1.875→1.88, discount tie 0.625→0.63, float-prone 0.10×3 subtotal 0.30, 3-decimal price 2.675→2.68, empty invoice): all passed.

## Assumptions
- Prices/percentages are decimal strings as documented; inputs are parsed exactly with `Decimal` (float inputs are converted via `str` to keep exactness).
- Amounts displayed on the invoice are rounded half-up to the cent, per the module docstring's rounding rule; 2-decimal order-form prices (the documented format) are unaffected since their exact amounts already land on whole cents.
