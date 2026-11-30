# Solution

## Status
done

## What was wrong / what was added
`rocm_core::disk_space::format_bytes` promoted a unit only when the raw value was `>= 1024.0`, but rendered with one decimal place. A value like `1_048_525` bytes becomes `1023.95… KiB`, which formats as `"1024.0 KiB"` — a unit the value has silently outgrown. The fix promotes a value whenever the one-decimal rendering would show `1024.0` in the current unit (checked via `format!("{value:.1}") == "1024.0"` alongside the raw `>= 1024.0` comparison). Values that still round to less than 1024 of the smaller unit (e.g. 1_048_524 bytes → `"1023.9 KiB"`) are left in place. This applies at every boundary (KiB→MiB, MiB→GiB, GiB→TiB). No PiB unit was added; values at the top unit stay in TiB as before.

## Files changed
- `crates/rocm-core/src/disk_space.rs` — `format_bytes` now promotes based on the rounded rendering, not just the raw threshold; added a regression test covering the KiB→MiB, MiB→GiB and GiB→TiB boundaries.

## Tests run
- `cargo test -p rocm-core --lib` — passed (575 passed, 0 failed)

## Assumptions
- The task covers only `rocm_core::disk_space::format_bytes`; the same defect exists in unrelated formatters (e.g. `apps/rocm/src/main.rs`), which were left untouched.
- Sizes beyond TiB are not handled (the unit table tops out at TiB, as before).
