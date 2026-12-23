# Solution

## Status
done

## What was wrong / what was added
`Client.request` made a single attempt and threw immediately on any non-2xx or network failure. It now loops: network errors (fetch rejects), any 5xx, and 429 are retried up to `retries` extra attempts (default 0, preserving prior behaviour), other 4xx and non-retryable statuses throw immediately. Delays double from `baseDelayMs` (default 200) and are capped by `maxDelayMs` (default 5000), all via the injected `sleep`. A 429 with a whole-seconds `Retry-After` header uses that delay instead of backoff (still capped; non-integer/missing values fall back to backoff). When retries are exhausted, the last attempt's `HttpError` (with its body) or original network error is thrown. The request body is serialized once before the loop and re-sent on every attempt.

## Files changed
- `src/client.ts` — added `retries`, `baseDelayMs`, `maxDelayMs` to `ClientOptions` (defaults 0 / 200 / 5000), retry loop in `request`, backoff/`Retry-After` delay calculation.
- `test/client.test.ts` — added tests for 5xx backoff, `maxDelayMs` cap, 429 `Retry-After` override and cap, invalid `Retry-After` fallback, non-retryable 4xx, network-error retry/last-error, exhausted-retries `HttpError`, and POST body re-sending.

## Tests run
- `npm test` — passed (13 tests)

## Assumptions
- A `Retry-After` value counts only if it is a non-negative integer number of whole seconds (after trimming); HTTP-dates, fractional, negative, or non-numeric values fall back to exponential backoff.
