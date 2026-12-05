# Solution

## Status
done

## What was wrong / what was added
`rocm_core::disk_space::format_bytes` chose its unit by comparing the *raw*
value (`value >= 1024.0`) before dividing, but prints with `{:.1}`, which
rounds to the nearest tenth. Any size whose value in the smaller unit lands in
[1023.95, 1024) — e.g. 1_048_525 bytes = 1023.9501… KiB — was kept in the
smaller unit and rendered as "1024.0 KiB" instead of being promoted to "1.0
MiB". The loop now promotes while the value *as printed* would reach 1024,
i.e. `(value * 10.0).round() >= 10_240.0`, matching the pattern already used
by `format_bytes_for_user` in `apps/rocm/src/main.rs` and `promoted_mib_unit`
in `rocm-dash-tui`. Values that still round below 1024.0 of the smaller unit
are not promoted (1_048_524 bytes stays "1023.9 KiB"); the top unit (TiB) has
nothing to promote to and keeps "1024.0 TiB". Below the first unit bytes print
whole, so the B→KiB comparison stays exact. Added a boundary unit test and a
proptest (with the boundary-visiting generator `main.rs`'s tests already
reference) asserting both edges: below the top unit the printed mantissa never
reaches 1024.0, and a promoted size would have printed 1024.0 or more in the
smaller unit.

## Files changed
- `crates/rocm-core/src/disk_space.rs` — fixed `format_bytes` to promote based
  on the rounded-tenths value; extended its doc comment; added
  `format_bytes_promotes_a_value_that_rounds_up_to_a_full_unit`,
  `BYTE_UNITS`, `byte_count_strategy`, and the
  `format_bytes_renders_a_size_in_its_own_unit` proptest.

## Tests run
- `cargo test -p rocm-core --lib` — passed (576 passed, 0 failed)
- `cargo test -p rocm-core --lib disk_space` — passed (22 passed, 0 failed),
  confirming the three `format_bytes` tests run, including the proptest.

## Assumptions
- The top unit (TiB) keeps printing "1024.0 TiB" for sizes ≥ 1024 TiB, since
  there is no larger unit — consistent with the existing top-unit behaviour
  tested for `format_bytes_for_user` ("1024.0 GB").
- The promotion threshold is the rounded-tenths comparison used by the other
  two formatters in the repo (`(value * 10.0).round() >= 10_240.0`), which
  reproduces the task's boundary examples exactly (1_048_524 → "1023.9 KiB",
  1_048_525 → "1.0 MiB").
