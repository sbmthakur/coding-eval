# Solution

## Status
done

## What was wrong / what was added
`format_bytes` in `crates/rocm-core/src/disk_space.rs` promoted units on raw
`value >= 1024.0`, but `format!("{:.1}")` rounds 1023.95 and up to "1024.0", so
1_048_525 bytes printed as "1024.0 KiB" instead of "1.0 MiB". The fix promotes
only when the scaled value is >= 1023.95 (`ROUNDS_UP_TO_NEXT_UNIT`, mirroring the
already-correct `format_bytes` / `format_bytes_for_user` in
`apps/rocm/src/main.rs` and `promoted_mib_unit` in
`crates/rocm-dash-tui/src/ui/format.rs`, which use the same rounded-tenths rule).
Bytes < 1024 keep the unchanged `"{bytes} B"` output. Boundary assertions were
added to `format_bytes_scales_units`: 1_048_524 -> "1023.9 KiB", 1_048_525 ->
"1.0 MiB", 1_073_741_823 -> "1.0 GiB", 1_099_511_627_776 -> "1.0 TiB".

## Files changed
- `crates/rocm-core/src/disk_space.rs` — fixed `format_bytes` promotion rule
  (1023.95 threshold) and added the four boundary assertions to
  `format_bytes_scales_units`. No other formatter changed; the rocm-dash-tui
  duplicate already used the correct rule.

## Tests run
- `cargo test -p rocm-core --lib` — 574 passed, 0 failed (includes the updated
  `format_bytes_scales_units` and
  `insufficient_space_message_reports_required_available_and_shortfall`).
- `cargo test -p rocm-core --lib format_bytes_scales_units` — passed.
- `cargo test -p rocm-core --lib insufficient_space_message` — passed.

## Assumptions
- Output text for values < 1024 stays "{bytes} B" (unchanged from the old code,
  distinct from the apps copy which prints "N bytes").
- Promotion caps at TiB, matching the five-entry UNITS table.
