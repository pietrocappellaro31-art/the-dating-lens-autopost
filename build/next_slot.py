#!/usr/bin/env python3
"""Sleep until the next queued slot is due (used by the self-chaining publish run).

GitHub's cron for this repo can be hours late or silent, so publish.yml also keeps one "chain" run
alive: it waits here, publishes, then dispatches the next chain run. Capped below the 6 h job limit.
"""
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_WAIT = 5 * 3600 + 40 * 60
AFTER_SLOT = 90  # seconds after the slot, so publish.py sees it as due


def main():
    now = dt.datetime.now(dt.timezone.utc)
    posts = json.loads((ROOT / "posts.json").read_text())["posts"]
    future = sorted(dt.datetime.fromisoformat(p["scheduled_utc"].replace("Z", "+00:00"))
                    for p in posts if p.get("status") in ("approved", "retryable_error"))
    due_now = any(t <= now for t in future)
    upcoming = [t for t in future if t > now]
    if os.environ.get("PUBLISH_ENABLED", "").lower() != "true":
        wait = 1800                              # paused: re-check every 30 min so enabling takes effect fast
    elif due_now:
        wait = 600                               # something is late or retrying; never spin
    elif upcoming:
        wait = min(MAX_WAIT, (upcoming[0] - now).total_seconds() + AFTER_SLOT)
    else:
        wait = MAX_WAIT
    print(f"now {now:%Y-%m-%d %H:%M}Z; next slot {upcoming[0] if upcoming else 'none'}; sleeping {wait / 60:.0f} min", flush=True)
    time.sleep(max(0, wait))
    return 0


if __name__ == "__main__":
    sys.exit(main())
