# Solution

## Status
done

## What was wrong / what was added
`overlaps` in `src/ranges.ts` used `a.start <= b.end && b.start <= a.end`, which treats back-to-back half-open ranges (e.g. 10:00–11:00 and 11:00–12:00) as overlapping. It now uses strict inequality (`a.start < b.end && b.start < a.end`), and explicitly returns false when either range is zero-length (`start >= end`), since such a range covers no time and must never overlap. `intersection` and `findConflicts` both build on `overlaps`, so they inherit the fix (intersection returns `null` for zero-length or non-overlapping ranges; conflicts are no longer reported for back-to-back bookings).

## Files changed
- `src/ranges.ts` — fixed `overlaps`: strict comparisons for half-open ranges plus an explicit zero-length guard.
- `test/ranges.test.ts` — added tests for back-to-back ranges, zero-length ranges, and `intersection` agreeing with `overlaps`.

## Tests run
- `npm test` — passed (8/8)

## Assumptions
- `freeSlots` was left unchanged as it was not part of the reported bug; it already excludes nothing extra for half-open ranges.
