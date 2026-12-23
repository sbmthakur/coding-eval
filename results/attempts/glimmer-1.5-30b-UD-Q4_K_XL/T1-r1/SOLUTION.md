# Solution

## Status
done

## What was wrong / what was added
`overlaps` used `<=` on both bounds, treating ranges that only touch at an endpoint (e.g. 10:00–11:00 and 11:00–12:00) as overlapping, and also treating a zero-length range inside another range as overlapping. Changed it to require a non-empty common interval, `Math.max(a.start, b.start) < Math.min(a.end, b.end)`, which correctly handles half-open `[start, end)` ranges and empty ranges. `intersection` and `findConflicts` both delegate to `overlaps`, so they now agree with the fix (returning `null` / no conflicts for touching or zero-length ranges). Added tests covering these cases.

## Files changed
- `src/ranges.ts` — fixed `overlaps` to use a strict non-empty-intersection test
- `test/ranges.test.ts` — added tests for back-to-back ranges, zero-length ranges, `intersection`, and `findConflicts`

## Tests run
- `npm test` — passed (9 tests)

## Assumptions
- none
