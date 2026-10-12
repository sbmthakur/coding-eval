# Solution

## Status
done

## What was wrong / what was added
Fixed TTL cache bug where expired entries were incorrectly counted toward capacity and would get evicted even when live entries existed. The fix ensures expired entries don't count toward capacity, are cleaned up before eviction decisions, and that `__len__()` only counts live entries.

## Files changed
- `ttlcache.py` - Complete rewrite to fix expiration handling

## Tests run
- `python3 -m unittest discover -s tests` — passed

## Assumptions
- None