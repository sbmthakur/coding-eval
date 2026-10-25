# Solution

## Status
done

## What was wrong / what was added
`TTLCache` tracked every key in the `OrderedDict` regardless of expiry, and
`set` compared the raw dict size against `capacity`, so expired entries still
consumed capacity and triggered LRU evictions (counting toward `evictions`).
`__len__` also returned the raw entry count without filtering out expired ones.

The fix adds a `_purge_expired()` helper that drops expired entries without
incrementing `evictions`, calls it in `set` before the capacity check, and makes
`__len__` count only live entries. `get`/`keys` already handled expiry correctly.

## Files changed
- `/work/ttlcache.py` — added `_purge_expired()`, purge before capacity check in
  `set`, and live-only counting in `__len__`.
- `/work/tests/test_ttlcache.py` — added tests for expired-entry capacity,
  eviction counting, and live-only length.

## Tests run
- `python3 -m unittest discover -s tests -v` — passed (7 tests, OK)

## Assumptions
- Overwriting an existing key is not treated as an eviction (TTL is refreshed),
  which the existing `test_overwrite_refreshes_ttl` test relies on.
