# Solution

## Status
done

## What was wrong / what was added
`run()` never cleared `inFlight` on a failed save, so every later save returned early and autosave appeared dead until reload. Also, when a save was in flight, the debounce timer's `run()` returned early and nothing re-ran after the save settled, so the latest edit scheduled during the save was lost until the next keystroke. `flush()` also awaited a single `run()`, which returns immediately while a save is in flight. Fixed by clearing `inFlight` in a `finally` (reporting failures via `onError` instead), re-running for a pending value whose debounce pause has already elapsed when a save settles, and making `flush()` drain the in-flight save plus pending values scheduled before it was called without ever rejecting.

## Files changed
- `src/autosave.ts` — fixed `run()` error handling/retry of pending values and made `flush()` wait for all pre-flush work.
- `test/autosave.test.ts` — added tests for typing during an in-flight save, debounce timing during a save, failure recovery, and `flush()` waiting for in-flight/pending work.

## Tests run
- `npm test` — passed (9 tests), run three times.

## Assumptions
- `flush()` guarantees only values scheduled before the `flush()` call; a value scheduled afterwards is left to its own debounce timer (unless its timer fires while `flush()` is still waiting, in which case it may be saved before `flush()` resolves).
- `saves` counts only successful saves, as before.
