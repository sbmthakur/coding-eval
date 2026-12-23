# Solution

## Status
done

## What was wrong / what was added
`select_runtime_manifest` matched `runtime_key` case-insensitively and returned the first hit from a newest-first list, so a selector that exactly matched an older key could resolve to a newer case-only twin. Fixed it to try an exact `runtime_key` match first, then accept a case-insensitive key match only when exactly one record matches, and otherwise bail with an error stating the keys "differ only in letter case" and listing the matching keys. The case-insensitive `runtime_id` fallback (including its existing ambiguous/not-found errors) is unchanged. Added four regression tests covering exact-over-twin, single case-insensitive match, ambiguous case twins, and the `runtime_id` fallback.

## Files changed
- `apps/rocm/src/main.rs` — rewrote the key-resolution stage of `select_runtime_manifest` and added tests for it
- `SOLUTION.md` — this report

## Tests run
- `cargo test -p rocm --bin rocm select_runtime_manifest` — passed (4 passed)
- `cargo test -p rocm --bin rocm` — passed (972 passed, 0 failed, 1 ignored)

## Assumptions
- An ambiguous case-insensitive key match is an error even if a `runtime_id` match would exist, since the task says to return an error in that case and to keep the `runtime_id` fallback for selectors with no key match.
- Case-insensitivity remains ASCII-only (`eq_ignore_ascii_case`), as in the surrounding code.
