# Solution

## Status
done

## What was wrong / what was added
`overlaps` used non-strict `<=` comparisons, treating half-open ranges that merely touched at an endpoint (e.g. 10:00–11:00 and 11:00–12:00) as overlapping. Strict `<` comparisons fix that, but alone would still report a zero-length range lying inside another range as overlapping, so `overlaps` now also requires both ranges to be non-empty (`start < end`). Since `intersection` and `findConflicts` both delegate to `overlaps`, they now agree: back-to-back or zero-length pairs produce `null` / no conflicts. `freeSlots` also skips zero-length bookings so they do not split a free gap.

## Files changed
- `src/ranges.ts` — Fixed `overlaps` to use strict inequalities plus non-empty checks; skipped zero-length bookings in `freeSlots`.

## Tests run
- `npm test` — passed (5 tests)
- Additional inline Node edge-case checks for back-to-back (both orders), zero-length inside/at boundaries/same point, containment, `intersection`, `findConflicts`, and `freeSlots` with a zero-length booking — passed

## Assumptions
- none
