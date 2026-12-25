# Solution

## Status
done

## What was wrong / what was added

`TTLCache.set` evicted the least-recently-used entry unconditionally whenever
the cache was at capacity, even if that entry was already expired. Expired
entries therefore occupied capacity: fresh inserts could evict live entries
(or count evictions) even though nothing live had to be dropped. `get`/`__contains__`
already removed expired entries, but `set` did not purge them, and `len(cache)`
reported all `_data` entries including expired ones.

Changes in `ttlcache.py`:

- Added `_purge_expired()`, which drops expired entries without touching `evictions`
  (a purge is not an eviction).
- `set` now purges expired entries before checking capacity, so only live entries
  count toward capacity; when a live entry must still be evicted, it is popped
  from the LRU end and `evictions` is incremented as before.
- `__len__` counts only entries whose TTL has not elapsed.

`get`/`__contains__` already dropped expired entries without counting evictions,
so their behavior is unchanged.

## Files changed

- `ttlcache.py` — expired-entry purge in `set`, live-only `__len__`, new `_purge_expired` helper.
- `tests/test_ttlcache.py` — added regression tests: expired entries don't occupy
  capacity (the capacity-3/ttl-10 example), expired drops aren't evictions, and
  `len` counts live entries only.

## Tests run

- `python3 -m unittest discover -s tests -v` — 7 tests, all passed (4 existing +
  3 new).
- Manual reproduction of the exact scenario from the task (capacity 3, ttl 10,
  insert a/b at t=0, c at t=5, insert d/e at t=11): `c` survives with 4s left,
  `len(c)` is 3 (live only), and `evictions` stays 0.

## Assumptions

- Expired entries are considered dead at exactly their expiry time
  (`clock() >= expires_at`), matching the existing `get` semantics, so a
  `set` at exactly the expiry instant purges the entry rather than refreshing it.
- Capacity enforcement only evicts live entries; purging expired ones is free
  and never increments `evictions`.
