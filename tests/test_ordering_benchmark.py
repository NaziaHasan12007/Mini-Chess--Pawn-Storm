import unittest

from afroza_ai.ordering.benchmark import compare, fixtures, run_search, unordered
from nazia_ai.position import Position


class OrderingBenchmarkTests(unittest.TestCase):
    def test_fixtures_replay_legally(self):
        self.assertEqual([name for name, _ in fixtures()],
                         ["opening", "after-6-plies", "after-12-plies",
                          "after-18-plies"])

    def test_fixed_depth_scores_match(self):
        position = Position.initial()
        before = position.copy()
        result = compare(position, depth=2, seconds=10)
        self.assertTrue(result["scores_match"])
        self.assertTrue(result["ordered"]["completed"])
        self.assertTrue(result["unordered"]["completed"])
        self.assertIsNotNone(result["node_reduction_pct"])
        self.assertEqual(position, before)

    def test_timeout_is_marked_incomplete(self):
        result = run_search(Position.initial(), 2, unordered, seconds=0)
        self.assertFalse(result["completed"])
        self.assertIsNone(result["score"])

    def test_invalid_settings(self):
        with self.assertRaises(ValueError):
            compare(Position.initial(), depth=0)
        with self.assertRaises(ValueError):
            compare(Position.initial(), seconds=0)


if __name__ == "__main__":
    unittest.main()
