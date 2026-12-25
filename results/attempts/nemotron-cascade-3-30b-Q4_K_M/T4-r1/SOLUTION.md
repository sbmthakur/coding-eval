# Solution

## Status
done

## What was wrong / what was added
`src/autosave.ts` was rewritten around a single serialized save queue.

Root causes of the original bug: `run()` returned early whenever `inFlight` was set,
so a value set by `schedule()` while a save was in flight was dropped, and on a
save failure `inFlight` was never reset to `null`, which permanently disabled
autosave (every later `run()`/flush returned early and nothing else was ever
saved).

The redesign keeps `save`, `delayMs`, `onError`, `timer`, `pending`, `inFlight`
(kept for busy tracking), `saves`, and adds `busy` based on `inFlight`/`pending`/
`timer`:

- `schedule(value)` stores the latest value in `pending` and (re)starts the one
  debounce timer. Only the latest value is saved, so per-value readiness is not
  tracked.
- `flush()` clears the timer, pulls the current `pending` value, and awaits
  `this.chain`, the tail of the save chain, so it resolves only after every save
  queued before it finished or failed. It never rejects.
- Saves run strictly sequentially: each queued save chains onto `this.chain`
  (`this.queued` counts queued-but-unfinished saves for `busy`).
- `saveValue()` awaits `save`, increments `saves` only on success, and on error
  calls `onError` inside its own try/catch (a throwing `onError` is swallowed)
  and never rejects, so failures are isolated and later saves always run.
- `busy` getter: `pending !== null || timer !== null || queued > 0` (`inFlight`
  is kept and used to track the running save for busy reporting).

## Files changed
- `src/autosave.ts` — replaced implementation with the serialized save queue,
  debounce timer, error-isolated `saveValue`, and `flush()` awaiting the chain.

## Tests run
- `npm test` — 4 passed, 0 failed (all existing `test/autosave.test.ts` tests).
- `node --test /tmp/autosave-extra.test.ts` — 6 passed, 0 failed (added
  regression checks: latest-save-wins under concurrency, no concurrent saves,
  flush waits for in-flight saves without resolving early, error isolation to
  `onError`, `flush()` never rejects, throwing `onError` does not stop later
  saves, no concurrency across 30 debounce bursts with `maxActive === 1`).

## Assumptions
- `flush()` must not reject even if `save` rejects; the failure is reported to
  `onError` instead. `busy` uses `queued > 0` (queued saves) alongside `pending`
  and `timer` so it is true during both queued and in-flight work.
