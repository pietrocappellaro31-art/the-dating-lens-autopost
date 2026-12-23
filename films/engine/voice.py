"""Voiceover for the premium films (founder, 2026-12-23: "We want voiceover on the videos").

meta.json:
  "voice": "af_heart"            (Kokoro-82M voice; af_heart @ 1.00 is the founder's narrator choice of 2026-12-12)
  "voiceover": [{"t": 0.15, "text": "She replies, ok."}, ...]   each line starts at t seconds (or right after the line before)

mix(music_wav, meta, dur, out_wav) synthesises every line with Kokoro, places it, ducks the music under the voice and writes
the stereo 48 kHz mix. Returns the placed lines [{t, start, end, text}] for qc.json. Kokoro runs on the CPU (GitHub Actions).
"""
import json, wave
import numpy as np

SR = 48000; KSR = 24000
GAP = 0.12            # minimum breath between two lines
DUCK_DB = -11.0       # music level under the voice


def read_wav(p):
    with wave.open(str(p)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767
        return x.reshape(-1, w.getnchannels()), w.getframerate()


def write_wav(p, x):
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def synth_lines(meta):
    from kokoro import KPipeline                      # CPU torch + kokoro are installed by films.yml
    voice = meta.get("voice", "af_heart"); speed = float(meta.get("voice_speed", 1.0))
    pipe = KPipeline(lang_code="b" if voice.startswith("b") else "a", repo_id="hexgrad/Kokoro-82M")
    out = []
    for ln in meta["voiceover"]:
        chunks = []
        for r in pipe(ln["text"], voice=voice, speed=speed):
            a = r.audio; a = a.detach().cpu().numpy() if hasattr(a, "detach") else np.asarray(a); chunks.append(a.astype(np.float32))
        a = np.concatenate(chunks) if chunks else np.zeros(1, np.float32)
        idx = np.where(np.abs(a) > 0.004)[0]                                 # trim silence
        if len(idx): a = a[max(0, idx[0] - int(0.02 * KSR)): idx[-1] + int(0.06 * KSR)]
        a = np.interp(np.arange(int(len(a) * SR / KSR)) * KSR / SR, np.arange(len(a)), a).astype(np.float32)   # 24k -> 48k
        out.append(a)
    return out


def mix(music_wav, meta, dur, out_wav):
    music, sr = read_wav(music_wav)
    assert sr == SR, sr
    n = len(music); voice = np.zeros(n, np.float32); placed = []; prev_end = 0.0
    for ln, a in zip(meta["voiceover"], synth_lines(meta)):
        start = max(float(ln["t"]), prev_end + GAP); i = int(start * SR); m = min(len(a), n - i)
        if m > 0: voice[i:i + m] += a[:m]
        end = start + len(a) / SR; prev_end = end
        placed.append({"t": float(ln["t"]), "start": round(start, 3), "end": round(end, 3), "text": ln["text"]})
    pk = np.max(np.abs(voice)) + 1e-9; voice *= 0.92 / pk
    # gentle presence: a light high-pass keeps the voice clear of the piano's low end
    X = np.fft.rfft(voice); f = np.fft.rfftfreq(n, 1 / SR); X *= np.clip((f - 60) / 60, 0, 1); voice = np.fft.irfft(X, n).astype(np.float32)
    # duck the music while she speaks (smooth 120 ms attack/release)
    env = np.zeros(n, np.float32)
    for p in placed: env[int(p["start"] * SR): int((p["end"] + 0.1) * SR)] = 1.0
    k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, mode="same")
    g = 10 ** (DUCK_DB / 20); music = music * (1 - (1 - g) * env)[:, None]
    x = music * 0.62 + voice[:, None] * 0.9
    x /= np.max(np.abs(x)) + 1e-9; x *= 0.8
    write_wav(out_wav, x)
    return placed


def check(placed, meta, dur):
    """QC: every line starts within 0.6 s of its cue and the last one ends before the film does."""
    late = [p for p in placed if p["start"] - p["t"] > 0.6]
    return {"voice lines on cue (<=0.6 s late)": not late, "voice ends before the film": bool(placed) and placed[-1]["end"] <= dur - 0.25}
