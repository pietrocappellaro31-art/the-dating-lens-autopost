#!/usr/bin/env python3
"""Weekly Instagram insights for published Reels -> 08_Analytics/insights.json (read-only Graph API calls).

Runs in GitHub Actions with the existing IG_ACCESS_TOKEN secret. It never prints the token, never posts, and never
changes anything on Instagram. Each metric is requested on its own so one retired metric can't hide the others;
a metric the API refuses is recorded as null with the reason, never estimated.
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "08_Analytics" / "insights.json"
METRICS = ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions",
           "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]


def graph(path, **params):
    params["access_token"] = os.environ["IG_ACCESS_TOKEN"]
    url = f"https://graph.facebook.com/{os.environ.get('META_API_VERSION') or 'v26.0'}/{path}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.loads(r.read()), None
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read()).get("error", {}).get("message", "")
        except Exception:
            msg = ""
        return None, f"HTTP {e.code}: {msg[:160]}"


MUSIC_FIELDS = ("title", "artist", "audio_id", "audio_type", "is_ads_eligible", "genres", "profile", "tier", "source", "rank", "score", "audio_volume", "video_volume")


def music_rows(posts, reels, account):
    """One row per Reel published since Instagram music arrived: the song, how it was chosen, and what was measured.
    A Reel doing well next to a song is a correlation; it does not show the song caused it."""
    by_id = {r["media_id"]: r for r in reels}; rows = []
    for p in posts:
        r = by_id.get(p.get("published_id"))
        if not r or p.get("status") != "published" or "music" not in p:
            continue
        m = p["music"]; got = m.get("attached") is True; x = r["metrics"]; b = r.get("basic") or {}
        likes, comments = (x.get(a) if x.get(a) is not None else b.get(c) for a, c in (("likes", "like_count"), ("comments", "comments_count")))
        rows.append({"account": account, "media_id": p["published_id"], "content_id": p["content_id"], "published_at_utc": p.get("published_at_utc"),
                     "content_category": p.get("experiment"), "instagram_music": got, "song": {k: m.get(k) for k in MUSIC_FIELDS} if got else None,
                     "views": x.get("views"), "reach": x.get("reach"), "likes": likes, "comments": comments, "shares": x.get("shares"), "saves": x.get("saved"),
                     "avg_watch_time_ms": x.get("ig_reels_avg_watch_time"), "total_watch_time_ms": x.get("ig_reels_video_view_total_time")})
    return sorted(rows, key=lambda r: r["published_at_utc"] or "")


def main():
    if not os.environ.get("IG_ACCESS_TOKEN"):
        print("IG_ACCESS_TOKEN not set; nothing to do"); return 0
    manifest = json.loads((ROOT / "posts.json").read_text()); posts = manifest["posts"]
    rows = []
    for p in posts:
        if p.get("status") != "published" or not p.get("published_id") or p.get("type") == "story":      # a story's numbers vanish after 24 h
            continue
        mid = p["published_id"]; row = {"content_id": p["content_id"], "title": p.get("title"), "type": p.get("type"), "format": p.get("audio_kind"),
                                         "published_at_utc": p.get("published_at_utc"), "media_id": mid, "metrics": {}, "errors": {}}
        for m in METRICS:
            data, err = graph(f"{mid}/insights", metric=m)
            if data and data.get("data"):
                vals = data["data"][0].get("values") or [{}]
                row["metrics"][m] = data["data"][0].get("total_value", {}).get("value", vals[0].get("value"))
            else:
                row["metrics"][m] = None; row["errors"][m] = err or "no data"
        basic, err = graph(mid, fields="like_count,comments_count,timestamp,permalink")   # works without insights permission
        if basic:
            row["basic"] = {k: basic.get(k) for k in ("like_count", "comments_count", "timestamp", "permalink")}
        else:
            row["errors"]["basic"] = err
        rows.append(row)
    rows.sort(key=lambda r: r.get("published_at_utc") or "")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"collected_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                               "source": "Instagram Graph API (read-only insights)", "reels": rows}, indent=2) + "\n")
    music = music_rows(posts, rows, manifest.get("expected_handle"))
    (OUT.parent / "music_performance.json").write_text(json.dumps({"collected_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "note": "null means Instagram did not report it; differences between songs are correlations, not causes", "reels": music}, indent=2, ensure_ascii=False) + "\n")
    ok = sum(1 for r in rows for v in r["metrics"].values() if v is not None)
    nb = sum(1 for r in rows if r.get("basic"))
    print(f"insights: {len(rows)} published Reels, {ok} insight values, {nb} with likes/comments")
    if rows and ok == 0:
        print("::warning::no insight metrics: the token likely lacks instagram_manage_insights (founder: add it to the tdl-autopost system user token)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
