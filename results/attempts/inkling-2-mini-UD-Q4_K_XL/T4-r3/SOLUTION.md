# Solution

## Status
done

## What was wrong / what was added
Two bugs in `src/autosave.ts`:

1. **Lost last edit** — `run()` returned early whenever a save was in flight, so a value scheduled while a save was pending was never processed (its timer fired into a no-op and nothing retried after the in-flight save finished). The fix replaces the one-shot `run()` with a serial `runQueue()`: a persistent drain promise that loops over `pending`, awaiting each save one at a time. Anything scheduled during a save is picked up when the current save settles, so the latest value is always written, never concurrently.
2. **Failed save kills autosave** — on error, the rejected promise stayed in `inFlight`, so every later `run()` returned early. Now `doSave()` always clears `inFlight` in a `finally` and never throws (save errors go only to `onError`, even if `onError` itself throws, so `flush()` never rejects); the queue keeps processing subsequent values.

`flush()` clears the debounce timer, starts the drain (if needed), and awaits the drain, so it resolves only after everything scheduled before it has been written or failed. `busy` still reflects pending/timer/in-flight work.

## Files changed
- `src/autosave.ts` — rewrote the scheduling/processing machinery (serial drain loop, error-tolerant doSave, flush awaits the drain).

## Tests run
- `npm test` — passed (4 tests)
- ad-hoc verification test (last edit while save in flight; failed save then later save; flush during in-flight save) — passed (removed afterwards)

## Assumptions
- A value scheduled while a save is in flight is saved as soon as the in-flight save settles, rather than being held back for another `delayMs` window; the requirements only mandate that the latest value is saved eventually.
