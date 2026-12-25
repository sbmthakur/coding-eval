# Solution

## Status
done

## What was wrong / what was added
`format_bytes` in `crates/rocm-core/src/disk_space.rs` promoted units based on the raw value (`value >= 1024.0`), so a size whose rounded-tenths print as a full 1024 of the current unit stayed in it: 1_048_525 bytes printed "1024.0 KiB" instead of "1.0 MiB" (same defect at MiB→GiB and GiB→TiB boundaries). Fixed by promoting only when the printed tenths reach 1024 of the current unit — `(value * 10.0).round() >= 10240.0` — matching the idiom already used by the sibling formatters (`format_bytes_for_user` in `apps/rocm/src/main.rs`, `promoted_mib_unit` in `crates/rocm-dash-tui/src/ui/format.rs`). Unit list, "B" whole-byte formatting (`{bytes} B`), and `.1` precision are unchanged; "B" still prints for values that never promote (e.g. 1023 → "1023 B"). Added boundary tests covering KiB/MiB/GiB/TiB promotion edges, including the last-below-boundary and last-at-boundary cases (1_048_524 → "1023.9 KiB", 1_048_525 → "1.0 MiB").

## Files changed
- `crates/rocm-core/src/disk_space.rs` — promotion condition in `format_bytes` (line ~289) plus new test `format_bytes_promotes_only_when_rounded_tenths_reach_next_unit`.

## Tests run
- `cargo test -p rocm-core --lib` — 575 passed, 0 failed.
- `cargo check -p rocm` — clean.
- `cargo test -p rocm --bin rocm format_bytes` — 3 passed, 0 failed (main.rs's own `format_bytes`/`format_bytes_for_user` tests, confirming the same tenths semantics).

## Assumptions
- The task's "promote while printed tenths ≥ 1024" rule applied to the smallest non-B unit (KiB) means values < 1024 bytes print as plain "N B", and promotion stops at TiB since u64::MAX < 1024 TiB — no top-unit issue beyond the loop guard `unit + 1 < UNITS.len()`.
- No test files were modified or deleted; the temporary scratch test file I created was removed.
