# Solution

## Status
done

## What was wrong / what was added
Root cause: `Invoice.totals()` used Python's built-in `round()`, which rounds
half-to-even (banker's rounding). On the spec's half-up rule, 0.625 must become
0.63, but `round(0.625, 2)` yields 0.62, so tax came out a cent short. The fix
rewrites all money arithmetic in `decimal.Decimal` (exact for the string prices
from the order form) and replaces every cent rounding with `ROUND_HALF_UP`
(0.625 -> 0.63). Subtotal, discount, tax and total are each rounded half-up to
the cent, with tax computed on (subtotal - discount) after the discount is
rounded. `totals()` still returns floats, `Line.amount` still returns a float, so
the public surface is unchanged. Rounding drift from binary floats is gone for
any input.

## Files changed
- `invoice.py` — Decimal-based half-up cent arithmetic in `Line`/`Invoice`
  (added `_round_half_up`/`_money` helpers; `amount` is a half-up cent value).

## Tests run
- `python3 -m unittest discover -s tests -v` — 4 tests, all passed
  (`test_tax_rounds_half_up` now passes: Tax 0.63, Total 10.63).
- Edge cases checked separately via `/tmp/opencode/check_invoice.py`:
  0.10 @ 5% tax -> 0.01 (was 0.00 banker's), 0.15 @ 10% discount -> -0.02,
  1.005 -> 1.01, 0.10+0.20 subtotal exact, empty invoice -> 0.00.

## Assumptions
- "Rounded to the cent, half-up" applies to every monetary amount (line amounts,
  subtotal, discount, tax, total); each line amount is a cent value and the
  subtotal is the half-up sum of those cent values, then discount is the
  half-up percent of that subtotal and tax the half-up percent of
  (subtotal - discount). Percentages/prices are parsed from their input strings
  exactly via Decimal, per the module docstring's string input note.
