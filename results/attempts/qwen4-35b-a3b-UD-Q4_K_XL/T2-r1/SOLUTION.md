# Solution

## Status
done

## What was wrong / what was added
Added retry-with-backoff support to `Client` in `src/client.ts`. New `ClientOptions`: `retries` (extra attempts after the first, default 0), `baseDelayMs` (delay before the first retry, default 200, doubling per further retry), and `maxDelayMs` (cap on any single delay, default 5000). The request loop now retries on network errors (fetch rejects), any 5xx, and 429, but never on other 4xx. For a 429 carrying a numeric `Retry-After` header in whole seconds, that value (×1000) is used as the delay instead of the backoff, still capped by `maxDelayMs`; a missing, empty, or non-numeric header falls back to backoff. All waits go through the injected `sleep`. When retries run out, the client throws what the last attempt produced: an `HttpError` for a status, or the original error for a network failure. The request `init` (including the serialized POST body) is built once and re-sent unchanged on every retry, so bodies are re-sent correctly. With the defaults (`retries: 0`) the loop performs exactly one attempt and never sleeps, matching the previous behaviour.

## Files changed
- `src/client.ts` — added `retries`/`baseDelayMs`/`maxDelayMs` options and fields; rewrote `request` as a retry loop; added `isRetryableStatus`, `backoffDelay`, and `retryDelay` helpers.
- `test/client.test.ts` — added tests covering 5xx retry with backoff, network-error retry and rethrow, exhausted-retry `HttpError` from the last attempt, no retry on other 4xx, `Retry-After` handling ( honoured, capped, non-numeric fallback), delay doubling/capping, and POST body re-sending on retry.

## Tests run
- `npm test` — passed (14 tests, 0 failures)

## Assumptions
- `Retry-After` is only honoured on 429 responses, and a non-numeric/empty value falls back to the exponential backoff (rather than, e.g., treating it as 0).
- Non-numeric `Retry-After` values such as HTTP-date strings fall back to backoff, since the task specifies whole seconds.
- The 1xx/3xx non-2xx statuses remain non-retryable (they were thrown as `HttpError` before and the task only lists 5xx and 429 as retryable).
