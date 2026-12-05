# Solution

## Status
done

## What was wrong / what was added
The root cause is that `invoice.py` did all money math in binary `float` and rounded with the built-in `round()`. Both violate the module docstring's spec:

1. `round()` uses banker's rounding (halves to even), so an exact tie like `0.625` rounded to `0.62` instead of the spec-mandated half-up `0.63` — this is the failing test (`10.00` @ 6.25% tax came out a cent short).
2. Binary floats cannot represent most decimal cents exactly at all (e.g. `2.675` is stored as `2.67499...`, so `round(2.675, 2)` gives `2.67` instead of the half-up `2.68`), so the error was not limited to the one value in the test.

The fix does all arithmetic in `decimal.Decimal`: prices and percentages are parsed exactly from their string form (`Decimal(str(x))`, which also handles numeric input via its shortest decimal representation), line amounts and the subtotal are exact, and discount/tax are rounded to the cent with `ROUND_HALF_UP`, which is the spec's "0.625 -> 0.63" rule. `render()` is unchanged (it formats `Decimal` values the same way). Verified against an independent exact-rational (`Fraction`) half-up ground truth: all 4 unit tests pass, plus a 3,000-invoice randomized sweep of prices/quantities/percentages (including tie-producing values) with zero numeric mismatches, and classic tie cases (0.625 -> 0.63, 2.675 -> 2.68, 1.005 -> 1.01, 0.025 -> 0.03) now round correctly.

## Files changed
- `invoice.py` — parse `unit_price`, `discount_pct`, `tax_pct` as `Decimal` instead of `float`; compute subtotal/amounts exactly in `Decimal`; replace `round(x, 2)` with a `_round_half_up` helper that quantizes to the cent with `ROUND_HALF_UP`. Docstring/spec and `render()` untouched.

## Tests run
- `python3 -m unittest discover -s tests` — passed (4 tests, including the previously failing `test_tax_rounds_half_up`)
- Ad-hoc verification scripts (exact `Fraction` ground truth): 11 hand-picked edge-case invoices and a 3,000-invoice randomized fuzz — all discount/tax/total values and rendered cent strings matched; 3 renders showed `-0.00` instead of `0.00` only for absurd `discount_pct > 100%` inputs (negative zero), which is pre-existing behavior of the old float code, numerically equal, and out of scope.

## Assumptions
- "Half-up" for the cent rule means halves away from zero (the spec's only example is positive); `decimal.ROUND_HALF_UP` implements this.
- `totals()`/`Line.amount` now return `Decimal` instead of `float`. The spec says amounts must be right to the cent for any input, which binary floats cannot guarantee; `Decimal` is exact at cent precision and `render()` output is unchanged.
- The subtotal itself is not rounded (the spec only mandates rounding for discount and tax); with string prices of cent precision and integer quantities it is already exact.
