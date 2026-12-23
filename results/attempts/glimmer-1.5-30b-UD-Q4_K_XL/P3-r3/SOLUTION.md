# Solution

## Status
done

## What was wrong / what was added
The invoice used binary floats and Python's built-in `round()`, which rounds half-to-even (and float values such as `1.005`/`2.675` are stored slightly below their decimal value), so exact half-cent amounts such as `10.00 * 6.25% = 0.625` came out as `0.62` instead of half-up `0.63`. All money maths now uses `decimal.Decimal` parsed from the original string inputs (never via float), and discount and tax are quantized to the cent with `ROUND_HALF_UP`, with tax computed on the subtotal minus the already-rounded discount. Public attributes and `totals()` still return floats derived from the exact Decimal results, and `render()` formats Decimal values half-up to the cent.

## Files changed
- `invoice.py` — Replaced float/`round()` arithmetic with `Decimal` and `ROUND_HALF_UP` quantization for line amounts, subtotal, discount, tax and total, and made `render()` format Decimal amounts half-up.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests, including `test_tax_rounds_half_up`).
- Ad-hoc checks (inline script, not a file) covering half-even ties (`0.125` → `0.13`), binary-float traps (`1.005` → `1.01`, `2.675` → `2.68`), discount-then-tax, empty invoices, numeric/`Decimal` inputs, and a brute-force comparison against an independent Decimal calculation for every cent subtotal from 0.01 to 200.00 at several discount/tax rates — all matched.

## Assumptions
- None. Amounts to be correct to the cent for all inputs, including non-cent inputs, are handled by quantizing displayed amounts half-up; `totals()` preserves the original float return types.
