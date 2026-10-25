# Solution

## Status
done

## What was wrong / what was added
`rocm_core::disk_space::format_bytes` promoted to the next unit based on the
raw value (`value >= 1024.0`), but the value is printed with one decimal
place. A size like 1_048_525 bytes is 1023.9501… KiB — below 1024 raw, so it
stayed in KiB — yet `{:.1}` rounds it to "1024.0 KiB", a value in a unit it has
outgrown. The loop condition now compares the value as printed: it promotes
while `(value * 10.0).round() >= 10_240.0`, i.e. while the rounded tenths
would read 1024.0 of the current unit. Values that still round to less than
1024 of the smaller unit (e.g. 1_048_524 bytes → "1023.9 KiB") are not
promoted. This mirrors the already-correct `format_bytes_for_user` in
apps/rocm/src/main.rs.

## Files changed
- crates/rocm-core/src/disk_space.rs — changed the unit-promotion loop in
  `format_bytes` to compare the rounded-to-tenths value against 1024.0; added
  a boundary test (`format_bytes_steps_up_instead_of_printing_1024_of_the_smaller_unit`)
  covering KiB→MiB, MiB→GiB and GiB→TiB edges.

## Tests run
- `cargo test -p rocm-core --lib` — passed (575 passed; 0 failed)
- `cargo test -p rocm-core --lib format_bytes` — passed (2 passed)

## Assumptions
- none
