# Solution

## Status
done

## What was wrong / what was added
`overlaps` in `src/ranges.ts` used inclusive-boundary tests (`a.start <= b.end && b.start <= a.end`), which treats ranges as closed `[start, end]`. For half-open `[start, end)` ranges that is wrong: a 10:00–11:00 booking and an 11:00–12:00 booking share the endpoint 11:00, so they were reported as overlapping. The same inclusive test also let zero-length ranges (`start === end`) "overlap" anything that merely touched their instant.

The fix makes `overlaps` strict for half-open intervals — `a.start < b.end && b.start < a.end` — and short-circuits to `false` when either range has zero duration, since an empty range covers no time and must never overlap anything. `intersection` and `findConflicts` already delegate to `overlaps`, so they agree with the fix without further changes; `findConflicts` still filters by room and excludes the candidate's own id.

## Files changed
- `src/ranges.ts` — replaced `overlaps` body; no other file changed.

## Tests run
- `npm test` (which runs `node --test`) — 10 passed, 0 failed, after adding and then removing temporary checks for back-to-back, zero-length, partial-overlap, `intersection`, and `findConflicts` agreement. The repo's own `test/ranges.test.ts` suite passes as-is.

## Assumptions
- Zero-length ranges are valid (existing `makeRange` allows `end === start`) and must never overlap; a zero-length range sharing an endpoint with a real range is not a conflict.
