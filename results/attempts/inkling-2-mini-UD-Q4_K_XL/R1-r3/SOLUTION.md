# Solution

## Status
done

## What was wrong / what was added
`rocm_core::disk_space::format_bytes` promoted a value to a larger unit only
while the *raw* value was >= 1024 of the current unit. Because `{:.1}` rounds,
a value just below a boundary (e.g. 1_048_525 bytes = 1023.9502… KiB) could
arrive at formatting as "1024.0 KiB" — a size shown in a unit it had outgrown.
It now promotes while the value *as printed* would reach 1024.0, comparing the
rounded tenths (`(value * 10.0).round() >= 10_240.0`), the same comparison the
other byte formatters in this repo use. This fixes every boundary (B→KiB,
KiB→MiB, MiB→GiB, GiB→TiB). A value that still rounds to less than 1024 of the
smaller unit (e.g. 1_048_524 bytes = 1023.9 KiB) is deliberately not promoted.

## Files changed
- crates/rocm-core/src/disk_space.rs — `format_bytes` now promotes on the
  rounded tenths instead of the raw value, with an explanatory comment; added
  a boundary test (`format_bytes_steps_up_instead_of_printing_1024_of_the_smaller_unit`)
  covering the KiB→MiB, MiB→GiB and GiB→TiB edges.

## Tests run
- `cargo test -p rocm-core --lib` — passed (575 passed, 0 failed)
- `cargo test -p rocm-core --lib format_bytes` — passed (2 passed, 0 failed)

## Assumptions
- The top unit (TiB) caps promotion: a value that rounds to 1024.0 of TiB is
  left in TiB, matching the repo's other formatters (e.g. `format_bytes_for_user`
  leaves "1024.0 GB" in GB).
