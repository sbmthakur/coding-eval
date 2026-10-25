# Solution

## Status
done

## What was wrong / what was added
`TTLCache.set` decided whether to evict based on the raw size of the underlying
`OrderedDict`, which includes expired-but-not-yet-removed entries. A cache full
of expired entries therefore triggered an LRU eviction of a still-live entry,
and that drop was counted in `evictions`. `__len__` had the same problem: it
returned the raw dict size, so expired entries were reported as present.

Fix: `set` now purges all expired entries (without counting them as evictions)
before checking capacity, so an eviction only happens when a live entry must be
dropped, and `evictions` is only incremented in that case. `__len__` now counts
only entries whose TTL has not elapsed.

## Files changed
- `ttlcache.py` — added `_purge_expired()`; `set()` purges expired entries before
  the capacity check (and only then evicts/increments `evictions`); `__len__`
  counts only live entries.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (4 tests)
- Manual scenario from the report (capacity 3, ttl 10s: set 2 keys, +5s, set
  3rd, +6s, set 2 more) — passed: 3rd key retained, `evictions == 0`,
  `len == 3`
- Edge cases (all entries expired then refill; live LRU eviction still counted;
  mixed expired/live) — passed

## Assumptions
- None.
