# Solution

## Status
done

## What was wrong / what was added
`set()` evicted the least-recently-used entry whenever the raw stored count reached capacity, without first dropping expired entries, so a live entry could be evicted while expired entries still occupied slots (and expired drops were conflated with evictions). `__len__` also returned the raw stored count including expired entries. Added `_purge_expired()`, which removes all expired entries without touching `evictions`; `set()` now purges before checking capacity so only a still-full cache of live entries triggers an LRU eviction, and `__len__` purges before counting so it reports only live entries.

## Files changed
- `ttlcache.py` — added `_purge_expired()` helper; `set()` purges expired entries before the capacity check; `__len__` purges expired entries before returning the count.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests)
- Manual verification script for the described scenario (capacity 3, ttl 10, staggered sets) — passed: third key retained, `len` counted only live entries, `evictions` stayed 0; also verified live LRU eviction still increments `evictions` and overwriting an expired key does not evict.

## Assumptions
- none
