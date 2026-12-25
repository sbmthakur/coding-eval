# Solution

## Status
done

## What was wrong / what was added
`overlaps` in `src/ranges.ts` used inclusive bounds (`a.start <= b.end && b.start <= a.end`), so half-open ranges `[start, end)` were treated as overlapping when they merely touch (10:00–11:00 vs 11:00–12:00 reported a conflict), and a zero-length range nested inside a longer one also matched (`4..6` vs `5..5` → true). Changed `overlaps` to strict half-open overlap (`a.start < b.end && b.start < a.end`) with an explicit early-out that zero-length ranges never overlap. `intersection` and `findConflicts` both delegate to `overlaps`, so they now agree with the fix; `findConflicts` additionally drops zero-length existing bookings automatically. Added regression tests for back-to-back bookings, zero-length ranges against `overlaps`/`intersection`/`findConflicts`, and same-room filtering.

## Files changed
- `src/ranges.ts` — fixed `overlaps` bounds/zero-length handling.
- `test/ranges.test.ts` — added regression tests (import of `intersection` updated).

## Tests run
- `npm test` — 7 passed, 0 failed.
