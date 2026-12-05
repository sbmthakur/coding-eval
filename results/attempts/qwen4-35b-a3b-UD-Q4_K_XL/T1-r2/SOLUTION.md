# Solution

## Status
done

## What was wrong / what was added
`overlaps` in `src/ranges.ts` used the closed-interval test `a.start <= b.end && b.start <= a.end`, so a 10:00–11:00 booking and an 11:00–12:00 booking in the same room were reported as conflicting even though the ranges are half-open `[start, end)`. It also treated a zero-length range (which covers no time) as overlapping anything it touches. The fix uses strict bounds — `a.start < b.end && b.start < a.end` — and returns `false` when either range is zero-length. `intersection` and `findConflicts` already delegate to `overlaps`, so they now agree with the fix without further changes (back-to-back and zero-length inputs yield `null` / no conflicts respectively).

## Files changed
- `src/ranges.ts` — fixed `overlaps` to use strict half-open interval comparison and exclude zero-length ranges from ever overlapping.
- `test/ranges.test.ts` — added regression tests: back-to-back ranges/bookings do not overlap or conflict, zero-length ranges/bookings never overlap or conflict, `intersection` returns the shared part for overlapping ranges and `null` for back-to-back and zero-length pairs.

## Tests run
- `npm test` — passed (12 tests, 0 failures)

## Assumptions
- Zero-length bookings are legal input (`makeRange` allows `end === start`), so `overlaps`/`findConflicts`/`intersection` must explicitly exclude them rather than reject them at construction.
- `freeSlots` already used correct half-open logic (zero-length bookings at the cursor are skipped via `b.end <= cursor`), so it needed no change and its existing test still passes.
