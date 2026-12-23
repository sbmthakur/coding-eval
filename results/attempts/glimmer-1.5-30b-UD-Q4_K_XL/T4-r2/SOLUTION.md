# Solution

## Status
done

## What was wrong / what was added
Two bugs in `AutoSaver`: (1) when the debounce timer fired while a save was in flight, `run()` returned early and cleared the timer, stranding any newer pending value forever; (2) the `catch` path never cleared `inFlight`, so one failed save permanently blocked all later saves. `flush()` also returned as soon as it saw an in-flight save. The save logic was rewritten as a serialized `startIfNeeded()` pump: pending work stays queued during a save and is started when the save settles (immediately if the debounce already elapsed, otherwise when the timer fires), `inFlight` is always cleared on settle, failures go to `onError` (guarded against throwing handlers) and never reject, and `flush()` drains until no in-flight or pending work remains.

## Files changed
- `src/autosave.ts` — serialized save pump that drains pending work after in-flight saves, always clears `inFlight` on success/failure, and a `flush()` that waits for all scheduled work without rejecting.
- `test/autosave.test.ts` — regression tests: saves scheduled during an in-flight save (including coalescing and debounce timing), recovery after failure, `flush()` waiting for in-flight plus newer pending values, `flush()` resolving on failure, synchronously throwing saves, and throwing `onError`.

## Tests run
- `npm test` — passed (12 tests)

## Assumptions
- `flush()` draining until the saver is completely idle is acceptable, i.e. it may also wait for values scheduled while it was waiting for an in-flight save, not only values scheduled before the `flush()` call.
- A value scheduled during an in-flight save should still respect the remaining debounce delay if the save finishes before the timer fires.
