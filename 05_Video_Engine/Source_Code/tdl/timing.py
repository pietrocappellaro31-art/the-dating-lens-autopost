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
    # on-screen tokens reveal across the first ~75% of each beat
    for i, b in enumerate(beats):
        toks = parse_show(b["show"])
        span = max(0.4, (b["end"] - b["start"]) * 0.75)
        n = max(1, len(toks))
        for k, tok in enumerate(toks):
            tok["t"] = b["start"] + span * k / n
        b["tokens"] = toks
        b["next_start"] = beats[i + 1]["start"] if i + 1 < len(beats) else duration
    return {"beats": beats, "duration": round(duration, 3), "source": source}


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
