# Solution

## Status
done

## What was wrong / what was added
`overlaps` in `src/ranges.ts` used `a.start <= b.end && b.start <= a.end`, which treats range bounds as inclusive. That wrongly reported a conflict for back-to-back half-open bookings (10:00–11:00 vs 11:00–12:00) and let a zero-length range `[t, t)` overlap a range spanning `t`, even though a zero-length range covers no time. Fixed by testing `Math.max(a.start, b.start) < Math.min(a.end, b.end)`: half-open intervals overlap exactly when they share a non-empty span, which covers both cases automatically. `intersection` (returns `null` when `!overlaps`) and `findConflicts` (filters on `overlaps`) already delegate to `overlaps`, so they agree with the fix without changes.

## Files changed
- `src/ranges.ts` — corrected the half-open overlap condition in `overlaps`.

## Tests run
- `npm test` — 5/5 passed.
- Ad-hoc verification of back-to-back, zero-length (vs positive, adjacent, and zero-length ranges), `intersection` returning `null`, positive overlaps (partial/contained) still returning the correct intersection, and `findConflicts` returning only the overlapping booking — all OK.

## Assumptions
- Ranges are guaranteed valid (`makeRange` rejects reversed/non-finite bounds), so no extra validation was added.
- Assumed callers may construct `Range` objects directly without `makeRange`; the `max(start) < min(end)` test handles any input consistently.
