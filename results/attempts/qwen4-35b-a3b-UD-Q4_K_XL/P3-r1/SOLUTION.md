# Solution

## Status
done

## What was wrong / what was added
`Invoice.totals()` computed money with binary floats and Python's built-in
`round()`. Two bugs compounded: (1) `round()` uses banker's rounding — ties go
to the even cent, so `round(0.625, 2)` gave `0.62` where the spec requires
half-up (`0.63`); (2) binary floats cannot represent most decimal fractions
exactly, so values like 8.25% of 10.00 (0.825) were stored as 0.824999… and
rounded down even before reaching `round()`. The fix parses prices and
percentages as exact `Decimal` values (from the order-form strings) and rounds
discount and tax to the cent with `ROUND_HALF_UP` via
`quantize(Decimal("0.01"))`. Subtotal and total remain exact sums per the
docstring spec. Verified against an independent exact-rational reference
implementation on 20,000 randomized invoices (0 mismatches) plus targeted
half-up/float-trap cases.

## Files changed
- `invoice.py` — replaced float parsing (`float(...)`) with exact `Decimal`
  parsing (`_to_decimal`); replaced `round(x, 2)` with `_round_cent`
  (`quantize` + `ROUND_HALF_UP`) for discount and tax; subtotal summed from
  `Decimal("0")`; docstring note added. `render()` unchanged (Decimal
  formats identically under `:.2f`).
- `SOLUTION.md` — this report.

## Tests run
- `python3 -m unittest discover -s tests` — passed (4 tests, including the
  previously failing `test_tax_rounds_half_up`)
- Ad-hoc cross-check script: 20,000 random invoices vs. an exact
  `Fraction`-based half-up reference — 0 mismatches; targeted cases
  (0.625→0.63, 8.25% of 10.00→0.83, 2.675→2.68, 0.05@10%→0.01, empty
  invoice, render formatting) — all correct

## Assumptions
- `Decimal(str(value))` is used so inputs that are ints/floats (instead of
  the documented strings) still convert via their shortest repr rather than
  the float's exact binary expansion.
- Only discount and tax are rounded, per the spec; subtotal and total are
  exact sums (they are exact to the cent whenever line amounts are, which
  holds for cent-precision unit prices and integer quantities).
