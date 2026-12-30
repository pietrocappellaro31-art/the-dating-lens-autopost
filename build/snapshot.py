#!/usr/bin/env python3
"""Daily account numbers -> 08_Analytics/account_daily.json, the source of the founder's Sunday email (ops/WEEKLY_EMAIL.md).

One row per UTC day: the public follower count (readable without the insights permission) and the account's views over
the 7 days before the reading and the 7 days before those. Read-only. A number Instagram refuses is stored as null with
the reason, never estimated. Sales never go in this file: this repository is public.

  python build/snapshot.py             take today's reading (needs IG_ACCESS_TOKEN)
  python build/snapshot.py --report    print last week's numbers from the stored readings (no token needed)
"""
import json, os, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "build")]
from insights import graph  # noqa: E402

OUT = ROOT / "08_Analytics" / "account_daily.json"
KEEP_DAYS = 400


def load():
    return json.loads(OUT.read_text())["days"] if OUT.exists() else []


def views(user, end):
    """(views in the 7 days before `end`, reason when unavailable)"""
    data, err = graph(f"{user}/insights", metric="views", period="day", metric_type="total_value",
                      since=int((end - timedelta(days=7)).timestamp()), until=int(end.timestamp()))
    value = ((data or {}).get("data") or [{}])[0].get("total_value", {}).get("value")
    return value, None if value is not None else err or "no data"


def take(now):
    import publish
    user = publish.resolve_identity()          # stops unless the token reaches exactly @thedatinglens_
    basic, err = graph(user, fields="followers_count,media_count")
    basic = basic or {}
    this, e1 = views(user, now)
    before, e2 = views(user, now - timedelta(days=7))
    row = {"date": now.strftime("%Y-%m-%d"), "taken_at_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "followers": basic.get("followers_count"), "media_count": basic.get("media_count"),
           "views_last_7_days": this, "views_previous_7_days": before}
    errors = {k: v for k, v in (("followers", err), ("views_last_7_days", e1), ("views_previous_7_days", e2)) if v}
    return {**row, "errors": errors} if errors else row


def merge(days, row):
    return sorted([d for d in days if d["date"] != row["date"]] + [row], key=lambda d: d["date"])[-KEEP_DAYS:]


def report(days, today):
    """Growth compares the newest reading with the newest one at least 7 days older; until that exists, with the oldest
    there is, and `followers_since` / `full_week` say so."""
    if not days:
        return {"status": "no readings yet"}
    last = days[-1]; end = date.fromisoformat(last["date"])
    known = [d for d in days if d["followers"] is not None and d["date"] < last["date"]]
    week = [d for d in known if date.fromisoformat(d["date"]) <= end - timedelta(days=7)]
    base = week[-1] if week else known[0] if known else None
    ok = base is not None and last["followers"] is not None
    return {"reading_date": last["date"], "stale": (today - end).days > 1, "followers": last["followers"],
            "followers_gained": last["followers"] - base["followers"] if ok else None,
            "followers_since": base["date"] if ok else None,
            "full_week": ok and (end - date.fromisoformat(base["date"])).days == 7,
            "views_last_7_days": last["views_last_7_days"], "views_previous_7_days": last["views_previous_7_days"],
            "errors": last.get("errors", {})}


def main(argv):
    now = datetime.now(timezone.utc)
    if "--report" in argv:
        print(json.dumps(report(load(), now.date()), indent=2)); return 0
    if not os.environ.get("IG_ACCESS_TOKEN"):
        print("IG_ACCESS_TOKEN not set; nothing to do"); return 0
    row = take(now)
    OUT.write_text(json.dumps({"source": "Instagram Graph API (read-only)", "days": merge(load(), row)}, indent=1) + "\n")
    print("snapshot:", json.dumps(row))
    granted, err = graph("me/permissions")     # names only: shows what the token still lacks
    print("token permissions:", ", ".join(sorted(p["permission"] for p in (granted or {}).get("data", []) if p.get("status") == "granted")) or err)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
