# Solution

## Status
done

## What was wrong / what was added
`TTLCache.set()` compared `len(self._data)` against `capacity` and evicted the
least-recently-used entry without checking whether it had expired. Expired
entries therefore occupied capacity and could force eviction of live entries,
and dropping an expired entry incremented `evictions` even though nothing
live was lost. `__len__` also counted expired entries.

Fix: added `_purge_expired()`, which removes all expired entries (without
touching `evictions`) and is called at the start of a new-key `set()` before
the capacity check, so only live entries count toward capacity and only true
LRU evictions of live entries increment `evictions`. `__len__` now counts
only entries whose `expires_at` is still in the future.

## Files changed
- ttlcache.py — added `_purge_expired()`; `set()` purges expired entries before
  the capacity check; `__len__` counts only live entries.
- tests/test_ttlcache.py — added tests for the reported scenario (expired
  entries don't consume capacity, no eviction counted for expired drops) and
  for `len()` counting only live entries.

## Tests run
- `python3 -m unittest discover -s tests` — passed (7 tests, OK)

## Assumptions
- Expiry comparison keeps the existing `>=` semantics (`_expired`: an entry
  expires exactly at `expires_at`), used consistently in purge and `len()`.
- Purging happens on insert of a new key; overwrite of an existing (possibly
  expired) key needs no purge since it replaces the entry in place.
