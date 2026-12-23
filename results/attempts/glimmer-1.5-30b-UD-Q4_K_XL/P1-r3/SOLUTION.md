# Solution

## Status
done

## What was wrong / what was added
`set()` checked `len(self._data) >= capacity` and evicted the LRU entry without first removing expired entries, so stale entries occupied capacity, could cause a still-live entry to be evicted, and dropping an expired entry was counted in `evictions`. `__len__` likewise returned the raw number of stored entries, including expired ones. Added a `_purge_expired()` helper that drops all expired entries (without touching `evictions`) and calls it at the start of `set()` (before the capacity/eviction check), and in `__len__`/`keys()` so they report only live entries. After purging, any remaining LRU eviction is of a live entry and is still counted.

## Files changed
- `ttlcache.py` — added `_purge_expired()`; `set()` purges expired entries before checking capacity; `__len__` and `keys()` purge expired entries before reporting.
- `tests/test_ttlcache.py` — added tests for the reported scenario, expired-entry-not-an-eviction, a live LRU with an expired entry elsewhere, and `len()` counting only live entries.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (8 tests)

## Assumptions
- none
