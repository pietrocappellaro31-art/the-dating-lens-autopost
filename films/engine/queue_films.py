"""Queues approved premium films into posts.json (3 a day: 08:00, 12:00 and 19:00 New York time; never two posts in one slot).

    python films/engine/queue_films.py --media-dir _media

A film is queued only when all of these hold:
* films/<ID>/meta.json has status "approved" and approved_src_sha equal to the rendered qc.json src_sha
  (the approval belongs to the exact code that was rendered and reviewed);
* qc.json passes every technical check;
* the MP4 and cover on the media branch hash to what qc.json recorded;
* the caption passes films/engine/caption.py (hook, keywords, CTA, 3-5 hashtags, disclaimer);
* the film is not already in posts.json.
"""
import argparse, datetime as dt, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from caption import compose, lint                   # noqa: E402
from zoneinfo import ZoneInfo                       # noqa: E402

EASTERN = ZoneInfo("America/New_York")
SLOTS_ET = ["08:00", "12:00", "19:00"]              # morning, lunch, evening (founder, 2026-12-22)
PER_DAY = len(SLOTS_ET)
BUFFER_DAYS = 3
MIN_LEAD = dt.timedelta(minutes=45)


def free_slots(posts, now):
    taken = {p["scheduled_utc"] for p in posts if p.get("status") not in ("missed", "blocked")}   # retired posts free their slots
    today = now.astimezone(EASTERN).date(); out = []
    for d in range(0, 60):
        day = today + dt.timedelta(days=d)
        for hhmm in SLOTS_ET:
            h, m = map(int, hhmm.split(":"))
            t = dt.datetime(day.year, day.month, day.day, h, m, tzinfo=EASTERN).astimezone(dt.timezone.utc)
            s = t.strftime("%Y-%m-%dT%H:%M:%SZ")
            if t - now >= MIN_LEAD and s not in taken:
                out.append(s)
    return sorted(out)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def refresh_queued(posts, media):
    """A queued film that was re-rendered (new engine, cover or voice) either carries its fresh, re-approved media into
    its queue entry, or leaves the queue until it is approved again. Publishing never sees stale hashes."""
    changed = 0
    for p in list(posts):
        if p.get("status") != "approved" or not str(p.get("content_id", "")).startswith("TDL-F"):
            continue
        fid = p["content_id"]; meta_f = ROOT / "films" / fid / "meta.json"; qc_f = media / "films" / fid / "qc.json"
        if not meta_f.exists() or not qc_f.exists():
            continue
        meta = json.loads(meta_f.read_text()); qc = json.loads(qc_f.read_text())
        want = {f"films/{fid}/{fid}.mp4": qc["mp4_sha"], f"films/{fid}/{fid}_cover.jpg": qc["cover_sha"]}
        if all(p["asset_hashes"].get(k) == v for k, v in want.items()):
            continue
        mp4, cover = media / "films" / fid / f"{fid}.mp4", media / "films" / fid / f"{fid}_cover.jpg"
        ok = (meta.get("status") == "approved" and meta.get("approved_src_sha") == qc["src_sha"] and qc.get("pass")
              and sha(mp4.read_bytes()) == qc["mp4_sha"] and sha(cover.read_bytes()) == qc["cover_sha"] and not lint(meta))
        if ok:
            cap = compose(meta); cap_rel = f"build/captions/{fid}.txt"
            (ROOT / cap_rel).write_text(cap + "\n", encoding="utf-8")
            p.update(title=meta["title"], caption_file=cap_rel, asset_hashes={**want, "caption": sha(cap.encode())},
                     audio_kind="synthetic_narration" if meta.get("voiceover") else "original_music")
            print(f"REFRESHED {fid}: queued entry now carries the re-approved render")
        else:
            posts.remove(p)
            print(f"UNQUEUED {fid}: re-rendered media is not approved yet; it will queue again once approved")
        changed += 1
    return changed


def attach_nobed(posts, media):
    """Gives queued films the hash of their version without a music bed (nobed.py), the only one Instagram music goes on."""
    changed = 0
    for p in posts:
        fid = str(p.get("content_id", ""))
        if p.get("status") not in ("approved", "retryable_error") or not fid.startswith("TDL-F"):
            continue
        name = f"films/{fid}/{fid}_nobed.mp4"; info_f = media / "films" / fid / "nobed.json"; mp4 = media / name
        info = json.loads(info_f.read_text()) if info_f.exists() else {}
        good = (info.get("pass") and mp4.exists() and info.get("of_mp4_sha") == p["asset_hashes"].get(p["media"][0])
                and sha(mp4.read_bytes()) == info["mp4_sha"])
        before = (p.get("nobed"), p["asset_hashes"].get(name))
        if good:
            p["nobed"] = name; p["asset_hashes"][name] = info["mp4_sha"]
        else:
            p.pop("nobed", None); p["asset_hashes"].pop(name, None)
        if (p.get("nobed"), p["asset_hashes"].get(name)) != before:
            changed += 1; print(f"{fid}: {'ready for Instagram music' if good else 'posts with its own music'}")
    return changed


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--media-dir", required=True); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    media = Path(a.media_dir)
    data = json.loads((ROOT / "posts.json").read_text()); posts = data["posts"]
    changed = refresh_queued(posts, media)
    have = {p["content_id"] for p in posts}
    now = dt.datetime.now(dt.timezone.utc)
    pending = [p for p in posts if p.get("status") == "approved" and p.get("type") == "reel"]      # promos have their own queue
    room = PER_DAY * BUFFER_DAYS - len(pending)
    slots = free_slots(posts, now)
    queued = 0
    for meta_f in sorted((ROOT / "films").glob("TDL-F*/meta.json")):
        meta = json.loads(meta_f.read_text()); fid = meta["id"]
        if fid in have or meta.get("status") != "approved":
            continue
        qc_f = media / "films" / fid / "qc.json"
        if not qc_f.exists():
            print(f"{fid}: approved but not rendered yet"); continue
        qc = json.loads(qc_f.read_text())
        if not qc.get("pass"):
            print(f"{fid}: QC failed, not queued: {[k for k, v in qc['checks'].items() if not v]}"); continue
        if meta.get("approved_src_sha") != qc["src_sha"]:
            print(f"{fid}: approval is for different code (approved {str(meta.get('approved_src_sha'))[:12]}, rendered {qc['src_sha'][:12]}); not queued"); continue
        mp4, cover = media / "films" / fid / f"{fid}.mp4", media / "films" / fid / f"{fid}_cover.jpg"
        if sha(mp4.read_bytes()) != qc["mp4_sha"] or sha(cover.read_bytes()) != qc["cover_sha"]:
            print(f"{fid}: media on the branch does not match qc.json; not queued"); continue
        problems = lint(meta)
        if problems:
            print(f"{fid}: caption does not meet the standard, not queued: {problems}"); continue
        if room <= 0 or not slots:
            print(f"{fid}: ready, waiting for a free slot ({len(pending)} queued)"); continue
        cap = compose(meta); cap_rel = f"build/captions/{fid}.txt"
        slot = slots.pop(0)
        post = {"id": f"{fid}-v{meta.get('version', 1)}", "type": "reel", "content_id": fid, "title": meta["title"],
                "series": meta.get("series"), "palette": None, "experiment": meta.get("kind", "premium_film"),
                "scheduled_utc": slot, "media": [f"films/{fid}/{fid}.mp4"], "cover": f"films/{fid}/{fid}_cover.jpg",
                "caption_file": cap_rel, "status": "approved", "approval_id": f"claude-film-gate-{now.date().isoformat()}-{fid}",
                "ai_generated": True, "audio_kind": "synthetic_narration" if meta.get("voiceover") else "original_music", "render_version": "film-engine-1",
                "asset_hashes": {f"films/{fid}/{fid}.mp4": qc["mp4_sha"], f"films/{fid}/{fid}_cover.jpg": qc["cover_sha"], "caption": sha(cap.encode())}}
        print(f"QUEUED {fid} '{meta['title']}' at {slot}")
        if not a.dry:
            (ROOT / cap_rel).write_text(cap + "\n", encoding="utf-8")
            posts.append(post)
        room -= 1; queued += 1
    posts.sort(key=lambda p: p["scheduled_utc"])
    changed += attach_nobed(posts, media)
    if not a.dry and (queued or changed):
        (ROOT / "posts.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    ready = [m for m in (ROOT / "films").glob("TDL-F*/meta.json") if json.loads(m.read_text()).get("status") == "approved"
             and json.loads(m.read_text())["id"] not in have]
    print(f"SUMMARY queued={queued} queued_ahead={len(pending) + queued} approved_unqueued={len(ready) - queued}")


if __name__ == "__main__":
    main()
