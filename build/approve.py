#!/usr/bin/env python3
"""Script-approval gate for The Dating Lens (gate v1).

The founder delegated script approval to Claude on 2026-12-09. A script is approved only when every
check below passes; anything else stays "draft" with the reasons written to stdout. produce.py re-runs
the same checks before rendering, so a hand-edited "approved" flag cannot skip the gate.

  python build/approve.py --check  [IDS...]   report only
  python build/approve.py --approve [IDS...]  approve the drafts that pass (default: all drafts)
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "03_Content" / "Scripts"
RESEARCH = ROOT / "02_Research" / "Psychology_Studies" / "research_db.json"
GATE = "v1"
APPROVER = "Claude (script-approval gate v1; approval delegated by founder Pietro Cappellaro on 2026-12-09)"

WORDS_MIN, WORDS_MAX = 40, 130          # ~17-55 s at am_michael 1.0 (~2.4 words/s)
BEAT_WORDS_MAX = 32
SHOW_LINES_MAX, SHOW_CHARS_MAX = 3, 30
VISUALS = {"none", "circles", "arrows", "messages", "checklist", "lens"}
PALETTES = {"champagne", "monochrome", "emerald", "crimson", "blue"}   # brand.json palettes
DISCLAIMER = "Educational content, not therapy."

BANNED = [  # (pattern, reason)
    (r"\bnarcissis|\bsociopath|\bpsychopath|\bbipolar|\bborderline\b|\bbpd\b|\bptsd\b|\btrauma[- ]bond", "diagnostic label"),
    (r"\bmanipulat(e|ion|ing)\b(?! (?:is|isn't|are|tactics? to avoid))|\bnegging\b|\bmake (him|her|them) (chase|obsess|jealous|miss you)|\bdark psychology\b|\bmind games?\b(?! are)", "manipulation tactic"),
    (r"\bguarantee|\b100 ?%|\balways works\b|\bnever fails\b|\bscience proves\b|\bproven to\b", "overclaim"),
    (r"\bsex(ual|y)?\b|\bnude|\bhook ?up\b|\bin bed\b", "sexual content"),
    (r"\bteen|\bhigh school|\bminor\b|\bunder ?18\b", "minors"),
    (r"\bmedicat|\bdiagnos|\bsuicid|\bself[- ]harm|\babuse\b", "clinical/safety topic (needs human review)"),
    (r"\bmen are\b|\bwomen are\b|\ball (men|women|guys|girls)\b", "gender generalisation"),
    (r"\bTODO\b|\bTBD\b|\bXXX\b|\[.*?\]|lorem", "placeholder"),
]
NEGATED = re.compile(r"\b(not|aren't|isn't|never)\b[^.]{0,40}?\bdiagnos\w*", re.I)
HONEST_NO_STUDY = re.compile(r"\b(not a study|isn't research|not research|isn't a study)", re.I)
RESEARCH_WORDS = re.compile(r"\b(study|studies|research|researchers|experiment|scientists|psycholog(ists|y shows)|data show|(19|20)\d\d)\b", re.I)


def load_research():
    db = json.loads(RESEARCH.read_text())
    return {s["doi"].lower(): s for s in db if s.get("doi")}, {s["citation"][:60]: s for s in db}


def check(rec, approved_titles=()):
    """Returns a list of problems (empty list = passes)."""
    p = []
    by_doi, by_cit = load_research()
    for f in ("id", "title", "beats", "sources", "caption", "hashtags", "brandPalette"):
        if not rec.get(f):
            p.append(f"missing {f}")
    if p:
        return p
    try:
        import jsonschema
        schema = json.loads((ROOT / "05_Video_Engine" / "Configuration" / "video.schema.json").read_text())
        jsonschema.validate(rec, schema)
    except ImportError:
        pass
    except Exception as e:                      # jsonschema.ValidationError
        p.append(f"schema: {str(e).splitlines()[0][:120]}")
    if not re.fullmatch(r"TDL-\d{4}", rec["id"]):
        p.append("bad id")
    if rec["brandPalette"] not in PALETTES:
        p.append(f"unknown palette {rec['brandPalette']}")
    beats = rec["beats"]
    if not 3 <= len(beats) <= 9:
        p.append(f"{len(beats)} beats (need 3-9)")
    words = 0
    for i, b in enumerate(beats, 1):
        say, show = b.get("say", ""), b.get("show", "")
        n = len(say.split())
        words += n
        if not say or not show:
            p.append(f"beat {i}: empty say/show")
        if n > BEAT_WORDS_MAX:
            p.append(f"beat {i}: {n} words spoken (max {BEAT_WORDS_MAX})")
        lines = show.split("|")
        if len(lines) > SHOW_LINES_MAX:
            p.append(f"beat {i}: {len(lines)} on-screen lines (max {SHOW_LINES_MAX})")
        for ln in lines:
            if len(ln.replace("*", "").strip()) > SHOW_CHARS_MAX:
                p.append(f"beat {i}: on-screen line too long: {ln!r}")
        if show.count("*") % 2:
            p.append(f"beat {i}: unbalanced *emphasis*")
        if (b.get("visual") or {}).get("type") not in VISUALS:
            p.append(f"beat {i}: bad visual")
    if not WORDS_MIN <= words <= WORDS_MAX:
        p.append(f"{words} spoken words (need {WORDS_MIN}-{WORDS_MAX})")
    text = " ".join([rec["title"], rec.get("hook", ""), rec["caption"]] + [b["say"] + " " + b["show"] for b in beats])
    text = NEGATED.sub(" ", text)        # "these aren't labels or diagnoses" is a caveat, not a diagnosis
    for pat, why in BANNED:
        m = re.search(pat, text, re.I)
        if m:
            p.append(f"{why}: {m.group(0)!r}")
    research_sources = 0
    for s in rec["sources"]:
        c = s.get("citation", "")
        if c.startswith("Practical guidance"):
            continue
        hit = by_doi.get((s.get("doi") or "").lower()) or by_cit.get(c[:60])
        if not hit:
            p.append(f"source not in verified research library: {c[:60]!r}")
        elif not hit.get("verified"):
            p.append(f"source not verified: {hit['id']}")
        else:
            research_sources += 1
    spoken = " ".join(s for b in beats for s in re.split(r"(?<=[.!?])\s+", b["say"]) if not HONEST_NO_STUDY.search(s))
    if RESEARCH_WORDS.search(spoken) and research_sources == 0:
        p.append("mentions research but cites no verified study")
    if DISCLAIMER not in rec["caption"]:
        p.append("caption lacks the disclaimer")
    tags = rec["hashtags"]
    if not 3 <= len(tags) <= 5 or not all(t.startswith("#") and " " not in t for t in tags) or "#thedatinglens" not in tags:
        p.append("hashtags must be 3-5, well-formed, and include #thedatinglens")
    if rec["title"].strip().lower() in approved_titles:
        p.append("duplicate title")
    return p


def all_records():
    return [(f, json.loads(f.read_text())) for f in sorted(SCRIPTS.glob("TDL-*.json"))]


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--approve", action="store_true")
    ap.add_argument("ids", nargs="*")
    a = ap.parse_args(argv)
    recs = all_records()
    approved_titles = {r["title"].strip().lower() for _, r in recs if r.get("approvalStatus") == "approved"}
    failed = 0
    for f, rec in recs:
        if a.ids and rec["id"] not in a.ids:
            continue
        if not a.ids and a.approve and rec.get("approvalStatus") != "draft":
            continue
        own = approved_titles - ({rec["title"].strip().lower()} if rec.get("approvalStatus") == "approved" else set())
        probs = check(rec, own)
        if probs:
            failed += 1
            print(f"FAIL {rec['id']}: " + "; ".join(probs))
            continue
        if a.approve and rec.get("approvalStatus") != "approved":
            rec["approvalStatus"] = "approved"
            rec["voiceId"], rec["voiceSpeed"] = None, None      # brand narrator (am_michael @ 1.00)
            rec.setdefault("history", []).append({"version": rec.get("version", 1), "date": dt.date.today().isoformat(),
                                                  "note": f"approved by {APPROVER}", "gate": GATE})
            f.write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
            approved_titles.add(rec["title"].strip().lower())
            print(f"APPROVED {rec['id']}: {rec['title']}")
        else:
            print(f"PASS {rec['id']}")
    return 1 if (failed and a.check) else 0


if __name__ == "__main__":
    sys.exit(main())
