# Solution

## Status
done

## What was wrong / what was added
`overlaps` in `src/ranges.ts` used closed-interval comparisons (`a.start <= b.end && b.start <= a.end`), so ranges that merely touched at an endpoint (back-to-back, e.g. 10:00–11:00 and 11:00–12:00) were treated as overlapping, and zero-length ranges ([x, x)) were treated as overlapping themselves. It now uses strict half-open comparisons (`a.start < b.end && b.start < a.end`), which makes touching ranges disjoint and zero-length ranges overlap nothing. Since `intersection` and `findConflicts` are both built on `overlaps`, they now agree with the fix.

## Files changed
- `src/ranges.ts` — fixed `overlaps` to use strict half-open interval comparisons.

## Tests run
- `npm test` — passed (5/5).

## Assumptions
- None; the fix follows the half-open `[start, end)` semantics documented in the source.
