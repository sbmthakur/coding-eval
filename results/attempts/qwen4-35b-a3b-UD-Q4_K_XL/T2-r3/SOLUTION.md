# Solution

## Status
done

## What was wrong / what was added
`Client.request` made a single attempt and propagated any failure. Added retry
with exponential backoff: new `ClientOptions` fields `retries` (extra attempts
after the first, default 0), `baseDelayMs` (default 200, doubling per retry:
200, 400, 800, ...) and `maxDelayMs` (default 5000, caps any single delay).
Retries happen on network errors (fetch rejecting), any 5xx, and 429; other 4xx
are thrown immediately. A 429 with a `Retry-After` header in whole seconds waits
that long instead of the backoff, still capped by `maxDelayMs`; a missing or
unparseable header falls back to the backoff. All waits go through the injected
`sleep`. When retries run out, the error from the last attempt is thrown: an
`HttpError` for a status, the raw error for a network failure. The request init
(including the JSON body) is built once and re-sent on every retry. With the
defaults (`retries: 0`) behaviour is identical to before: one attempt, no sleeps.

## Files changed
- `src/client.ts` — added `retries`/`baseDelayMs`/`maxDelayMs` options with the
  specified defaults, `isRetryableStatus` and `parseRetryAfterMs` helpers, and a
  retry loop in `request` with exponential backoff, `Retry-After` handling and
  final-attempt error propagation.
- `test/client.retry.test.ts` — new tests covering: retry-then-success on 5xx,
  doubling backoff (200/400/800), `maxDelayMs` cap, last `HttpError` thrown on
  exhaustion, no retry for 4xx, network-error retries and last-error propagation,
  `Retry-After` override, its cap, and fallback when unusable, backoff doubling
  across mixed failure kinds, POST body re-sent on retry, custom option values,
  and unchanged default (no-retry) behaviour.

## Tests run
- `npm test` — passed (20 tests, 0 failures; 4 pre-existing + 15 new + fake.ts)

## Assumptions
- `Retry-After` values that are missing, empty, non-numeric or negative fall back
  to the normal exponential backoff (the spec only defines the whole-seconds case).
- "Throw what the last attempt produced" is interpreted literally: after multiple
  failed attempts, the error object from the final attempt is thrown (e.g. the
  second network error when two attempts fail), not an aggregate or the first one.
- A 3xx response keeps its current behaviour: thrown as `HttpError`, never retried
  (only 5xx and 429 retry).
- No `tsc` typecheck was possible (TypeScript is not installed and there is no
  network); `npm test` on Node 26 type-strips and runs the code, which passed.