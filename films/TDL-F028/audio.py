"""Sound for LAW 27 (DUSK standard, after "Look, a bird." v7): a licensed Pixabay music bed (meta.music; decrypted on GitHub
from 04_Audio/encrypted with the MUSIC_KEY secret) under original foley, all on the narration's word timings.
The voice itself is mixed in by render.py. Without the library (local preview), a composed warm pad stands in."""
import json, math, os, subprocess, wave
import numpy as np
import film as F

SR = 48000; N = int(F.DUR * SR); rng = np.random.default_rng(28); t = np.arange(N) / SR
OUT = os.environ.get("FILM_RAW_WAV", "raw.wav")
sfx = np.zeros(N)
def put(sig, at, g):
    i = int(at * SR); n = min(len(sig), N - i)
    if i >= 0 and n > 0: sfx[i:i + n] += sig[:n] * g
def env(n, a=0.005, r=None):
    tt = np.arange(n) / SR; r = r or n / SR
    return np.minimum(1, tt / a) * np.exp(-tt / (r / 4))
def bp(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); X[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(X, len(x))
def tone(f, d, g, at, a=.005, f1=None):
    n = int(d * SR); ff = np.full(n, f) if f1 is None else np.linspace(f, f1, n)
    sig = np.sin(2 * np.pi * np.cumsum(ff) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(ff) / SR)
    put(sig * env(n, a, d), at, g)
def tick(): n = int(.03 * SR); return bp(rng.normal(0, 1, n), 3000, 9000) * env(n, .001, .03)
def rustle(at, d=.4, g=.04, lo=500, hi=3200):
    n = int(d * SR); put(bp(rng.normal(0, 1, n), lo, hi) * env(n, .06, d), at, g)
def shimmer(t0, d, g, up=True):
    n = int(d * SR); out = np.zeros(n)
    for k in range(14):
        f = (1200 + 160 * k) if up else (3400 - 160 * k); s0 = int(k / 14 * n * 0.8); m = int(0.25 * SR)
        seg = np.sin(2 * np.pi * f * np.arange(m) / SR) * env(m, .004, .25); out[s0:s0 + m] += seg[:max(0, min(m, n - s0))]
    put(out, t0, g)
def clink(at, g=.05):
    for f, d in ((2637, .5), (3951, .35), (5274, .22)): tone(f, d, g * (0.6 if f > 3000 else 1), at, a=.001)

# the terrace at dusk: soft city air, a far murmur of the street, a cup now and then
n = N; air = bp(rng.normal(0, 1, n), 300, 2400) * (0.7 + 0.3 * np.sin(t * 2 * np.pi * 0.07))
sfx += 0.009 * air
murmur = bp(rng.normal(0, 1, n), 180, 700) * (0.6 + 0.4 * np.sin(t * 2 * np.pi * 0.23) * np.sin(t * 2 * np.pi * 0.11))
sfx += 0.006 * murmur
clink(1.2, .018); clink(F.S[5] + 0.6, .014)
def buzz(at, d, g):
    n = int(d * SR); tt_ = np.arange(n) / SR
    sig = np.sign(np.sin(2 * np.pi * 100 * tt_)) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt_)) ** 2
    put(bp(sig, 200, 3000) * np.sin(np.linspace(0, np.pi, n)), at, g)
# BEFORE: her laugh-light line; "funny": her bulb glows with a soft bell; the dodge: two dull notes; it flickers and dies
rustle(0.15, .5, .03)
tone(783.99, .9, .026, F.T_FUNNY + 0.05, a=.01); tone(1174.66, .7, .014, F.T_FUNNY + 0.1, a=.01)
tone(196, .18, .03, F.T_HAHA + 0.02, a=.003); tone(185, .2, .026, F.T_NOT + 0.02, a=.003)
rustle(F.T_HAHA - 0.1, .45, .03, 300, 1800)
buzz(F.T_NOT - 0.05, F.T_LANDW - F.T_NOT + 0.2, .012)
tone(392.0, .9, .024, F.T_LANDW - 0.05, a=.02, f1=330)
put(tick(), F.T_LANDW + 0.25, .02)
rustle(F.T_NOWHERE - 0.2, .6, .03)
# AFTER: a breath; "thank you": the bulb comes back and the string lights up, a rising run of small tinks
rustle(F.T_TAKE, .5, .022, 300, 1600)
notes = (523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66)
for i in range(F.NB):
    k = abs(i - F.MID)
    if i != F.MID and i < F.MID: continue
    at = F.T_THANK + (0.0 if i == F.MID else 0.18 + 0.13 * k)
    tone(notes[min(k, len(notes) - 1)], .4, .02, at, a=.002); put(tick(), at, .012)
shimmer(F.T_THANK + 0.2, 1.1, .02)
tone(523.25, 2.0, .03, F.T_EASY + 0.1, a=.01); tone(659.25, 2.0, .024, F.T_EASY + 0.15, a=.01)
rustle(F.T_MAKE - 0.1, .5, .035)
# WHY: soft plucks as the lines arrive
tone(587.33, .45, .022, F.T_BRUSH, a=.003); tone(783.99, .45, .022, F.T_TAKING, a=.003)
shimmer(F.S[7] - 0.4, 0.8, .018, up=False)
# CLOSE: a warm chord under the law
for f, d in ((261.63, 3.2), (329.63, 3.2), (392.0, 3.2), (493.88, 3.0)): tone(f, d, .03, F.T_DONT + 0.05, a=.05)
tone(1046.5, 1.6, .02, F.T_END + 0.8, a=.01)

# music: the licensed library track if it is here, else a composed warm bed
def library(mid):
    for d in (os.environ.get("MUSIC_DIR", ""), os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../04_Audio/Music_Library/prepared")):
        p = os.path.join(d, mid + ".opus")
        if d and os.path.exists(p):
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "14", "-i", p, "-t", str(F.DUR), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True).stdout
            m = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
            return np.pad(m, ((0, max(0, N - len(m))), (0, 0)))[:N], True
    pad = sum(np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 0.2 * t)) for f in (130.81, 164.81, 196.0, 246.94)) * 0.05
    return np.stack([pad, np.roll(pad, 800)], 1), False
mus, licensed = library(F.META.get("music", "lofi-585360"))
print("music:", "library " + F.META.get("music", "") if licensed else "composed fallback")
g = np.full(N, 0.30 if licensed else 1.0)
dip = np.clip((t - (F.T_NOWHERE - 0.2)) / .5, 0, 1) * (1 - np.clip((t - (F.T_THANK - 0.1)) / .6, 0, 1))
g *= 1 - 0.7 * dip                                                        # the compliment dies: the music almost stops
g *= np.clip((F.DUR - t) / 1.2, 0, 1) ** 1.5 * np.clip(t / 0.15, 0, 1)
x = mus * g[:, None] + sfx[:, None]
x = np.clip(x / (np.max(np.abs(x)) + 1e-9) * 0.7, -1, 1)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
