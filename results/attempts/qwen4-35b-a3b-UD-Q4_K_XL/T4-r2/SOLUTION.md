# Solution

## Status
done

## What was wrong / what was added
Two bugs in `src/autosave.ts`. (1) When `schedule()` was called while a save was
already running, `run()` returned early (`if (this.inFlight) return;`) and left
the value in `pending` with no timer to retry — so the latest edit was lost
until the next keystroke. (2) In the `catch` path `this.inFlight` was never
reset, so the rejected-promise guard permanently blocked every later save.
Additionally, `flush()` awaited `run()`, which returned immediately when a save
was in flight, so `flush()` resolved before everything scheduled was written.

The rewrite serializes work through a promise chain: every pump appends a
`drain()` loop onto `chain`, which saves the latest pending value repeatedly
until none is left, respecting the debounce pause (if a timer is still counting
down, the loop stops and the timer triggers the next drain). `pending` is
nulled synchronously when consumed, so no value is saved twice. Save failures
are routed to `onError` inside `try/catch/finally` — the chain has a
`.catch` guard so even a throwing `onError` can never stall later saves or
reject `flush()`. `flush()` clears the timer, pumps unconditionally (closing a
microtask-window gap where a drain had just broken on a pending timer), then
awaits the chain — so it resolves only once everything scheduled before it has
been written or failed. `busy` now means "pending, saving, or timer armed".

## Files changed
- `src/autosave.ts` — replaced the broken `inFlight`/`run()` logic with a
  serialized `chain` + `drain()` loop; fixed `flush()` to await the full chain;
  fixed error recovery so later saves still run.
- `test/autosave.test.ts` — added 4 new tests (existing tests untouched):
  edit during an in-flight save is eventually saved with `maxActive === 1`;
  a failed save reports to `onError` and does not stop later saves; `flush()`
  waits for the in-flight save plus values scheduled during it; `flush()`
  never rejects when the save it overlaps fails.

## Tests run
- `npm test` — passed: 8 tests, 8 pass, 0 fail (includes `test/helpers.ts`
  being listed as a passing "test" file, as in the baseline).
- `node /tmp/opencode/edge.ts` — extra edge-case script (burst typing during a
  slow save, concurrent flushes, repeated failures then recovery, empty flush):
  all passed; no concurrent saves (`maxActive === 1`), latest value always
  saved last.

## Assumptions
- Under debounce semantics, a value overwritten by a newer `schedule()` call
  before its save starts is expected to be discarded; only the latest value
  must be saved eventually (the task requirement states this explicitly).
- `saves` keeps counting successful saves only (matching existing test
  expectations); failures go to `onError` and are not counted.
- No `tsc` is available offline (`npx tsc` fails with ENOTCACHED); Node 26's
  type stripping runs the sources directly, so typechecking could not be run
  separately.