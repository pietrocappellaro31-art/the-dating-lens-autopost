import hashlib
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import publish  # noqa: E402

H = lambda b: hashlib.sha256(b).hexdigest()
CAPTION = "Attraction is not compatibility.\n\n#thedatinglens"
VIDEO = b"video-bytes"


def post(i, slot, **kw):
    d = {"id": f"TDL-{i:04d}-v1", "type": "reel", "content_id": f"TDL-{i:04d}", "scheduled_utc": slot,
         "media": [f"media/TDL-{i:04d}.mp4"], "caption_file": f"build/captions/TDL-{i:04d}.txt",
         "status": "approved", "approval_id": f"founder-2026-12-09-TDL-{i:04d}", "ai_generated": True,
         "audio_kind": "synthetic_narration",
         "asset_hashes": {f"media/TDL-{i:04d}.mp4": H(VIDEO), "caption": H(CAPTION.encode())}}
    d.update(kw)
    return d


def manifest(posts, **kw):
    m = {"brand": "the-dating-lens", "expected_handle": "thedatinglens_",
         "media_base": "https://raw.githubusercontent.com/pietrocappellaro31-art/the-dating-lens-autopost/main/",
         "publishing_enabled": False, "selftest_image": "media/selftest.jpg", "posts": posts}
    m.update(kw)
    return m


T = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


class Selection(unittest.TestCase):
    def test_not_due_before_slot(self):
        due, missed = publish.select_due(manifest([post(1, "2026-12-14T17:00:00Z")]), T("2026-12-14T16:50:00Z"))
        self.assertEqual((due, missed), ([], []))

    def test_due_within_grace(self):
        due, _ = publish.select_due(manifest([post(1, "2026-12-14T12:00:00Z")]), T("2026-12-14T15:00:00Z"))
        self.assertEqual(len(due), 1)

    def test_missed_after_grace_never_dumped(self):
        due, missed = publish.select_due(manifest([post(1, "2026-12-14T12:00:00Z")]), T("2026-12-14T20:30:00Z"))
        self.assertEqual((len(due), len(missed)), (0, 1))

    def test_missed_from_earlier_eastern_day(self):
        # 23:00 ET slot on the 14th, run at 01:00 ET on the 15th -> missed (different Eastern day)
        due, missed = publish.select_due(manifest([post(1, "2026-12-15T04:00:00Z")]), T("2026-12-15T06:00:00Z"))
        self.assertEqual((len(due), len(missed)), (0, 1))

    def test_daily_cap(self):
        posts = [post(i, f"2026-12-14T{12 + i:02d}:00:00Z", status="published", published_id=str(i),
                      published_at_utc=f"2026-12-14T{12 + i:02d}:05:00+00:00") for i in range(9)]
        posts.append(post(99, "2026-12-14T21:30:00Z"))
        due, _ = publish.select_due(manifest(posts), T("2026-12-14T21:40:00Z"))
        self.assertEqual(due, [])

    def test_unknown_outcome_freezes(self):
        posts = [post(1, "2026-12-14T12:00:00Z", status="needs_reconciliation"), post(2, "2026-12-14T13:00:00Z")]
        due, _ = publish.select_due(manifest(posts), T("2026-12-14T13:10:00Z"))
        self.assertEqual(due, [])

    def test_unapproved_ignored(self):
        due, _ = publish.select_due(manifest([post(1, "2026-12-14T12:00:00Z", status="draft")]), T("2026-12-14T12:10:00Z"))
        self.assertEqual(due, [])


class Validation(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(publish.validate_manifest(manifest([post(1, "2026-12-14T12:00:00Z")])), [])

    def test_ai_flag_required(self):
        probs = publish.validate_manifest(manifest([post(1, "2026-12-14T12:00:00Z", ai_generated=False)]))
        self.assertTrue(any("ai_generated" in p for p in probs))

    def test_wrong_media_host(self):
        probs = publish.validate_manifest(manifest([], media_base="https://example.com/"))
        self.assertTrue(probs)

    def test_path_traversal(self):
        probs = publish.validate_post(post(1, "2026-12-14T12:00:00Z", media=["../secret.mp4"]))
        self.assertTrue(any("not allowed" in p for p in probs))


class Flow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        here = Path(self.tmp.name)
        (here / "build" / "captions").mkdir(parents=True)
        (here / "build" / "captions" / "TDL-0001.txt").write_text(CAPTION + "\n")
        self.p_here = mock.patch.object(publish, "HERE", str(here))
        self.p_here.start()
        self.m = manifest([post(1, "2026-12-14T12:00:00Z")])
        self.now = T("2026-12-14T12:20:00Z")
        os.environ["IG_ACCESS_TOKEN"] = "secret-token-value"
        os.environ.pop("PUBLISH_ENABLED", None)

    def tearDown(self):
        self.p_here.stop()
        self.tmp.cleanup()
        for k in ("IG_ACCESS_TOKEN", "PUBLISH_ENABLED", "IG_USER_ID"):
            os.environ.pop(k, None)

    def graph(self, calls, username="thedatinglens_"):
        def f(path, params=None, method="GET"):
            calls.append((method, path, dict(params or {})))
            if path == "me/accounts":
                return {"data": [{"instagram_business_account": {"id": "178", "username": username}}]}
            if path.endswith("content_publishing_limit"):
                return {"data": [{"quota_usage": 0, "config": {"quota_total": 100}}]}
            if path == "178/media":
                return {"id": "C1"}
            if path == "C1":
                return {"status_code": "FINISHED"}
            if path == "178/media_publish":
                return {"id": "M1"}
            raise AssertionError(path)
        return f

    def run_publish(self, calls, username="thedatinglens_"):
        states = []
        with mock.patch.object(publish, "call_graph", self.graph(calls, username)), \
             mock.patch.object(publish, "_fetch", lambda url: VIDEO):
            rc = publish.run_publish(self.m, self.now, persist_fn=lambda msg: states.append(msg))
        return rc, states

    def test_paused_by_default_touches_nothing(self):
        calls = []
        rc, _ = self.run_publish(calls)
        self.assertEqual((rc, calls), (0, []))

    def test_publishes_with_ai_flag_and_persists_before_publish(self):
        os.environ["PUBLISH_ENABLED"] = "true"
        calls = []
        rc, states = self.run_publish(calls)
        self.assertEqual(rc, 0)
        p = self.m["posts"][0]
        self.assertEqual((p["status"], p["published_id"]), ("published", "M1"))
        create = next(c for c in calls if c[1] == "178/media")
        self.assertEqual(create[2]["media_type"], "REELS")
        self.assertEqual(create[2]["is_ai_generated"], "true")
        self.assertLess(states.index("TDL-0001-v1 publish_pending"), states.index("TDL-0001-v1 published"))

    def test_wrong_account_stops(self):
        os.environ["PUBLISH_ENABLED"] = "true"
        calls = []
        rc, _ = self.run_publish(calls, username="someoneelse")
        self.assertEqual(rc, 1)
        self.assertFalse(any(c[1].endswith("media_publish") for c in calls))

    def test_tampered_video_blocked(self):
        os.environ["PUBLISH_ENABLED"] = "true"
        calls = []
        with mock.patch.object(publish, "call_graph", self.graph(calls)), \
             mock.patch.object(publish, "_fetch", lambda url: b"different"):
            publish.run_publish(self.m, self.now, persist_fn=lambda msg: None)
        self.assertNotEqual(self.m["posts"][0]["status"], "published")
        self.assertFalse(any(c[1].endswith("media_publish") for c in calls))

    def test_token_redacted(self):
        self.assertNotIn("secret-token-value", publish.redact("error with secret-token-value inside"))


if __name__ == "__main__":
    unittest.main()
