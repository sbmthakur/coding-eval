# Solution

## Status
done

## What was wrong / what was added
`select_runtime_manifest` (apps/rocm/src/main.rs) resolved a selector by
`runtime_key` with a case-insensitive match and returned the first hit from a
newest-first list. Because `runtimes adopt --runtime-key` stores keys verbatim, two
registry keys can differ only in letter case (generated keys are lowercase), and the
adopted one (always newest) would be silently selected for another runtime's exact
key — which is how `rocm storage remove-old-installs` could de-register the wrong
runtime. The function now:

- returns an exact `runtime_key` match immediately, so it always wins;
- otherwise uses the case-insensitive key match only when exactly one record matches;
- otherwise, if several keys match case-insensitively, errors with a message saying
  the keys "differ only in letter case" and listing the matching keys;
- otherwise falls back to the existing `runtime_id` matching (single match selects,
  none is "not found", many is the existing ambiguity error), unchanged.

## Files changed
- apps/rocm/src/main.rs — rewrote `select_runtime_manifest` (exact key match, single
  unambiguous case-insensitive key match, ambiguity error naming the case-twin keys,
  unchanged runtime_id fallback); added 4 unit tests covering exact-match-wins over
  case twins, single case-insensitive match, ambiguous case-twin error, and the
  unchanged runtime_id fallback.

## Tests run
- `cargo test -p rocm --bin rocm` — passed (972 passed, 0 failed, 1 ignored; the
  ignored test fills /dev/shm and is not run by default)

## Assumptions
- Exact `runtime_key` match takes precedence over the case-insensitive ambiguity
  error, per the task's "exact runtime_key match always wins".
- The ambiguity error lists the matching keys in registry order.
