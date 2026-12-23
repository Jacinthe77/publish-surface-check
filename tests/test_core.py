import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from publish_surface_check import check, load_entries, stale_entries, validate_entries  # noqa: E402
from publish_surface_check.core import Entry  # noqa: E402

DATA = Path(__file__).parent.parent / "data" / "surfaces.json"


class TestDataset(unittest.TestCase):
    def setUp(self):
        self.entries = load_entries(DATA)

    def test_shipped_dataset_is_valid(self):
        self.assertEqual(validate_entries(self.entries), [])
        self.assertGreaterEqual(len(self.entries), 10)

    def test_same_feature_differs_by_surface(self):
        # The founding example: anchor exists in the app, not on the web.
        found = check(self.entries, "douyin", "interactive-space-anchor")
        by_surface = {e.surface: e.status for e in found}
        self.assertEqual(by_surface["web-creator-center"], "unsupported")
        self.assertEqual(by_surface["app-publish-page"], "supported")

    def test_unknown_is_not_a_pass(self):
        self.assertEqual(check(self.entries, "douyin", "no-such-feature"), [])

    def test_validator_rejects_rumors(self):
        rumor = Entry("douyin", "app", "x", "supported", None,
                      "not-a-date", "heard it somewhere", "high")
        errors = validate_entries([rumor])
        self.assertTrue(any("verified_at" in e for e in errors))
        self.assertTrue(any("must say how" in e for e in errors))

    def test_stale_detection(self):
        old = Entry("douyin", "app", "x", "supported", "tap it",
                    "2025-01-01", "firsthand check on device", "high")
        self.assertEqual(stale_entries([old], 90, today=date(2026, 12, 23)), [old])


if __name__ == "__main__":
    unittest.main()
