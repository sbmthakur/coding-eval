# Solution

## Status
done

## What was wrong / what was added
`Client.request` made a single attempt and threw on the first non-2xx or network failure. Added configurable retries (`retries`, `baseDelayMs`, `maxDelayMs`) with exponential backoff capped by `maxDelayMs`, retrying only on fetch rejections, 429, and 5xx. 429 responses with a whole-second `Retry-After` header wait that long (capped) instead of the backoff. All waits go through the injected `sleep`, the request init/body is built once so POST bodies are re-sent, and exhaustion rethrows the last attempt's `HttpError` (reading its body only then) or the original network error. With default `retries: 0` behaviour is unchanged.

## Files changed
- `src/client.ts` — Added `retries` (default 0), `baseDelayMs` (default 200), and `maxDelayMs` (default 5000) to `ClientOptions`; rewrote `request` as a retry loop with backoff/`Retry-After` helpers.
- `test/client.test.ts` — Added tests for 5xx backoff, cap, 429 `Retry-After` (including cap and invalid header), non-retryable 4xx, network-error retry/exhaustion, last-attempt `HttpError`, and POST body re-sending.

## Tests run
- `npm test` — passed (13 tests)

## Assumptions
- `Retry-After` is honoured only for 429 and only when the header value is a non-negative whole number of seconds (digits, optionally surrounded by whitespace); other values (fractional, date, non-numeric, negative) fall back to backoff.
- Non-finite or negative option values are sanitised (defaults for non-finite, clamped/floored for negative/fractional `retries`).
