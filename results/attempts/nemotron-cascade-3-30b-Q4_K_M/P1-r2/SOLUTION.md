# Solution

## Status
done

## What was wrong / what was added
In `TTLCache.set`, when the cache was at capacity it blindly evicted the least-recently-used entry via `popitem` and incremented `evictions` — even when that entry was already expired. In the reported scenario (capacity 3, ttl 10s), setting the two fresh keys after the first two had expired popped the still-live key `c` instead of the expired `a`/`b`. Fixed by purging all expired entries first (which frees capacity without counting as evictions), and only evicting — and counting — a live entry when the cache is still full after purging. `__len__` now counts only live (non-expired) entries instead of every entry in storage.

## Files changed
- `ttlcache.py` — added `_purge_expired()` helper; `set()` purges expired entries before the capacity check; `evictions` only increments when a live entry is evicted; `__len__()` counts live entries only.
- `tests/test_ttlcache.py` — added `test_expired_entries_do_not_evict_live_entries` and `test_len_counts_only_live_entries`.

## Tests run
- `python3 -m unittest discover -s tests -v` — 6 tests, all passed.
- Real-clock reproduction of the report (capacity 3, ttl 10s, sleeps of 5s and 6s): live key survives, `evictions == 0`, `len(cache)` counts live entries only — passed.

## Assumptions
- `get()`/`__contains__()` already removed expired entries on access and didn't count them as evictions; that behavior is unchanged.
- Expired entries are purged lazily on `set` of a new key; `keys()` continues to report only live keys (unchanged).
