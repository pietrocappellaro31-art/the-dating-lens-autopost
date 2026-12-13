"""Original sound effects (synthesised here, no licence needed), each tied to what is on screen.

* opening hit: soft sub boom + airy shimmer under the first word
* message received ("them" bubble): a two-note notification ding
* message sent ("me" bubble): a quick upward "sent" swoop with a soft pop
* checklist: a crisp pen-tick as each check mark draws
* arrows: a short airy zip as the arrows shoot across
* circles: a warm rising swell as the two circles move together or apart
* closing lens card: a soft click as the rings lock, then a two-bell chime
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


def ding(rng, dur=0.55):
    """Incoming message notification: two quick bright notes (original pitch pair)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for k, fr in enumerate((1396.9, 2093.0)):          # F6 then C7
        d = int(k * 0.085 * SR)
        tt = t[: n - d]
        s[d:] += (np.sin(2 * np.pi * fr * tt) + 0.25 * np.sin(2 * np.pi * 2 * fr * tt) * np.exp(-tt * 20)) * np.exp(-tt * 11) * (1 - np.exp(-tt * 900))
    return s / (np.abs(s).max() + 1e-9)


def sent(rng, dur=0.32):
    """Outgoing message: a fast upward swoop ending in a soft pop."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 500 + 1300 * (t / dur) ** 1.6
    sw = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.clip(t / (dur * 0.8), 0, 1)) * 0.5
    pop_t = t[: int(0.06 * SR)]
    pop = np.sin(2 * np.pi * 900 * pop_t) * np.exp(-pop_t * 70)
    s = sw.copy()
    i = int(dur * 0.72 * SR)
    s[i:i + len(pop)] += pop[: max(0, n - i)]
    return s / (np.abs(s).max() + 1e-9)


def pen_tick(rng, dur=0.12):
    n = int(dur * SR)
    t = np.arange(n) / SR
    click = _bandsweep(_noise(n, rng), 3000, 4500) * np.exp(-t * 120)
    tone = np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 60) * 0.4
    s = click + tone
    return s / (np.abs(s).max() + 1e-9)


def zip_(rng, dur=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = _bandsweep(_noise(n, rng), 1200, 6000) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return s / (np.abs(s).max() + 1e-9)


def swell(rng, dur=1.0, up=True):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0, f1 = (220, 330) if up else (330, 247)
    f = f0 + (f1 - f0) * (t / dur)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    s = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(2 * np.pi * np.cumsum(2 * f) / SR)) * env
    return s / (np.abs(s).max() + 1e-9)


def lock_click(rng, dur=0.1):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90) + 0.5 * _bandsweep(_noise(n, rng), 2500, 2500) * np.exp(-t * 150))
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
    for i, b in enumerate(beats):
        v, t0 = b["visual"], b["start"]
        prev = beats[i - 1]["visual"] if i else {"type": "none"}
        kind = v.get("type")
        if kind == "messages":
            from .scenes import message_times
            for (dots_t, pop_t), it in zip(message_times(v.get("items", [])), v.get("items", [])):
                at = t0 + pop_t                                 # when each bubble pops in (scenes.messages)
                if it.get("from") == "me":
                    put(sent(rng), at - 0.2, 0.30)
                else:
                    put(ding(rng), at, 0.34)
        elif kind == "checklist":
            for k, _ in enumerate(v.get("items", [])):
                put(pen_tick(rng), t0 + 0.5 + k * 0.9 + 0.12, 0.30)   # as each check mark draws
        elif kind == "arrows" and not (prev.get("type") == "arrows" and prev.get("mode") == v.get("mode")):
            put(zip_(rng), t0 + 0.05, 0.22)
        elif kind == "circles":
            g0 = prev.get("gap", 3.0) if prev.get("type") == "circles" else 3.0
            if i == 0 or prev.get("type") != "circles" or abs(v.get("gap", 3.0) - g0) > 0.2:
                put(swell(rng, up=v.get("gap", 3.0) <= g0), t0, 0.20)
        elif kind == "lens":
            put(lock_click(rng), t0 + 0.95, 0.24)               # rings finish sliding together
    o = timeline.get("outro")
    if o:                                                       # Follow outro (motion.FollowOutro timings)
        s0 = o["start"]
        put(swell(rng, 0.5, up=True), s0, 0.18)                 # card pops in
        put(lock_click(rng), s0 + 1.0, 0.34)                    # tap on Follow
        put(ding(rng), s0 + 1.12, 0.22)                         # followed
        put(sent(rng), s0 + 1.95, 0.26)                         # avatar jumps onto the pill
        put(whoosh(rng, 0.6), s0 + 2.3, 0.26)                   # pill fills the screen
        put(chime(rng), s0 + 2.8, 0.24)
    elif beats[-1]["visual"].get("type") == "lens":
        put(chime(rng), beats[-1]["start"] + 1.0, 0.22)
    buf = buf[: int(duration * SR)]
    stereo = np.stack([buf, buf], axis=1)
    stereo = np.clip(stereo, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
    return path
