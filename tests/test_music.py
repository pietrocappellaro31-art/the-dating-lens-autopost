import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import publish  # noqa: E402
import trending_audio as T  # noqa: E402
from test_publish import CAPTION, H, VIDEO, manifest, post  # noqa: E402

NOW = datetime(2026, 12, 30, 12, 0, tzinfo=timezone.utc)
FACTS = {"coldplay": {"known": 150, "genres": ["pop rock", "alternative rock"]}, "lana del rey": {"known": 90, "genres": ["dream pop", "baroque pop"]},
         "carlos puebla": {"known": 20, "genres": ["nueva trova"]}, "nobody": {"known": 0, "genres": []}}


def song(i, title, artist, ads=False, seconds=200):
    return {"audio_id": str(i), "title": title, "display_artist": artist, "duration_in_ms": seconds * 1000, "audio_type": "music", "is_ads_eligible": ads}


TREND = [song(1, "Viva La Vida", "Coldplay"), song(2, "Unknown Thing", "Nobody"), song(3, "Cuba", "Carlos Puebla"),
         song(4, "Video Games", "Lana Del Rey"), song(5, "Champagne Under Christmas", "Coldplay"), song(6, "Love Short", "Coldplay", seconds=9)]
LIB = [song(90, "Peaceful Piano", "Dr. Pheel", ads=None), song(91, "Moondust", "Flow Loris", ads=True)]


def audio_api(params):
    return {"audio": LIB if params.get("search_query") else TREND}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.here = Path(self.tmp.name)
        env = mock.patch.dict(os.environ, {"IG_ACCESS_TOKEN": "secret-token-value", "PUBLISH_ENABLED": "true"})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("MUSIC_ENABLED", None)
        self.config = T.load_config("thedatinglens_")
        self.calls = []

    def engine(self, api=audio_api, config=None, facts=lambda tracks: FACTS, now=NOW):
        def call(path, params=None, method="GET"):
            self.calls.append(params)
            return api(params)
        return T.Engine(call, "thedatinglens_", config or self.config, str(self.here / "cache.json"), facts, log=lambda m: None, now=now)

    reel = {"id": "x", "text": "", "moods": {"romantic": 1.0, "calm": 1.0}, "kind": "voiceover", "sponsored": False}


class Selection(Base):
    def test_prefers_known_relevant_songs_and_filters_the_rest(self):
        titles = [c["title"] for c in self.engine().plan("178", self.reel)]
        self.assertEqual(set(titles[:2]), {"Viva La Vida", "Video Games"})
        for bad in ("Unknown Thing", "Cuba", "Champagne Under Christmas", "Love Short"):
            self.assertNotIn(bad, titles)

    def test_falls_back_to_mood_search(self):
        plan = self.engine(lambda p: {"audio": LIB if p.get("search_query") else []}).plan("178", self.reel)
        self.assertEqual({c["tier"] for c in plan}, {"library"})

    def test_api_down_gives_empty_plan(self):
        def down(params):
            raise publish.StopRun("Graph API 403")
        self.assertEqual(self.engine(down).plan("178", self.reel), [])

    def test_facts_down_never_picks_blind(self):
        def boom(tracks):
            raise RuntimeError("offline")
        plan = self.engine(facts=boom).plan("178", self.reel)
        self.assertNotIn("Unknown Thing", [c["title"] for c in plan])

    def test_no_repeat(self):
        history = [{"audio_id": "1", "artist": "Coldplay", "genres": ["pop rock"], "published_id": "m"}]
        self.assertNotIn("1", [c["audio_id"] for c in self.engine().plan("178", self.reel, history)])

    def test_seasons(self):
        for day, ok in (("2026-12-30", True), ("2027-01-01", True), ("2027-01-02", False), ("2026-12-20", False)):
            self.assertEqual(T.in_window("12-28..01-01", datetime.fromisoformat(day)), ok)

    def test_sponsored_needs_ads_clearance(self):
        plan = self.engine().plan("178", {**self.reel, "sponsored": True})
        self.assertEqual([c["audio_id"] for c in plan], ["91"])

    def test_missing_factor_hands_its_weight_over(self):
        engine = self.engine()
        t = {**engine._row(TREND[0], 1, "trending"), **FACTS["coldplay"], "performance": None}
        score, parts = engine.score(t, self.reel, [], 10, ({}, 0))
        self.assertNotIn("performance", parts)
        w = self.config["weights"]
        self.assertAlmostEqual(score, sum(w[k] * v for k, v in parts.items()) / sum(w[k] for k in parts), places=2)

    def test_performance_is_observed_only(self):
        insights = [{"media_id": f"m{i}", "metrics": {"reach": 100}} for i in range(6)] + [{"media_id": f"h{i}", "metrics": {"reach": 400}} for i in range(3)]
        history = [{"audio_id": "4", "artist": "Lana Del Rey", "genres": [], "published_id": f"h{i}"} for i in range(3)]
        index, used = T.performance_index(history, insights, 3)
        self.assertEqual((index[("song", "4")], used), (1.0, 3))
        blank = [{"media_id": "m", "metrics": {"reach": None, "views": None}}] * 5
        self.assertEqual(T.performance_index(history, blank, 3), ({}, 0))

    def test_cache_limits_requests(self):
        first = self.engine()
        first.trending("178")
        first.save_cache()
        n = len(self.calls)
        self.engine(now=NOW + timedelta(hours=1)).trending("178")
        self.assertEqual(len(self.calls), n)
        self.engine(now=NOW + timedelta(hours=9)).trending("178")
        self.assertGreater(len(self.calls), n)


class Style(Base):
    def plan(self, licensed):
        fan = {"audio_id": "7", "title": "Metamorphosis (slowed)", "ig_username": "fan_page", "duration_in_ms": 60000, "audio_type": "original_sound"}
        namesake = song(8, "Metamorphosis", "Brent Bourgeois", ads=None)

        def api(p):
            q = p.get("search_query") or ""
            if "INTERWORLD" in q:
                return {"audio": [fan, namesake] + ([song(9, "METAMORPHOSIS (Slowed)", "INTERWORLD")] if licensed else [])}
            return {"audio": [song(50, "Drift Skunk", "Company Money", ads=None)] if q == "phonk" else [] if q else TREND}
        return [c["audio_id"] for c in self.engine(api, T.load_config("thedatinglens_", style="dark_slowed")).plan("178", self.reel)]

    def test_licensed_song_goes_first(self):
        self.assertEqual(self.plan(True), ["9", "50"])

    def test_never_a_fan_upload_a_namesake_or_a_pop_hit(self):
        self.assertEqual(self.plan(False), ["50"])

    def test_artists_own_sound_counts_but_not_a_copy(self):
        w = {"title": "We Do What We Want", "artist": "Alan Fitzpatrick", "handle": "alanfitzpatrick"}
        t = {"title": "We Do What We Want ‘26", "audio_type": "original_sound"}
        self.assertTrue(T.is_wanted({**t, "artist": "alanfitzpatrick"}, w))
        self.assertFalse(T.is_wanted({**t, "artist": "alanfitzpatrick_fan"}, w))
        self.assertFalse(T.is_wanted({**t, "artist": "alanfitzpatrick"}, {k: w[k] for k in ("title", "artist")}))

    def test_wanted_list_is_looked_up_once_a_day(self):
        config = T.load_config("thedatinglens_", style="dark_slowed")
        first = self.engine(lambda p: {"audio": []}, config)
        first.wanted("178")
        first.save_cache()
        n = len(self.calls)
        self.engine(lambda p: {"audio": []}, config, now=NOW + timedelta(hours=5)).wanted("178")
        self.assertEqual(len(self.calls), n)

    def test_other_films_keep_the_channel_sound(self):
        for style in (None, "no-such-style"):
            self.assertEqual(T.load_config("thedatinglens_", style=style)["genres"], self.config["genres"])


class Config(Base):
    def test_switches(self):
        with mock.patch.dict(os.environ, {"MUSIC_ENABLED": "false"}):
            self.assertIsNone(T.load_config("thedatinglens_"))
        self.assertIsNone(T.load_config("another_channel"))

    def test_every_profile_loads_and_volumes_stay_in_range(self):
        raw = json.loads((ROOT / "ops" / "music.json").read_text())
        for name in raw["profiles"]:
            raw["channels"][name] = {"profile": name, "volumes": {"voiceover": {"music": 99, "video": 100, "range": [8, 15]}}}
        path = self.here / "music.json"
        path.write_text(json.dumps(raw))
        for name in raw["profiles"]:
            config = T.load_config(name, str(path))
            self.assertEqual(T.volumes(config, "voiceover"), {"audio_volume": 15, "video_volume": 100})
            self.assertAlmostEqual(sum(config["weights"].values()), 1.0)
            self.assertTrue(config["searches"] and config["genres"])

    def test_kinds(self):
        self.assertEqual(T.describe_reel(post(1, "2026-12-14T12:00:00Z"))["kind"], "voiceover")
        self.assertEqual(T.describe_reel({"audio_kind": "original_music"}, {"audio_profile": "text_only"})["kind"], "text_only")
        self.assertEqual(T.describe_reel({"audio_kind": "original_music"})["kind"], "cinematic")


class Publishing(Base):
    NOBED = "media/TDL-0001_nobed.mp4"

    def setUp(self):
        super().setUp()
        (self.here / "build" / "captions").mkdir(parents=True)
        (self.here / "build" / "captions" / "TDL-0001.txt").write_text(CAPTION + "\n")
        (self.here / "ops").mkdir()
        (self.here / "ops" / "music.json").write_text((ROOT / "ops" / "music.json").read_text())
        (self.here / "08_Analytics").mkdir()
        for patch in (mock.patch.object(publish, "HERE", str(self.here)), mock.patch.object(publish.time, "sleep", lambda s: None),
                      mock.patch.object(T, "lookup_facts", lambda tracks: FACTS),
                      mock.patch.object(T.Engine.__init__, "__defaults__", (T.CACHE, lambda tracks: FACTS, print, None)),
                      mock.patch.object(publish, "_fetch", lambda url: VIDEO)):
            patch.start()
            self.addCleanup(patch.stop)
        self.m = manifest([post(1, "2026-12-14T12:00:00Z", nobed=self.NOBED)])
        self.p = self.m["posts"][0]
        self.p["asset_hashes"][self.NOBED] = H(VIDEO)
        self.now = datetime(2026, 12, 14, 12, 20, tzinfo=timezone.utc)
        self.profile = []

    def run_it(self, refuse=lambda params: None, status=lambda cid: "FINISHED", copyright=False, publish_error=lambda cid: None, audio=audio_api):
        containers, self.published, self.created = {}, [], []

        def graph(path, params=None, method="GET"):
            params = dict(params or {})
            if path == "me/accounts":
                return {"data": [{"instagram_business_account": {"id": "178", "username": "thedatinglens_"}}]}
            if path.endswith("content_publishing_limit"):
                return {"data": [{"quota_usage": 0, "config": {"quota_total": 100}}]}
            if path == "ig_audio":
                return audio(params)
            if path == "178/media" and method == "GET":
                return {"data": self.profile}
            if path == "178/media":
                self.created.append(params)
                error = refuse(params)
                if error:
                    raise error
                cid = f"C{len(self.created)}"
                containers[cid] = params
                return {"id": cid}
            if path in containers:
                if "copyright" in params["fields"]:
                    return {"copyright_check_status": {"status": "completed", "matches_found": copyright}}
                return {"status_code": status(path)}
            if path == "178/media_publish":
                error = publish_error(params["creation_id"])
                if error:
                    raise error
                self.published.append(params["creation_id"])
                return {"id": "M1"}
            raise AssertionError(path)

        with mock.patch.object(publish, "call_graph", graph):
            return publish.run_publish(self.m, self.now, persist_fn=lambda msg: None)

    def assert_own_music(self, rc):
        self.assertEqual((rc, self.p["status"], self.p["music"], len(self.published)), (0, "published", {"attached": False}, 1))
        self.assertNotIn("audio_configuration", self.created[-1])
        self.assertTrue(self.created[-1]["video_url"].endswith("TDL-0001.mp4"))

    def test_attaches_music_to_the_version_without_our_bed(self):
        self.assertEqual(self.run_it(), 0)
        self.assertEqual(len(self.published), 1)
        self.assertTrue(self.created[0]["video_url"].endswith(self.NOBED))
        audio = json.loads(self.created[0]["audio_configuration"])
        self.assertEqual((audio["audio_volume"], audio["video_volume"]), (15, 100))
        self.assertEqual((self.p["status"], self.p["music"]["attached"], self.p["music"]["audio_id"]), ("published", True, audio["audio_id"]))

    def test_no_second_track_without_that_version(self):
        self.p.pop("nobed")
        self.assert_own_music(self.run_it())

    def test_switched_off(self):
        with mock.patch.dict(os.environ, {"MUSIC_ENABLED": "false"}):
            self.assert_own_music(self.run_it())

    def test_refused_song_tries_the_next(self):
        rc = self.run_it(refuse=lambda p: RuntimeError("Graph API 400") if len(self.created) == 1 else None)
        self.assertEqual((rc, len(self.created), self.p["music"]["attached"]), (0, 2, True))

    def test_all_songs_refused(self):
        self.assert_own_music(self.run_it(refuse=lambda p: publish.StopRun("Graph API 403 on 178/media: no") if "audio_configuration" in p else None))
        self.assertEqual(len(self.created), 4)

    def test_processing_failure_and_copyright_match(self):
        self.assert_own_music(self.run_it(status=lambda cid: "ERROR" if cid != "C4" else "FINISHED"))

    def test_copyright_match(self):
        self.assert_own_music(self.run_it(copyright=True))

    def test_audio_api_down(self):
        def down(params):
            raise TimeoutError("network")
        self.assert_own_music(self.run_it(audio=down))

    def test_account_block_stops_everything(self):
        rc = self.run_it(refuse=lambda p: publish.StopRun('Graph API 400: {"code":368}'))
        self.assertEqual((rc, len(self.created), self.published), (1, 1, []))

    def test_clear_refusal_at_publish_falls_back(self):
        self.assert_own_music(self.run_it(publish_error=lambda cid: RuntimeError("Graph API 400 on 178/media_publish: audio") if cid == "C1" else None))

    def test_unclear_publish_error_never_posts_twice(self):
        rc = self.run_it(publish_error=lambda cid: RuntimeError("Graph API 500 on 178/media_publish: x"))
        self.assertEqual((rc, self.p["status"], len(self.created)), (1, "needs_reconciliation", 1))
        # next run: the Reel turns out to be on the profile, so it is recorded, not posted again
        self.profile = [{"id": "M9", "caption": CAPTION, "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000")}]
        self.run_it()
        self.assertEqual((self.p["status"], self.p["published_id"], self.created), ("published", "M9", []))

    def test_unknown_outcome_stays_frozen(self):
        self.p.update(status="needs_reconciliation", last_attempt_utc="2026-12-14T12:01:00+00:00", container_id="C0")
        self.run_it()
        self.assertEqual((self.p["status"], self.created), ("needs_reconciliation", []))


class Tracking(unittest.TestCase):
    def test_rows_keep_unknown_metrics_null(self):
        sys.path.insert(0, str(ROOT / "build"))
        import insights
        posts = [{"status": "published", "published_id": "M1", "content_id": "A", "music": {"attached": True, "title": "S", "audio_id": "1", "audio_volume": 12}},
                 {"status": "published", "published_id": "M2", "content_id": "B", "music": {"attached": False}},
                 {"status": "published", "published_id": "M3", "content_id": "C"}]
        reels = [{"media_id": f"M{i}", "metrics": {"views": None, "likes": None}, "basic": {"like_count": 4, "comments_count": 0}} for i in (1, 2, 3)]
        rows = insights.music_rows(posts, reels, "thedatinglens_")
        self.assertEqual([r["content_id"] for r in rows], ["A", "B"])
        self.assertEqual((rows[0]["song"]["title"], rows[0]["views"], rows[0]["likes"], rows[1]["song"]), ("S", None, 4, None))


class Queue(unittest.TestCase):
    def test_nobed_hash_follows_the_approved_render(self):
        sys.path.insert(0, str(ROOT / "films" / "engine"))
        import queue_films
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "films" / "TDL-F099"
            d.mkdir(parents=True)
            (d / "TDL-F099_nobed.mp4").write_bytes(b"nobed")
            info = {"pass": True, "of_mp4_sha": "orig", "mp4_sha": H(b"nobed")}
            (d / "nobed.json").write_text(json.dumps(info))
            p = {"content_id": "TDL-F099", "status": "approved", "media": ["films/TDL-F099/TDL-F099.mp4"], "asset_hashes": {"films/TDL-F099/TDL-F099.mp4": "orig"}}
            self.assertEqual(queue_films.attach_nobed([p], Path(tmp)), 1)
            self.assertEqual(p["asset_hashes"][p["nobed"]], H(b"nobed"))
            self.assertEqual(queue_films.attach_nobed([p], Path(tmp)), 0)
            p["asset_hashes"]["films/TDL-F099/TDL-F099.mp4"] = "re-rendered"
            self.assertEqual(queue_films.attach_nobed([p], Path(tmp)), 1)
            self.assertNotIn("nobed", p)


if __name__ == "__main__":
    unittest.main()
