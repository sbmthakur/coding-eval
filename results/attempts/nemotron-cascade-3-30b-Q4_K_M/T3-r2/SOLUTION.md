# Solution

## Status
done

## What was wrong / what was added
- `tsconfig.json` had `"strict": false`; set it to `"strict": true`, which surfaced implicit-`any` errors and unassigned-property errors. Fixed without any runtime behavior change.
- `src/cache.ts`:
  - `PriceCache.prices` / `PriceCache.loadedAt` are lazily initialized by `refresh()`, so declared them with definite-assignment assertions (`!`) — the only way to keep the lazy init and identical staleness semantics.
  - `priceOr`: kept the original `has`-then-`get` order (an `undefined` value in the map is still returned, not the fallback); used a `!` on the `get` result to satisfy strict mode.
  - `formatters.format(cents)`: annotated the previously implicit-`any` parameter as `number` (signature-only change).
- `src/report.ts`:
  - `parseOrderRow(row: string)` and `totalsByTier`'s accumulator typed as `Record<string, number>` (compile-time only).
  - `totalsByTier` keeps `customer!.tier` so a missing customer still throws the same `TypeError` ("Cannot read properties of undefined") instead of a `null` check short-circuiting.
  - `safeParse` catches `unknown` and pushes `e instanceof Error ? e.message : String(e)`; every throw site inside `parseOrderRow` throws real `Error` instances, so every reachable message stays byte-identical.
  - No `any`, `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck`, or `as unknown as` anywhere in `src`.

## Files changed
- `tsconfig.json` — `"strict": false` → `"strict": true`
- `src/cache.ts` — definite-assignment `!` assertions on `prices`/`loadedAt`, `get` null-assertion in `priceOr`, `number` param type on `formatters.format`
- `src/report.ts` — `row: string` / `cents: number` param annotations, `Record<string, number>` accumulator, `customer!` access, `e instanceof Error` narrowing in `safeParse`

## Tests run
- `npm run typecheck` (i.e. `tsc -p .`) — passes cleanly with strict mode on.
- `npm test` — 5/5 pass.
- Differential parity run: 37 probes comparing original vs. modified `report.ts`/`cache.ts` across edge inputs (bad rows, empty rows, missing customer, lowercase SKUs, bad dates, fractional cents, `withDiscount`, staleness/reload, `priceOr` with `undefined` values, `price()` on a fresh cache). All matched exactly, including identical error types/messages.

## Assumptions
- Strict-mode assertions (`!`, `instanceof Error`) were chosen solely to satisfy the compiler while preserving the original runtime behavior; they introduce no observable difference, as confirmed by the parity probes.
- No other files needed changes.
