# Solution

## Status
done

## What was wrong / what was added
`format_bytes` in `crates/rocm-core/src/disk_space.rs` decided which unit to
promote to using the raw value (`while value >= 1024.0`), but rendered the
result with `{:.1}`, which rounds to one decimal place. A size just under the
boundary therefore stayed in the smaller unit while still *displaying* as
1024.0 of it — e.g. 1_048_525 bytes is 1023.9501953125 KiB, so the old code
kept the KiB unit and printed "1024.0 KiB" instead of "1.0 MiB". The fix
promotes based on the figure the reader actually sees: the loop now runs while
the one-decimal-rounded value reaches 1024.0 (`(value * 10.0).round() >=
10240.0`), so values that would render as 1024.0 of the smaller unit move to
the next unit, while values that still round below 1024 of the smaller unit
stay put (1_048_524 bytes remains "1023.9 KiB"). This holds at every unit
boundary (KiB→MiB, MiB→GiB, GiB→TiB); since no integer byte count lands
exactly on the 1023.95 rounding threshold, the rounded-figure comparison
matches the rendered output exactly. Added regression tests for both sides of
each boundary.

## Files changed
- `crates/rocm-core/src/disk_space.rs` — changed the promotion condition in
  `format_bytes` from the raw-value check `value >= 1024.0` to the
  rounded-figure check `(value * 10.0).round() >= 10240.0`, with a comment
  explaining the rounding threshold; extended `format_bytes_scales_units` and
  added two new tests (`format_bytes_promotes_when_the_rendered_figure_reaches_the_next_unit`,
  `format_bytes_keeps_values_that_still_render_below_the_next_unit`) covering
  the KiB→MiB, MiB→GiB and GiB→TiB boundaries in both directions.

## Tests run
- `cargo test -p rocm-core --lib` — passed (576 passed; 0 failed)
- `cargo test -p rocm-core --lib format_bytes` — passed (3 passed; 0 failed)

## Assumptions
- Values at the top of the unit list are left capped at TiB (e.g. ~1024 TiB
  still prints "1024.0 TiB" rather than adding a PiB unit); the task scopes
  the fix to the existing boundaries KiB→MiB, MiB→GiB and GiB→TiB, and the
  unit list is unchanged.
- The `unit == 0` branch keeps printing whole bytes ("512 B"), as before; the
  rounding promotion applies identically at the B→KiB boundary (1024 bytes →
  "1.0 KiB", 1023 bytes → "1023 B").
