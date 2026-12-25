# Solution

## Status
done

## What was wrong / what was added
`select_runtime_manifest` in `apps/rocm/src/main.rs` resolved its key
case-insensitively against the newest-first manifest list, while
`build_prune_plan` in `apps/rocm/src/storage.rs` looks up keys by exact
`runtime_key`. When two registry keys differ only in letter case, the removal
path could therefore pick the newest differently-cased registry key and
de-register the wrong runtime. The fix gives `select_runtime_manifest` the
same precedence:

- An exact `runtime_key` match always wins (new `runtime_key == selector`
  lookup).
- Otherwise all case-insensitive `runtime_key` matches are collected; exactly
  one match is used, and more than one raises an error stating the keys
  "differ only in letter case" and listing them.
- The existing `runtime_id` fallback is unchanged (single match, "installed
  runtime not found" when none, ambiguous-key message when several).

## Files changed
- `apps/rocm/src/main.rs` — `select_runtime_manifest` now tries exact key match
  first, then a unique case-insensitive match, erroring on ambiguous
  case-only keys before falling back to `runtime_id`.

## Tests run
- `cargo test -p rocm --bin rocm` — 968 passed, 0 failed, 1 ignored.

## Assumptions
- The case-insensitive match is checked before the `runtime_id` fallback, as in
  the previous code's ordering (no runtime_key match at all reaches the
  fallback). Keys are listed in registry order in the error message.
