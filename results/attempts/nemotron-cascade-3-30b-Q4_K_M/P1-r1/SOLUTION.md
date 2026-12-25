# Solution

## Status
done

## What was wrong / what was added
`TTLCache.set()` inserted new entries without first dropping expired ones, so stale entries still occupied capacity and were evicted as if they were live, incrementing `evictions`. `len()` also counted expired entries. The fix:

- Added `TTLCache._purge_expired()`, which collects expired keys into a list (no mutation during iteration) and deletes them without touching `evictions`.
- `set()` now deletes an existing key (preserving LRU re-set semantics), purges expired entries, then checks `len(self._data) >= capacity` before `popitem(last=False)` and `evictions += 1` — so only live entries force an eviction.
- `__len__()` now sums only entries whose expiry hasn't passed (`not self._expired(exp)`); `keys()` already filtered expired keys.

## Files changed
- `/work/ttlcache.py` — `_purge_expired()` helper added; `set()` and `__len__()` fixed.
- `/work/tests/test_ttlcache.py` — added two regression tests (`test_expired_entries_do_not_consume_capacity`, `test_expired_entries_do_not_count_as_evictions`); existing tests untouched.

## Tests run
- `python3 -m unittest discover -s tests -v` (from `/work`) — 6 tests, all OK.
- Standalone scenario check for PROMPT.md (capacity 3, ttl 10s, fake clock): third key survives with 4s TTL left, `evictions == 0`, `len()` excludes expired entries — passed.

## Assumptions
- Expired means `clock() >= expires_at` (consistent with existing `_expired`).
- "Dropping expired entries must not increment `evictions`" applies to expired-entry drops only; dropping a live LRU entry on a full cache still increments `evictions` (covered by existing `test_least_recently_used_is_evicted`).
