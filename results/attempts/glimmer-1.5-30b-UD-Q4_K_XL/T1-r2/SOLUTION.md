# Solution

## Status
done

## What was wrong / what was added
`overlaps` in `src/ranges.ts` used `<=` (`a.start <= b.end && b.start <= a.end`), treating half-open `[start, end)` ranges that merely touch at an endpoint as overlapping, and letting a zero-length range overlap anything covering its point. It now returns `Math.max(a.start, b.start) < Math.min(a.end, b.end)`, so only a non-empty shared span counts as an overlap. `intersection` and `findConflicts` already delegate to `overlaps`, so they agree with the fix with no further changes: back-to-back or zero-length pairs give `null` / no conflicts.

## Files changed
- `src/ranges.ts` — fixed `overlaps` to use strict `<` on the shared span (`max(start) < min(end)`).

## Tests run
- `npm test` — passed (5 tests)
- `node --input-type=module -e '...'` (ad-hoc checks for back-to-back, zero-length inside/at boundaries, identical, contained, and `intersection`/`findConflicts` agreement) — passed

## Assumptions
- none
