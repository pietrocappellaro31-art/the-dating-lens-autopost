#!/usr/bin/env python3
"""Queue APPROVED videos from the private production workspace into this public repo.

Run on the Mac, from this repo's folder:
  python build/schedule.py --workspace ~/Documents/"The Dating Lens" --per-day 3 [--start 2026-12-10] [--dry]

For every script record with approvalStatus == "approved" that is rendered, passed QC and is not yet queued:
  * copies the final MP4 + cover JPEG into media/ (nothing else leaves the workspace)
  * builds the Instagram caption (caption + one short source line + hashtags)
  * assigns the next free slot (America/New_York times, DST-safe) and records sha256 checksums
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from publish import POSTS, eastern_day  # noqa: E402

# Test slots from the master directive (Eastern). The first N per day are used.
SLOTS_ET = ["07:00", "09:00", "11:00", "13:00", "15:00", "17:00", "19:00", "21:00", "23:00"]
SLOT_ORDER = [0, 5, 7, 2, 4, 6, 1, 3, 8]   # with 3/day -> 07:00, 17:00, 21:00 ; 6/day adds 11,15,19


def et_to_utc(day, hhmm):
    """Eastern wall-clock time -> UTC. Slots are >= 07:00, so the 02:00 DST switch never interferes."""
    h, m = map(int, hhmm.split(":"))
    noon = dt.datetime(day.year, day.month, day.day, 16, tzinfo=dt.timezone.utc)
    off = 4 if _is_dst(noon) else 5
    return dt.datetime(day.year, day.month, day.day, h, m, tzinfo=dt.timezone.utc) + dt.timedelta(hours=off)


def _is_dst(t):
    y = t.year
    mar = dt.datetime(y, 3, 8, 7, tzinfo=dt.timezone.utc)
    start = mar + dt.timedelta(days=(6 - mar.weekday()) % 7)
    nov = dt.datetime(y, 11, 1, 6, tzinfo=dt.timezone.utc)
    end = nov + dt.timedelta(days=(6 - nov.weekday()) % 7)
    return start <= t < end


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def build_caption(rec):
    cap = re.sub(r"\n*Sources in comments\.?", "", rec["caption"]).strip()
    cap = cap.replace("Educational content, not therapy.", "").strip()
    refs = []
    for x in rec.get("sources", []):
        if not x.get("verified"):
            continue
        c = x["citation"]
        year = re.search(r"\((\d{4})\)", c)
        surname = c.split(",")[0].strip()
        refs.append(f"{surname}{' et al.' if '&' in c.split(')')[0] else ''} ({year.group(1) if year else 'n.d.'})")
    lines = [cap, ""]
    if refs:
        lines.append("Research: " + "; ".join(refs[:3]))
    lines.append("Educational content, not therapy.")
    lines += ["", " ".join(rec.get("hashtags", [])[:5])]
    return "\n".join(lines).strip()[:2200]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--per-day", type=int, default=3)
    ap.add_argument("--start", help="first Eastern date to fill (default: tomorrow)")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    ws = Path(a.workspace).expanduser()
    data = json.loads(POSTS.read_text())
    queued_ids = {p["id"] for p in data["posts"]}
    taken = {p["slot_utc"] for p in data["posts"] if p.get("state") != "missed"}
    start = dt.date.fromisoformat(a.start) if a.start else eastern_day(dt.datetime.now(dt.timezone.utc)) + dt.timedelta(days=1)
    slots = []
    for d in range(60):
        day = start + dt.timedelta(days=d)
        for idx in SLOT_ORDER[: a.per_day]:
            s = et_to_utc(day, SLOTS_ET[idx]).strftime("%Y-%m-%dT%H:%M:%SZ")
            if s not in taken:
                slots.append(s)
    slots.sort()
    added = 0
    for f in sorted((ws / "03_Content" / "Scripts").glob("TDL-*.json")):
        rec = json.loads(f.read_text())
        if rec.get("approvalStatus") != "approved" or rec["id"] in queued_ids:
            continue
        vdir = ws / "06_Production" / "Drafts" / rec["id"]
        mp4, cover, qc = vdir / f"{rec['id']}.mp4", vdir / f"{rec['id']}_cover.jpg", vdir / "qc_report.json"
        if not (mp4.exists() and qc.exists()):
            print(f"skip {rec['id']}: not rendered/QC'd"); continue
        rep = json.loads(qc.read_text())
        if rep["status"] == "FAIL" or not any(c["check"] == "narration present" and c["pass"] for c in rep["checks"]):
            print(f"skip {rec['id']}: QC status {rep['status']} or no narration"); continue
        slot = slots.pop(0)
        vid_rel, cov_rel = f"media/{rec['id']}.mp4", f"media/{rec['id']}_cover.jpg"
        if not a.dry:
            (ROOT / "media").mkdir(exist_ok=True)
            shutil.copy2(mp4, ROOT / vid_rel)
            shutil.copy2(cover, ROOT / cov_rel)
        data["posts"].append({"id": rec["id"], "version": rec["version"], "title": rec["title"], "slot_utc": slot,
                              "video": vid_rel, "cover": cov_rel,
                              "video_sha256": sha(mp4), "cover_sha256": sha(cover),
                              "caption": build_caption(rec), "palette": rec.get("brandPalette"),
                              "series": rec.get("series"), "approved": True, "state": "queued"})
        added += 1
        print(f"queued {rec['id']} at {slot}")
    data["posts"].sort(key=lambda p: p["slot_utc"])
    if not a.dry:
        POSTS.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"{added} added{' (dry run, nothing written)' if a.dry else ''}")


if __name__ == "__main__":
    main()
