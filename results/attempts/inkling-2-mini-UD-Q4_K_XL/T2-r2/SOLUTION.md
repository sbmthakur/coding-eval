# Solution

## Status
done

## What was wrong / what was added
`Client` had no retry support: every response — successful or not — was handled on a
single attempt, and the fetch error/HttpError from that one attempt was thrown
immediately. `src/client.ts` now implements bounded retries with doubling backoff:

- New `ClientOptions`: `retries` (default 0) = extra attempts after the first;
  `baseDelayMs` (default 200) = delay before the first retry, doubling each further
  retry (200, 400, 800, ...); `maxDelayMs` (default 5000) = cap on any single delay.
- Retryable conditions: fetch rejects (network error), any 5xx, and 429. Other 4xx
  are never retried (and other statuses, e.g. 3xx that are non-2xx, keep current
  behavior of throwing immediately).
- A 429 with a whole-second `Retry-After` header makes the client wait that long
  instead of the backoff, still capped by `maxDelayMs`. Non-integer/unparseable
  headers fall back to the backoff.
- All waits go through the injected `sleep`.
- When retries run out, the original network error is re-thrown for a network
  failure, or an `HttpError` for the last attempt's status.
- The POST/JSON body (and headers) are re-sent on each attempt.
- With the defaults (`retries: 0`) the behavior is identical to before.

## Files changed
- `src/client.ts` — added `retries` / `baseDelayMs` / `maxDelayMs` options, the retry
  loop in `request()`, `backoffDelay()` and `retryAfterMs()` helpers.
- `test/client.test.ts` — added tests covering backoff doubling, maxDelayMs cap,
  Retry-After precedence/cap, non-retryable 4xx, network-error retry/re-throw,
  last-attempt HttpError, POST body re-send on retry, and default behavior.

## Tests run
- `npm test` — passed (14 tests, 0 failures)

## Assumptions
- Retry-After is interpreted as whole seconds only (`/^\d+$/`); anything else
  (e.g. HTTP-date, fractional seconds) falls back to the exponential backoff. Whole
  seconds are converted to milliseconds and capped by `maxDelayMs`.
- A 204 response is still treated as success on any attempt; retries only apply to
  failed attempts.
