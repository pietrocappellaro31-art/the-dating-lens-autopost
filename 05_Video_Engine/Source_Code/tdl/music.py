"""Original lo-fi / soft-pop music beds, synthesised here (no licence needed).

Each Reel gets its own variation (key, chord progression, tempo, drum feel) chosen from its id, so the feed
doesn't repeat one loop. Built for phone speakers: warm electric-piano chords in the 200 Hz-2 kHz range, a soft
melodic line, sub-bass that also has audible harmonics, and a gentle kick/snare/hat groove.
"""
import hashlib
import wave

import numpy as np
from scipy.signal import lfilter

SR = 48000
KEYS = {"D": 146.83, "C": 130.81, "E": 164.81, "F": 174.61, "G": 196.00, "A": 220.00}
# progressions as (semitones from root, quality) - quality 'M' major triad+7, 'm' minor triad+7
PROGRESSIONS = [
    [(0, "M"), (9, "m"), (5, "M"), (7, "M")],     # I vi IV V
    [(0, "M"), (7, "M"), (9, "m"), (5, "M")],     # I V vi IV
    [(9, "m"), (5, "M"), (0, "M"), (7, "M")],     # vi IV I V
    [(0, "M"), (4, "m"), (5, "M"), (7, "M")],     # I iii IV V
    [(2, "m"), (7, "M"), (0, "M"), (9, "m")],     # ii V I vi
]


def _hz(base, semis):
    return base * 2 ** (semis / 12)


def _ep(f, dur, vel=1.0):
    """Electric-piano-ish tone: sine + bell partial with fast decay."""
    t = np.arange(int(dur * SR)) / SR
    env = (1 - np.exp(-t * 300)) * np.exp(-t * 1.6)
    tone = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3)
            + 0.18 * np.sin(2 * np.pi * 3.5 * f * t) * np.exp(-t * 9))
    return tone * env * vel


def _kick(vel=1.0):
    t = np.arange(int(0.35 * SR)) / SR
    f = 50 + 70 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) * vel


def _snare(rng, vel=1.0):
    t = np.arange(int(0.22 * SR)) / SR
    noise = rng.normal(0, 1, len(t))
    noise = lfilter([1, -1], [1, -0.6], noise)            # brighten
    return (0.6 * noise * np.exp(-t * 22) + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)) * vel


def _hat(rng, vel=1.0):
    t = np.arange(int(0.06 * SR)) / SR
    n = lfilter([1, -1], [1, 0.3], rng.normal(0, 1, len(t)))
    return n * np.exp(-t * 70) * vel


def _add(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    n = min(len(sig), len(buf) - i)
    buf[i:i + n] += sig[:n]


def generate_track(path, duration, seed_text="tdl"):
    h = int(hashlib.sha256(seed_text.encode()).hexdigest(), 16)
    rng = np.random.default_rng(h % (2 ** 32))
    key = list(KEYS.values())[h % len(KEYS)]
    prog = PROGRESSIONS[(h // 7) % len(PROGRESSIONS)]
    bpm = 78 + (h // 13) % 18                              # 78-95 bpm, relaxed
    beat = 60 / bpm
    bar = 4 * beat
    n = int((duration + 1) * SR)
    chords, mel, bass, drums = (np.zeros(n) for _ in range(4))

    scale = [0, 2, 4, 7, 9, 12, 14, 16]                    # major pentatonic + octave
    b = 0
    while b * bar < duration + 1:
        root, q = prog[b % len(prog)]
        third = 4 if q == "M" else 3
        voicing = [root, root + third, root + 7, root + (11 if q == "M" else 10)]
        t0 = b * bar
        for hit, vel in ((0, 1.0), (2.5 * beat, 0.6)):    # chord + soft push
            for s in voicing:
                _add(chords, _ep(_hz(key * 2, s), bar * 0.9, vel * 0.32), t0 + hit + rng.uniform(0, 0.012))
        bf = _hz(key / 2, root)
        for k, at in enumerate((0, 1.5 * beat, 2 * beat, 3.5 * beat)):
            tt = np.arange(int(beat * 0.9 * SR)) / SR
            env = np.exp(-tt * 3) * (1 - np.exp(-tt * 200))
            tone = np.sin(2 * np.pi * bf * tt) + 0.35 * np.sin(2 * np.pi * 2 * bf * tt) + 0.15 * np.sin(2 * np.pi * 3 * bf * tt)
            _add(bass, tone * env * (0.9 if k == 0 else 0.6), t0 + at)
        # melody: 8th-note phrases with rests, notes from the pentatonic near the chord
        for e in range(8):
            if rng.random() < 0.42:
                continue
            s = root + scale[rng.integers(0, len(scale))]
            _add(mel, _ep(_hz(key * 4, s % 24), beat * 1.4, 0.24 + 0.1 * rng.random()), t0 + e * beat / 2)
        # drums: kick 1 & 3(+), snare 2 & 4, swung hats
        for q4 in range(4):
            at = t0 + q4 * beat
            if q4 in (0, 2):
                _add(drums, _kick(0.9), at)
            if q4 == 2 and rng.random() < 0.5:
                _add(drums, _kick(0.5), at + beat * 0.5)
            if q4 in (1, 3):
                _add(drums, _snare(rng, 0.35), at)
            _add(drums, _hat(rng, 0.18), at)
            _add(drums, _hat(rng, 0.1), at + beat * 0.58)
        b += 1

    # intro: drums enter after the first bar; whole bed fades in/out
    drums[: int(bar * SR)] *= np.linspace(0, 1, int(bar * SR))
    mix = 0.95 * chords + 0.55 * mel + 0.7 * bass + 0.55 * drums
    alpha = np.exp(-2 * np.pi * 7000 / SR)                 # soft top end
    mix = lfilter([1 - alpha], [1, -alpha], mix)
    mix = np.tanh(mix * 1.2)                                # gentle glue
    mix = mix[: int(duration * SR)]
    fi, fo = int(0.6 * SR), int(1.5 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.8
    stereo = np.stack([mix, np.roll(mix, int(0.008 * SR))], axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
    return {"bpm": bpm, "progression": prog}
