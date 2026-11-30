# Solution

## Status
done

## What was wrong / what was added
`select_runtime_manifest` (apps/rocm/src/main.rs) resolved a selector to a runtime record by the first case-insensitive `runtime_key` hit in a newest-first manifest list. Because `runtimes adopt --runtime-key` stores keys verbatim while generated keys are lowercase, two registry keys can differ only in letter case; the adopted twin (always newest) won even when the caller named the original exactly — e.g. `storage remove-old-installs` picked a manifest by exact `runtime_key`, then re-resolved that key through `select_runtime_manifest` and uninstalled the wrong twin. The function now: (1) lets an exact `runtime_key` match win unconditionally, (2) falls back to a case-insensitive key match only when exactly one record matches, and (3) errors when several keys match case-insensitively, naming the case collision ("differ only in letter case") and listing the matching keys. The `runtime_id` fallback is unchanged.

## Files changed
- apps/rocm/src/main.rs — rewrote the `runtime_key` resolution in `select_runtime_manifest`; added four unit tests (exact-match-wins, unambiguous case-insensitive match, ambiguous case collision error, `runtime_id` fallback) in the existing test module.

## Tests run
- `cargo test -p rocm --bin rocm` — passed (972 passed, 0 failed, 1 ignored; includes the 4 new tests).

## Assumptions
- Only the selector function and its tests were changed; `build_prune_plan` was left as-is (it already picks by exact `runtime_key`, which now reliably wins on re-resolution).
- The ambiguity error is raised before the `runtime_id` fallback, per the task's ordering of the new rules.
