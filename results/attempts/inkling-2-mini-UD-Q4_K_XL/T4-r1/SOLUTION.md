# Solution

## Status
done

## What was wrong / what was added
The autosave had three structural bugs, all in `src/autosave.ts`:

1. **Lost last edits.** `run()` early-returned when a save was already in flight, so a value scheduled while a save ran was never written — the in-flight save resolved and nothing re-triggered a save of the pending latest value.
2. **Failed save stopped autosave forever.** On error, `run()` caught the failure and called `onError` but never reset `inFlight` to `null`, so every later call to `run()` returned early and no further saves happened until reload.
3. **`flush()` resolved too early.** It only awaited a `run()` that returned immediately when a save was in flight, and it could leave pending work unsaved.

The rewrite keeps the debounce and the single-flight guarantee with a serialized job chain: `schedule()` always records the latest value and (debounced) enqueues a job; jobs are chained onto a never-rejecting tail so saves run strictly one at a time; each job consumes whatever `pending` value exists when it runs, so the latest value is always eventually saved. `save` failures are caught in the job, reported via `onError`, and leave the chain healthy for later saves. `flush()` clears the debounce timer and awaits a job chained behind all in-flight work, so it resolves only after everything scheduled before it has been written or failed (failures go to `onError` and never reject `flush()`). A throwing `onError` is also swallowed so it can never break the chain.

Also added regression tests (`test/autosave.test.ts`): typing during an in-flight save (latest value saved, no concurrency), failed save does not stop later saves, `flush()` waits for an in-flight save, and `flush()` never rejects on failure.

## Files changed
- `src/autosave.ts` — rewritten save scheduling: serialized chain of jobs, pending-value tracking, failure isolation, `flush()` awaits all scheduled work.
- `test/autosave.test.ts` — four new regression tests.

## Tests run
- `npm test` — passed (8 tests, all green)

## Assumptions
- Debounce semantics are unchanged: a value is saved `delayMs` after the most recent keystroke (or immediately on `flush()`); the latest scheduled value wins and intermediate values are skipped.
- `busy` now reports pending/timer/queued-job work instead of the previous `inFlight` promise bookkeeping.
