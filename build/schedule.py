#!/usr/bin/env python3
"""Queue APPROVED videos from the private production workspace into this public repo.

Run on the Mac, from this repo's folder:
  python build/schedule.py --workspace ~/Documents/"The Dating Lens" --per-day 3 [--start 2026-12-14] [--dry]

For every script record with approvalStatus == "approved" that is rendered, narrated, QC-passed and not queued:
  * copies the final MP4 + cover JPEG into media/ (nothing else leaves the workspace)
  * writes the Instagram caption to build/captions/<ID>.txt
  * assigns the next free Eastern slot and records sha256 of video, cover and caption
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "posts.json"
EASTERN = ZoneInfo("America/New_York")
SLOTS_ET = ["07:00", "09:00", "11:00", "13:00", "15:00", "17:00", "19:00", "21:00", "23:00"]
SLOT_ORDER = [0, 5, 7, 2, 4, 6, 1, 3, 8]   # 3/day -> 07,17,21 ; 6/day adds 11,15,19 ; 9/day all


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def et_slot(day, hhmm):
    h, m = map(int, hhmm.split(":"))
    return dt.datetime(day.year, day.month, day.day, h, m, tzinfo=EASTERN).astimezone(dt.timezone.utc)


def build_caption(rec):
    cap = re.sub(r"\n*Sources in comments\.?", "", rec["caption"]).replace("Educational content, not therapy.", "").strip()
    refs = []
    for x in rec.get("sources", []):
        c = x.get("citation", "")
        if not x.get("verified") or c.startswith("Practical guidance"):
            continue
        year = re.search(r"\((\d{4})\)", c)
        head = c.split(")")[0]
        refs.append(f"{c.split(',')[0].strip()}{' et al.' if '&' in head else ''} ({year.group(1) if year else 'n.d.'})")
    lines = [cap, ""]
    if refs:
        lines.append("Research: " + "; ".join(refs[:3]))
    lines.append("Educational content, not therapy. Narration is AI-generated.")
    lines += ["", " ".join(rec.get("hashtags", [])[:5])]
    return "\n".join(lines).strip()[:2200]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--per-day", type=int, default=3, choices=range(1, 10))
    ap.add_argument("--start", help="first Eastern date to fill (default: tomorrow)")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    ws = Path(a.workspace).expanduser()
    data = json.loads(POSTS.read_text())
    queued = {p["content_id"] for p in data["posts"] if p.get("status") != "missed"}
    taken = {p["scheduled_utc"] for p in data["posts"] if p.get("status") != "missed"}
    start = dt.date.fromisoformat(a.start) if a.start else dt.datetime.now(EASTERN).date() + dt.timedelta(days=1)
    slots = sorted(s for d in range(90) for i in SLOT_ORDER[: a.per_day]
                   for s in [et_slot(start + dt.timedelta(days=d), SLOTS_ET[i]).strftime("%Y-%m-%dT%H:%M:%SZ")]
                   if s not in taken)
    added = 0
    for f in sorted((ws / "03_Content" / "Scripts").glob("TDL-*.json")):
        rec = json.loads(f.read_text())
        cid = rec["id"]
        if rec.get("approvalStatus") != "approved" or cid in queued:
            continue
        vdir = ws / "06_Production" / "Drafts" / cid
        mp4, cover, qc = vdir / f"{cid}.mp4", vdir / f"{cid}_cover.jpg", vdir / "qc_report.json"
        if not (mp4.exists() and cover.exists() and qc.exists()):
            print(f"skip {cid}: not rendered / no QC report")
            continue
        rep = json.loads(qc.read_text())
        narrated = any(c["check"] == "narration present" and c["pass"] for c in rep["checks"])
        if rep["status"] == "FAIL" or not narrated:
            print(f"skip {cid}: QC {rep['status']}, narration={'yes' if narrated else 'no'}")
            continue
        caption = build_caption(rec)
        vid_rel, cov_rel, cap_rel = f"media/{cid}.mp4", f"media/{cid}_cover.jpg", f"build/captions/{cid}.txt"
        if not a.dry:
            (ROOT / "media").mkdir(exist_ok=True)
            (ROOT / "build" / "captions").mkdir(parents=True, exist_ok=True)
            shutil.copy2(mp4, ROOT / vid_rel)
            shutil.copy2(cover, ROOT / cov_rel)
            (ROOT / cap_rel).write_text(caption + "\n", encoding="utf-8")
        slot = slots.pop(0)
        approval = next((h for h in reversed(rec.get("history", [])) if "approved" in h.get("note", "")), {})
        data["posts"].append({
            "id": f"{cid}-v{rec['version']}", "type": "reel", "content_id": cid, "title": rec["title"],
            "series": rec.get("series"), "palette": rec.get("brandPalette"), "experiment": rec.get("experimentGroup"),
            "scheduled_utc": slot, "media": [vid_rel], "cover": cov_rel, "caption_file": cap_rel,
            "status": "approved", "approval_id": f"founder-{approval.get('date', dt.date.today().isoformat())[:10]}-{cid}",
            "ai_generated": True, "audio_kind": "synthetic_narration",
            "asset_hashes": {vid_rel: sha_bytes(mp4.read_bytes()), cov_rel: sha_bytes(cover.read_bytes()),
                             "caption": sha_bytes(caption.encode())}})
        added += 1
        print(f"queued {cid} at {slot}")
    data["posts"].sort(key=lambda p: p["scheduled_utc"])
    if not a.dry:
        POSTS.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"{added} added{' (dry run, nothing written)' if a.dry else ''}")


if __name__ == "__main__":
    main()
