# Solution

## Status
done

## What was wrong / what was added
`TTLCache.set()` counted every stored entry against capacity, including ones
whose TTL had already elapsed, so an expired entry could force a live entry to
be evicted (and incrementing `evictions`). `__len__` also returned the raw
number of stored entries, including expired ones. The fix adds a
`_purge_expired()` helper that drops expired entries silently (without counting
an eviction) and is called at the top of `set()`, so only live entries compete
for capacity; `__len__` now counts only live entries.

## Files changed
- `ttlcache.py` — added `_purge_expired()`; `set()` purges expired entries before
  checking capacity and only counts a real LRU eviction in `evictions`;
  `__len__` reports only live entries.
- `tests/test_ttlcache.py` — added tests for expired entries not taking capacity,
  `len` counting only live entries, and live-entry eviction still counting.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (7 tests)

## Assumptions
- Dropping an expired entry (via purge in `set` or in `get`) is never an eviction,
  matching the task's wording.
