# Solution

## Status
done

## What was wrong / what was added
`format_bytes` only promoted to the next unit when the raw value was `>= 1024.0`, but it prints with `{:.1}`, so values from 1023.95 of a unit upward (e.g. 1_048_525 bytes = 1023.95… KiB) were rendered as "1024.0 KiB" instead of "1.0 MiB". The promotion condition now compares the rounded tenths — `(value * 10.0).round() >= 10_240.0` — at every unit boundary, so a size is promoted exactly when it would print as 1024.0 of the smaller unit, and values that still round to 1023.9 (e.g. 1_048_524 bytes) stay in the smaller unit. TiB remains the top unit.

## Files changed
- `crates/rocm-core/src/disk_space.rs` — fixed the promotion condition in `format_bytes` to use rounded tenths and added a boundary test covering KiB→MiB, MiB→GiB, and GiB→TiB (last input staying at 1023.9 and first input promoting to 1.0 of the next unit).

## Tests run
- `cargo test -p rocm-core --lib` — passed (575 passed; 0 failed)

## Assumptions
- TiB stays the largest unit, so values of 1024 TiB and above still print in TiB, matching the existing unit list.
