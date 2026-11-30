# Solution

## Status
done

## What was wrong / what was added
Turned `"strict": true` in `tsconfig.json` and fixed the code to typecheck under it, without relaxing any strict flag. The root causes were missing/implicit types (`parseOrderRow`, `formatters.format`), unchecked property initialization in `PriceCache` (`prices`/`loadedAt` were used before being assigned), `this.prices` staying `undefined` until first refresh, `totalsByTier` indexing untyped keys with an unchecked `find()` result, and `catch (e)` producing `unknown` under `useUnknownInCatchVariables`.

`PriceCache` now stores `Map | undefined` / `number | undefined` and resolves the map through a private `loadedPrices()` helper (refresh-if-stale, then read) so the null-check is explicit. `totalsByTier` is typed as `Partial<Record<"standard" | "gold", number>>` and keeps its original runtime behaviour (including the same `TypeError` when an order's customer is missing). `safeParse` maps any thrown value to an error message via `e instanceof Error ? e.message : String(e)`.

## Files changed
- `tsconfig.json` — `"strict": false` → `"strict": true`
- `src/report.ts` — added `string`/`Order` types to `parseOrderRow`; typed `totalsByTier` return type and `totals` accumulator; narrowed `catch (e)` in `safeParse`
- `src/cache.ts` — `prices`/`loadedAt` are `| undefined`; added `loadedPrices()` helper; typed `formatters.format(cents: number)`

## Tests run
- `npm run typecheck` — passed (0 errors)
- `npm test` — passed (5/5)

## Assumptions
- Non-null assertion `customers.find(...)!` in `totalsByTier` and the `?? fallback` in `priceOr` preserve today's runtime behaviour: the old code crashed with the same `TypeError` on a missing customer, and for well-typed loaders `?? fallback` is identical to the old `.has() ? .get() : fallback`.
- No test was edited or skipped; no new dependencies or flags were added.
