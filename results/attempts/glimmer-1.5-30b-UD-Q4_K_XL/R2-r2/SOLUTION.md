# Solution

## Status
done

## What was wrong / what was added
`select_runtime_manifest` in `apps/rocm/src/main.rs` matched `runtime_key` case-insensitively and returned the first hit from the newest-first manifest list, so a case-only twin (e.g. an adopted mixed-case key vs. a generated lowercase key) could win over the key the caller actually named. It now tries an exact `runtime_key` match first; a case-insensitive key match is accepted only when exactly one record matches, and several matches produce an error stating the keys "differ only in letter case" and listing all matching keys. The existing `runtime_id` fallback (unique match, not-found, and multiple-match errors) is unchanged. Four unit tests cover exact-over-twin, unique case-insensitive, ambiguous case-only, and `runtime_id` fallback behaviour.

## Files changed
- `apps/rocm/src/main.rs` — fixed `select_runtime_manifest` selection order and ambiguity handling; added four tests for it.

## Tests run
- `cargo test -p rocm --bin rocm select_runtime_manifest` — passed (4 passed)
- `cargo test -p rocm --bin rocm status_reports_stopped_when_saved_comfyui_pid_is_gone` — passed (1 passed, isolated re-run after an unrelated flaky failure in the first full run)
- `cargo test -p rocm --bin rocm` — passed on re-run (972 passed, 0 failed, 1 ignored)

## Assumptions
- An ambiguous case-insensitive key match errors before falling through to the `runtime_id` fallback, per the order given in the task.
- "Case-insensitive" remains ASCII-only, consistent with the existing `eq_ignore_ascii_case` usage; duplicate identical keys still resolve to the first exact match.
