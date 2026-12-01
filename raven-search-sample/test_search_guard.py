import unittest
from unittest.mock import Mock

from search_guard import Outcome, Reply, SearchGuard, retry_seconds


class SearchGuardTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.fetch = Mock(return_value=Reply(200, ("fictional listing",)))
        self.guard = SearchGuard(
            self.fetch, clock=lambda: self.now, wall_clock=lambda: self.now,
        )

    def test_exact_cache_hit_makes_no_extra_request(self):
        self.assertEqual(self.guard.search("job").mode, "fresh")
        self.assertEqual(self.guard.search(" job ").mode, "cache")
        self.fetch.assert_called_once_with("job")

    def test_cache_expires(self):
        self.guard.search("job")
        self.now = 900
        self.assertEqual(self.guard.search("job").mode, "fresh")
        self.assertEqual(self.fetch.call_count, 2)

    def test_retry_after_outlasts_default_and_blocks_distinct_queries(self):
        self.fetch.return_value = Reply(429, retry_after="240")
        self.assertEqual(self.guard.search("one"), Outcome("rate_limited", retry_in=240))
        self.now = 239
        self.assertEqual(self.guard.search("two"), Outcome("cooldown", retry_in=1))
        self.assertEqual(self.fetch.call_count, 1)
        self.fetch.return_value = Reply(200)
        self.now = 240
        self.assertEqual(self.guard.search("two").mode, "fresh")
        self.assertEqual(self.fetch.call_count, 2)

    def test_failed_fetch_does_not_replace_or_block_fresh_cache(self):
        cached = self.guard.search("one")
        self.fetch.return_value = Reply(429)
        self.guard.search("two")
        self.assertEqual(self.guard.search("one"), Outcome("cache", cached.rows))
        self.assertEqual(self.fetch.call_count, 2)

    def test_retry_after_parses_http_date_and_falls_back_on_invalid(self):
        self.assertEqual(retry_seconds("Thu, 01 Jan 1970 00:05:00 GMT", 0, 180), 300)
        self.assertEqual(retry_seconds("bad date", 0, 180), 180)
        self.assertEqual(retry_seconds("10", 0, 180), 180)
        self.assertEqual(retry_seconds(None, 0, 180), 180)

    def test_cache_has_a_capacity(self):
        guard = SearchGuard(self.fetch, clock=lambda: self.now, capacity=2)
        for query in ("one", "two", "one", "three", "one"):
            guard.search(query)
        self.assertEqual(self.fetch.call_count, 3)
        self.assertEqual(guard.search("two").mode, "fresh")
        self.assertEqual(self.fetch.call_count, 4)

    def test_error_is_not_a_successful_empty_result(self):
        self.fetch.side_effect = [Reply(503), Reply(200)]
        self.assertEqual(self.guard.search("one"), Outcome("upstream_error"))
        self.assertEqual(self.guard.search("one"), Outcome("fresh"))


if __name__ == "__main__":
    unittest.main()
