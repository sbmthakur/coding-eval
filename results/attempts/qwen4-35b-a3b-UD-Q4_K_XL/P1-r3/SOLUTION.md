# Solution

## Status
done

## What was wrong / what was added
`TTLCache.set()` treated expired entries as occupying capacity: when the cache
was full it evicted the oldest entry unconditionally (which was often already
expired) and incremented `evictions`, so live entries could be pushed out while
expired ones sat in the dict, and expired drops were miscounted as evictions.
`set()` now purges expired entries first (without counting them as evictions)
and only evicts a live LRU entry when the cache is genuinely full. `__len__`
also counted expired entries; it now counts only live ones. Added tests covering
the reported scenario, eviction counting for expired drops, and `len()`.

## Files changed
- `ttlcache.py` — added `_purge_expired()` helper; `set()` purges expired entries before the capacity check (overwrites still skip purge/eviction); `__len__` now counts only non-expired entries.
- `tests/test_ttlcache.py` — added `test_expired_entries_do_not_take_up_capacity`, `test_dropping_expired_entry_is_not_an_eviction`, and `test_len_counts_only_live_entries`.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (7 tests, OK)

## Assumptions
- Expiry uses the existing `>=` boundary (an entry is expired once the clock reaches its `expires_at`), consistent with `_expired()` and `get()`.
- `__len__` is read-only and does not purge expired entries from the underlying dict (purging still happens in `set()` and `get()`), keeping `len()` consistent with `keys()`.
