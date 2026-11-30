# Solution

## Status
done

## What was wrong / what was added
`TTLCache.set` counted expired entries against capacity (`len(self._data) >= self.capacity`), so a cache full of expired entries would evict a live least-recently-used entry instead of just dropping the expired ones. `len(cache)` also reported expired entries. Fixed by purging expired entries before the capacity check in `set` (purging never increments `evictions`), and by making `__len__` (and `keys()`) report only live entries.

## Files changed
- `ttlcache.py` — added `_purge_expired()`; `set` purges expired entries before the capacity check (evicting a live LRU entry only if still over capacity); `__len__` purges and returns the live count; `keys()` purges and returns live keys.
- `tests/test_ttlcache.py` — added regression tests: expired entries don't consume capacity and aren't counted as evictions, and `len` counts only live entries.

## Tests run
- `python3 -m unittest discover -s tests` — passed (6 tests)

## Assumptions
- Dropping an expired entry (via `set` purge, `get`, `__len__`, `keys`) never increments `evictions`; only evicting a live entry does.
- `keys()` now purges expired entries as a side effect, consistent with `__len__` and `get`.
