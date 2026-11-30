# Solution

## Status
done

## What was wrong / what was added
The project did not compile with `strict: true`. Fixes (behaviour preserved):
- `src/cache.ts` — `private prices` was declared as `Map<string, number>` but
  only assigned lazily at refresh time, so it is now `Map<string, number> | undefined`;
  `loadedAt` gets an initializer (`0`) — it is only consulted when `prices` is
  defined, and the `prices === undefined` short-circuit in `stale()` keeps
  behavior identical. `refresh()` now returns the refreshed map and `price()`/`priceOr()`
  share a `loadedPrices()` helper, letting the (`undefined`-capable) map be handled
  with `?.`/`??` instead of unsafe `.get()`/`.has()`. `formatters.format` got its `cents: number` parameter type.
- `src/report.ts` — `parseOrderRow` got `row: string` and an `Order` return type,
  the inner `part` map callback got `part: string`. `totalsByTier` got a typed accumulator
  (`Partial<Record<Customer["tier"], number>>`) with the same return shape, and the
  possibly-undefined `find()` result keeps the original runtime behavior (throwing
  when the customer is missing) via a non-null assertion. In `safeParse`, the caught
  error is narrowed with `e instanceof Error ? e.message : String(e)` — every thrown
  value in the try block is an `Error`, so messages are unchanged.

## Files changed
- `tsconfig.json` — `"strict": false` -> `"strict": true`
- `src/cache.ts` — typed lazy-loaded fields, `refresh()` returns the map, shared `loadedPrices()` helper, typed `format` parameter
- `src/report.ts` — typed `parseOrderRow`, `part`, typed `totalsByTier` (incl. non-null assertion on the existing `find()` path), narrowed `catch` in `safeParse`

## Tests run
- `npm run typecheck` — passed
- `npm test` — passed (5/5)

## Assumptions
- The single non-null assertion (`customers.find(...)!.tier`) preserves the existing
  runtime behavior: when a customer is missing, `totalsByTier` throws at the `.tier`
  access exactly as before the change.
- `safeParse`'s `String(e)` fallback only matters for non-`Error` throws, which cannot
  occur inside the try block; all real throws are `Error`s, so the error messages are unchanged.
