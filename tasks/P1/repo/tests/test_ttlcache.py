import unittest

from ttlcache import TTLCache


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class TTLCacheTest(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()

    def test_get_returns_stored_value(self):
        c = TTLCache(2, 10, clock=self.clock)
        c.set("a", 1)
        self.assertEqual(c.get("a"), 1)

    def test_entry_expires_after_ttl(self):
        c = TTLCache(2, 10, clock=self.clock)
        c.set("a", 1)
        self.clock.advance(10)
        self.assertIsNone(c.get("a"))

    def test_least_recently_used_is_evicted(self):
        c = TTLCache(2, 10, clock=self.clock)
        c.set("a", 1)
        c.set("b", 2)
        c.get("a")
        c.set("c", 3)
        self.assertIn("a", c)
        self.assertNotIn("b", c)
        self.assertEqual(c.evictions, 1)

    def test_overwrite_refreshes_ttl(self):
        c = TTLCache(2, 10, clock=self.clock)
        c.set("a", 1)
        self.clock.advance(8)
        c.set("a", 2)
        self.clock.advance(8)
        self.assertEqual(c.get("a"), 2)


if __name__ == "__main__":
    unittest.main()
