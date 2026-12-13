"""Beat timing: real Kokoro timestamps when narration exists, otherwise a documented estimate."""
import json
import re

from .common import video_dir

LEAD_IN = 0.15   # seconds of silence before the first word
TAIL = 1.0       # hold after the last word


def _estimate_beat(text, cfg):
    words = text.split()
    t, out = 0.0, []
    wps = cfg["wordsPerSecond"]
    for w in words:
        # longer words take longer; normalised so the average matches wps
        dur = (0.55 + 0.45 * min(len(re.sub(r"\W", "", w)), 12) / 5.0) / wps
        out.append({"word": w, "start": round(t, 3), "end": round(t + dur, 3)})
        t += dur
        if w.endswith((",", ";", ":")):
            t += cfg["commaPause"]
        elif w.endswith((".", "?", "!")) and w is not words[-1]:
            t += cfg["sentencePause"]
    return out, t


def build_timeline(record, brand):
    """Returns dict(beats=[...], duration=float, source='kokoro'|'estimate')."""
    vdir = video_dir(record["id"])
    wfile = vdir / "narration_words.json"
    beats = []
    if wfile.exists():
        data = json.loads(wfile.read_text())
        for b, nb in zip(record["beats"], data["beats"]):
            beats.append({**b, "start": nb["start"], "end": nb["end"], "words": nb["words"]})
        duration = data["duration"] + TAIL
        source = "kokoro"
    else:
        cfg = brand["timingFallback"]
        t = LEAD_IN
        for b in record["beats"]:
            words, d = _estimate_beat(b["say"], cfg)
            for w in words:
                w["start"] = round(w["start"] + t, 3)
                w["end"] = round(w["end"] + t, 3)
            beats.append({**b, "start": round(t, 3), "end": round(t + d, 3), "words": words})
            t += d + cfg["sentencePause"]
        duration = beats[-1]["end"] + TAIL
        source = "estimate"
    outro = None
    last = beats[-1]["words"]
    for k in range(len(last) - 1, -1, -1):          # the spoken "Follow (for more.)" drives the Follow outro
        if _norm(last[k]["word"]) == "follow":
            from .motion import FollowOutro
            ft = last[k]["start"]
            outro = {"start": round(max(beats[-1]["start"] + 0.6, ft - FollowOutro.TAP), 3), "follow_t": ft}
            duration = max(duration, outro["start"] + FollowOutro.DUR + 0.4)
            break
    for i, b in enumerate(beats):
        b["next_start"] = beats[i + 1]["start"] if i + 1 < len(beats) else duration
    segments = build_segments(beats, duration)
    if outro:                                         # the outro card says it; no caption for "Follow for more."
        segments = [sg for sg in segments if sg["start"] < outro["start"] - 0.05]
        if segments:
            segments[-1]["next_start"] = outro["start"]
    return {"beats": beats, "segments": segments, "outro": outro, "duration": round(duration, 3), "source": source}


WORD_LEAD = 0.05     # a word appears this long before it is heard
SEG_MAX = 7          # words on screen at once


def _norm(w):
    return re.sub(r"[^\w']", "", w.lower()).replace("’", "'")


def build_segments(beats, duration):
    """On-screen text = the spoken words, in short phrases, each word revealed exactly when it is said.

    Emphasis (gold italic) comes from the *starred* words of the beat's `show` line."""
    segs = []
    for b in beats:
        em = {_norm(t["text"]) for t in parse_show(b["show"]) if t["em"]}
        words = b["words"]
        chunk = []
        for k, w in enumerate(words):
            chunk.append(w)
            end_sentence = w["word"].endswith((".", "?", "!"))
            soft = w["word"].endswith((",", ";", ":")) and len(chunk) >= 3
            if len(chunk) >= SEG_MAX or end_sentence or soft or k == len(words) - 1:
                segs.append({"beat": b, "tokens": [{"text": x["word"], "em": _norm(x["word"]) in em, "line": 0,
                                                    "t": max(0.0, x["start"] - WORD_LEAD)} for x in chunk],
                             "start": max(0.0, chunk[0]["start"] - WORD_LEAD)})
                chunk = []
    for i, s in enumerate(segs):
        s["next_start"] = segs[i + 1]["start"] if i + 1 < len(segs) else duration
    return segs


def parse_show(show):
    """'Attraction is *not*|compatibility.' -> tokens with emphasis and line breaks."""
    toks = []
    for li, line in enumerate(show.split("|")):
        for m in re.finditer(r"\*([^*]+)\*|(\S+)", line):
            if m.group(1):
                for w in m.group(1).split():
                    toks.append({"text": w, "em": True, "line": li})
            else:
                toks.append({"text": m.group(2), "em": False, "line": li})
    return toks


def write_srt(timeline, path, max_words=6):
    """Caption groups of <= max_words, split at punctuation, from the spoken words."""
    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    groups = []
    for b in timeline["beats"]:
        cur = []
        for w in b["words"]:
            cur.append(w)
            if len(cur) >= max_words or w["word"].endswith((",", ".", "?", "!", ":", ";")):
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
    lines = []
    for i, g in enumerate(groups, 1):
        lines += [str(i), f"{ts(g[0]['start'])} --> {ts(g[-1]['end'] + 0.05)}", " ".join(w["word"] for w in g), ""]
    path.write_text("\n".join(lines))
    return len(groups)
