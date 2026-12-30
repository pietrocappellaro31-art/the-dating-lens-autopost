#!/usr/bin/env python3
"""Lists what Instagram's Audio API offers this account for each search (read-only).   python build/music_search.py "phonk" "slowed" """
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publish  # noqa: E402


def main(queries):
    uid = publish.resolve_identity()
    for kind in ("music", "original_sound"):
        for q in queries:
            try:
                rows = publish.call_graph("ig_audio", {"user_id": uid, "audio_type": kind, "search_query": q}).get("audio", [])
            except Exception as error:
                print(f"{kind} {q!r}: {publish.redact(error)[:200]}")
                continue
            print(f"{kind} {q!r}: {len(rows)}")
            for r in rows[:12]:
                print(f"    {r.get('audio_id')} | {r.get('title')} | {r.get('display_artist') or r.get('ig_username')} | "
                      f"{(r.get('duration_in_ms') or 0) // 1000}s | ads {r.get('is_ads_eligible')}")


if __name__ == "__main__":
    main(sys.argv[1:])
