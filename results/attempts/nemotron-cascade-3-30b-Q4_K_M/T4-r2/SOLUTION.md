# Solution

## Status
done

## What was wrong / what was added

Two bugs in `src/autosave.ts`:

1. **Lost edits while typing during an in-flight save.** `run()` bailed out when `inFlight` was set, but nothing restarted it after the save finished, so a pending value scheduled during an in-flight save was never written (unless a later `schedule()` happened to restart the timer). The new implementation drains the queue with a single serial worker (`workLoop`) that keeps saving the latest pending value until the queue is idle, so every latest `schedule()` value is eventually written.
2. **Autosave wedged after the first failed save.** `run()` never cleared `inFlight` on failure, so every later `run()` returned early and no save ever ran again. The worker now always clears `inFlight` in a `finally`, routes failures to `onError`, and continues to the next pending value. A throwing `onError` is also swallowed so it cannot stop later saves.

Concurrency and flush guarantees are enforced by the same worker: `save()` is only ever called from the single loop, one call awaited before the next, so saves never run concurrently. `flush()` clears the debounce timer, starts the worker (which saves the pending value immediately), and resolves only after the worker promise settles — i.e. once everything scheduled before it was written or failed. Failures inside the worker are caught and sent to `onError`, so `flush()` never rejects.

## Files changed

- `src/autosave.ts` — rewritten save loop (`AutoSaver` keeps debounce timer, `pending` value, `inFlight` promise and a single serial `worker`; `schedule`/`busy`/`flush` semantics preserved).
- `test/autosave.extra.test.ts` — new regression tests: latest value saved when typing continues during an in-flight save, `flush()` waits for in-flight save + pending value, failed save goes to `onError` with `flush()` resolving and later saves continuing, saves never run concurrently, repeated failures don't stop later saves.

## Tests run

- `npm test` (i.e. `node --test`) — 9 passed, 0 failed (run twice, stable): the 4 existing tests plus the 5 new regression tests in `test/autosave.extra.test.ts`.

## Assumptions

- Debounce semantics are unchanged: only the latest value of a burst is saved once the user pauses for `delayMs`; a failure of that save is reported via `onError` and not retried, but later schedules are still saved.
- `flush()` waits for everything scheduled *before* it; values scheduled during a `flush()` drain (after its timer was cleared) are saved by the still-running worker and by a later debounce cycle — resolving earlier than that is never required.
- `busy` stays true while a debounce timer, pending value, in-flight save, or active worker exists.
