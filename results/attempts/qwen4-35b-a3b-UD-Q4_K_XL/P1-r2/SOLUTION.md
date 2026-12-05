# Solution

## Status
done

## What was wrong / what was added
`TTLCache.set` treated expired entries as if they were still occupying
capacity. When the internal `OrderedDict` was full of expired-but-not-yet-removed
entries, `set` would evict (and count as an eviction) the oldest live entry via
`popitem(last=False)`, discarding a fresh value while stale ones sat in the map.
Separately, `__len__` returned `len(self._data)`, which counted expired entries too.

Fix: added `_purge_expired()`, which drops all entries whose `expires_at` has been
reached. `set` now calls `_purge_expired()` before deciding whether it must evict, so
expired entries never consume capacity and removing them never increments `evictions`.
`__len__` now counts only entries whose `expires_at` is still in the future. The
existing `_expired` boundary (`clock() >= expires_at`) is reused for consistency, so
purging and length agree with `get`/`keys` about what "expired" means.

## Files changed
- `ttlcache.py` — added `_purge_expired()`; `set` purges expired entries first;
  `__len__` now counts only live entries.
- `tests/test_ttlcache.py` — added tests: expired entries don't take capacity,
  dropping an expired entry isn't an eviction, LRU eviction among live entries,
  and `len` counts only live entries.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (8 tests, OK)

## Assumptions
- Expired entries are only physically removed during `set` (via purge) or on `get`
  of that key (existing behavior). `__len__` and `keys()` report the live count
  without mutating the map, so reads are side-effect free.
- An overwrite of a key that still exists (live or expired) is not counted as an
  eviction; after purging, an expired key is treated as absent, so re-setting it
  neither evicts nor increments `evictions`.
