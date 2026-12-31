"""Minimal covers: swapped without touching a film's approval."""
import hashlib, json, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "films" / "covers")]
try:
    import minimal as M
except ImportError:
    M = None


@unittest.skipIf(M is None, "skia not installed")
class Covers(unittest.TestCase):
    def test_key_word_is_in_every_title(self):
        for f in (ROOT / "films").glob("TDL-F*/meta.json"):
            law, title = M.law_and_title(json.loads(f.read_text()))
            if law in M.OBJECTS:
                self.assertIn(M.OBJECTS[law][1], [w.strip(".,!?*").lower() for w in title.split()])

    def test_swap_keeps_approval_and_skips_posted(self):
        with tempfile.TemporaryDirectory() as t:
            for fid in ("TDL-F031", "TDL-F032"):
                d = Path(t, "films", fid); d.mkdir(parents=True); (d / "qc.json").write_text(json.dumps({"src_sha": "s", "mp4_sha": "m", "cover_sha": "old"}))
            posts = [{"content_id": "TDL-F031", "status": "published"}, {"content_id": "TDL-F032", "status": "approved"}]
            self.assertEqual(M.swap(Path(t), posts), 1)
            self.assertEqual(json.loads(Path(t, "films/TDL-F031/qc.json").read_text())["cover_sha"], "old")
            qc = json.loads(Path(t, "films/TDL-F032/qc.json").read_text())
            self.assertEqual((qc["src_sha"], qc["mp4_sha"]), ("s", "m"))
            self.assertEqual(qc["cover_sha"], hashlib.sha256(Path(t, "films/TDL-F032/TDL-F032_cover.jpg").read_bytes()).hexdigest())
            self.assertEqual(M.swap(Path(t), posts), 0)


if __name__ == "__main__":
    unittest.main()
