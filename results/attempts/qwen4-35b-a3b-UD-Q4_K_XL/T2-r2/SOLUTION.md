# Solution

## Status
done

## What was wrong / what was added
`Client.request` made a single fetch attempt with no retry logic. Added retry
support to `Client`:

- New `ClientOptions`: `retries` (default 0 — extra attempts after the first),
  `baseDelayMs` (default 200, doubled per further retry), `maxDelayMs`
  (default 5000, cap on any single delay).
- Retries happen on network errors (fetch rejects), any 5xx, and 429. Other
  4xx (and any other non-2xx/3xx) throw immediately without retrying.
- For a 429 with a `Retry-After` header in whole seconds, that many milliseconds
  is waited instead of the backoff, still capped by `maxDelayMs`. If the header
  is missing or unparseable, plain backoff is used.
- All waits go through the injected `sleep`; with `retries: 0` it is never
  called, so default behaviour is identical to before (single attempt, no
  sleeps, `HttpError` for non-2xx, network errors propagate unchanged).
- The request `init` (method, headers, serialised body) is built once and
  re-passed to every attempt, so POST bodies are re-sent verbatim.
- When retries run out, the last attempt's result is thrown: `HttpError` for a
  status failure, the original error object for a network failure.

## Files changed
- `src/client.ts` — added `retries`/`baseDelayMs`/`maxDelayMs` options and
  fields, retry loop in `request`, `backoffDelayMs` and `retryDelayMs` helpers.
- `test/client.test.ts` — added 10 tests covering: retry-then-success on 5xx,
  exhaustion on 429, `Retry-After` handling (incl. the `maxDelayMs` cap), no
  retry on 4xx, network-error retry/rethrow/recovery, POST body re-sending,
  and doubling of a custom `baseDelayMs`.

## Tests run
- `npm test` — passed (14 tests, 0 failures).

## Assumptions
- A `Retry-After` value that is not a whole number (e.g. missing or
  unparseable) falls back to the exponential backoff.
- Negative or zero `Retry-After` values are clamped to 0 ms.
- Non-integer status ranges are treated exactly as before: anything outside
  200–299 is an `HttpError`; only 5xx and 429 among those are retryable.
