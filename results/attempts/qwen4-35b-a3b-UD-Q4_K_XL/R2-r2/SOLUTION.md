# Solution

## Status
done

## What was wrong / what was added
`select_runtime_manifest` resolved a runtime selector by taking the first
`runtime_key` that matched case-insensitively, from a registry list sorted
newest-first. Since `runtime_key` is stored verbatim (`runtimes adopt
--runtime-key` keeps what the user typed, while generated keys are lowercase),
two registry keys can differ only in letter case; a selector such as
`Adopted-x` then silently resolved to the *newest* twin instead of erroring,
so operations like `runtimes uninstall` / activation (re-resolved by
`prune`) could act on a different runtime than the one named.

The fix makes resolution order explicit: an exact `runtime_key` match always
wins; otherwise a case-insensitive key match is used only when exactly one
record matches; a selector matching several keys ignoring case now bails with
an error stating the keys "differ only in letter case" and listing the
matching keys, telling the user to pass the exact `runtime_key`. The
`runtime_id` fallback (including its existing "matches multiple installed
runtimes" / "installed runtime not found" messages) is unchanged.

Four tests were added: exact key beats a newer case twin; an ambiguous
case-only selector is refused with both keys listed; a lone case-insensitive
key match still resolves; and an end-to-end uninstall with case-twin keys
refuses the ambiguous selector and, given the exact key, removes only that
runtime's registry entry and install root. Verified the three bug-catching
tests fail against the old implementation.

## Files changed
- `apps/rocm/src/main.rs` — rewrote `select_runtime_manifest` resolution
  (exact key first, single case-insensitive match, new "differ only in letter
  case" error listing matching keys; `runtime_id` fallback untouched) and
  added four unit tests after `runtime_activation_rejects_ambiguous_runtime_id`.

## Tests run
- `cargo test --offline -p rocm --bin rocm` — passed (972 passed; 0 failed; 1 ignored)
- `cargo test --offline -p rocm --bin rocm -- case_twin case_only runtime_selection` — passed (7 passed; 0 failed)
- Temporary revert check: with the old case-insensitive-first logic restored, the three new bug-catching tests fail as expected (`test result: FAILED. 3 failed`), confirming they guard the fix; fix then restored and full suite re-run green.

## Assumptions
- Only `select_runtime_manifest` was in scope; `runtime_manifest_for_selector`
  (main.rs:4975) has a similar case-insensitive-first pattern but was left
  untouched as the task names only the former.
- Any set of multiple case-insensitive `runtime_key` matches necessarily
  consists of keys differing only in case (all equal the selector ignoring
  case), so the new "differ only in letter case" error replaces the old
  multiple-key-match error on the key path; the legacy
  "matches multiple installed runtimes; activate one by runtime_key: …"
  message remains only on the `runtime_id` fallback path, where existing
  tests assert it.
- `cargo test` needs `--offline` in this environment (no network); the task's
  command `cargo test -p rocm --bin rocm` works with that flag added.
