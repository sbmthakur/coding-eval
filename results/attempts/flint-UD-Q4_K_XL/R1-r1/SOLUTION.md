# Solution

## Status
done

## What was wrong / what was added
`rocm_core::disk_space::format_bytes` picked a unit by comparing the raw
(unrounded) value against 1024, but rendered with `{value:.1}`, which rounds to
one decimal. A byte count of 1,048,525 — just over 1 MiB — lands at 1023.95 KiB
raw, prints as "1024.0 KiB" after rounding, and is never promoted to the MiB
unit. Every size that crossed a unit boundary by less than half a tenth therefore
showed the full 1024 of the smaller unit instead of a whole unit of the next one.

The fix judges promotion on the rounded tenths (`(value * 10.0).round() >= 10_240.0`)
before stepping the unit up, so a size that rounds up to a full 1024 promotes to
the next unit, while one that still rounds below 1024 keeps its current unit.

## Files changed
- `crates/rocm-core/src/disk_space.rs` — fixed the promotion condition in
  `format_bytes` and replaced the scratch debug test with a regression test
  (`format_bytes_promotes_instead_of_printing_1024_of_the_smaller_unit`).

## Tests run
- `cargo test -p rocm-core --lib` — passed (575 tests, 0 failed).

## Assumptions
- None; the fix mirrors the already-correct local copies in the `rocm` app and the
  `rocm-dash-tui` crate, which use the same rounded-tenths comparison.
