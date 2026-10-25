# Solution

## Status
done

## What was wrong / what was added
The `Client` in `src/client.ts` performed a single fetch attempt and failed fast
on any non-2xx status, with no retry mechanism. Retries have now been added:
transient failures (network errors, 429, any 5xx) are retried up to `retries`
times (default 0) with exponential backoff (`baseDelayMs` doubling per retry,
default 200, capped by `maxDelayMs`, default 5000). On a 429 with a valid whole-
second `Retry-After` header, that value (in ms, capped) is used instead of the
backoff. Waits go through the injected `sleep`. When retries are exhausted the
last failure is rethrown (`HttpError` for status failures, original error for
network failures). POST bodies are re-sent because the request is re-issued
with the same serialized body. With the defaults, behaviour is unchanged (no
retries).

## Files changed
- `src/client.ts` — added `retries`, `baseDelayMs`, `maxDelayMs` to `ClientOptions`
  and `Client`; retry loop with backoff/`Retry-After` handling via `sleep`.
- `test/client.test.ts` — added tests for retry success, retry exhaustion,
  network-error retry, 429 `Retry-After` (incl. cap and invalid fallback), POST
  re-send, backoff cap, and no-retry for other 4xx.

## Tests run
- `npm test` — passed (13 tests, 13 pass, 0 fail)

## Assumptions
- `Retry-After` is expressed in whole seconds and converted to milliseconds
  before being capped by `maxDelayMs` and passed to `sleep`.
- Retryable statuses are exactly 429 and any 5xx; all other 4xx fail immediately.
