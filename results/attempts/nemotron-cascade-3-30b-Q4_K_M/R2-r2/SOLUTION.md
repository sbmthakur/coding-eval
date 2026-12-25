# Solution

## Status
done

## What was wrong / what was added
`select_runtime_manifest` in `apps/rocm/src/main.rs` resolved selectors case-insensitively with a first-hit `find`, so when two registry keys differed only in letter case (and stored keys are otherwise verbatim), a removal lookup could resolve to a different manifest than the exact-key one `build_prune_plan` had used. The fix makes resolution deterministic:

1. An exact `runtime_key == selector` match always wins, with no case-insensitive or `runtime_id` path overriding it.
2. A case-insensitive `runtime_key` match is used only when exactly one record matches.
3. When several records match case-insensitively, it errors with a message stating the keys "differ only in letter case" and lists them via the existing `runtime_keys_text` helper.
4. The original `runtime_id` fallback (case-insensitive, with its multi-match error) is preserved unchanged, byte-for-byte.

## Files changed
- `apps/rocm/src/main.rs` (only file changed) — exact-match-first lookup, unique case-insensitive match returns the manifest, multiple case-insensitive matches bail with the ambiguity error listing keys; `runtime_id` fallback untouched.

## Tests run
- `cargo test -p rocm --bin rocm` (working dir `/work`) — 968 passed, 0 failed, 1 ignored (pre-existing ignored ENOSPC test, unrelated); full output shows all `test ... ok`. `cargo fmt -p rocm -- --check` clean.

## Assumptions
- No ambiguity encountered: the task specified exact-match precedence, unique case-insensitive match, and ambiguity error; the existing `runtime_id` fallback was specified as unchanged, so it was preserved verbatim rather than reimplemented.
- The case-insensitive comparison uses `eq_ignore_ascii_case`, consistent with how keys are compared elsewhere in the resolution path.
