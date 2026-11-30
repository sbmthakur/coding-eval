# Solution

## Status
done

## What was wrong / what was added
The old `run()` had two defects. (1) If a save was still in flight when the debounce timer fired, it returned early, leaving `pending` set — and nothing re-triggered `run()` after the in-flight save settled, so the latest value was silently dropped. (2) On a rejected save it never cleared `inFlight`, so every later `run()` early-returned and autosave stopped until reload. `flush()` also resolved by awaiting `run()`, which returned immediately when a save was in flight, so it could resolve before the scheduled work was written.

The rewrite serializes saves through a promise chain: `schedule()` records the latest value and a debounce timer; when the timer fires (or `flush()` is called), the pending value is dequeued and appended to a chain that only advances after the previous save settles, so saves never run concurrently. Errors are caught inside the chain segment, reported through `onError`, and never reject the chain or `flush()`. `flush()` clears the pending debounce timer, enqueues any pending value, then awaits the whole chain — resolving only once everything scheduled before the call has been written or failed. A failed save leaves subsequent scheduled saves running.

## Files changed
- `src/autosave.ts` — rewrote save scheduling: serialized promise chain, `pump()`/`enqueue()`, correct `busy`, `flush()` awaits the full chain (never rejects).
- `test/autosave-regression.test.ts` — new regression tests: latest value during an in-flight save is saved after it settles; bursts during a save yield only the latest value with no concurrent saves; a failed save doesn't stop later saves; `flush()` waits for in-flight work and never rejects on failure; `flush()` resolves only after pending debounced work is written.

## Tests run
- `npm test` — 10 pass, 0 fail (ran 5 times, stable).

## Assumptions
- Debounce semantics are preserved: only the latest value scheduled within the debounce window is saved (intermediate values are intentionally dropped); the latest value must be saved eventually — that is what the chain guarantees.
- `onError` is called for each failed save; `saves` counts successful saves only, as before.
- No explicit typecheck script exists in `package.json` (only `npm test`); TypeScript is not installed locally and there is no network access, so typechecking was not run. Type stripping via `node --test` passes.
