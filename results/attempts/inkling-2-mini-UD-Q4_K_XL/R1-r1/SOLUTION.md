# Solution

## Status
done

## What was wrong / what was added
`format_bytes` advanced the unit while the raw value was >= 1024 of the current
unit, but the displayed string is rounded to one decimal — so a value like
1023.95 KiB printed as "1024.0 KiB" instead of "1.0 MiB". The loop now promotes
to the next unit whenever the value as printed (rounded to one decimal, i.e.
`round(value * 10.0) >= 10_240.0`) would reach 1024.0, and stays in the smaller
unit otherwise (`1_048_524` bytes is still "1023.9 KiB"). This applies at every
boundary (KiB→MiB, MiB→GiB, GiB→TiB) and matches the rule already used by
`rocm-dash-tui`'s `promoted_mib_unit`. No PiB unit was added; sizes at the top
of the ladder are unchanged, as the task only asks for correct units.

## Files changed
- `crates/rocm-core/src/disk_space.rs` — `format_bytes` promotion rule + a new test `format_bytes_promotes_when_rounded_value_would_reach_1024` covering the KiB→MiB, MiB→GiB and GiB→TiB boundaries (just below / just above the promotion threshold).

## Tests run
- `cargo test -p rocm-core --lib` — passed (575 passed, 0 failed)

## Assumptions
- The promotion threshold is based on the printed value rounded to one decimal
  (round half away from zero), consistent with the task's example and with the
  `rocm-dash-tui` convention.
- The unit ladder (B, KiB, MiB, GiB, TiB) is unchanged; the task only asks for
  correct units at the existing boundaries.
