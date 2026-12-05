# Solution

## Status
done

## What was wrong / what was added
`overlaps` in `src/ranges.ts` used inclusive comparisons
(`a.start <= b.end && b.start <= a.end`), which treats the shared endpoint of
two half-open ranges as overlap. Since ranges cover `[start, end)`, a 10:00–11:00
booking and an 11:00–12:00 booking share no instant, yet the old test returned
`true`, so `findConflicts` reported a spurious conflict. It also made any
zero-length range "overlap" any range containing its single instant, even though
a zero-length range covers no time. The fix compares the intersection bounds:
`Math.max(a.start, b.start) < Math.min(a.end, b.end)`. Two ranges now overlap
only when they share a positive amount of time, which excludes both back-to-back
ranges and any zero-length range. `intersection` and `findConflicts` both
delegate to `overlaps`, so they agree with the fix automatically:
`intersection` returns `null` exactly when `overlaps` is false (so it never
returns a zero-length range), and `findConflicts` no longer reports
back-to-back or zero-length bookings as conflicts. Added tests covering
back-to-back ranges/bookings, zero-length ranges, `intersection` agreement, and
`freeSlots` ignoring zero-length bookings.

## Files changed
- `src/ranges.ts` — fixed `overlaps` to require a positive-length intersection
  (`max(starts) < min(ends)`), added a doc comment explaining the half-open
  semantics.
- `test/ranges.test.ts` — added tests: back-to-back ranges do not overlap,
  zero-length ranges never overlap (including inside another range),
  back-to-back same-room bookings do not conflict, genuinely overlapping
  bookings still conflict, `intersection` is `null` for back-to-back and
  zero-length inputs and returns the shared part otherwise, and `freeSlots`
  ignores zero-length bookings.

## Tests run
- `npm test` — passed (12 tests, 0 failures)

## Assumptions
- "Overlap" means the two ranges share a positive amount of time; a
  zero-length range (empty intersection, e.g. `[10:00, 10:00)` inside
  `[9:00, 11:00)`) must not conflict with anything, per the task statement.
- `freeSlots` already handled zero-length bookings correctly, so it was left
  unchanged (a test documents this).
