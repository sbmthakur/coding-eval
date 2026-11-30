# Solution

## Status
done

## What was wrong / what was added
`Client` made exactly one attempt and always threw on a non-2xx. It now performs up to `retries` extra attempts with exponential backoff (`baseDelayMs` doubled per retry, capped by `maxDelayMs`). It retries network errors (fetch rejects), any 5xx, and 429; other 4xx fail immediately. A 429 carrying a whole-seconds `Retry-After` header waits that long instead of the backoff (still capped by `maxDelayMs`). Waits go through the injected `sleep`. The request init (including the JSON body) is rebuilt on every attempt so POST bodies are re-sent. Exhaustion throws the last attempt's `HttpError` (for a status) or the original network error. With default options (`retries: 0`) the code path is identical to before.

## Files changed
- `src/client.ts` — added `retries`, `baseDelayMs`, `maxDelayMs` to `ClientOptions` (defaults 0 / 200 / 5000); rewrote `request()` as a retry loop; added `backoffMs()` and `retryAfterMs()` helpers.
- `test/retry.test.ts` — new tests covering retry-on-5xx, backoff doubling, maxDelay cap, 4xx no-retry, network-error retry/exhaustion, 429 + Retry-After (capped, malformed fallback), HttpError on exhaustion, POST body re-send, and 429 without Retry-After.

## Tests run
- `npm test` — 15 passed, 0 failed

## Assumptions
- `Retry-After` is only honoured for 429 (per the task). A malformed or non-integer header (e.g. "soon", "5.5") falls back to the backoff delay.
- `Retry-After: 0` yields a 0 ms wait (sleep(0)).
- Network-error backoff uses the same exponential schedule as status retries.
