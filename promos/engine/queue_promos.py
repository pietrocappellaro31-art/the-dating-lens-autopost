"""Queues approved promos: one carousel a day at 10:00 and its story at 17:00, New York time.

    python promos/engine/queue_promos.py --media-dir _media

Nothing is queued unless ops/products.json has enabled = true and the promo's product is on_sale with an https url and a
bio_link_checked date. A promo also needs status "approved" with approved_src_sha equal to the rendered qc.json, a QC pass,
files that match their hashes and a caption that meets the standard. Queued promos that stop meeting any of this leave the
queue; they are never posted with an old price.
"""
import argparse, datetime as dt, hashlib, json, sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "films" / "engine"), str(Path(__file__).resolve().parent)]
import publish                                     # noqa: E402
from caption import compose, lint                  # noqa: E402
from promo import src_sha                          # noqa: E402

EASTERN = ZoneInfo("America/New_York")
SLOTS = {"carousel": 10, "story": 17}              # hour, New York; between the Reels at 8, 12 and 19
BUFFER_DAYS = 3
MIN_LEAD = dt.timedelta(minutes=45)
WAITING = ("approved", "retryable_error")
sha = lambda b: hashlib.sha256(b).hexdigest()


def slot(day, kind):
    return dt.datetime(day.year, day.month, day.day, SLOTS[kind], tzinfo=EASTERN).astimezone(dt.timezone.utc)


def problem(meta, folder, media):
    """why this promo can't be queued, or None"""
    if meta.get("status") != "approved":
        return "not approved"
    if not publish.promo_live({"type": "carousel", "product": meta["product"]}):
        return "promos are off, or the product isn't on sale with a checked link (ops/products.json)"
    f = media / "promos" / meta["id"] / "qc.json"
    if not f.exists():
        return "not rendered yet"
    qc = json.loads(f.read_text(encoding="utf-8"))
    if not qc["pass"]:
        return "QC failed"
    if not meta.get("approved_src_sha") == qc["src_sha"] == src_sha(folder):
        return "the approval, the render and the text are not the same version"
    if any(not (f.parent / n).exists() or sha((f.parent / n).read_bytes()) != h for n, h in qc["files"].items()):
        return "files don't match qc.json"
    return f"caption: {lint(meta)}" if lint(meta) else None


def run(data, media, now, captions, promos=None):
    """Updates data["posts"] and fills captions with the caption files to write, as {path: text}."""
    posts, metas = data["posts"], {}
    for f in sorted((promos or ROOT / "promos").glob("TDL-P*/promo.json")):
        meta = json.loads(f.read_text(encoding="utf-8")); metas[meta["id"]] = (meta, f.parent)
    why = {pid: problem(m, d, media) for pid, (m, d) in metas.items()}
    for p in [p for p in posts if p.get("type") in publish.PROMOS and p.get("status") in WAITING]:
        pid = p["content_id"]; meta = metas.get(pid, ({},))[0]
        if pid not in metas or why[pid] or p.get("src_sha") != meta.get("approved_src_sha"):
            posts.remove(p); print(f"UNQUEUED {p['id']}: {why.get(pid) or 'a new version was approved'}")
    ids = {p["id"] for p in posts}
    taken = {p["scheduled_utc"] for p in posts if p.get("status") not in ("missed", "blocked")}
    today = now.astimezone(EASTERN).date()
    days = [d for d in (today + dt.timedelta(days=i) for i in range(BUFFER_DAYS + 1))
            if slot(d, "carousel") - now >= MIN_LEAD and not any(slot(d, k).strftime("%Y-%m-%dT%H:%M:%SZ") in taken for k in SLOTS)]
    for pid, (meta, _) in metas.items():
        v = f"{pid}-v{meta.get('version', 1)}"
        if why[pid]:
            print(f"{pid}: {why[pid]}"); continue
        if any(f"{v}-{k}" in ids for k in SLOTS):
            continue
        if not days:
            print(f"{pid}: ready, waiting for a free day"); continue
        day, qc = days.pop(0), json.loads((media / "promos" / pid / "qc.json").read_text(encoding="utf-8")); cap = compose(meta); rel = f"build/captions/{pid}.txt"; captions[rel] = cap
        for kind, names in (("carousel", qc["slides"]), ("story", [qc["story"]])):
            posts.append({"id": f"{v}-{kind}", "type": kind, "content_id": pid, "title": meta["title"], "series": "Promo", "experiment": "promo", "product": meta["product"],
                          "scheduled_utc": slot(day, kind).strftime("%Y-%m-%dT%H:%M:%SZ"), "media": [f"promos/{pid}/{n}" for n in names], "caption_file": rel, "status": "approved",
                          "approval_id": f"promo-gate-{today.isoformat()}-{pid}", "ai_generated": True, "src_sha": qc["src_sha"],
                          "asset_hashes": {**{f"promos/{pid}/{n}": qc["files"][n] for n in names}, "caption": sha(cap.encode())}})
        print(f"QUEUED {pid} '{meta['title']}' on {day}")
    posts.sort(key=lambda p: p["scheduled_utc"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--media-dir", required=True); a = ap.parse_args()
    f = ROOT / "posts.json"; data = json.loads(f.read_text(encoding="utf-8")); before = json.dumps(data); captions = {}
    run(data, Path(a.media_dir), dt.datetime.now(dt.timezone.utc), captions)
    if json.dumps(data) != before:
        for rel, text in captions.items(): (ROOT / rel).write_text(text + "\n", encoding="utf-8")
        f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
