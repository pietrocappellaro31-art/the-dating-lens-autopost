#!/usr/bin/env python3
"""Exit 0 when a production run is needed (queue running low or covers on an old template), else 1.

Called by the self-chaining publish run, because GitHub's cron for produce.yml can be late or silent.
"""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIN_AHEAD = 8
COVER_VERSION = 2   # keep in step with tdl/cover.py
RENDER_VERSION = 2  # keep in step with build/produce.py


def main():
    now = dt.datetime.now(dt.timezone.utc)
    posts = json.loads((ROOT / "posts.json").read_text())["posts"]
    pending = [p for p in posts if p.get("status") in ("approved", "retryable_error")]
    ahead = [p for p in pending if dt.datetime.fromisoformat(p["scheduled_utc"].replace("Z", "+00:00")) > now]
    stale = [p["content_id"] for p in pending if (p.get("cover") and p.get("cover_version") != COVER_VERSION)
             or p.get("render_version") != RENDER_VERSION]
    print(f"{len(ahead)} queued ahead; {len(stale)} Reels on an old cover or render version")
    return 0 if (len(ahead) < MIN_AHEAD or stale) else 1


if __name__ == "__main__":
    sys.exit(main())
