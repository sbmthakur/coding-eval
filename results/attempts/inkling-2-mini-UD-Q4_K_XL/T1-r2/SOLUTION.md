# Solution

## Status
done

## What was wrong / what was added
`overlaps` in `src/ranges.ts` used `<=` for both bounds, so back-to-back half-open ranges (e.g. 10:00–11:00 vs 11:00–12:00) were reported as overlapping. It now returns false for empty/zero-length ranges and otherwise uses strict bounds (`a.start < b.end && b.start < a.end`). Because `intersection` and `findConflicts` are built on `overlaps`, they now agree with the fix: `intersection` returns `null` for disjoint or zero-length ranges, and `findConflicts` no longer reports back-to-back or zero-length bookings. New regression tests were added to `test/ranges.test.ts`.

## Files changed
- `src/ranges.ts` — fixed `overlaps` (strict inequalities + zero-length guard)
- `test/ranges.test.ts` — added tests for back-to-back ranges, zero-length ranges, `findConflicts`, and `intersection`

## Tests run
- `npm test` — passed (10/10)

## Assumptions
- `freeSlots` was left as-is: the task scoped the fix to overlaps/`intersection`/`findConflicts`, and no zero-length invariant was requested for it.
