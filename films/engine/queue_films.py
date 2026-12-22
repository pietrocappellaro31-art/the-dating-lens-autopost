"""Queues approved premium films into posts.json (2 a day, the same slots as before; never two posts in one slot).

    python films/engine/queue_films.py --media-dir _media

A film is queued only when all of these hold:
* films/<ID>/meta.json has status "approved" and approved_src_sha equal to the rendered qc.json src_sha
  (the approval belongs to the exact code that was rendered and reviewed);
* qc.json passes every technical check;
* the MP4 and cover on the media branch hash to what qc.json recorded;
* the film is not already in posts.json.
"""
import argparse, datetime as dt, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
import produce                                      # noqa: E402  (free_slots: same 11:00 / 19:00 ET slots)

PER_DAY = 2
BUFFER_DAYS = 3


def sha(b):
    return hashlib.sha256(b).hexdigest()


def caption_text(meta):
    tags = " ".join(meta.get("hashtags", []))
    return (meta["caption"].strip() + ("\n\n" + tags if tags else "")).strip()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--media-dir", required=True); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    media = Path(a.media_dir)
    data = json.loads((ROOT / "posts.json").read_text()); posts = data["posts"]
    have = {p["content_id"] for p in posts}
    now = dt.datetime.now(dt.timezone.utc)
    pending = [p for p in posts if p.get("status") == "approved"]
    room = PER_DAY * BUFFER_DAYS - len(pending)
    slots = produce.free_slots([p for p in posts if p.get("status") not in ("blocked", "missed")], PER_DAY, now)   # retired posts free their slots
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
        if room <= 0 or not slots:
            print(f"{fid}: ready, waiting for a free slot ({len(pending)} queued)"); continue
        cap = caption_text(meta); cap_rel = f"build/captions/{fid}.txt"
        slot = slots.pop(0)
        post = {"id": f"{fid}-v{meta.get('version', 1)}", "type": "reel", "content_id": fid, "title": meta["title"],
                "series": meta.get("series"), "palette": None, "experiment": meta.get("kind", "premium_film"),
                "scheduled_utc": slot, "media": [f"films/{fid}/{fid}.mp4"], "cover": f"films/{fid}/{fid}_cover.jpg",
                "caption_file": cap_rel, "status": "approved", "approval_id": f"claude-film-gate-{now.date().isoformat()}-{fid}",
                "ai_generated": True, "audio_kind": "original_music", "render_version": "film-engine-1",
                "asset_hashes": {f"films/{fid}/{fid}.mp4": qc["mp4_sha"], f"films/{fid}/{fid}_cover.jpg": qc["cover_sha"], "caption": sha(cap.encode())}}
        print(f"QUEUED {fid} '{meta['title']}' at {slot}")
        if not a.dry:
            (ROOT / cap_rel).write_text(cap + "\n", encoding="utf-8")
            posts.append(post)
        room -= 1; queued += 1
    posts.sort(key=lambda p: p["scheduled_utc"])
    if not a.dry and queued:
        (ROOT / "posts.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    ready = [m for m in (ROOT / "films").glob("TDL-F*/meta.json") if json.loads(m.read_text()).get("status") == "approved"
             and json.loads(m.read_text())["id"] not in have]
    print(f"SUMMARY queued={queued} queued_ahead={len(pending) + queued} approved_unqueued={len(ready) - queued}")


if __name__ == "__main__":
    main()
