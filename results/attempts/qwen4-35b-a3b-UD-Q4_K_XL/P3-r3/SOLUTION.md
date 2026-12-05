# Solution

## Status
done

## What was wrong / what was added
The invoice maths was done in binary floats and rounded with the built-in `round()`.
Both are wrong for money and together they lost a cent:

1. `round()` breaks ties to **even** (banker's rounding), so the spec's own example
   `10.00` at `6.25%` (= `0.625` exactly) came out as `0.62` instead of `0.63`.
2. Parsing prices/percentages with `float()` corrupts decimal values (e.g.
   `4.35` becomes `4.3499999999999996...`), so a product can land just *below* a
   half-cent boundary and round down a cent even when the true value is a tie
   (e.g. `0.15` at `50%` = `0.075`, but `0.15*50/100` is `0.0749...` as a float,
   giving `0.07` instead of `0.08`).

The fix makes money `Decimal` end to end and every rounding step `ROUND_HALF_UP`:
inputs are parsed with `Decimal(str(value))` (exact for the documented string
prices, and it recovers the typed digits for float/int inputs), percentages are
divided by 100 with `scaleb(-2)` (an exact decimal shift, not a float division),
and all arithmetic runs in a 60-digit context so intermediates are never rounded
early. `render()` formats each amount half-up to the cent via a small `_fmt`
helper, because formatting a `Decimal` directly would fall back to the context's
half-even rounding. A sub-cent negative amount that would print as `-0.00` is
normalised to `0.00`.

## Files changed
- `invoice.py` — rewrote the money path to use `Decimal` with `ROUND_HALF_UP`
  throughout: `_as_decimal` (exact input parsing), `_round_half_up` (cent
  rounding + `-0.00` guard), `_percent_of` (exact percent-of via `scaleb(-2)`),
  `_fmt` (half-up display formatting), and an `_exact` 60-digit decimal context.
  `Line.unit_price`, `Invoice.discount_pct`/`tax_pct`, `Line.amount`,
  `Invoice.totals()` and `Invoice.render()` all use it. Column widths in
  `render()` are unchanged.
- `tests/test_invoice_rounding.py` — new regression tests (the existing
  `tests/test_invoice.py` is untouched): half-up ties for tax and discount, the
  float-error case, exact line amounts/subtotal, `Decimal` cent amounts from
  `totals()`, an empty invoice, the `-0.00` guard, and float-vs-string input
  agreement.

## Tests run
- `python3 -m unittest discover -s tests` — passed (12 tests: the 4 original in
  `tests/test_invoice.py` plus 8 new ones in `tests/test_invoice_rounding.py`).
- Independent brute-force verifier (outside the repo, `/tmp/opencode/verify.py`):
  compared `invoice.py` against a `fractions.Fraction`-based exact reference over
  29,376 price/quantity/percentage combinations (single-line, multi-line and
  rendered-string checks) plus float-input cases — 0 mismatches.

## Assumptions
- `totals()` now returns `Decimal` values instead of `float`. This is the correct
  representation for money; the repository's own tests only inspect the rendered
  strings, and nothing else in the repo consumes the module, so the change is safe.
- Per the spec, only **discount** and **tax** are "rounded to the cent";
  **subtotal** and **total** are the exact sum / `subtotal - discount + tax`. For
  the documented 2-decimal order-form prices these are always whole cents anyway.
  For an out-of-spec sub-cent unit price (e.g. `"1.005"`), `totals()` returns the
  exact value while `render()` still displays half-up to the cent; the rendered
  page stays internally consistent (subtotal − discount + tax = total) because
  discount and tax are whole cents.
- Inputs are accepted as `str`/`int`/`float`/`Decimal`; floats are converted via
  `Decimal(str(value))` so the digits the user typed are preserved rather than the
  binary-float approximation.
