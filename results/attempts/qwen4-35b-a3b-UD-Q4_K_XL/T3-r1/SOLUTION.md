# Solution

## Status
done

## What was wrong / what was added
`tsconfig.json` had `"strict": false`, so the code relied on implicit `any` parameters, untyped object indexing, a `catch (e)` variable typed as `any`, and class fields read before being assigned. Turning on `"strict": true` surfaced 10 errors. Fixed each properly: typed the previously-implicit parameters (`row: string`, `cents: number`), modelled `PriceCache.prices`/`loadedAt` honestly as `| undefined` (they are genuinely undefined until the first refresh), added a private `freshPrices()` helper so `price`/`priceOr` narrow the map without casts, typed the `totalsByTier` accumulator as `Record<string, number>`, and narrowed the `catch` variable with `e instanceof Error`. No `any`, no `@ts-ignore`/`@ts-expect-error`/`@ts-nocheck`, no `as unknown as` casts, and no strict sub-flag was disabled. Runtime behaviour is unchanged, including the untested edges: `totalsByTier` with an unknown customer still throws the same `TypeError` (preserved via `!`), loader rejections still propagate from `price`/`priceOr`, and `safeParse` still pushes the same messages (the only throw in its `try` is an `Error`, so the `String(e)` fallback is unreachable).

## Files changed
- `tsconfig.json` — `"strict": false` → `"strict": true`.
- `src/cache.ts` — typed `prices`/`loadedAt` as `| undefined` with an extra `loadedAt === undefined` check in `stale()` (the two fields are always assigned together, so this is equivalent); added private `freshPrices()` that returns the refreshed price map, used by `price`/`priceOr`; `priceOr` now reads `get(sku)` once and falls back when `undefined`; annotated `formatters.format(cents: number): string`.
- `src/report.ts` — annotated `parseOrderRow(row: string)`; typed `totals` as `Record<string, number>` and used `!` on the `find` result to keep the existing TypeError for unknown customers; `safeParse` catch now uses `e instanceof Error ? e.message : String(e)`.

## Tests run
- `npm run typecheck` — passed (clean, with `strict: true`)
- `npm test` — passed (5/5 tests)

## Assumptions
- The unreachable `throw` in `PriceCache.freshPrices()` is only a type-narrowing guard (`refresh()` always assigns `prices` when `stale()` is true); it cannot change observable behaviour.
- `priceOr`'s `get(sku) === undefined ? fallback : value` is equivalent to the old `has(sku) ? get(sku) : fallback` for any input permitted by the typed `Record<string, number>` loader contract.
