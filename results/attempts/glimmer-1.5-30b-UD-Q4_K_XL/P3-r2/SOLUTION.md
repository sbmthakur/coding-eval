# Solution

## Status
done

## What was wrong / what was added
Prices and percentages were converted to binary `float` and discount/tax were rounded with Python's built-in `round()`, which uses banker's rounding (round-half-to-even) — so 0.625 became 0.62 instead of the half-up 0.63. Binary floats also misrepresent exact decimals (e.g. 53.50 at 5% is stored just below 2.675, rounding to 2.67). The fix does all money arithmetic with `Decimal` (converted via `str()` so float inputs keep their decimal meaning) and quantizes to the cent with `ROUND_HALF_UP` for the subtotal, discount, tax, total, and every rendered amount, following the module docstring order (discount before tax).

## Files changed
- `invoice.py` — replaced `float`/`round()` with `Decimal` arithmetic and half-up cent rounding (`_to_decimal`, `_round_to_cent`); `totals()` and `render()` now use it.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests, including `test_tax_rounds_half_up`).
- Manual spot-checks via `python3` REPL script — passed for float-trap cases: 53.50 at 5% tax → 2.68, 10.00 at 6.25% discount → 0.63, 100.00 with 10% discount and 6.25% tax → tax 5.63, and multi-line 8.25% tax.

## Assumptions
- Inputs may arrive as strings (per docstring) but `_to_decimal` also handles ints, floats and `Decimal`s correctly.
- `totals()` and `Line.amount` now return `Decimal` values quantized to cents rather than floats; rendered output is unchanged in format.
- Subtotal is rounded half-up to the cent before discount/tax are computed, so all downstream amounts are cent-exact; this is identical to the unrounded subtotal for normal cent-denominated prices.
