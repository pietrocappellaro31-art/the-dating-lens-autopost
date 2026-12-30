#!/usr/bin/env python3
"""Read-only check of Instagram's Audio API for this account, plus one UNPUBLISHED Reel container. Publishes nothing.

    python build/music_probe.py            trending lists, a search, metadata, token permissions
    python build/music_probe.py --container   also creates one unpublished container with audio attached
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publish  # noqa: E402


def attempt(label, fn):
    try:
        out = fn()
        print(f"OK   {label}")
        return out
    except Exception as error:                      # a probe reports every failure and carries on
        print(f"FAIL {label}: {publish.redact(error)[:400]}")
        return None


def show(result, n=30):
    rows = (result or {}).get("audio") or (result or {}).get("data") or []
    print("  top-level keys:", sorted((result or {}).keys()), "| rows:", len(rows))
    if rows:
        print("  row keys:", sorted(rows[0].keys()))
    for i, r in enumerate(rows[:n], 1):
        print(f"  {i:2d}. {r.get('title')!r} / {r.get('display_artist') or r.get('ig_username')!r} "
              f"{(r.get('duration_in_ms') or 0) / 1000:.0f}s ads={r.get('is_ads_eligible')} id={r.get('audio_id')}")
    return rows


def main(argv):
    uid = publish.resolve_identity()
    perms = attempt("token permissions", lambda: publish.call_graph("me/permissions"))
    print("  ", sorted(p["permission"] for p in (perms or {}).get("data", []) if p.get("status") == "granted"))
    g = lambda **kw: publish.call_graph("ig_audio", {"user_id": uid, **kw})
    music = show(attempt("trending music", lambda: g(audio_type="music")))
    show(attempt("trending original sounds", lambda: g(audio_type="original_sound")), 10)
    for q in ("romantic", "Taylor Swift", "lofi"):
        show(attempt(f"search {q!r}", lambda q=q: g(audio_type="music", search_query=q)), 8)
    if music:
        meta = attempt("metadata", lambda: publish.call_graph(music[0]["audio_id"], {"user_id": uid}))
        print("  ", {k: v for k, v in (meta or {}).items() if "url" not in k and "link" not in k and "uri" not in k})
    if "--container" in argv and music:
        manifest = publish.load_manifest()
        post = next(p for p in manifest["posts"] if p["status"] == "approved")
        cfg = {"audio_id": music[0]["audio_id"], "audio_volume": 12, "video_volume": 100}
        c = attempt("unpublished container with audio", lambda: publish.call_graph(f"{uid}/media", {
            "media_type": "REELS", "video_url": publish.media_url(manifest, post["media"][0]), "caption": "test",
            "is_ai_generated": "true", "audio_configuration": json.dumps(cfg)}, "POST"))
        for _ in range(30):
            if not c:
                break
            st = attempt("container status", lambda: publish.call_graph(c["id"], {"fields": "status_code,status,copyright_check_status"}))
            print("  ", st)
            if not st or st.get("status_code") != "IN_PROGRESS":
                break
            time.sleep(10)
    print("Nothing was published.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
