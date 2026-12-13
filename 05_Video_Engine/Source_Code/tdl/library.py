"""Music library (Pixabay tracks supplied by the founder, 2026-12-12).

Tracks live in <ROOT>/04_Audio/Music_Library (library.json + prepared/*.opus). In GitHub Actions they are
decrypted there from 04_Audio/encrypted/ with the MUSIC_KEY secret, because the repo is public and the
Pixabay licence doesn't allow redistributing the tracks as standalone music files.

Each Reel gets a track whose mood fits its series, a fresh section of it, and never the same track as the
Reel before it. If the library is missing, the caller falls back to the composed bed (tdl/music.py).
"""
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

from .common import ROOT

LIB = Path(os.environ.get("TDL_MUSIC_DIR", ROOT / "04_Audio" / "Music_Library"))

SERIES_MOODS = {
    "attraction": ["warm", "jazz", "lofi"],
    "psychology of dating": ["lofi", "warm", "jazz", "ambient"],
    "compatibility": ["warm", "lofi", "ambient"],
    "green flag": ["warm", "house", "lofi"],
    "red flag": ["tension", "piano"],
    "communication": ["lofi", "jazz", "warm"],
    "case study": ["house", "lofi", "ambient"],
    "self-awareness": ["piano", "ambient"],
    "post-date": ["piano", "ambient", "warm"],
}
DEFAULT_MOODS = ["lofi", "warm", "jazz", "ambient"]
INTRO_SKIP = 6.0


def load_library():
    p = LIB / "library.json"
    if not p.exists():
        return []
    tracks = json.loads(p.read_text())["tracks"]
    return [t for t in tracks if (LIB / "prepared" / t["file"]).exists()]


def moods_for(record):
    s = (record.get("series") or "").lower()
    for key, moods in SERIES_MOODS.items():
        if key in s:
            return moods
    return DEFAULT_MOODS


def _num(cid):
    m = re.search(r"(\d+)", cid)
    return int(m.group(1)) if m else 0


def _pick(record, tracks):
    moods = moods_for(record)
    pool = sorted([t for t in tracks if t["mood"] in moods] or tracks, key=lambda t: t["id"])
    return pool, pool[_num(record["id"]) % len(pool)]


def choose(record, tracks):
    """Series-matched track, rotating through the pool, never the same as the previous Reel's."""
    pool, pick = _pick(record, tracks)
    prev_path = ROOT / "03_Content" / "Scripts" / f"TDL-{_num(record['id']) - 1:04d}.json"
    if prev_path.exists() and len(pool) > 1:
        _, prev = _pick(json.loads(prev_path.read_text()), tracks)
        if prev["id"] == pick["id"]:
            pick = pool[(pool.index(pick) + 1) % len(pool)]
    return pick


def make_bed(record, out_wav, duration, sr=48000):
    """Write a music bed for this Reel to out_wav. Returns the chosen track dict, or None if no library."""
    tracks = load_library()
    if not tracks:
        return None
    t = choose(record, tracks)
    src = LIB / "prepared" / t["file"]
    need = duration + 0.5
    room = t["duration"] - INTRO_SKIP - need - 2
    h = int(hashlib.sha256(record["id"].encode()).hexdigest(), 16)
    start = INTRO_SKIP + (h % int(room * 10)) / 10 if room > 1 else min(INTRO_SKIP, max(0.0, t["duration"] - need))
    loop = ["-stream_loop", "-1"] if t["duration"] - start < need else []
    af = f"atrim=0:{need:.2f},afade=t=in:st=0:d=0.8,afade=t=out:st={max(0, need - 2.0):.2f}:d=2.0,aresample={sr}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *loop, "-ss", f"{start:.2f}", "-i", str(src), "-af", af,
                    "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)], check=True)
    return {**t, "start": round(start, 1)}
