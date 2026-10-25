# Solution

## Status
done

## What was wrong / what was added
`totals()` used Python's built-in `round()` on `float` values. `round()` uses
banker's rounding (half-even), so `round(0.625, 2)` returns `0.62` instead of
the spec's half-up `0.63` — the cent-short tax. Floats also make arithmetic on
decimal prices inexact (e.g. `19.99 * 3 == 59.969999...`). Fixed by computing
all amounts with `decimal.Decimal` (prices/percentages parsed directly from the
strings they arrive as) and rounding to the cent with `quantize(Decimal("0.01"),
rounding=ROUND_HALF_UP)`, matching the module docstring spec for any input.

## Files changed
- `invoice.py` — `Line.unit_price` and `Invoice.discount_pct`/`tax_pct` are now
  `Decimal`; added `_to_cents()` helper using `ROUND_HALF_UP`; `totals()` sums
  with a `Decimal` start and quantizes discount and tax instead of using
  `round()`.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests, including
  `test_tax_rounds_half_up`)

## Assumptions
- none
