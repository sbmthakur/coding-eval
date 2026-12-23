# Solution

## Status
done

## What was wrong / what was added
`format_bytes` promoted units only when the raw value reached 1024, so values such as 1_048_525 bytes (1023.950… KiB) stayed in KiB and `{:.1}` rounded the printed value to "1024.0 KiB". The loop now promotes while the value as printed — `(value * 10.0).round()` — would reach 1024.0, so such values move to the next unit ("1.0 MiB") while values that still round to 1023.9 (e.g. 1_048_524 bytes) stay put. The guard on the largest unit is unchanged, so TiB values are not promoted beyond it. Added a boundary test covering the KiB→MiB, MiB→GiB and GiB→TiB thresholds on both sides.

## Files changed
- crates/rocm-core/src/disk_space.rs — fixed the promotion condition in `format_bytes` and added `format_bytes_promotes_a_value_that_rounds_up_to_a_full_unit`

## Tests run
- `cargo test -p rocm-core --lib` — passed (575 passed, 0 failed)
- `cargo test -p rocm-core --lib format_bytes` — passed (2 passed)

## Assumptions
- none
