"""Sound for LAW 23 (DUSK standard, after "Look, a bird." v7): a licensed Pixabay music bed (meta.music; decrypted on GitHub
from 04_Audio/encrypted with the MUSIC_KEY secret) under original foley, all on the narration's word timings.
The voice itself is mixed in by render.py. Without the library (local preview), a composed warm pad stands in."""
import json, math, os, subprocess, wave
import numpy as np
import film as F

SR = 48000; N = int(F.DUR * SR); rng = np.random.default_rng(24); t = np.arange(N) / SR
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

# the city from a rooftop at golden hour: a far, soft traffic hum and air
n = N; hum = bp(rng.normal(0, 1, n), 80, 500) * (0.7 + 0.3 * np.sin(t * 2 * np.pi * 0.13)); air = bp(rng.normal(0, 1, n), 900, 4000)
sfx += 0.016 * hum + 0.006 * air
# BEFORE: the quiet; the filler, each word on a small hurried tick; it lands: a note that sinks
rustle(0.15, .5, .025)
tone(392.0, .5, .018, F.T_QUIET, a=.02)
for w in F.W1[6:11]:
    tone(246.94, .12, .022, w["start"] + 0.01, a=.002); put(tick(), w["start"], .014)
rustle(F.T_SO, .3, .03); rustle(F.T_BUSY, .3, .03)
clink(F.T_NERV + 0.1, .025)                                               # she looks down at her cup
tone(220, .9, .028, F.T_FEELS - 0.05, a=.02, f1=185)
# AFTER: he stops and breathes; in the silence the city lights up: soft rising plucks, far then near
n2 = int(1.2 * SR); put(bp(rng.normal(0, 1, n2), 200, 1200) * np.sin(np.linspace(0, np.pi, n2)) ** 2, F.T_LET - 0.1, .03)   # a breath
for i, (wx, wy, ph, d, t_on) in enumerate(sorted(F.WINS, key=lambda w: w[4])[::6]):
    tone(rng.choice([1046.5, 1174.7, 1318.5, 1568.0, 1760.0]), .35, .006 + .004 * d, t_on, a=.003)
shimmer(F.T_SIT_END + 0.2, 1.4, .02)
for f in (261.63, 329.63, 392.0): tone(f, 2.6, .022, F.T_SIT_END + 0.3, a=.5)
rustle(F.T_THIS - 0.2, .45, .03, 300, 2000)
tone(659.25, .5, .03, F.T_SPOT + 0.02, a=.003); tone(987.77, .4, .02, F.T_SPOT + 0.1, a=.003)
rustle(F.T_LEANS, .5, .035)
# WHY: soft plucks as the lines arrive
tone(587.33, .45, .022, F.T_NERVES, a=.003); tone(783.99, .5, .022, F.T_EASE, a=.003)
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
mus, licensed = library(F.META.get("music", "piano-590996"))
print("music:", "library " + F.META.get("music", "") if licensed else "composed fallback")
g = np.full(N, 0.30 if licensed else 1.0)
dip = np.clip((t - (F.T_SO - 0.2)) / .4, 0, 1) * (1 - np.clip((t - (F.T_LET - 0.1)) / .5, 0, 1))
g *= 1 - 0.45 * dip                                                       # the filler: the music thins
hush = np.clip((t - (F.T_SIT - 0.1)) / .4, 0, 1) * (1 - np.clip((t - (F.T_SIT_END + 0.4)) / 1.0, 0, 1))
g *= 1 - 0.4 * hush                                                       # the silence itself: a real hush, then the lights
g *= np.clip((F.DUR - t) / 1.2, 0, 1) ** 1.5 * np.clip(t / 0.15, 0, 1)
x = mus * g[:, None] + sfx[:, None]
x = np.clip(x / (np.max(np.abs(x)) + 1e-9) * 0.7, -1, 1)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
