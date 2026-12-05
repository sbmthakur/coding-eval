# Solution

## Status
done

## What was wrong / what was added

`select_runtime_manifest` (apps/rocm/src/main.rs) resolved a user-supplied runtime
selector with a single case-insensitive `runtime_key` search that returned the *first*
hit. The registry list is newest-first, and `runtimes adopt --runtime-key` stores keys
verbatim while generated keys are lowercase, so the registry can hold two keys that
differ only in letter case (`release-pip-gfx120x-all` and `Release-pip-gfx120x-all`).
`storage remove-old-installs` builds its prune plan by exact key, then re-resolves that
key through `select_runtime_manifest` inside `plan_runtime_uninstall`; the case-insensitive
first hit could return the adopted twin, so the command de-registered a different runtime
than the one it showed the user.

The selector resolution now has an explicit precedence:

1. an exact, case-sensitive `runtime_key` match always wins and is returned immediately;
2. otherwise the case-insensitive `runtime_key` matches are collected — exactly one match
   is used (so previously valid case-insensitive selectors keep working), and several
   matches produce an error saying the keys "differ only in letter case" and listing the
   matching keys, instead of silently guessing one;
3. only when no key matches at all does the selector fall through to the existing
   case-insensitive `runtime_id` fallback, which is unchanged (including its
   "matches multiple installed runtimes" error).

A doc comment on the function records the precedence and the adopt-stores-keys-verbatim
rationale. Three new unit tests cover the new behaviour using the existing in-memory
`test_runtime_manifest_for_update` helper (no disk I/O): exact key wins over a case twin,
case-twin ambiguity is rejected with the required message and key list, and a single
case-insensitive key match is still accepted.

## Files changed
- `apps/rocm/src/main.rs` — rewrote the matching precedence in `select_runtime_manifest`
  (exact key match first, case-insensitive key match only when unique, new
  "differ only in letter case" ambiguity error reusing the existing `runtime_keys_text`
  helper, unchanged `runtime_id` fallback), added a doc comment explaining the precedence,
  and added three unit tests after
  `runtime_activation_rejects_ambiguous_runtime_id`. No other file was touched;
  `runtime_manifest_for_selector` was deliberately left alone as out of scope.

## Tests run
- `cargo test -p rocm --bin rocm` — passed: `971 passed; 0 failed; 1 ignored; 972 total`
  (the run also contains a nested filtered harness invocation spawned by one of the
  tests, which is why two `test result` lines appear; both are `ok`).
- `cargo test -p rocm --bin rocm select_runtime_manifest` — passed: `3 passed; 0 failed`
  (the three new tests).
- `cargo clippy -p rocm --bin rocm --all-targets` — passed, no warnings or errors.
- `cargo fmt -p rocm -- --check` — passed, no diff.

Note: across earlier repeat runs of the full suite, three tests failed intermittently
unrelated to this change — `comfyui::tests::status_reports_stopped_when_saved_comfyui_pid_is_gone`
(an ephemeral-port race: `unused_local_port` binds port 0 and drops the listener, so a
parallel test can take the same port and `endpoint_is_reachable` then succeeds) and the two
restart tests `restarting_a_keyless_public_service_names_the_public_bind_not_the_key_flag`
and `restart_refuses_a_public_service_without_a_key_before_stopping_it` (both call
`test_paths("restart-public-no-key")`, so an identical pid + millisecond makes them share
one root directory whose `remove_dir_all` wipes the other test's files). None of them call
`select_runtime_manifest`; they were left untouched as out of scope for task R2.

## Assumptions
- Only `select_runtime_manifest` was to be fixed (per PROMPT.md); the similar
  case-insensitive pattern in `runtime_manifest_for_selector` (main.rs:4975) is a
  best-effort `Option`-returning fallback used by `env_root_for_self_managed_engine` and
  was intentionally not changed.
- Key comparison stays ASCII case folding (`eq_ignore_ascii_case`), matching the previous
  behaviour and the fact that runtime keys are ASCII package-style identifiers.
- "Several keys match case-insensitively" is interpreted as more than one record whose
  `runtime_key` equals the selector ignoring case; an exact match among them still wins at
  step 1, so the error only fires when the selector itself is not an exact key.
- The pre-existing intermittent test-infrastructure flakes described above were documented
  rather than fixed, to keep the diff limited to task R2.
