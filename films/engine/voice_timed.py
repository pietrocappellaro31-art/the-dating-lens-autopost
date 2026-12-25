"""Voice-first narration for DUSK films (the "Look, a bird." v7 standard, founder 2026-12-25).

The voice is made before any frame: every word's time drives the captions, the words in the sky, the camera cuts and
the gestures, as in v7. render.py calls:

    timing = synth(meta, out_dir)        # writes voice.wav (48 kHz mono) and timing.json, returns the timing dict
    mix(music_wav, voice_wav, timing, out_wav)

meta.json:
    "style": "dusk", "voice": "af_heart", "voice_speed": 1.0,
    "voiceover": [{"text": "...", "pause": 0.3}, ...]     lines are spoken one after another; `pause` follows the line;
                                                           an optional "t" holds a line until that second.
"""
import json, re, wave
import numpy as np

KSR = 24000; SR = 48000; LEAD = 0.1
DUCK_DB = -11.0


def _words(pipe, text, voice, speed):
    chunks, words, off = [], [], 0.0
    for res in pipe(text, voice=voice, speed=speed):
        a = res.audio; a = a.detach().cpu().numpy() if hasattr(a, "detach") else np.asarray(a)
        for tok in (res.tokens or []):
            if not re.search(r"\w", tok.text):
                if words and tok.text.strip(): words[-1]["word"] += tok.text.strip()
                continue
            if getattr(tok, "start_ts", None) is None: continue
            words.append({"word": tok.text, "start": off + tok.start_ts, "end": off + tok.end_ts})
        chunks.append(a.astype(np.float32)); off += len(a) / KSR
    return (np.concatenate(chunks) if chunks else np.zeros(1, np.float32)), words


def _trim(a, thr=0.004):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a, 0.0
    s = max(0, idx[0] - int(0.03 * KSR)); e = min(len(a), idx[-1] + int(0.08 * KSR))
    return a[s:e], s / KSR


def synth(meta, out_dir):
    from kokoro import KPipeline
    voice = meta.get("voice", "af_heart"); speed = float(meta.get("voice_speed", 1.0))
    pipe = KPipeline(lang_code="b" if voice.startswith("b") else "a", repo_id="hexgrad/Kokoro-82M")
    parts = [np.zeros(int(LEAD * KSR), np.float32)]; cur = LEAD; lines = []
    for ln in meta["voiceover"]:
        hold = float(ln.get("t", 0)) - cur
        if hold > 0: parts.append(np.zeros(int(hold * KSR), np.float32)); cur += hold
        a, w = _words(pipe, ln["text"], voice, speed); a, off = _trim(a)
        for x in w: x["start"] = round(x["start"] - off + cur, 3); x["end"] = round(x["end"] - off + cur, 3)
        lines.append({"text": ln["text"], "cue": ln.get("t"), "start": round(cur, 3), "end": round(cur + len(a) / KSR, 3), "words": w})
        parts.append(a); cur += len(a) / KSR
        p = float(ln.get("pause", 0.3)); parts.append(np.zeros(int(p * KSR), np.float32)); cur += p
    v = np.concatenate(parts)
    v = np.interp(np.arange(int(len(v) * SR / KSR)) * KSR / SR, np.arange(len(v)), v).astype(np.float32)
    with wave.open(str(out_dir / "voice.wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes())
    tm = {"duration": round(cur, 3), "voice": voice, "speed": speed, "lines": lines}
    (out_dir / "timing.json").write_text(json.dumps(tm, indent=1) + "\n")
    return tm


def _read(p):
    with wave.open(str(p)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767
        return x.reshape(-1, w.getnchannels()), w.getframerate()


def mix(music_wav, voice_wav, tm, out_wav):
    music, sr = _read(music_wav); voice, vsr = _read(voice_wav); assert sr == vsr == SR
    n = len(music); v = np.zeros(n, np.float32); m = min(n, len(voice)); v[:m] = voice[:m, 0]
    v *= 0.92 / (np.max(np.abs(v)) + 1e-9)
    X = np.fft.rfft(v); f = np.fft.rfftfreq(n, 1 / SR); X *= np.clip((f - 60) / 60, 0, 1); v = np.fft.irfft(X, n).astype(np.float32)
    env = np.zeros(n, np.float32)
    for ln in tm["lines"]: env[int(ln["start"] * SR): int((ln["end"] + 0.1) * SR)] = 1.0
    k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, mode="same")
    music = music * (1 - (1 - 10 ** (DUCK_DB / 20)) * env)[:, None]
    x = music * 0.62 + v[:, None] * 0.9; x /= np.max(np.abs(x)) + 1e-9; x *= 0.8
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def check(tm, dur):
    late = [ln for ln in tm["lines"] if ln.get("cue") is not None and ln["start"] - float(ln["cue"]) > 0.6]
    return {"voice ends before the film": tm["lines"][-1]["end"] <= dur - 0.4, "voice lines on cue": not late}
