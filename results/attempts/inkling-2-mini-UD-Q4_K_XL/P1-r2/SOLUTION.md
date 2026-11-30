# Solution

## Status
done

## What was wrong / what was added
`TTLCache` kept expired entries in `self._data` and treated them as live occupants of capacity. In `set`, a full cache evicted the least-recently-used entry (incrementing `evictions`) even when that entry was already expired — so fresh live entries were dropped and expiry-related drops were miscounted as evictions. `len()` also returned the raw number of stored entries, including expired ones.

Fix: added a `_purge_expired()` helper that deletes expired entries (silently, without touching `evictions`) and called it from `set` before the capacity check, from `__len__`, and from `keys`. In `set`, the eviction branch then only runs on the remaining live entries (still counted in `evictions`). `__len__` and `keys` now reflect only live entries.

## Files changed
- `ttlcache.py` — added `_purge_expired()`; `set` purges before the capacity check; `__len__` and `keys` purge before measuring.
- `tests/test_ttlcache.py` — added tests for the reported scenario (live key survives, `evictions` stays 0), `len()` counting only live entries, and expiry-during-eviction not counting as an eviction.

## Tests run
- `python3 -m unittest discover -s tests` — passed (7 tests)

## Assumptions
- An expired entry may be dropped at any time without bumping `evictions`; only drops of live entries count as evictions (overwriting an existing key never counts, as before).
- `keys()` now purges expired entries in place rather than merely filtering them, which keeps it consistent with `len()`.
