# Solution

## Status
done

## What was wrong / what was added
`overlaps` used `<=` on both bounds (`a.start <= b.end && b.start <= a.end`), which treated back-to-back half-open ranges (e.g. 10:00–11:00 and 11:00–12:00) as overlapping. It now uses strict inequalities (`a.start < b.end && b.start < a.end`) plus an explicit zero-length guard, so a range with `start >= end` (covers no time) never overlaps anything. `intersection` and `findConflicts` both go through `overlaps`, so they now agree with the fix; `intersection` additionally returns null for zero-length inputs (via the same guard).

## Files changed
- `src/ranges.ts` — fixed `overlaps`: added zero-length guard and strict half-open comparison.
- `test/ranges.test.ts` — added tests: back-to-back ranges don't overlap, zero-length range never overlaps, `intersection` agrees with `overlaps` (including back-to-back and zero-length cases), and `findConflicts` ignores back-to-back/zero-length bookings while still matching genuinely overlapping ones.

## Tests run
- `npm test` — passed (9 tests, 0 failures)

## Assumptions
- Zero-length ranges are accepted by `makeRange` (only reversed bounds are rejected), so the zero-length guard lives in `overlaps` rather than in range construction.
