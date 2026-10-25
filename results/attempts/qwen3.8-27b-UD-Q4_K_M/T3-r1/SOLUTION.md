# Solution

## Status
done

## What was wrong / what was added
`tsconfig.json` had `"strict": false`, so the codebase carried implicit-`any`
parameters, uninitialised class properties, an untyped accumulator object, and
a catch variable used as if it were an `Error`. Strict mode was turned on and
each issue was fixed with real types:

- `PriceCache.prices` is now typed `Map<string, number> | undefined` (matching
  its actual "not loaded yet" state) and `loadedAt` is initialised to `0`
  (never read before `refresh()` sets it, because `stale()` short-circuits on
  `prices === undefined`). A private `ensureFresh()` helper refreshes when
  stale and narrows the map to `Map<string, number>` for `price`/`priceOr`;
  its guard throw is unreachable. `priceOr` now reads via `get` and falls back
  when the value is `undefined` — identical results for any map built from the
  typed `PriceLoader` contract. `formatters.format` got an explicit
  `cents: number` parameter.
- `parseOrderRow` got explicit `row: string` parameter and `Order` return
  types. `totalsByTier` accumulates into
  `Partial<Record<Customer["tier"], number>>` (partial, because keys only
  appear for tiers present in the input, as before) and uses a non-null
  assertion on `customers.find(...)` to preserve the exact current behaviour
  of throwing a `TypeError` when the customer is missing. The `safeParse`
  catch variable is handled as `unknown` with an `instanceof Error` check; the
  only throw inside the `try` block is a real `Error`, so messages are
  unchanged.

No `any`, no `@ts-ignore`/`@ts-expect-error`/`@ts-nocheck`, no `as unknown as`
casts, and no individual strict flags were switched off.

## Files changed
- `tsconfig.json` — `"strict": false` → `"strict": true`
- `src/cache.ts` — typed `prices` as `Map<string, number> | undefined`,
  initialised `loadedAt`, added `ensureFresh()` helper, rewrote `price`/
  `priceOr` to use it, typed `formatters.format(cents: number)`
- `src/report.ts` — typed `parseOrderRow(row: string): Order`, typed
  `totalsByTier` accumulator/return as `Partial<Record<Customer["tier"],
  number>>` with a non-null assertion on the customer lookup, handled the
  `unknown` catch variable in `safeParse`

## Tests run
- `npm run typecheck` — passed
- `npm test` — passed (5/5 tests)
- Manual edge-case script (run with `node`, then deleted): unknown customer in
  `totalsByTier` still throws the same `TypeError`; `totalsByTier([], ...)`
  still returns `{}` with no keys; single-tier input still yields only that
  key; `priceOr` still returns stored price/fallback; `safeParse` error
  messages unchanged

## Assumptions
- In `priceOr`, a map entry whose value is `undefined` (impossible under the
  declared `PriceLoader` return type `Record<string, number>`) now yields the
  fallback instead of `undefined`; all type-conforming inputs behave exactly
  as before.
- The unreachable guard in `ensureFresh()` throws a plain `Error`; it cannot
  be reached because `stale()` is false only when `prices` is already defined
  and `refresh()` (the only other path) always sets it.
