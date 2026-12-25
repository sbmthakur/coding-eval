# Solution

## Status
done

## What was wrong / what was added
Root cause: `Invoice.totals()` used Python's built-in `round()` on `float` values. `round()` uses banker's rounding (round-half-to-even), but the module docstring spec requires half-up rounding (0.625 -> 0.63), so e.g. a 6.25% tax on 10.00 (0.625) came out as 0.62, a cent short. Float arithmetic also adds binary-representation error (e.g. 0.1+0.2 style sums). Fixed in `invoice.py` by computing all money with `decimal.Decimal` parsed from the string inputs (exact arithmetic) and rounding to the cent with `ROUND_HALF_UP` via a new `money()` helper; `render()` formats every displayed amount through the same half-up cent rounding so line/subtotal/total displays agree with the spec for any input.

## Files changed
- `invoice.py` — switched `Line.unit_price` and `Invoice`'s `discount_pct`/`tax_pct` to `Decimal`, added `money()` (`quantize` with `ROUND_HALF_UP`), applied it to discount/tax rounding, and used it when rendering all monetary lines.

## Tests run
- `python3 -m unittest discover -s tests -v` — 4 tests, all passed (including `test_tax_rounds_half_up`).
- Edge checks: discount half-up (0.625 -> 0.63), tax boundary 0.005 -> 0.01, exact sum 0.10 x 3 = 0.30, float trap 0.2675 -> 0.27, 3-decimal line amount renders 0.13 half-up; 500 randomized invoices matched an exact `Fraction`-based half-up reference.

## Assumptions
- Inputs are non-negative money strings/quantities as produced by the order form; `money()` assumes non-negative magnitudes (quantize works the same for negatives anyway). `totals()` returns `Decimal` values (exact), while `render()` shows them half-up rounded to the cent.