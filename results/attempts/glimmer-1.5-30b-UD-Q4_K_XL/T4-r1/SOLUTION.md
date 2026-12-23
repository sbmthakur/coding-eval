# Solution

## Status
done

## What was wrong / what was added
`run()` returned immediately while a save was in flight, so a debounce timer firing during a save left the pending value stranded with no timer to retry it. On error it also never cleared `inFlight`, permanently blocking all later saves, and `flush()` returned as soon as it saw an in-flight save. Replaced this with a single serialized drain loop: it saves the latest pending value sequentially, waits for any in-flight drain before starting another, re-checks for pending work after each save (respecting a still-pending debounce timer, or saving immediately if the timer already fired / `flush()` cancelled it), routes save failures to `onError` without clearing/stopping subsequent work, and `flush()` awaits the drain so it only resolves after all previously scheduled work succeeds or fails.

## Files changed
- `src/autosave.ts` — serialized drain loop with proper error handling and `flush()` waiting.
- `test/autosave.test.ts` — regression tests for scheduling during a save, timer firing during a save, error recovery, and `flush()` waiting / not rejecting.

## Tests run
- `npm test` — passed (8 tests).

## Assumptions
- A value scheduled while a save is in flight still respects its debounce timer if that timer has not fired yet; if the timer fires during the save, the next save runs as soon as the in-flight save settles. `flush()` bypasses the timer as before.
- `none` beyond the above.
