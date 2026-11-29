import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from ledger import count_replacements, interruption_upper_bound, cross_check, summarize_bounds, event_verdict

class TestCounting(unittest.TestCase):
    def test_first_observation_is_baseline(self):
        self.assertEqual(count_replacements(["a"]), 0)
        self.assertEqual(count_replacements(["a", "a", "a"]), 0)
    def test_changes_count(self):
        self.assertEqual(count_replacements(["a", "a", "b", "b", "c"]), 2)
    def test_56_snapshots_55_replacements_shape(self):
        ids = [f"boot-{i}" for i in range(56)]
        self.assertEqual(count_replacements(ids), 55)

class TestBounds(unittest.TestCase):
    def test_upper_bound(self):
        self.assertEqual(interruption_upper_bound(100, 425), 325)
    def test_missing_endpoint_is_gap(self):
        self.assertIsNone(interruption_upper_bound(None, 425))
        s = summarize_bounds([325, None, 100])
        self.assertEqual(s["gaps"], 1); self.assertEqual(s["median_upper_bound"], 212.5)

class TestCrossCheck(unittest.TestCase):
    def test_missing_source_is_visible(self):
        out = cross_check(["e1", "e2"], ["e1"], ["e1", "e2"])
        self.assertTrue(out["e1"]["log"])
        self.assertFalse(out["e2"]["log"])  # negative evidence stays visible

class TestVerdict(unittest.TestCase):
    def test_recovered_needs_all_three(self):
        self.assertEqual(event_verdict({"detected": True, "relaunched": True, "healthy_after": True}), "recovered")
        self.assertEqual(event_verdict({"detected": True, "relaunched": True, "healthy_after": False}), "relaunched_unverified")
        self.assertEqual(event_verdict({"detected": False}), "not_detected")

if __name__ == "__main__":
    unittest.main()
