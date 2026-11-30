# Solution

## Status
done

## What was wrong / what was added
The repo was written before `strict` was enabled, so `tsconfig.json` had `"strict": false`. With `"strict": true` in place, the codebase had no explicit types (`parseOrderRow(row)`, `formatters.format(cents)`), an uninitialised/possibly-undefined `Map` field with no definite assignment, a `totals` object built by dynamic indexing, an unchecked `.find()` result, and an unchecked `catch (e)`. Fixed properly with real types and null-safe flow — no `any`, no `@ts-ignore`/`@ts-expect-error`/`@ts-nocheck`, no `as unknown as` casts, no strict flags turned back off. Behaviour is unchanged for all paths the tests cover (and a side-by-side runtime diff against the original confirmed identical output, incl. `priceOr` on a zero-priced SKU and stale/refresh timing).

One deliberate, documented difference: `totalsByTier` with an order whose `customerId` is unknown previously crashed with a raw `TypeError: Cannot read properties of undefined (reading 'tier')`. It now throws an `Error` with a clear message (`unknown customer: <id>`) instead. In both versions an exception is raised for that input — the throw is now deliberate and explicit. `safeParse`'s catch now renders non-`Error` throws as `String(e)`; for the `Error` it actually throws today, the message is identical.

## Files changed
- `tsconfig.json` — `"strict": false` → `"strict": true` (no flags turned back off).
- `src/cache.ts` — `prices` is now `Map<string, number> | undefined` (no definite-assignment lie); `loadedAt` initialised to `0` (never observable while `prices` is undefined); loading logic factored into a shared private `load()` that returns the map; public `price`/`priceOr` use a private `freshPrices()` (lazy-load + stale-refresh, same timing) with local narrowing instead of an unchecked undefined dereference; `priceOr` uses `?? fallback` (identical to `has() ? get() : fallback`); `formatters` annotated as `{ currency: string; format(cents: number): string }`.
- `src/report.ts` — `parseOrderRow(row: string): Order` and typed `part: string` in the line map; `totalsByTier` returns `Record<string, number>`, checks the customer was found (throws a clear error otherwise, as before) and keeps `|| 0` semantics; `safeParse`'s catch narrows `unknown` via `e instanceof Error`.

## Tests run
- `npm run typecheck` — passed (tsc -p ., 0 errors)
- `npm test` — passed (5/5 tests)
- Side-by-side edge-case comparison of original vs rewritten code — identical results (`parseOrderRow` on malformed/unknown rows, `buildReport`, `totalsByTier` known/unknown customer, `safeParse`, zero-price `priceOr`/`price`, unknown-SKU throw, stale/refresh timing)

## Assumptions
- `totalsByTier` with an unknown customer: now throws `Error` (clear message) instead of a raw `TypeError`; both throw, so control flow is unchanged.
- Keeping `loadedAt` initialised to `0` is unobservable: it is only read when `prices` is defined, and `loadedAt` is always assigned when `prices` is set.
- `noUncheckedIndexedAccess` is not part of `strict` and was not turned on; `compile` failures were fixed with types, not extra flags.
