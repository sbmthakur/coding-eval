# Solution

## Status
done

## What was wrong / what was added
`format_bytes` promoted units only when the raw value reached 1024, but `{:.1}` formatting rounds values from 1023.95 upward to "1024.0", so e.g. 1_048_525 bytes printed as "1024.0 KiB" instead of "1.0 MiB" at every boundary. The promotion loop now compares the value as printed — `(value * 10.0).round() >= 10_240.0` — so values that round to 1024.0 step up while values that still round below it (e.g. 1_048_524 bytes = "1023.9 KiB") stay in the smaller unit. Added a boundary test covering KiB→MiB, MiB→GiB, and GiB→TiB, including the largest-unit case where promotion stops at TiB.

## Files changed
- crates/rocm-core/src/disk_space.rs — rounded-tenths promotion condition in `format_bytes` and a new boundary regression test.

## Tests run
- `cargo test -p rocm-core --lib` — passed (575 passed; 0 failed)
- `cargo test -p rocm-core --lib format_bytes` — passed (2 passed; 0 failed)

## Assumptions
- none
