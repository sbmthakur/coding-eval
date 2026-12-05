# Solution

## Status
done

## What was wrong / what was added
`overlaps` in `src/ranges.ts` used closed-interval logic (`a.start <= b.end && b.start <= a.end`), so the shared boundary instant of back-to-back half-open ranges counted as an overlap — a 10:00–11:00 booking conflicted with an 11:00–12:00 booking in the same room. It also reported zero-length ranges as overlapping anything they touched or were contained in. The fix replaces the predicate with the half-open overlap condition `Math.max(a.start, b.start) < Math.min(a.end, b.end)`: back-to-back ranges give `max === min` (no overlap), and a zero-length range forces `min(end) <= max(start)`, so it never overlaps anything. Simply switching `<=` to `<` would not have been enough — a zero-length range strictly inside another range (e.g. `[5,5)` in `[3,10)`) would still have matched. `intersection` and `findConflicts` both delegate to `overlaps`, so they agree with the fix automatically (and `intersection` can now only return a non-degenerate range or `null`); no changes were needed there. Added regression tests for back-to-back ranges/bookings, zero-length ranges in every positional case, and an exhaustive check that `intersection(a, b) !== null` exactly when `overlaps(a, b)`.

## Files changed
- `src/ranges.ts` — fixed `overlaps` to use the half-open condition `max(start) < min(end)` with an explanatory comment; `intersection` and `findConflicts` unchanged (they delegate to `overlaps`).
- `test/ranges.test.ts` — added `intersection`/`Range` imports and 7 regression tests: back-to-back ranges don't overlap (both orders), zero-length ranges never overlap (inside / touching start / touching end / disjoint / both empty), back-to-back same-room bookings don't conflict, zero-length bookings never conflict (as candidate and as existing), intersection of overlapping ranges, intersection null for back-to-back and zero-length, and intersection-vs-overlaps agreement over all pairs.

## Tests run
- `npm test` — passed: 12 tests, 0 failures (5 pre-existing + 7 new).

## Assumptions
- None.
