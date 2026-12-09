import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import approve  # noqa: E402

BASE = json.loads((ROOT / "03_Content" / "Scripts" / "TDL-0004.json").read_text())


class Gate(unittest.TestCase):
    def rec(self, **kw):
        r = copy.deepcopy(BASE)
        r.update(kw)
        return r

    def test_real_scripts_pass(self):
        for _, r in approve.all_records():
            self.assertEqual(approve.check(r), [], r["id"])

    def test_rejects_diagnosis_and_overclaim(self):
        r = self.rec()
        r["beats"][0]["say"] = "Your ex is a narcissist, guaranteed."
        probs = " ".join(approve.check(r))
        self.assertIn("diagnostic", probs)
        self.assertIn("overclaim", probs)

    def test_rejects_unverified_source(self):
        r = self.rec(sources=[{"citation": "Nobody, A. (2021). Invented.", "doi": "10.9/none", "verified": True}])
        self.assertTrue(any("not in verified research library" in p for p in approve.check(r)))

    def test_research_claim_needs_study(self):
        r = self.rec(sources=[{"citation": "Practical guidance (not a research claim).", "supports": "framing", "verified": True}])
        self.assertTrue(any("cites no verified study" in p for p in approve.check(r)))

    def test_honest_caveat_allowed(self):
        r = self.rec(sources=[{"citation": "Practical guidance (not a research claim).", "supports": "framing", "verified": True}])
        r["beats"] = [b for b in r["beats"] if not approve.RESEARCH_WORDS.search(b["say"])]
        r["beats"].append({"say": "This is practical guidance, not a study.", "show": "Practical *guidance.*", "visual": {"type": "lens"}})
        self.assertEqual(approve.check(r), [])

    def test_manipulation_rejected(self):
        r = self.rec()
        r["beats"][1]["say"] = "Here is how to make him chase you."
        self.assertTrue(any("manipulation" in p for p in approve.check(r)))

    def test_disclaimer_required(self):
        r = self.rec(caption="No disclaimer here.")
        self.assertIn("caption lacks the disclaimer", approve.check(r))


if __name__ == "__main__":
    unittest.main()
