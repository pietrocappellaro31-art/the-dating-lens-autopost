import datetime as dt
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "promos" / "engine")]
import promo  # noqa: E402
import publish  # noqa: E402
import queue_promos as Q  # noqa: E402
from test_publish import H, T, manifest, post  # noqa: E402

LIVE = {"enabled": True, "products": {"book": {"on_sale": True, "url": "https://example.com/b", "bio_link_checked": "2027-01-04"}}}
JPG = b"jpg-bytes"
CAP = "Hello.\n\n#thedatinglens"


def pic(kind, slot, n=3, **kw):
    names = [f"promos/TDL-P900/{i}.jpg" for i in range(n if kind == "carousel" else 1)]
    return {"id": f"TDL-P900-v1-{kind}", "type": kind, "content_id": "TDL-P900", "product": "book", "scheduled_utc": slot, "media": names,
            "caption_file": "build/captions/TDL-P900.txt", "status": "approved", "approval_id": "x", "ai_generated": True,
            "asset_hashes": {**{m: H(JPG) for m in names}, "caption": H(CAP.encode())}, **kw}


def shop(value):
    real = publish._read_json
    return mock.patch.object(publish, "_read_json", lambda rel, d: value if rel.endswith("products.json") else real(rel, d))


class Gate(unittest.TestCase):
    now = T("2027-01-05T15:05:00Z")

    def due(self, posts, value=LIVE):
        with shop(value):
            return [p["id"] for p in publish.select_due(manifest(posts), self.now)[0]]

    def test_an_unknown_product_is_never_live(self):
        with shop(LIVE):
            self.assertFalse(publish.promo_live(pic("story", "2027-01-05T15:00:00Z", product="course")))

    def test_every_condition_is_needed(self):
        p = pic("carousel", "2027-01-05T15:00:00Z")
        self.assertEqual(self.due([p]), [p["id"]])
        self.assertEqual(self.due([p], {**LIVE, "enabled": False}), [])
        for k, v in (("on_sale", False), ("url", ""), ("bio_link_checked", "")):
            self.assertEqual(self.due([p], {"enabled": True, "products": {"book": {**LIVE["products"]["book"], k: v}}}), [], k)
        self.assertEqual(self.due([p], {}), [])

    def test_a_reel_ignores_the_switch_and_goes_first(self):
        r = post(1, "2027-01-05T15:01:00Z"); p = pic("carousel", "2027-01-05T15:00:00Z")
        self.assertEqual(self.due([p, r]), [r["id"], p["id"]]); self.assertEqual(self.due([p, r], {}), [r["id"]])

    def test_caps_and_freezes_are_per_format(self):
        done = [post(i, "2027-01-05T13:00:00Z", status="published", published_id="1", published_at_utc="2027-01-05T13:01:00Z") for i in range(3)]
        p = pic("carousel", "2027-01-05T15:00:00Z"); r = post(9, "2027-01-05T15:00:00Z")
        self.assertEqual(self.due(done + [p, r]), [p["id"]])
        stuck = {**p, "id": "stuck", "status": "needs_reconciliation"}
        self.assertEqual(self.due([stuck, p, r]), [r["id"]])
        shown = {**p, "id": "shown", "status": "published", "published_id": "2", "published_at_utc": "2027-01-05T14:00:00Z"}
        self.assertEqual(self.due([shown, p]), [])

    def test_validation(self):
        s = "2027-01-05T15:00:00Z"
        self.assertEqual(publish.validate_post(pic("carousel", s)) + publish.validate_post(pic("story", s)), [])
        for bad in (pic("carousel", s, 1), pic("carousel", s, 11), pic("story", s, media=["a.mp4"]), pic("carousel", s, product=None), pic("story", s, media=["../a.jpg"])):
            self.assertTrue(publish.validate_post(bad))


class Publishing(unittest.TestCase):
    def go(self, kind, fail=False):
        calls, p = [], pic(kind, "2027-01-05T15:00:00Z")

        def graph(path, params=None, method="GET"):
            calls.append((path, params or {}))
            if path == "me/accounts": return {"data": [{"instagram_business_account": {"id": "178", "username": "thedatinglens_"}}]}
            if path.endswith("limit"): return {"data": [{"quota_usage": 0, "config": {"quota_total": 100}}]}
            if path == "178/media": return {"id": f"C{len(calls)}"}
            if path == "178/media_publish":
                if fail: raise TimeoutError("network")
                return {"id": "M1"}
            return {"status_code": "FINISHED"}
        with tempfile.TemporaryDirectory() as t, shop(LIVE), mock.patch.object(publish, "HERE", t), mock.patch.object(publish, "call_graph", graph), \
             mock.patch.object(publish, "_fetch", lambda u: JPG), mock.patch.dict("os.environ", {"PUBLISH_ENABLED": "true", "IG_USER_ID": ""}):
            f = Path(t) / "build" / "captions"; f.mkdir(parents=True); (f / "TDL-P900.txt").write_text(CAP + "\n")
            publish.run_publish(manifest([p]), T("2027-01-05T15:05:00Z"), persist_fn=lambda m: None)
        return p, [x for path, x in calls if path == "178/media"]

    def test_carousel(self):
        p, made = self.go("carousel")
        self.assertEqual((p["status"], p["published_id"], len(made)), ("published", "M1", 4))
        self.assertTrue(all(m["is_carousel_item"] == "true" and "caption" not in m for m in made[:3]))
        self.assertEqual((made[3]["media_type"], len(made[3]["children"].split(",")), made[3]["caption"]), ("CAROUSEL", 3, CAP))
        self.assertNotIn("music", p)

    def test_story(self):
        p, made = self.go("story")
        self.assertEqual((p["status"], len(made), made[0]["media_type"]), ("published", 1, "STORIES")); self.assertNotIn("caption", made[0])

    def test_the_selftest_tries_both_formats_and_publishes_nothing(self):
        paths = []

        def graph(path, params=None, method="GET"):
            paths.append((path, (params or {}).get("media_type")))
            return {"id": "C1", "status_code": "FINISHED"}
        m = {**manifest([]), "selftest_image": "a.jpg"}
        with mock.patch.object(publish, "call_graph", graph), mock.patch.object(publish, "resolve_identity", lambda: "178"), \
             mock.patch.object(publish, "remaining_quota", lambda u: 100):
            self.assertEqual(publish.run_selftest(m), 0)
        self.assertLessEqual({"STORIES", "CAROUSEL"}, {t for _, t in paths}); self.assertNotIn("178/media_publish", [p for p, _ in paths])

    def test_unknown_outcome_is_never_repeated(self):
        self.assertEqual(self.go("carousel", fail=True)[0]["status"], "needs_reconciliation")

    def test_a_story_is_found_again_by_its_time(self):
        p = pic("story", "2027-01-05T15:00:00Z", last_attempt_utc="2027-01-05T15:05:00Z")
        for stamps, want in ((["2027-01-05T15:06:00Z"], "S0"), (["2027-01-05T12:00:00Z"], None), (["2027-01-05T15:06:00Z", "2027-01-05T15:07:00Z"], None)):
            with mock.patch.object(publish, "call_graph", lambda *a, **k: {"data": [{"id": f"S{i}", "timestamp": s} for i, s in enumerate(stamps)]}):
                self.assertEqual(publish.find_published("178", p), want)


class Queue(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.media = Path(t.name) / "m"; self.promos = Path(t.name) / "p"
        for i in (1, 2):
            meta = json.loads((ROOT / "promos" / f"TDL-P00{i}" / "promo.json").read_text()); d = self.promos / meta["id"]; d.mkdir(parents=True)
            (d / "promo.json").write_text(json.dumps(meta)); sha = promo.src_sha(d); meta.update(status="approved", approved_src_sha=sha); (d / "promo.json").write_text(json.dumps(meta))
            out = self.media / "promos" / meta["id"]; out.mkdir(parents=True); names = [f"{meta['id']}_{k}.jpg" for k in (1, 2, "story")]
            for n in names: (out / n).write_bytes(JPG)
            (out / "qc.json").write_text(json.dumps({"src_sha": sha, "pass": True, "slides": names[:2], "story": names[2], "files": {n: H(JPG) for n in names}}))
        self.data = manifest([])

    def run_queue(self, value=LIVE):
        with shop(value): Q.run(self.data, self.media, T("2027-01-05T12:00:00Z"), {}, self.promos)
        return [(p["id"], p["scheduled_utc"]) for p in self.data["posts"]]

    def test_one_a_day_with_its_story_and_no_repeats(self):
        want = [("TDL-P001-v1-carousel", "2027-01-05T15:00:00Z"), ("TDL-P001-v1-story", "2027-01-05T22:00:00Z"),
                ("TDL-P002-v1-carousel", "2027-01-06T15:00:00Z"), ("TDL-P002-v1-story", "2027-01-06T22:00:00Z")]
        self.assertEqual(self.run_queue(), want); self.assertEqual(self.run_queue(), want)
        self.assertEqual(publish.validate_manifest(self.data), [])

    def test_switching_off_empties_the_queue(self):
        self.run_queue(); self.assertEqual(self.run_queue({**LIVE, "enabled": False}), [])

    def test_changed_text_or_files_leave_the_queue(self):
        self.run_queue(); f = self.promos / "TDL-P001" / "promo.json"; m = json.loads(f.read_text()); m["title"] = "Other"; f.write_text(json.dumps(m))
        (self.media / "promos" / "TDL-P002" / "TDL-P002_1.jpg").write_bytes(b"x"); self.assertEqual(self.run_queue(), [])


class Copy(unittest.TestCase):
    def test_every_promo_meets_the_standard(self):
        for f in sorted((ROOT / "promos").glob("TDL-P*/promo.json")):
            m = json.loads(f.read_text()); text = json.dumps(m, ensure_ascii=False)
            self.assertEqual((m["id"], promo.lint(m), m["slides"][-1]["kind"]), (f.parent.name, [], "offer"))
            self.assertNotIn("$", text, "prices live in ops/products.json")


if __name__ == "__main__":
    unittest.main()
