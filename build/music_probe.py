#!/usr/bin/env python3
"""Checks Instagram music end to end WITHOUT publishing: discovery, the choice for every queued Reel, and (with
--container) one unpublished Reel container with the first choice attached, which Instagram discards after 24 hours.

    python build/music_probe.py [--container]
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publish  # noqa: E402
import trending_audio as T  # noqa: E402


def main(argv):
    uid = publish.resolve_identity()
    manifest = publish.load_manifest()
    settings = T.load_config(manifest["expected_handle"])
    if not settings:
        print("Instagram music is off for this channel")
        return 0
    engine = T.Engine(publish.call_graph, manifest["expected_handle"], settings, log=print)
    for style in publish._read_json("ops/music.json", {}).get("styles", {}):
        styled = T.Engine(publish.call_graph, manifest["expected_handle"], T.load_config(manifest["expected_handle"], style=style), log=print)
        print(f"style {style}:")
        for c in styled.plan(uid, {"id": style, "text": "", "moods": {}, "kind": "voiceover", "sponsored": False}):
            print(f"    {c['score']} {c['title']} / {c['artist']} [{c['tier']}] {c['source']} {c['parts']} id {c['audio_id']}")
    tracks = engine.trending(uid)
    print(f"trending now: {len(tracks)} songs")
    for t in engine._measure(tracks, ({}, 0)):
        print(f"  {t['rank']:2d}. {t['title']} / {t['artist']} | ads {t['is_ads_eligible']} | known {t['known']} | {', '.join(t['genres'][:5])}")
    engine.save_cache()
    queued = [p for p in manifest["posts"] if p["status"] == "approved"]
    first = None
    history = [p["music"] for p in manifest["posts"] if p["status"] == "published" and (p.get("music") or {}).get("attached")]
    for post in queued:
        meta = publish._read_json(f"films/{post['content_id']}/meta.json", {})
        reel = T.describe_reel(post, meta)
        engine.c = T.load_config(manifest["expected_handle"], style=meta.get("music_style"))
        choices = engine.plan(uid, reel, history)
        print(f"{post['id']} {post['title']} | {reel['kind']} | {', '.join(f'{m} {v:.1f}' for m, v in reel['moods'].items())}")
        for c in choices:
            print(f"    {c['score']} {c['title']} / {c['artist']} [{c['tier']}] {c['parts']} vol {c['audio_volume']}/{c['video_volume']}")
        if choices:
            history.append(choices[0])
            first = first or (post, choices[0])
    if "--container" in argv and first:
        post, choice = first
        test = {**post, "nobed": post.get("nobed") or post["media"][0]}
        cid = publish.create_container(uid, manifest, test, choice)
        print(f"unpublished container created with {choice['title']}")
        for i in range(30):
            try:
                code = publish.container_status(cid)
            except RuntimeError as error:
                code = f"error: {error}"
            print(f"  {i * 10:3d} s: {code}")
            if code in ("FINISHED", "ERROR", "EXPIRED"):
                break
            time.sleep(10)
        print(f"  copyright match: {publish.copyright_match(cid)}")
        print(f"  on the profile: {publish.find_published(uid, {**post, 'last_attempt_utc': publish.now_iso()})}")
    print("Nothing was published.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
