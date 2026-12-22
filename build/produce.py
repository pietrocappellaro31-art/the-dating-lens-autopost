#!/usr/bin/env python3
"""Daily production: approved script -> Kokoro narration -> render -> QC -> queued Reel. Runs in GitHub Actions.

  python build/produce.py --media-dir _media [--per-day 4] [--buffer-days 3] [--max-new 12] [--dry]

* keeps at least per_day * buffer_days future Reels queued in posts.json
* only scripts that are "approved" AND still pass build/approve.py's gate are rendered
* a render is queued only if QC passes and real narration is present (never a music-only preview)
* media go to --media-dir (the checked-out `media` branch); files for posts that are finished
  (published / missed / blocked) for more than KEEP_DAYS are pruned so the branch stays small
* each Reel's YouTube Shorts package (thumbnails, title, description, captions) goes to youtube/<ID>/
"""
import argparse
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "build"))
import approve                      # noqa: E402
sys.path.insert(0, str(ROOT / "05_Video_Engine" / "Source_Code"))
from schedule import build_caption  # noqa: E402

POSTS = ROOT / "posts.json"
CLI = ROOT / "05_Video_Engine" / "Source_Code" / "tdl_cli.py"
DRAFTS = ROOT / "06_Production" / "Drafts"
EASTERN = ZoneInfo("America/New_York")
SLOTS_ET = ["11:00", "19:00", "07:00", "21:00", "09:00", "13:00", "15:00", "17:00", "23:00"]  # first N used for N/day (2/day since 2026-12-22)
FINISHED = ("published", "missed", "blocked")
KEEP_DAYS = 14
RENDER_VERSION = 8       # v8: hook type hierarchy, zoom-through captions, emphasis pop, roll lists, 3D tilt entrances; v7: motion (living background, kinetic captions, camera push/zoom-through, typing dots, Follow outro); v6: context sound effects (message dings, checks, zips, swells); v5: Pixabay music library matched to series mood; v4: narrator af_heart (founder), on-screen text = spoken words in sync, sound effects; v3: composed music bed (chords, melody, soft drums), clearly audible; v2 added "Follow for more."
MIN_LEAD = dt.timedelta(hours=2)        # rendering a batch can take ~1 h


def sha(b):
    return hashlib.sha256(b).hexdigest()


def utc(s):
    t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def free_slots(posts, per_day, now):
    taken = {p["scheduled_utc"] for p in posts if p.get("status") not in ("missed",)}
    today = now.astimezone(EASTERN).date()
    out = []
    for d in range(0, 120):
        day = today + dt.timedelta(days=d)
        for hhmm in SLOTS_ET[:per_day]:
            h, m = map(int, hhmm.split(":"))
            t = dt.datetime(day.year, day.month, day.day, h, m, tzinfo=EASTERN).astimezone(dt.timezone.utc)
            s = t.strftime("%Y-%m-%dT%H:%M:%SZ")
            if t - now >= MIN_LEAD and s not in taken:
                out.append(s)
    return sorted(out)


def park(rec, why, log):
    """Moves a script that fails QC to in_review so it never blocks the queue; Claude's script run rewrites it."""
    f = approve.SCRIPTS / f"{rec['id']}.json"
    if not f.exists():
        return
    r = json.loads(f.read_text())
    r["approvalStatus"] = "in_review"
    r.setdefault("history", []).append({"version": r.get("version", 1), "date": dt.date.today().isoformat(), "note": f"parked by produce: {why[:200]}"})
    f.write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n")
    log(f"parked {rec['id']} as in_review")


def render(cid, log):
    r = subprocess.run([sys.executable, str(CLI), "make", cid], cwd=CLI.parent, capture_output=True, text=True)
    log(r.stdout[-3000:] + r.stderr[-3000:])
    qc = DRAFTS / cid / "qc_report.json"
    if r.returncode != 0 or not qc.exists():
        return None, "render failed"
    rep = json.loads(qc.read_text())
    narrated = any(c["check"] == "narration present" and c["pass"] for c in rep["checks"])
    if rep["status"] == "FAIL" or not narrated:
        bad = "; ".join(f"{c['check']}: {c.get('detail', '')}" for c in rep["checks"] if not c["pass"] and c.get("severity") not in ("review", "ok"))
        return None, f"QC {rep['status']}, narration={'yes' if narrated else 'NO'} [{bad}]"
    return rep, "ok"


def rerender_outdated(media_dir, posts, log, limit=12):
    """Re-render queued Reels made with an older engine version, soonest first."""
    todo = sorted((p for p in posts if p.get("status") in ("approved", "retryable_error")
                   and p.get("render_version") != RENDER_VERSION), key=lambda p: p["scheduled_utc"])[:limit]
    done = 0
    for p in todo:
        cid = p["content_id"]
        rep, why = render(cid, log)
        if not rep:
            log(f"::warning::re-render of {cid} failed ({why}); keeping the previous version")
            continue
        vdir = DRAFTS / cid
        vid_rel = p["media"][0]
        shutil.copy2(vdir / f"{cid}.mp4", media_dir / vid_rel)
        p["asset_hashes"][vid_rel] = sha((media_dir / vid_rel).read_bytes())
        p["render_version"] = RENDER_VERSION
        for yt in (ROOT / "07_Distribution" / "YouTube").glob(f"*/{cid}"):
            dest = media_dir / "youtube" / cid
            shutil.rmtree(dest, ignore_errors=True)
            shutil.copytree(yt, dest, ignore=shutil.ignore_patterns("*.mp4"))
        if p.get("status") == "retryable_error" and "hash" in (p.get("last_error") or ""):
            p["status"], p["last_error"] = "approved", None
        done += 1
        log(f"RE-RENDERED {cid} (engine v{RENDER_VERSION})")
    log(f"re-rendered {done} queued Reels")


def refresh_covers(media_dir, posts, recs_by_id, log):
    """Re-make the designed cover for every Reel not yet published, so template upgrades reach the queue."""
    from tdl.cover import COVER_VERSION, make_cover
    from tdl.common import load_brand
    from tdl.render import Fonts
    brand = load_brand()
    fonts = Fonts(brand)
    n = 0
    for p in posts:
        if p.get("status") not in ("approved", "retryable_error") or not p.get("cover"):
            continue
        rec = recs_by_id.get(p["content_id"])
        if not rec:
            continue
        out = media_dir / p["cover"]
        make_cover(rec, fonts, out, brand)
        h = sha(out.read_bytes())
        if p["asset_hashes"].get(p["cover"]) != h or p.get("cover_version") != COVER_VERSION:
            p["asset_hashes"][p["cover"]] = h
            p["cover_version"] = COVER_VERSION
            if p.get("status") == "retryable_error" and "hash" in (p.get("last_error") or ""):
                p["status"], p["last_error"] = "approved", None
            n += 1
    log(f"covers refreshed: {n}")
    return n


def prune(media_dir, posts, now):
    keep = set()
    for p in posts:
        done = p.get("status") in FINISHED
        stamp = p.get("published_at_utc") or p["scheduled_utc"]
        if not done or now - utc(stamp) < dt.timedelta(days=KEEP_DAYS):
            keep |= set(p["media"]) | ({p["cover"]} if p.get("cover") else set())
            keep.add(f"youtube/{p['content_id']}")
    keep |= {"media/selftest.jpg", "README.md"}
    removed = 0
    for f in sorted(media_dir.rglob("*")):
        if not f.is_file() or ".git" in f.parts:
            continue
        rel = f.relative_to(media_dir).as_posix()
        if rel in keep or any(rel.startswith(k + "/") for k in keep if k.startswith("youtube/")):
            continue
        f.unlink()
        removed += 1
    return removed


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--media-dir", required=True)
    ap.add_argument("--per-day", type=int, default=4, choices=range(1, 10))
    ap.add_argument("--buffer-days", type=int, default=3)
    ap.add_argument("--max-new", type=int, default=12)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    log = print
    media_dir = Path(a.media_dir).resolve()
    (media_dir / "media").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "media" / "selftest.jpg", media_dir / "media" / "selftest.jpg")
    data = json.loads(POSTS.read_text())
    posts = data["posts"]
    now = dt.datetime.now(dt.timezone.utc)

    pending = [p for p in posts if p.get("status") in ("approved", "retryable_error") and utc(p["scheduled_utc"]) > now]
    need = min(a.max_new, a.per_day * a.buffer_days - len(pending))
    log(f"{len(pending)} Reels queued ahead; target {a.per_day * a.buffer_days}; producing up to {max(need, 0)}")

    queued = {p["content_id"] for p in posts if p.get("status") not in ("missed",)}
    recs = approve.all_records()
    approved_titles = set()
    candidates = []
    for f, rec in recs:
        if rec.get("approvalStatus") != "approved" or rec["id"] in queued:
            continue
        problems = approve.check(rec, approved_titles)
        approved_titles.add(rec["title"].strip().lower())
        if problems:
            log(f"skip {rec['id']}: gate now fails: {'; '.join(problems)}")
            continue
        candidates.append(rec)
    log(f"{len(candidates)} approved scripts waiting")

    slots = free_slots(posts, a.per_day, now)
    made = failures = qc_fails = 0
    for rec in candidates:
        if made >= need or failures >= 2:          # two failed renders in a row = environment problem; stop
            break
        cid = rec["id"]
        if a.dry:
            log(f"[dry] would render {cid} for {slots[made]}")
            made += 1
            continue
        rep, why = render(cid, log)
        if not rep:
            log(f"::error::NOT QUEUED {cid}: {why}")
            if why.startswith("QC"):                   # a script-specific QC failure: park the script, keep going
                qc_fails += 1
                park(rec, why, log)
                if qc_fails >= 4:                      # many QC failures in one run = systemic; stop
                    failures = 2
                continue
            failures += 1
            continue
        failures = 0
        vdir = DRAFTS / cid
        mp4, cover = vdir / f"{cid}.mp4", vdir / f"{cid}_cover.jpg"
        vid_rel, cov_rel, cap_rel = f"media/{cid}.mp4", f"media/{cid}_cover.jpg", f"build/captions/{cid}.txt"
        shutil.copy2(mp4, media_dir / vid_rel)
        shutil.copy2(cover, media_dir / cov_rel)
        for yt in (ROOT / "07_Distribution" / "YouTube").glob(f"*/{cid}"):
            dest = media_dir / "youtube" / cid
            shutil.rmtree(dest, ignore_errors=True)
            shutil.copytree(yt, dest, ignore=shutil.ignore_patterns("*.mp4"))   # the Reel MP4 is already in media/
        caption = build_caption(rec)
        (ROOT / "build" / "captions").mkdir(parents=True, exist_ok=True)
        (ROOT / cap_rel).write_text(caption + "\n", encoding="utf-8")
        slot = slots.pop(0)
        appr = next((h for h in reversed(rec.get("history", [])) if "approved" in h.get("note", "")), {})
        posts.append({
            "id": f"{cid}-v{rec['version']}", "type": "reel", "content_id": cid, "title": rec["title"],
            "series": rec.get("series"), "palette": rec.get("brandPalette"), "experiment": rec.get("experimentGroup"),
            "scheduled_utc": slot, "media": [vid_rel], "cover": cov_rel, "caption_file": cap_rel,
            "status": "approved", "approval_id": f"claude-gate{approve.GATE}-{appr.get('date', now.date().isoformat())}-{cid}",
            "ai_generated": True, "audio_kind": "synthetic_narration", "render_version": RENDER_VERSION,
            "asset_hashes": {vid_rel: sha(mp4.read_bytes()), cov_rel: sha(cover.read_bytes()), "caption": sha(caption.encode())}})
        made += 1
        log(f"QUEUED {cid} '{rec['title']}' at {slot} ({rep['status']})")

    posts.sort(key=lambda p: p["scheduled_utc"])
    if not a.dry:
        rerender_outdated(media_dir, posts, log)
        refresh_covers(media_dir, posts, {r["id"]: r for _, r in recs}, log)
    removed = prune(media_dir, posts, now)
    log(f"pruned {removed} old media files")
    if not a.dry:
        POSTS.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    left = len(candidates) - made
    log(f"SUMMARY produced={made} approved_scripts_left={left} days_of_scripts_left={left / a.per_day:.1f}")
    if left < a.per_day * 4:
        log(f"::warning::Only {left} approved scripts left (~{left / a.per_day:.1f} days). Claude's weekly script run should refill this.")
    return 1 if failures >= 2 else 0


if __name__ == "__main__":
    sys.exit(main())
