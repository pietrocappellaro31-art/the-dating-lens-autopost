"""Local Kokoro-82M narration with per-word timestamps. Runs offline once the model is cached.

Requires (installed by setup_mac.sh into the project venv): kokoro, espeak-ng (Homebrew).
"""
import json
import re
import time
import wave

import numpy as np

from .common import CONFIG, load_brand, video_dir

SR = 24000
BEAT_PAUSE = 0.32  # seconds between beats


def _pipeline(voice):
    from kokoro import KPipeline  # imported lazily so the rest of the engine works without it
    lang = "b" if voice.startswith("b") else "a"
    return KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M")


def _apply_pronunciations(text):
    p = CONFIG / "pronunciations.json"
    if not p.exists():
        return text
    for word, ipa in json.loads(p.read_text()).items():
        if word.startswith("_"):
            continue
        text = re.sub(rf"\b{re.escape(word)}\b", f"[{word}](/{ipa}/)", text)
    return text


def synth(pipe, text, voice, speed):
    """Returns (float32 audio, [ {word,start,end} ])."""
    chunks, words, offset = [], [], 0.0
    for res in pipe(_apply_pronunciations(text), voice=voice, speed=speed):
        a = res.audio
        a = a.detach().cpu().numpy() if hasattr(a, "detach") else np.asarray(a)
        for tok in (res.tokens or []):
            if not re.search(r"\w", tok.text):
                if words and tok.text.strip():           # keep punctuation on the word before it (for on-screen text)
                    words[-1]["word"] += tok.text.strip()
                continue
            if getattr(tok, "start_ts", None) is None:
                continue
            words.append({"word": tok.text, "start": round(offset + tok.start_ts, 3), "end": round(offset + tok.end_ts, 3)})
        chunks.append(a.astype(np.float32))
        offset += len(a) / SR
    return (np.concatenate(chunks) if chunks else np.zeros(1, np.float32)), words


def trim(a, thresh=0.004):
    idx = np.where(np.abs(a) > thresh)[0]
    if len(idx) == 0:
        return a, 0.0
    s = max(0, idx[0] - int(0.03 * SR))
    e = min(len(a), idx[-1] + int(0.08 * SR))
    return a[s:e], s / SR


def write_wav(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


def narrate(record, voice=None, speed=None, log=print):
    brand = load_brand()
    voice = voice or record.get("voiceId") or brand["narrator"]["voiceId"]
    speed = speed or record.get("voiceSpeed") or brand["narrator"]["speed"] or 1.0
    if not voice:
        raise SystemExit("No narrator voice approved yet. Pass --voice am_michael (etc.) or approve one in brand.json.")
    pipe = _pipeline(voice)
    t0 = time.time()
    out, beats, cursor = [np.zeros(int(0.15 * SR), np.float32)], [], 0.15
    for b in record["beats"]:
        a, words = synth(pipe, b["say"], voice, speed)
        a, cut = trim(a)
        for w in words:
            w["start"] = round(max(0.0, w["start"] - cut) + cursor, 3)
            w["end"] = round(max(0.0, w["end"] - cut) + cursor, 3)
        if not words:  # timestamps unavailable: spread words evenly over the audio
            ws = b["say"].split()
            L = len(a) / SR
            words = [{"word": w, "start": round(cursor + L * k / len(ws), 3), "end": round(cursor + L * (k + 1) / len(ws), 3)} for k, w in enumerate(ws)]
        beats.append({"start": round(cursor, 3), "end": round(cursor + len(a) / SR, 3), "words": words})
        out += [a, np.zeros(int(BEAT_PAUSE * SR), np.float32)]
        cursor += len(a) / SR + BEAT_PAUSE
    audio = np.concatenate(out)
    vdir = video_dir(record["id"])
    vdir.mkdir(parents=True, exist_ok=True)
    write_wav(vdir / "narration.wav", audio)
    dur = len(audio) / SR
    (vdir / "narration_words.json").write_text(json.dumps({"voice": voice, "speed": speed, "duration": round(dur, 3), "beats": beats}, indent=2))
    secs = time.time() - t0
    log(f"  narration {dur:.1f}s generated in {secs:.1f}s with {voice} @ {speed}")
    return {"duration": dur, "seconds": secs, "voice": voice, "speed": speed}
