# Solution

## Status
done

## What was wrong / what was added
`src/client.ts`'s `Client` had a single-shot `request` with no retry support. Added `retries` (default 0), `baseDelayMs` (default 200, doubling per retry), and `maxDelayMs` (default 5000) to `ClientOptions`, and rewrote `request` as a retry loop that:

- Retries network errors (fetch rejects), any 5xx, and 429; never retries other 4xx.
- Waits `baseDelayMs * 2^retry` before retry `retry`, capped by `maxDelayMs`.
- For a 429 with a numeric `Retry-After` header (whole seconds), waits that many seconds instead of backoff, still capped by `maxDelayMs`; non-numeric or empty values fall back to backoff.
- Routes all waits through the injected `sleep`.
- Re-throws what the last attempt produced: `HttpError` for a status, the original error for a network failure.
- Re-sends the same JSON body string on every attempt (init is built once from the body, so POST bodies are identical across retries).
- With defaults (`retries: 0`), it performs exactly one attempt, makes no sleep calls, and throws `HttpError`/the fetch error as before.

## Files changed
- `src/client.ts` — new option fields, retry loop, backoff/Retry-After delay computation.
- `test/client.test.ts` — added tests for 5xx backoff, exhausted retries, 429 Retry-After (capped and uncapped), 429 backoff fallback, no retry on other 4xx, network-error retry and rethrow, and POST body re-send.

## Tests run
- `npm test` — 13 tests, all passed (12 task tests + fake.ts module test).
- Also verified via a scratch suite in `/tmp/opencode` (since removed): Retry-After sleep once when retries then run out, non-numeric/empty Retry-After falls back to backoff, backoff capped by `maxDelayMs`, 401 never retried.

## Assumptions
- `Retry-After` is parsed as a numeric whole-seconds value; non-numeric or empty values (e.g. an HTTP-date) fall back to the regular backoff.
- Negative parsed `Retry-After` values wait 0 ms; all delays are non-negative.
- TypeScript typechecking was not run: no `typescript` package is installed and there is no `typecheck` script; `npm test` (Node type stripping) runs the full suite green.
