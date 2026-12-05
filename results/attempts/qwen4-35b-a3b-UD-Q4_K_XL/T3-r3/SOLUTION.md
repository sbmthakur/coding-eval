# Solution

## Status
done

## What was wrong / what was added
The project had `"strict": false` in `tsconfig.json`, so the code carried errors that strict mode rejects: untyped parameters (`parseOrderRow(row)`, `formatters.format(cents)`), class fields that were only ever `undefined` before the first refresh but declared as non-optional (`PriceCache.prices`/`loadedAt`), an untyped accumulator plus an unchecked `Array.find` result in `totalsByTier`, and an `unknown`-typed catch variable in `safeParse`. Each was fixed with real types: the cache fields became explicitly optional with a matching guard (they are always assigned together in `refresh()`, so `stale()` is unchanged in effect), lookups use `?.`/`??` where the map is provably populated after the staleness check, `parseOrderRow` is annotated with the existing `Order` return type, `totalsByTier` uses `Record<string, number>` and a non-null assertion on the `find` result (erased at runtime, so an unknown customer still throws the same `TypeError` as before), and the catch narrows with `instanceof Error`. No `any`, no suppression comments, no `as unknown as` casts, and no individual strict flags disabled.

## Files changed
- `tsconfig.json` — `"strict": false` → `"strict": true`.
- `src/cache.ts` — `prices`/`loadedAt` typed as `Map<string, number> | undefined` / `number | undefined`; `stale()` checks `loadedAt === undefined` too; `price()`/`priceOr()` read via `this.prices?.get(sku)` (with `?? fallback` in `priceOr`, equivalent since map values are never `undefined`); `formatters.format` got `cents: number` and a `string` return type.
- `src/report.ts` — `parseOrderRow(row: string): Order`; `totalsByTier` accumulator typed `Record<string, number>` and the `find` result asserted with `!` to preserve the existing throw-on-missing-customer behaviour; `safeParse` catch uses `e instanceof Error ? e.message : String(e)`.

## Tests run
- `npm run typecheck` — passed
- `npm test` — passed (5/5)
- Ad-hoc runtime script (outside the repo) verifying untested edge cases — passed: `totalsByTier` with an unknown customer still throws `TypeError: Cannot read properties of undefined (reading 'tier')`; a row with a missing shipped field still yields `shippedAt: null`; `safeParse` still collects `"bad date in …"`; `PriceCache.price` on an unknown SKU still rejects with `no price for Z`.

## Assumptions
- In `totalsByTier`, the non-null assertion (`!`) is used deliberately instead of handling the missing customer, because the task requires unchanged behaviour for edge cases the tests don't cover: today an unknown customer makes `undefined.tier` throw a `TypeError`, and `!` compiles to nothing, preserving that exactly.
- In `safeParse`, the only value that can reach the `catch` through the public API is the `Error` thrown by the function itself (no statement in the `try` can throw anything else for `string` inputs), so `e instanceof Error ? e.message : String(e)` is behaviour-identical to `e.message` for every reachable input.
- The extra `this.loadedAt === undefined` check in `PriceCache.stale()` is unreachable (both fields are assigned together in `refresh()` and start `undefined` together), so it cannot change observable behaviour.
