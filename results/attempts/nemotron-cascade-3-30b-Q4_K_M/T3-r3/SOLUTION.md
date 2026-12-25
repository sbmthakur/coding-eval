# Solution

## Status
done

## What was wrong / what was added
- Enabled `"strict": true` in `tsconfig.json` (no individual strict flags were toggled off; all other compiler options unchanged).
- `src/cache.ts`: added definite-assignment assertions for `prices`/`loadedAt` (they are intentionally `undefined` before the first `refresh()`, so `stale()` still triggers the first load exactly as before); reworked `priceOr` to keep the original `has()`/`get()` semantics; annotated `formatters.format`'s `cents` parameter.
- `src/report.ts`: annotated `parseOrderRow`'s `row` and the map callback's `part`; typed `totalsByTier`'s accumulator as `Record<string, number>` (fixes indexing a plain `{}`); guarded `find()` result for `totalsByTier` (unknown customer still throws a `TypeError` at runtime, as today); made the `catch` binding `unknown` with an `instanceof Error` check.

No `any`, no `@ts-ignore`/`@ts-expect-error`/`@ts-nocheck`, no `as unknown as` casts, no behavior changes: `prices` remains `undefined` until first `refresh()`, `stale()` still short-circuits on that, `price()` still throws `no price for <sku>` for missing keys, and `safeParse` still collects `Error.message` strings.

## Files changed
- `tsconfig.json` — `"strict": true`
- `src/cache.ts` — definite assignment for `prices`/`loadedAt`; `priceOr` keeps `has`/`get` path; `format(cents: number)` annotated
- `src/report.ts` — parameter types for `parseOrderRow`/`formatters`-adjacent code, `Record<string, number>` totals map, non-null-safe customer lookup, `unknown` catch binding

## Tests run
- `npm run typecheck` — passed (exit 0, no diagnostics)
- `npm test` — 5 passed, 0 failed

## Assumptions
- Non-`Error` values thrown inside `safeParse`'s try block are unreachable today (all throws are `new Error`), so the `instanceof Error` guard is purely a typing fix and cannot alter observable behavior for any input this code can actually produce.
