# Solution

## Status
done

## What was wrong / what was added
`tsconfig.json` had `"strict": false`, so the code had never been checked under
strict null/any rules. Turning on `"strict": true` surfaced ten errors:

- `src/report.ts`: untyped `row` parameter in `parseOrderRow` (implicit `any`,
  which also made `part` implicit `any`); `totalsByTier` indexed a `{}`
  accumulator with a string key (implicit `any`) and dereferenced
  `customers.find(...)` which is `Customer | undefined`; `safeParse`'s catch
  variable `e` is `unknown` under `useUnknownInCatchVariables`, so `e.message`
  was rejected.
- `src/cache.ts`: `PriceCache.prices`/`loadedAt` were declared as always-set
  but are only assigned in `refresh()` (`strictPropertyInitialization`, and
  `stale()` proves they are `undefined` before the first refresh); `priceOr`
  returned `Map.get`'s `number | undefined` where `number` was required;
  `formatters.format` had an implicit-`any` parameter.

All were fixed with real types: the cache fields are now honestly
`Map<string, number> | undefined` / `number | undefined` with non-null
assertions only where the "both assigned together in `refresh()`" invariant
makes them provably safe (assertions erase to the same JavaScript as before);
the accumulator is `Record<string, number>`; the missing-customer case keeps
its historical `TypeError` via `!` on `find(...)`; the catch narrows with
`e instanceof Error` (the only reachable throw is an `Error`, so behaviour is
unchanged); `parseOrderRow` is typed `row: string` and annotated `: Order`.
No `any`, no `@ts-*` directives, no `as unknown as` casts, and no individual
strict flags were re-disabled. Emitted runtime code is unchanged except the
`instanceof` branch in `safeParse`'s catch and a local capture of `this.prices`
in `priceOr` (no `await` in between, so identical behaviour).

## Files changed
- `tsconfig.json` — flipped `"strict": false` to `"strict": true`.
- `src/report.ts` — typed `parseOrderRow(row: string): Order`; typed
  `totalsByTier` accumulator as `Record<string, number>` with a return type,
  kept missing-customer throw behaviour via `!`; narrowed the `catch (e)` with
  `e instanceof Error ? e.message : String(e)`.
- `src/cache.ts` — typed `prices`/`loadedAt` as possibly-`undefined` (their
  real pre-refresh state) with invariant-preserving `!` at use sites; captured
  `this.prices` in `priceOr` and used `!` on `Map.get` after the `has()` check;
  typed `formatters.format(cents: number)`.

## Tests run
- `npm run typecheck` — passed (clean, no errors)
- `npm test` — passed (5/5 tests, 0 failures)

## Assumptions
- Non-null assertions (`!`) are acceptable: they are not in the prohibited
  list, they erase to no runtime code, and in `totalsByTier` they preserve the
  exact historical behaviour (a `TypeError` for an unknown customer id) that
  the task requires for uncovered edge cases.
- In `safeParse`, only `Error` values can realistically be thrown (the sole
  `throw` is `new Error(...)` and nothing in `parseOrderRow` throws), so the
  `instanceof Error` narrowing is behaviour-identical for all reachable
  inputs; `String(e)` is a total fallback for exotic non-`Error` throws.
- `noUncheckedIndexedAccess` is not part of `"strict"` and was not enabled,
  so existing destructuring patterns (e.g. short CSV rows) keep their current
  types and runtime behaviour.
