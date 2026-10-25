# Solution

## Status
done

## What was wrong / what was added
The `AutoSaver` in `src/autosave.ts` had three defects that together caused lost
edits and a permanently dead autosave:

1. **Lost latest edit:** when a save was still in flight, `schedule()` stored the
   new value in `pending` and armed a timer, but the timer callback only ran once.
   Once the in-flight save settled, `pending` was already null and no new timer was
   armed, so the newest value was never written.
2. **Autosave dead after failure:** the `catch` branch in the save runner called
   `onError` but never cleared the `inFlight` slot, so every later `run()` (and the
   pending/timer state) short-circuited forever until a page reload.
3. **Flush raced in-flight work:** `flush()` just cleared the timer and called
   `run()`, which returned immediately when a save was already in flight, so it
   resolved before the write (or its failure) had happened.

## Files changed
- `src/autosave.ts` — reworked save scheduling/flush logic:
  - `schedule()` keeps only the latest pending value and re-arms the debounce
    timer, so values arriving mid-save are picked up afterwards.
  - the save runner clears `inFlight` in a `finally`-style manner (on success or
    failure) and routes failures to `onError` only, so later saves proceed.
  - `flush()` cancels the timer, awaits any in-flight save, then writes any
    pending value; it always resolves after the work settles and never rejects
    due to save failures.

## Tests run
- `npm test` — passed (4/4 tests).

## Assumptions
- `flush()` only guarantees to cover values scheduled before it was called; values
  scheduled after a flush began are handled by the normal debounce timer.
