# Solution

## Status
done

## What was wrong / what was added
`rocm storage remove-old-installs` can de-register a different runtime than the
one it showed the user. `build_prune_plan` (apps/rocm/src/storage.rs) picks a
manifest by exact `runtime_key`, but the removal re-resolves that key through
`select_runtime_manifest` (apps/rocm/src/main.rs), which matched keys with
`eq_ignore_ascii_case` and took the first hit from a newest-first list. Since
`runtimes adopt --runtime-key` stores keys verbatim (generated keys are
lowercase), two registry keys can differ only in letter case — and the adopted
one (always newest) won, so the wrong runtime got de-registered.

`select_runtime_manifest` now resolves in this order:
1. an exact `runtime_key` match always wins;
2. otherwise a case-insensitive `runtime_key` match, used only when exactly one
   record matches;
3. if several keys match case-insensitively, it errors with a message saying the
   keys "differ only in letter case" and listing every matching `runtime_key`;
4. otherwise the existing case-insensitive `runtime_id` fallback is unchanged
   (single match resolves; none reports "installed runtime not found"; several
   reports the original "matches multiple installed runtimes" error).

Two unit tests were added covering: exact match winning over case variants,
the case-ambiguity error listing both keys, single case-insensitive key matches
still resolving, the `runtime_id` fallback still working, and a single
case-insensitive key match outranking the `runtime_id` fallback.

## Files changed
- apps/rocm/src/main.rs — `select_runtime_manifest` rewritten with the
  exact-key-first / single-case-insensitive-key / case-ambiguity-error /
  unchanged `runtime_id` fallback order; added tests
  `select_runtime_manifest_refuses_keys_that_differ_only_in_letter_case` and
  `select_runtime_manifest_keeps_single_key_and_runtime_id_fallbacks`.

## Tests run
- `cargo test -p rocm --bin rocm` — passed (970 passed, 0 failed, 1 ignored)
- `cargo test -p rocm --bin rocm select_runtime_manifest` — passed (2 passed)
- `cargo test -p rocm` — passed (all test targets: 970+1+3+1 passed, 0 failed)
- `cargo build -p rocm --bin rocm` — clean, no warnings

## Assumptions
- The case-ambiguity error takes precedence over the `runtime_id` fallback:
  when several keys match case-insensitively, the command errors instead of
  trying to resolve via `runtime_id`. This matches the task's wording ("If
  several keys match case-insensitively, return an error...").
- The new error message reuses the existing `runtime_keys_text` helper to list
  the matching keys, and reads: "runtime selector `<selector>` matches multiple
  installed runtimes whose keys differ only in letter case: <keys>; activate one
  by its exact runtime_key".
