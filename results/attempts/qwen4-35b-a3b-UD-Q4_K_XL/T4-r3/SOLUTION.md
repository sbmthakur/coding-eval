# Solution

## Status
done

## What was wrong / what was added
The old `run()` was a one-shot method with two defects. (1) Lost last edit: when the debounce timer fired while a save was still in flight, `run()` bailed out at `if (this.inFlight) return;`, leaving `pending` set with nothing left to reschedule it — so the latest value was never written until the next keystroke. (2) Dead autosave after a failure: the `catch` branch called `onError(err)` but never reset `this.inFlight` to `null`, so every later `run()` hit the same early return and autosave stayed broken until reload. Additionally, `flush()` only invoked `run()` once, so it could resolve while a save was still in flight or while newer pending work existed.

The fix replaces `run()` with a drain loop guarded by a `draining` flag: the loop saves the single latest `pending` value one at a time until none remain, so a value scheduled during a save is picked up by the running (or a later) loop instead of being dropped; the flag guarantees only one loop runs at a time, so saves never overlap. Per-iteration `try/catch/finally` routes every failure (including a synchronous throw from `save`) to `onError`, clears `inFlight`, and lets the loop continue, so a failed save never stops later saves. `flush()` clears the timer, calls `startDrain()` (which guarantees a loop is running), and awaits an `idle` promise resolved in the loop's `finally` — so it resolves only once everything scheduled before it has been written or failed, and never rejects. The loop also clears a redundant debounce timer when it picks up a value, keeping `busy` accurate. Five tests were added covering: no lost edit while typing during an in-flight save, no concurrent saves (`maxActive === 1`), recovery after a rejected save, `flush()` waiting for an in-flight save plus later-scheduled values, and `flush()` resolving without rejecting on failure.

## Files changed
- src/autosave.ts — replaced the one-shot `run()` with a `draining`-guarded drain loop; fixed the `inFlight`-never-cleared bug that killed autosave after a failure; made `flush()` await the drain loop's `idle` promise; clear redundant timers on pickup.
- test/autosave.test.ts — added five tests for the requirements above (existing tests untouched).

## Tests run
- `npm test` — passed (9/9 tests, 0 failures)

## Assumptions
- "The latest value passed to `schedule()` must always be saved eventually" is satisfied via the existing latest-wins single `pending` slot: a value superseded by a newer `schedule()` call is intentionally dropped (that is the documented debounce/coalescing behavior); only the most recent value is guaranteed to be saved.
- `flush()` may also wait for values scheduled *after* the `flush()` call if the drain loop picks them up before stopping; resolving later than strictly required is allowed by the "resolve only once everything scheduled before it has been written" requirement.
- No typecheck script exists in the project (tests run via `node --test` with native type stripping), so `npm test` was the only verification command available.