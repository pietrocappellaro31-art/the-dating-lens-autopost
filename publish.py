#!/usr/bin/env python3
"""The Dating Lens — Instagram Reels publisher (Python standard library only).

Runs in GitHub Actions on a schedule. Each run publishes at most ONE post: the earliest
entry in posts.json whose slot is due, approved, unpublished and not stale.

Modes
  --dryrun    (default) print what would publish now; no network
  --selftest  check token, account and API reachability; publishes nothing
  --publish   publish the due post, if PUBLISH_ENABLED=true

Environment
  IG_ACCESS_TOKEN    secret, Instagram User access token (Instagram API with Instagram Login)
  PUBLISH_ENABLED    "true" to allow publishing (repo variable, starts unset = paused)
  META_API_VERSION   pinned Graph API version, e.g. v26.0
  EXPECTED_USERNAME  account the token must belong to (default: thedatinglens_)
  RAW_BASE           public base URL of this repo's files, e.g.
                     https://raw.githubusercontent.com/<owner>/the-dating-lens-autopost/main
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
POSTS = ROOT / "posts.json"
HOST = "https://graph.instagram.com"
MAX_PER_DAY = 9            # hard cap, America/New_York calendar day
MAX_PER_WEEK = 63          # hard cap, Monday-Sunday
STALE_AFTER_MIN = 120      # a slot missed by more than this is marked "missed", never dumped later
EARLY_TOLERANCE_MIN = 2
POLL_SECONDS, POLL_MAX = 10, 60   # wait up to ~10 minutes for Meta to process the video


class PublishError(Exception):
    pass


# ----------------------------------------------------------------- time helpers
def now_utc():
    override = os.environ.get("TDL_NOW")   # tests only
    if override:
        return dt.datetime.fromisoformat(override.replace("Z", "+00:00"))
    return dt.datetime.now(dt.timezone.utc)


def parse_utc(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def eastern_day(t):
    """Calendar date in America/New_York without zoneinfo data (US DST rules since 2007)."""
    y = t.year
    # second Sunday in March, 07:00 UTC ; first Sunday in November, 06:00 UTC
    mar = dt.datetime(y, 3, 8, 7, tzinfo=dt.timezone.utc)
    start = mar + dt.timedelta(days=(6 - mar.weekday()) % 7)
    nov = dt.datetime(y, 11, 1, 6, tzinfo=dt.timezone.utc)
    end = nov + dt.timedelta(days=(6 - nov.weekday()) % 7)
    offset = -4 if start <= t < end else -5
    return (t + dt.timedelta(hours=offset)).date()


# ----------------------------------------------------------------- state
def load_posts():
    return json.loads(POSTS.read_text())


def save_posts(data):
    POSTS.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def published_counts(posts, t):
    day, week = 0, 0
    ed = eastern_day(t)
    monday = ed - dt.timedelta(days=ed.weekday())
    for p in posts:
        if p.get("state") in ("published", "unknown") and p.get("published_at"):
            d = eastern_day(parse_utc(p["published_at"]))
            day += d == ed
            week += monday <= d <= monday + dt.timedelta(days=6)
    return day, week


def choose(data, t):
    """Mark stale slots as missed, then return the single post due now (or None, reason)."""
    posts = data["posts"]
    if any(p.get("state") == "unknown" for p in posts):
        return None, "frozen: a previous publish has an unknown outcome — confirm it on the profile, then set its state"
    changed = False
    for p in posts:
        if p.get("state", "queued") == "queued" and t - parse_utc(p["slot_utc"]) > dt.timedelta(minutes=STALE_AFTER_MIN):
            p["state"], p["note"] = "missed", f"slot passed by >{STALE_AFTER_MIN} min at {t.isoformat()}"
            changed = True
    due = [p for p in posts if p.get("state", "queued") == "queued" and p.get("approved") is True
           and parse_utc(p["slot_utc"]) - dt.timedelta(minutes=EARLY_TOLERANCE_MIN) <= t]
    due.sort(key=lambda p: p["slot_utc"])
    day, week = published_counts(posts, t)
    if day >= MAX_PER_DAY:
        return None, f"daily cap reached ({day}/{MAX_PER_DAY})" + (" [stale slots marked]" if changed else "")
    if week >= MAX_PER_WEEK:
        return None, f"weekly cap reached ({week}/{MAX_PER_WEEK})"
    if not due:
        return None, "nothing due" + (" [stale slots marked]" if changed else "")
    return due[0], "due"


def validate_assets(p):
    for key in ("video", "cover"):
        rel = p.get(key)
        if not rel:
            if key == "video":
                raise PublishError("post has no video")
            continue
        f = ROOT / rel
        if not f.exists():
            raise PublishError(f"missing asset {rel}")
        want = p.get(f"{key}_sha256")
        if want and sha256(f) != want:
            raise PublishError(f"checksum mismatch for {rel}")
    if len(p.get("caption", "")) > 2200:
        raise PublishError("caption longer than 2,200 characters")
    if p.get("caption", "").count("#") > 30:
        raise PublishError("more than 30 hashtags")


# ----------------------------------------------------------------- API
def api(method, path, token, params=None, version=None):
    version = version or os.environ.get("META_API_VERSION", "v26.0")
    params = dict(params or {})
    url = f"{HOST}/{version}/{path.lstrip('/')}"
    body = None
    headers = {"Authorization": f"Bearer {token}"}
    if method == "GET":
        if params:
            url += "?" + urllib.parse.urlencode(params)
    else:
        body = urllib.parse.urlencode(params).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        raise PublishError(f"{method} {path} -> HTTP {e.code}: {detail}") from None


def whoami(token):
    me = api("GET", "me", token, {"fields": "user_id,username,account_type"})
    expected = os.environ.get("EXPECTED_USERNAME", "thedatinglens_")
    if me.get("username") != expected:
        raise PublishError(f"token belongs to @{me.get('username')}, expected @{expected} — refusing")
    return me


def publish_one(p, token, log=print):
    me = whoami(token)
    ig = me["user_id"]
    raw = os.environ["RAW_BASE"].rstrip("/")
    params = {"media_type": "REELS", "video_url": f"{raw}/{p['video']}", "caption": p.get("caption", ""),
              "share_to_feed": "true"}
    if p.get("cover"):
        params["cover_url"] = f"{raw}/{p['cover']}"
    c = api("POST", f"{ig}/media", token, params)
    cid = c["id"]
    log(f"container {cid} created for {p['id']}")
    for i in range(POLL_MAX):
        st = api("GET", cid, token, {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise PublishError(f"container {cid} {code}: {st.get('status')}")
        time.sleep(POLL_SECONDS)
    else:
        raise PublishError(f"container {cid} still processing after {POLL_MAX * POLL_SECONDS}s")
    return ig, cid


# ----------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--dryrun", action="store_true")
    g.add_argument("--selftest", action="store_true")
    g.add_argument("--publish", action="store_true")
    a = ap.parse_args(argv)
    t = now_utc()
    data = load_posts()

    if a.selftest:
        token = os.environ.get("IG_ACCESS_TOKEN")
        if not token:
            print("selftest: IG_ACCESS_TOKEN is not set"); return 1
        me = whoami(token)
        lim = api("GET", f"{me['user_id']}/content_publishing_limit", token, {"fields": "quota_usage,config"})
        print(f"selftest OK: @{me['username']} ({me.get('account_type')}), publishing usage: {json.dumps(lim)}")
        return 0

    p, reason = choose(data, t)
    if not a.publish:
        save_posts(data) if reason.endswith("[stale slots marked]") else None
        print(f"[dryrun {t.isoformat()}] " + (f"would publish {p['id']} ({p['slot_utc']})" if p else reason))
        return 0

    save_posts(data)  # persist any 'missed' marks
    if not p:
        print(reason); return 0
    if os.environ.get("PUBLISH_ENABLED", "").lower() != "true":
        print(f"PAUSED (PUBLISH_ENABLED != true): {p['id']} is due but was not published"); return 0
    token = os.environ.get("IG_ACCESS_TOKEN")
    if not token:
        print("IG_ACCESS_TOKEN missing"); return 1
    try:
        validate_assets(p)
        ig, cid = publish_one(p, token)
    except PublishError as e:
        p["state"], p["note"] = "failed", str(e)[:400]
        save_posts(data)
        print(f"FAILED {p['id']}: {e}"); return 1
    # record intent BEFORE media_publish so an interrupted run can never double-post
    p["state"], p["container_id"], p["published_at"] = "unknown", cid, t.isoformat()
    save_posts(data)
    try:
        r = api("POST", f"{ig}/media_publish", os.environ["IG_ACCESS_TOKEN"], {"creation_id": cid})
    except PublishError as e:
        p["note"] = f"media_publish error, outcome unknown: {str(e)[:300]}"
        save_posts(data)
        print(f"UNKNOWN {p['id']}: {e}"); return 1
    p["state"], p["media_id"] = "published", r.get("id")
    p.pop("note", None)
    save_posts(data)
    print(f"PUBLISHED {p['id']} -> media {p['media_id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
