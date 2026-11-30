# Solution

## Status
done

## What was wrong / what was added
`Client` (`src/client.ts`) had no retry logic: a single attempt, throwing
`HttpError` for any non-2xx and rethrowing any fetch rejection. It now supports
configurable retries with exponential backoff:

- `retries` (default 0): extra attempts after the first one.
- `baseDelayMs` (default 200): delay before the first retry, doubling per retry (200, 400, 800, ...).
- `maxDelayMs` (default 5000): cap on any single delay.

Retried on fetch rejections (network errors), any 5xx (500–599), and 429. Other 4xx are never retried. For a 429 with a whole-second `Retry-After` header, the wait is `Retry-After * 1000` ms instead of the backoff (still capped by `maxDelayMs`); other/absent/invalid values fall back to the backoff. All waits go through the injected `sleep`. When retries are exhausted, the last attempt's outcome is thrown as-is — an `HttpError` for a status, the original error for a network failure. The request init (and JSON body) is rebuilt per attempt so the body is re-sent on retry. With defaults (`retries` 0) the behavior is identical to before.

## Files changed
- `src/client.ts` — added `retries`, `baseDelayMs`, `maxDelayMs` to `ClientOptions`; retry loop in `request()` with backoff capped by `maxDelayMs`, `Retry-After` handling for 429, per-attempt init rebuild.
- `test/client.test.ts` — added tests for 5xx retry with backoff, cap, network-error retry and original-error rethrow, 429 Retry-After (incl. cap), 429 without Retry-After, 4xx never retried, POST body re-sent, and exhausting retries throwing HttpError.

## Tests run
- `npm test` — 13 pass, 0 fail (incl. 8 new tests)

## Assumptions
- `Retry-After` is parsed only as whole seconds (`^\s*(\d+)\s*$`); HTTP-date or non-numeric values fall back to the normal backoff.
- 5xx means 500–599; other out-of-range statuses are treated as non-retryable statuses and throw `HttpError`.
