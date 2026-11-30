# Solution

## Status
done

## What was wrong / what was added
`select_runtime_manifest` (apps/rocm/src/main.rs) resolved a selector by taking the first case-insensitive `runtime_key` hit from a newest-first list. `runtimes adopt --runtime-key` stores keys verbatim while generated keys are lowercase, so two registry keys can differ only in letter case; `build_prune_plan` picked a manifest by exact key, and the removal then re-resolved that exact key through this function — landing on the newer adopted twin instead of the planned record. The fix makes an exact `runtime_key` match win outright, permits a case-insensitive key match only when exactly one record matches, and otherwise (multiple case-insensitive matches) bails with an error stating the keys "differ only in letter case" and listing the matching keys. The `runtime_id` fallback is unchanged.

## Files changed
- apps/rocm/src/main.rs — rewrote `select_runtime_manifest` key resolution (exact match first; single case-insensitive match; error on multiple case twins; unchanged `runtime_id` fallback) and added four unit tests in the tests module covering: exact-match-over-newer-case-twin, unambiguous case-insensitive match, multiple-case-twin error message (contains "differ only in letter case" and lists both keys), and the `runtime_id` fallback.

## Tests run
- `cargo test -p rocm --bin rocm` — passed (972 passed, 0 failed, 1 ignored pre-existing)

## Assumptions
- The multiple-case-twin error is raised instead of falling back to `runtime_id` matching, since the selector clearly is meant to be a key.
- Matching keys in the error are listed in registry (newest-first) order, joined with ", ".
