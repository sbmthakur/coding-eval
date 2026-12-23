# Solution

## Status
done

## What was wrong / what was added
`TTLCache.set` checked capacity against the raw stored entry count, including expired entries, so inserting into a cache full of expired entries evicted the least-recently-used (possibly live) entry and counted it in `evictions`. `__len__` likewise reported all stored entries. Added a `_purge_expired` helper that removes expired entries without counting them as evictions; `set`, `__len__`, and `keys` now purge expired entries first, so only live entries count toward capacity and `len`, and only evicting a live entry increments `evictions`.

## Files changed
- `ttlcache.py` — Added `_purge_expired`; `set` purges expired entries before the capacity/eviction check, `__len__` purges before counting, and `keys` purges before listing.
- `tests/test_ttlcache.py` — Added regression tests: expired entries do not evict live entries (the reported scenario), `len`/`keys` count only live entries, eviction still counts when full of live entries, and overwriting an expired key is not an eviction.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (8 tests)

## Assumptions
- none
