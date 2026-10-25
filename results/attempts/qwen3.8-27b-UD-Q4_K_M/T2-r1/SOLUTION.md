# Solution

## Status
done

## What was wrong / what was added
`Client` had no retry logic: any non-2xx response or network failure was thrown
immediately. I added configurable retry with exponential backoff to `Client.request`.

- New `ClientOptions`: `retries` (default 0, extra attempts after the first),
  `baseDelayMs` (default 200, doubles per retry: 200, 400, 800, ...), and
  `maxDelayMs` (default 5000, caps every delay).
- Retries happen on network errors (fetch rejects), any 5xx, and 429. Other 4xx
  are never retried.
- A 429 whose `Retry-After` header is a whole number of seconds waits that many
  seconds instead of the backoff, still capped by `maxDelayMs`; otherwise the
  backoff is used.
- All waits go through the injected `sleep`.
- When retries are exhausted, the last attempt's outcome is thrown: an `HttpError`
  for a status, or the original error for a network failure.
- The request `init` (including the JSON body string) is reused across attempts, so
  POST bodies are re-sent on each retry.
- With the defaults (`retries: 0`) the loop never retries, so behaviour is exactly
  what it was before.

## Files changed
- `src/client.ts` — added `retries`/`baseDelayMs`/`maxDelayMs` to `ClientOptions` and
  the class, rewrote `request` as a retry loop, and added a private `delayFor`
  helper (backoff + 429 `Retry-After` handling, capped by `maxDelayMs`).
- `test/client.test.ts` — added tests covering 5xx backoff, network-error retry and
  re-throw, 429 `Retry-After` (and its cap), backoff cap, non-integer `Retry-After`
  fallback, non-retryable 4xx, exhausted-retry `HttpError`, and POST body re-send.

## Tests run
- `npm test` — passed (14 tests, 0 failures)

## Assumptions
- "whole seconds" means the header parses to a non-negative integer; a date or a
  fractional value falls back to the exponential backoff.
- `retries` counts attempts *after* the first, so total attempts = 1 + `retries`.
