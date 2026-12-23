# Solution

## Status
done

## What was wrong / what was added
`select_runtime_manifest` in `apps/rocm/src/main.rs` resolved `runtime_key` matches case-insensitively and returned the first hit from the newest-first manifest list, so a case twin (e.g. an adopted key stored verbatim) could win over the exact key shown by `build_prune_plan`. It now checks for an exact `runtime_key` match first, accepts a case-insensitive key match only when exactly one record matches, and otherwise errors with a message stating the keys "differ only in letter case" and listing the matching keys. The existing `runtime_id` fallback is unchanged. Added unit tests covering exact-wins-over-case-twin, unique case-insensitive match, ambiguous case-insensitive match, and the `runtime_id` fallback.

## Files changed
- `apps/rocm/src/main.rs` — fixed `select_runtime_manifest` key resolution and added four regression tests.

## Tests run
- `cargo test -p rocm --bin rocm` — passed (972 passed, 0 failed, 1 ignored)
- `cargo test -p rocm --bin rocm select_runtime_manifest` — passed (4 passed)

## Assumptions
- none
