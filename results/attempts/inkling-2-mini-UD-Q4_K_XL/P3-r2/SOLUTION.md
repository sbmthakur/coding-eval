# Solution

## Status
done

## What was wrong / what was added
The invoice math used floats and Python's `round()`. Two failure modes: floating-point error (e.g. 10.00 * 6.25 / 100 lands slightly off from 0.625) and `round()`'s banker's rounding (round(0.625, 2) -> 0.62), both violating the spec's half-up-to-the-cent rule. Rewrote `invoice.py` to do all money math with `decimal.Decimal` (parsed directly from the input strings) and to round explicitly with `ROUND_HALF_UP` at each money step (discount, tax, and displayed line/subtotal/total amounts). Line amount, subtotal, discount, tax, and total are all exact Decimal arithmetic; the spec's rounding is applied where the spec requires it (discount and tax) and for display.

## Files changed
- `invoice.py` — replaced float-based math with `Decimal`-based math; added `round_cent()` helper (quantize to 0.01, half-up); `Line`/`Invoice` now store `Decimal` values; `render()` uses the same half-up rounding for display.

## Tests run
- `python3 -m unittest discover -s tests` — passed (4 tests OK)

## Assumptions
- Input strings are well-formed decimal amounts/percents (as documented in the module docstring); quantities are integers.
- Subtotal is the exact sum of line amounts (no extra rounding), per the spec; rounding to the cent is applied to the discount and tax per the spec and to values shown in the rendered summary.
