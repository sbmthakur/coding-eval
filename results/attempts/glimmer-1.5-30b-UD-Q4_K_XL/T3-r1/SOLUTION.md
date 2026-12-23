# Solution

## Status
done

## What was wrong / what was added
`strict` was off, hiding uninitialized cache state, implicitly-typed parameters, a possibly-undefined customer lookup, an untyped `{}` accumulator, and an untyped `catch` variable. Enabled `"strict": true` and fixed each site with proper types and explicit guards, preserving runtime behaviour: the cache still loads lazily and refreshes only when stale, a stored price of `0` is not mistaken for a missing price, `totalsByTier` still throws for an unknown customer and still returns only the tiers present, and malformed rows still produce `NaN` quantities rather than new errors. No `any`, suppression comments, or `as unknown as` casts were used.

## Files changed
- `tsconfig.json` — turned `"strict"` from `false` to `true`.
- `src/cache.ts` — typed `prices`/`loadedAt` as possibly-undefined (with a matching guard in `stale()` instead of eager initializers that would break lazy loading), handled the possibly-undefined map in `price()`/`priceOr()` while keeping the `has`-then-`get` distinction and the `undefined` check so `0` is returned rather than the fallback, and typed `formatters.format`'s `cents` parameter.
- `src/report.ts` — typed `parseOrderRow(row: string): Order`, typed `totalsByTier`'s accumulator as `Partial<Record<Customer["tier"], number>>` (keeping `(totals[tier] || 0)` and only emitting tiers that occur) with an explicit `TypeError` for a missing customer, and narrowed the `catch` variable with `instanceof Error` (falling back to `String(e)` for non-Error values).

## Tests run
- `npm run typecheck` — passed.
- `npm test` — passed (5 tests).
- Manual inline Node checks (zero-price, stale boundary at exactly `maxAgeMs` vs. `maxAgeMs + 1`, empty/single-tier `totalsByTier`, unknown-customer throw, `safeParse` errors, missing line parts) — all behaved as before the change.

## Assumptions
- None.
