# Solution

## Status
done

## What was wrong / what was added
`select_runtime_manifest` (apps/rocm/src/main.rs) resolved a `runtime_key`
selector with a case-insensitive `find()` that returned the first hit in the
newest-first list. When two registry keys differ only in letter case (e.g. an
adopted key stored verbatim against a generated lowercase one), the newest
case-twin could shadow the key the caller actually selected. This is the path
`build_prune_plan` relies on: it picks a manifest by exact `runtime_key`, then
removal re-resolves that key through `select_runtime_manifest`, so the wrong
runtime could be deregistered.

The function now:
1. Returns an exact `runtime_key` match first (always wins, order-independent).
2. Falls back to a case-insensitive key match only when exactly one record
   matches.
3. When several keys match case-insensitively, errors with a message stating
   the keys "differ only in letter case" and lists the matching keys.
4. Leaves the existing `runtime_id` fallback unchanged.

## Files changed
- apps/rocm/src/main.rs — rewrote the key-matching logic in `select_runtime_manifest`
  (exact match, then unique case-insensitive match, then a case-twin ambiguity
  error) and added the unit test
  `select_runtime_manifest_prefers_exact_key_and_flags_case_twin_ambiguity`.

## Tests run
- `cargo test -p rocm --bin rocm` — passed (969 passed; 0 failed; 1 ignored).
  Note: one unrelated test
  (`tests::restart_refuses_a_public_service_without_a_key_before_stopping_it`)
  failed once in a full-suite run with a managed-service file-not-found and
  passed both in isolation and on the re-run of the full suite; it is a
  pre-existing flaky/isolation artifact and is not touched by this change.

## Assumptions
- The ambiguity error wording must contain the phrase "differ only in letter
  case" and list the colliding `runtime_key`s; the exact surrounding wording
  ("...is ambiguous: installed runtime keys differ only in letter case;
  activate one by its exact runtime_key: <keys>") was chosen to match the
  existing error style in the function.
- "Case-insensitive" means ASCII case-insensitive, matching the existing
  `eq_ignore_ascii_case` comparisons already used for keys and ids.
