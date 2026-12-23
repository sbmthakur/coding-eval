# Solution

## Status
done

## What was wrong / what was added
Enabled `"strict": true` and fixed the resulting errors without changing behaviour: `PriceCache` now tracks first-load with an explicit `hasLoaded` flag (instead of relying on uninitialised `prices`/`loadedAt`, preserving lazy load even at `now() === 0` or with infinite `maxAgeMs`), `priceOr` checks the `get` result for `undefined` (preserving a cached price of `0`), `formatters.format` and `parseOrderRow` are parameter/return-typed, `totalsByTier` uses `Partial<Record<Customer["tier"], number>>` (preserving the empty-object return for no orders and the previous `TypeError` for an unknown customer), and `safeParse` handles `unknown` catch values with an `instanceof Error` check. No `any`, `@ts-*` directives, `as unknown as` casts, or individual strict flags disabled.

## Files changed
- `tsconfig.json` — `"strict": false` → `"strict": true`
- `src/cache.ts` — `hasLoaded` flag for stale detection; `priceOr` undefined check; typed `formatters.format(cents: number)`
- `src/report.ts` — typed `parseOrderRow(row: string): Order`; typed `totalsByTier` totals; `instanceof Error` handling in `safeParse` catch

## Tests run
- `npm run typecheck` — passed
- `npm test` — passed (5 tests)

## Assumptions
- `totalsByTier` with an unknown customer previously threw a `TypeError` from accessing `.tier` on `undefined`; that behaviour is preserved rather than skipping unknown customers.
