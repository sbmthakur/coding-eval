"""A small in-process LRU cache whose entries expire after a fixed TTL."""
import time
from collections import OrderedDict

_MISSING = object()


class TTLCache:
    """Least-recently-used cache with a per-entry time-to-live.

    `clock` returns the current time in seconds; it defaults to
    `time.monotonic` and is injectable so tests can control time.
    """

    def __init__(self, capacity, ttl, clock=time.monotonic):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        if ttl <= 0:
            raise ValueError("ttl must be positive")
        self.capacity = capacity
        self.ttl = ttl
        self._clock = clock
        self._data = OrderedDict()  # key -> (expires_at, value)
        self.evictions = 0

    def _expired(self, expires_at):
        return self._clock() >= expires_at

    def get(self, key, default=None):
        entry = self._data.get(key, _MISSING)
        if entry is _MISSING:
            return default
        expires_at, value = entry
        if self._expired(expires_at):
            del self._data[key]
            return default
        self._data.move_to_end(key)
        return value

    def set(self, key, value):
        if key in self._data:
            del self._data[key]
        elif len(self._data) >= self.capacity:
            self._data.popitem(last=False)
            self.evictions += 1
        self._data[key] = (self._clock() + self.ttl, value)

    def __contains__(self, key):
        return self.get(key, _MISSING) is not _MISSING

    def __len__(self):
        return len(self._data)

    def keys(self):
        """Live keys, least recently used first."""
        return [k for k, (exp, _) in self._data.items() if not self._expired(exp)]
