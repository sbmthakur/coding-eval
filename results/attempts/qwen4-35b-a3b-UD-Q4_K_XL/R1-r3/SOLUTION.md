# Solution

## Status
done

## What was wrong / what was added
`rocm_core::disk_space::format_bytes` chose the unit by dividing while the
raw value was `>= 1024.0`, but it then prints with `{:.1}`. A value like
1_048_525 bytes is 1023.950… KiB: the loop stopped (raw < 1024) yet the
rounded text read "1024.0 KiB" — a size shown in a unit it had outgrown.
The fix promotes to the next unit whenever the value *as printed* would
reach 1024, i.e. `while (value * 10.0).round() >= 10_240.0`, matching the
pattern the repo already uses in the two other formatters that had this same
defect (`format_bytes_for_user` in apps/rocm/src/main.rs and
`promoted_mib_unit` in rocm-dash-tui). 1_048_524 bytes still rounds to
1023.95 KiB exactly and stays "1023.9 KiB"; 1_048_525 bytes now prints
"1.0 MiB". The `unit == 0` branch still prints whole bytes. Added a
regression test covering every boundary (KiB→MiB, MiB→GiB, GiB→TiB, and the
top-unit ceiling).

## Files changed
- crates/rocm-core/src/disk_space.rs — restructured the promotion loop in
  `format_bytes` to compare rounded tenths instead of the raw value, and
  added the regression test
  `format_bytes_steps_up_instead_of_printing_1024_of_the_smaller_unit`.

## Tests run
- `cargo test -p rocm-core --lib` — passed (575 tests, 0 failed)
- `cargo test -p rocm-core --lib disk_space` — passed (21 tests, 0 failed),
  including the new boundary test

## Assumptions
- The top unit (TiB) may still print "1024.0 TiB" when a size exceeds the
  largest available unit, since there is no larger unit to promote to —
  consistent with the accepted behavior of the reference implementation in
  apps/rocm/src/main.rs, whose tests allow "1024.0 GB" at its ceiling.