"""The LENS standard: caption mark-up, word clock, and the older films' approvals."""
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as Tok

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "films" / "engine"))
try:
    import numpy as np
    import voice_lens as V
except ImportError:
    np = None
import render  # noqa: E402


class Approvals(unittest.TestCase):
    def test_queued_films_keep_their_approval(self):
        queued = {p["content_id"] for p in json.loads((ROOT / "posts.json").read_text())["posts"] if p.get("status") == "approved"}
        for fid in queued:
            if (ROOT / "promos" / fid / "promo.json").exists(): continue    # carousels and stories: the next test
            meta = json.loads((ROOT / "films" / fid / "meta.json").read_text())
            self.assertEqual(render.src_sha(ROOT / "films" / fid), meta["approved_src_sha"], fid)

    def test_queued_promos_keep_their_approval(self):
        sys.path.insert(0, str(ROOT / "promos" / "engine"))
        import promo
        for p in json.loads((ROOT / "posts.json").read_text())["posts"]:
            folder = ROOT / "promos" / p["content_id"]
            if p.get("status") != "approved" or not (folder / "promo.json").exists(): continue
            meta = json.loads((folder / "promo.json").read_text())
            self.assertEqual(promo.src_sha(folder), meta["approved_src_sha"], p["id"])
            self.assertEqual(p["src_sha"], meta["approved_src_sha"], p["id"])


@unittest.skipIf(np is None, "numpy not installed")
class Voice(unittest.TestCase):
    def test_markup(self):
        self.assertEqual(V.parse("So | *walk into.* Now"), [(0, "So", False), (1, "walk", True), (1, "into.", True), (1, "Now", False)])
        self.assertEqual(V.parse("*Badly.* ok"), [(0, "Badly.", True), (0, "ok", False)])
        self.assertEqual(V.plain("I wouldn't | *chase* her."), "I wouldn't chase her.")

    def test_tokens_become_written_words(self):
        toks = [Tok(text="I", whitespace="", start_ts=0.1, end_ts=0.2), Tok(text="'d", whitespace=" ", start_ts=0.2, end_ts=0.3),
                Tok(text="go", whitespace="", start_ts=0.4, end_ts=0.6), Tok(text=".", whitespace="", start_ts=0.6, end_ts=0.7)]
        pipe = lambda text, voice, speed: [Tok(audio=np.zeros(24000), tokens=toks)]
        self.assertEqual(V.spoken(pipe, "I'd go.", "v", 1)[1], [(0.1, 0.3), (0.4, 0.6)])

    def test_every_lens_film_has_a_clock(self):
        for f in (ROOT / "films").glob("TDL-F*/meta.json"):
            meta = json.loads(f.read_text())
            if meta.get("style") == "lens":
                tm = V.estimate(meta)
                self.assertTrue(V.check(tm, tm["duration"] + 1.5)["word times in order"], f)
                self.assertEqual(meta.get("music_style"), "dark_slowed", f)


if __name__ == "__main__":
    unittest.main()
