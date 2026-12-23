# Solution

## Status
done

## What was wrong / what was added
`Client.request` made a single attempt with no retry configuration. Added `retries` (default 0), `baseDelayMs` (default 200) and `maxDelayMs` (default 5000) to `ClientOptions`. `request` now loops up to `retries` extra attempts, retrying only on fetch rejections, 429 and 5xx, waiting via the injected `sleep` with exponential backoff (`baseDelayMs * 2^attempt`, capped at `maxDelayMs`). A 429 with a `Retry-After` header in whole seconds waits that many seconds instead of the backoff, still capped. The request `init` (including the stringified body) is built once and reused, so POST bodies are re-sent identically. When attempts run out, the last `HttpError` is thrown for a status or the original error is rethrown unchanged for a network failure. With the defaults (`retries: 0`) behaviour is unchanged.

## Files changed
- `src/client.ts` — Added retry options, backoff/`Retry-After` delay calculation, retryable-status check, and a retry loop in `request`.
- `test/client.test.ts` — Added tests covering 5xx backoff and capping, network-error retries and rethrow, non-retryable 4xx, exhaustion, `Retry-After` handling, and POST body re-sending.

## Tests run
- `npm test` — passed (15 tests)

## Assumptions
- `Retry-After` values that are not a non-negative whole number of seconds (e.g. fractional, HTTP-date, or garbage) fall back to the exponential backoff; only the whole-seconds form is honoured.
- 5xx means 500–599; other non-2xx statuses (including 3xx and non-429 4xx) are never retried.
