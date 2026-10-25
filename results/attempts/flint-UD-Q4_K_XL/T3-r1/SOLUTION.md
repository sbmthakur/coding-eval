# Solution

## Status
done

## What was wrong / what was added
Enabling `"strict": true` in `tsconfig.json` surfaced type errors that the previously lax
configuration had been hiding. The fixes make the existing code type-safe without changing
runtime behaviour:

- `src/cache.ts`: the memoised `prices` field is now typed `Map<string, number> | undefined`
  (it is only populated after the first successful load, so it must be able to be unset),
  with `loadedAt` initialised to `0` (its value is never read before the first refresh
  populates it). Lookups go through optional chaining and narrow the cached value before use.
- `src/cache.ts`: `formatters.format` parameter is now typed (`cents: number`) and returns
  `string`.
- `src/report.ts`: `parseOrderRow` is fully typed (`row: string` in, `Order` out) with the
  line parts mapped to typed line objects.
- `src/report.ts`: `totalsByTier` now has an explicit return type and a typed totals map
  (`Record<string, number>`); an unknown customer is handled explicitly instead of dereferencing
  a possibly-missing lookup result.
- `src/report.ts`: the `catch` block narrows the caught value (`e instanceof Error ? e.message : String(e)`)
  before reading it.

## Files changed
- `tsconfig.json` — switched `"strict"` from `false` to `true`.
- `src/cache.ts` — strict-mode-safe cache field typing and typed formatter signature.
- `src/report.ts` — strict-mode-safe parsing, totals, and error handling.

## Tests run
- `npm run typecheck` — passed
- `npm test` — passed (5/5 tests)

## Assumptions
- The cache's `loadedAt` field was initialised to `0`; this is behaviour-neutral because
  `stale()` short-circuits on an unset `prices` map before ever reading it.
- `totalsByTier` throws for orders with unknown customers (as it did before via an implicit
  dereference failure); the exception type was made explicit rather than relying on an
  implicit `undefined` dereference.
- No `any`, `@ts-ignore`/`@ts-expect-error`/`@ts-nocheck`, `as unknown as`, or individual
  strict-flag relaxations were used.
