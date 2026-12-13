"""Original sound effects (synthesised here, no licence needed), placed on the timeline.

* opening hit: soft sub boom + airy shimmer under the first word
* whoosh: on every beat change, as the visual and text swap
* tick: a very light pop when each on-screen phrase appears
* chime: two bell notes under the closing line
"""
import wave

import numpy as np
from scipy.signal import butter, lfilter

SR = 48000


def _noise(n, rng):
    return rng.normal(0, 1, n)


def _bandsweep(sig, f0, f1):
    """Crude swept band-pass: filter in short blocks with a moving centre frequency."""
    out = np.zeros_like(sig)
    blk = 1024
    nb = max(1, len(sig) // blk)
    zi = None
    for k in range(nb + 1):
        seg = sig[k * blk:(k + 1) * blk]
        if not len(seg):
            break
        fc = f0 * (f1 / f0) ** (k / max(1, nb))
        lo, hi = max(40, fc * 0.6), min(SR / 2 - 100, fc * 1.6)
        b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], btype="band")
        if zi is None or len(zi) != max(len(a), len(b)) - 1:
            zi = np.zeros(max(len(a), len(b)) - 1)
        y, zi = lfilter(b, a, seg, zi=zi)
        out[k * blk:k * blk + len(seg)] = y
    return out


def whoosh(rng, dur=0.55):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6
    s = _bandsweep(_noise(n, rng), 500, 3500) * env
    return s / (np.abs(s).max() + 1e-9)


def boom(rng, dur=1.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 42 + 50 * np.exp(-t * 9)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    air = _bandsweep(_noise(n, rng), 6000, 3000) * np.exp(-t * 2.5) * 0.25
    shimmer = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * 2.2) for fr in (1174.7, 1760.0, 2349.3)) * 0.08
    s = sub + air + shimmer
    return s / (np.abs(s).max() + 1e-9)


def tick(rng, dur=0.07):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 1450 * t) * np.exp(-t * 90) + 0.3 * _noise(n, rng) * np.exp(-t * 160)
    return s / (np.abs(s).max() + 1e-9)


def chime(rng, dur=1.8):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for k, fr in enumerate((1318.5, 1975.5)):
        d = int(k * 0.14 * SR)
        tt = t[: n - d]
        s[d:] += (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * 2.76 * fr * tt) * np.exp(-tt * 6)) * np.exp(-tt * 2.8)
    return s / (np.abs(s).max() + 1e-9)


def build_sfx(path, timeline, segments, duration, seed=11):
    rng = np.random.default_rng(seed)
    buf = np.zeros(int((duration + 2) * SR))

    def put(sig, at, gain):
        i = max(0, int(at * SR))
        n = min(len(sig), len(buf) - i)
        if n > 0:
            buf[i:i + n] += sig[:n] * gain

    beats = timeline["beats"]
    put(boom(rng), max(0.0, beats[0]["start"] - 0.1), 0.55)
    for b in beats[1:]:
        put(whoosh(rng), b["start"] - 0.38, 0.32)
    for s in segments:
        put(tick(rng), s["start"] - 0.02, 0.10)
    put(chime(rng), beats[-1]["start"] + 0.05, 0.22)
    buf = buf[: int(duration * SR)]
    stereo = np.stack([buf, buf], axis=1)
    stereo = np.clip(stereo, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
    return path
