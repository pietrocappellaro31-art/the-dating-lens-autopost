import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import publish  # noqa: E402


def post(i, slot, **kw):
    d = {"id": f"TDL-{i:04d}", "slot_utc": slot, "video": "media/x.mp4", "approved": True, "state": "queued", "caption": "c"}
    d.update(kw)
    return d


class Choose(unittest.TestCase):
    def t(self, s):
        return publish.parse_utc(s)

    def test_nothing_due_before_slot(self):
        p, why = publish.choose({"posts": [post(1, "2026-12-10T12:00:00Z")]}, self.t("2026-12-10T11:50:00Z"))
        self.assertIsNone(p)

    def test_due_in_window(self):
        p, _ = publish.choose({"posts": [post(1, "2026-12-10T12:00:00Z")]}, self.t("2026-12-10T12:07:00Z"))
        self.assertEqual(p["id"], "TDL-0001")

    def test_stale_marked_missed_not_dumped(self):
        data = {"posts": [post(1, "2026-12-10T08:00:00Z")]}
        p, _ = publish.choose(data, self.t("2026-12-10T12:07:00Z"))
        self.assertIsNone(p)
        self.assertEqual(data["posts"][0]["state"], "missed")

    def test_unapproved_never_published(self):
        p, _ = publish.choose({"posts": [post(1, "2026-12-10T12:00:00Z", approved=False)]}, self.t("2026-12-10T12:07:00Z"))
        self.assertIsNone(p)

    def test_unknown_freezes(self):
        data = {"posts": [post(1, "2026-12-10T11:00:00Z", state="unknown", published_at="2026-12-10T11:07:00Z"),
                          post(2, "2026-12-10T12:00:00Z")]}
        p, why = publish.choose(data, self.t("2026-12-10T12:07:00Z"))
        self.assertIsNone(p)
        self.assertIn("frozen", why)

    def test_daily_cap(self):
        posts = [post(i, f"2026-12-10T{12 + i:02d}:00:00Z", state="published", published_at=f"2026-12-10T{12 + i:02d}:05:00Z")
                 for i in range(9)]
        posts.append(post(99, "2026-12-10T21:30:00Z"))
        p, why = publish.choose({"posts": posts}, publish.parse_utc("2026-12-10T21:37:00Z"))
        self.assertIsNone(p)
        self.assertIn("daily cap", why)

    def test_one_per_run_earliest_first(self):
        data = {"posts": [post(2, "2026-12-10T12:30:00Z"), post(1, "2026-12-10T12:00:00Z")]}
        p, _ = publish.choose(data, self.t("2026-12-10T12:37:00Z"))
        self.assertEqual(p["id"], "TDL-0001")


class EasternDay(unittest.TestCase):
    def test_winter_and_summer(self):
        self.assertEqual(str(publish.eastern_day(publish.parse_utc("2026-12-11T03:30:00Z"))), "2026-12-10")
        self.assertEqual(str(publish.eastern_day(publish.parse_utc("2026-07-11T03:30:00Z"))), "2026-07-10")
        self.assertEqual(str(publish.eastern_day(publish.parse_utc("2026-07-11T04:30:00Z"))), "2026-07-11")


class PublishFlow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        (root / "media").mkdir()
        (root / "media" / "x.mp4").write_bytes(b"video")
        self.posts = root / "posts.json"
        self.posts.write_text(json.dumps({"posts": [post(1, "2026-12-10T12:00:00Z")]}))
        self.p1 = mock.patch.object(publish, "POSTS", self.posts)
        self.p2 = mock.patch.object(publish, "ROOT", root)
        self.p1.start(); self.p2.start()
        os.environ.update({"TDL_NOW": "2026-12-10T12:07:00Z", "RAW_BASE": "https://raw.example/x", "IG_ACCESS_TOKEN": "t"})

    def tearDown(self):
        self.p1.stop(); self.p2.stop(); self.tmp.cleanup()
        for k in ("TDL_NOW", "PUBLISH_ENABLED", "IG_ACCESS_TOKEN", "RAW_BASE"):
            os.environ.pop(k, None)

    def fake_api(self, calls, username="thedatinglens_"):
        def f(method, path, token, params=None, version=None):
            calls.append((method, path, dict(params or {})))
            if path == "me":
                return {"user_id": "178", "username": username, "account_type": "MEDIA_CREATOR"}
            if path.endswith("/media"):
                return {"id": "C1"}
            if path == "C1":
                return {"status_code": "FINISHED"}
            if path.endswith("/media_publish"):
                return {"id": "M1"}
            raise AssertionError(path)
        return f

    def test_paused_by_default(self):
        calls = []
        with mock.patch.object(publish, "api", self.fake_api(calls)):
            publish.main(["--publish"])
        self.assertEqual(calls, [])
        self.assertEqual(json.loads(self.posts.read_text())["posts"][0]["state"], "queued")

    def test_publishes_when_enabled(self):
        os.environ["PUBLISH_ENABLED"] = "true"
        calls = []
        with mock.patch.object(publish, "api", self.fake_api(calls)):
            rc = publish.main(["--publish"])
        self.assertEqual(rc, 0)
        st = json.loads(self.posts.read_text())["posts"][0]
        self.assertEqual((st["state"], st["media_id"]), ("published", "M1"))
        media_call = next(c for c in calls if c[1].endswith("/media"))
        self.assertEqual(media_call[2]["media_type"], "REELS")
        self.assertTrue(media_call[2]["video_url"].endswith("media/x.mp4"))

    def test_wrong_account_refused(self):
        os.environ["PUBLISH_ENABLED"] = "true"
        calls = []
        with mock.patch.object(publish, "api", self.fake_api(calls, username="someoneelse")):
            rc = publish.main(["--publish"])
        self.assertEqual(rc, 1)
        self.assertFalse(any(c[1].endswith("media_publish") for c in calls))

    def test_checksum_mismatch_blocks(self):
        os.environ["PUBLISH_ENABLED"] = "true"
        d = json.loads(self.posts.read_text()); d["posts"][0]["video_sha256"] = "0" * 64
        self.posts.write_text(json.dumps(d))
        calls = []
        with mock.patch.object(publish, "api", self.fake_api(calls)):
            rc = publish.main(["--publish"])
        self.assertEqual(rc, 1)
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
