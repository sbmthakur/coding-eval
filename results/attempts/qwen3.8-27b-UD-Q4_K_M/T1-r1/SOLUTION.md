# Solution

## Status
done

## What was wrong / what was added
`overlaps` in src/ranges.ts used closed-interval logic (`a.start <= b.end && b.start <= a.end`), which treated back-to-back half-open ranges (10:00–11:00 vs 11:00–12:00) as overlapping and could even report a zero-length range as overlapping a range that contains its single instant. Fixed to the correct half-open condition: the ranges overlap iff their intersection has positive length, i.e. `Math.max(a.start, b.start) < Math.min(a.end, b.end)`. `intersection` (returns null when `!overlaps`, otherwise the max/min bounds) and `findConflicts` (filters by `overlaps`) both build on `overlaps`, so they agree with the fix with no further changes.

## Files changed
- src/ranges.ts — `overlaps` now requires a strictly positive-length intersection

## Tests run
- `npm test` — passed (5/5)

## Assumptions
- none
