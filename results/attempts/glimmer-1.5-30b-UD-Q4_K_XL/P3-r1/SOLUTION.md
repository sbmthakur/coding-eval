# Solution

## Status
done

## What was wrong / what was added
Two compounding causes: prices and percentages were parsed with `float()` (so exact half-cent values such as 0.625 could be stored just below the threshold in binary), and `round(..., 2)` uses banker's rounding (half-even), turning 0.625 into 0.62 instead of 0.63. The fix parses all prices/percentages as `decimal.Decimal` (via `str()` so float inputs keep their decimal face value) and quantizes only the discount and tax — in that order, tax on the subtotal minus the already-rounded discount — to the cent with `ROUND_HALF_UP`. Line amounts and the subtotal remain exact Decimal sums/products, and the total is subtotal − discount + tax.

## Files changed
- `invoice.py` — Decimal-based money math with half-up cent rounding for discount and tax; tests unchanged.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests, including `test_tax_rounds_half_up`)
- Manual ad-hoc checks via `python3 - <<'PY'` (not a repo test) — passed: discount half-up (10.00 at 6.25% → 0.63), tax on rounded discount, float traps (2.50 at 21% → 0.53; 1.15 at 10% → 0.12), 19.99 at 8.25% → 1.65, ten 0.10 lines, empty/zero invoices, and int/float inputs.

## Assumptions
- Inputs arrive as strings (per the docstring); int/float inputs are also accepted by converting through `str()` first.
- Only discount and tax are rounded to the cent, as the docstring specifies; line amounts and the subtotal are exact (they are exact cents when prices are given to the cent).
