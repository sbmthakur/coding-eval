# Solution

## Status
done

## What was wrong / what was added
`strict` was off, hiding definite-assignment, implicit-`any`, possibly-`undefined`, implicit index, and `unknown` catch-variable errors. Enabled `"strict": true` and fixed each site properly: `PriceCache` now models unloaded state with `| undefined` fields plus a shared `load()`/`ensureFresh()` helper (preserving the lazy first load and the `has`-then-`get` semantics of `priceOr`, including a stored price of 0); `parseOrderRow` is typed `string -> Order`; `totalsByTier` returns `Partial<Record<Customer["tier"], number>>`, keeps the `|| 0` accumulation, and still throws a `TypeError` for an unknown customer as before; `safeParse` uses `instanceof Error` for `e.message`; and `formatters.format` takes a `number` while keeping its method/`this` behaviour.

## Files changed
- `tsconfig.json` — `"strict": false` → `"strict": true`
- `src/cache.ts` — `| undefined` state, `load()`/`ensureFresh()` helpers, typed `priceOr` and `formatters.format`
- `src/report.ts` — typed `parseOrderRow`, `totalsByTier`, and `safeParse` catch handling

## Tests run
- `npm run typecheck` — passed
- `npm test` — passed (5 tests)

## Assumptions
- `totalsByTier` with an unknown customer should keep throwing as it does today (a `TypeError`), rather than silently skipping or grouping the order.
- `priceOr` falling back when a present key maps to `undefined` is unreachable for well-typed loaders (`Record<string, number>`); all defined values, including `0`, behave exactly as before.
