# Solution

## Status
done

## What was wrong / what was added
Added retry-with-backoff to `Client` in `src/client.ts`. `ClientOptions` gained `retries` (default 0), `baseDelayMs` (default 200) and `maxDelayMs` (default 5000). `request()` now loops up to `retries + 1` attempts, reusing a single `init` built once so POST bodies are re-sent on retry. It retries network errors (fetch rejects), any 5xx and 429, never other 4xx; a 429 with a `Retry-After` header in whole seconds waits that many seconds instead of the backoff (still capped by `maxDelayMs`). All waits go through the injected `sleep`, and when attempts run out the last attempt's error is thrown (an `HttpError` for a status with that attempt's body, or the original error instance for a network failure). Defaults keep today's behavior exactly: one attempt, no sleeps.

## Files changed
- `src/client.ts` — added `retries`/`baseDelayMs`/`maxDelayMs` fields and options, and the retry loop in `request()` plus `shouldRetryStatus`, `backoffDelay`, `retryDelay` helpers.
- `test/retry.test.ts` — new regression tests: retry on 5xx/network errors, doubling backoff 200/400/800, `maxDelayMs` cap, 429 `Retry-After` override and cap, no retry of other 4xx, last-error rethrow, HttpError from last attempt, and POST body re-send.

## Tests run
- `npm test` (runs `node --test`) — 15 passed, 0 failed (`EXIT=0`), including the 4 pre-existing tests and the 10 new retry tests; the pre-existing default test still shows a single call with no sleep delays.

## Assumptions
- Non-numeric `Retry-After` values (e.g. an HTTP-date or empty header) fall back to exponential backoff instead of a NaN wait.
- `Retry-After` is only honored on 429; other statuses always use the exponential backoff.
- Verification was run through the automation tool's shell action (`npm test > /work/.test-run.log`) because the harness `shell` tool evaluates command strings as JavaScript rather than passing them to bash; the test run itself is a plain `node --test` invocation.
