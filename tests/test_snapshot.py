import sys
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "build")]
import publish  # noqa: E402
import snapshot as S  # noqa: E402


def day(d, followers, views=None):
    return {"date": d, "followers": followers, "views_last_7_days": views, "views_previous_7_days": None}


class Report(unittest.TestCase):
    def test_full_week(self):
        r = S.report([day("2027-01-02", 90), day("2027-01-03", 100), day("2027-01-10", 130, 5000)], date(2027, 1, 10))
        self.assertEqual((r["followers_gained"], r["followers_since"], r["full_week"], r["views_last_7_days"]), (30, "2027-01-03", True, 5000))

    def test_first_week_is_flagged_as_partial(self):
        r = S.report([day("2026-12-30", 100), day("2027-01-03", 97)], date(2027, 1, 3))
        self.assertEqual((r["followers_gained"], r["full_week"]), (-3, False))

    def test_missing_numbers_stay_missing(self):
        r = S.report([day("2027-01-03", 100), day("2027-01-10", None)], date(2027, 1, 12))
        self.assertIsNone(r["followers_gained"]); self.assertIsNone(r["views_last_7_days"]); self.assertTrue(r["stale"])
        self.assertIsNone(S.report([day("2027-01-03", 100)], date(2027, 1, 3))["followers_gained"])


class Take(unittest.TestCase):
    def test_refused_views_are_null_with_the_reason(self):
        def graph(path, **p):
            return (None, "HTTP 400: (#10)") if path.endswith("/insights") else ({"followers_count": 12, "media_count": 3}, None)
        with mock.patch.object(publish, "resolve_identity", return_value="1"), mock.patch.object(S, "graph", graph):
            row = S.take(datetime(2027, 1, 3, tzinfo=timezone.utc))
        self.assertEqual((row["followers"], row["views_last_7_days"]), (12, None)); self.assertIn("(#10)", row["errors"]["views_last_7_days"])
        self.assertEqual(len(S.merge([row], row)), 1)


if __name__ == "__main__":
    unittest.main()
