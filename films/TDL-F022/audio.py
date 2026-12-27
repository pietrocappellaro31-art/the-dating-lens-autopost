"""Sound for LAW 21 (DUSK standard, after "Look, a bird." v7): a licensed Pixabay music bed (meta.music; decrypted on GitHub
from 04_Audio/encrypted with the MUSIC_KEY secret) under original foley, all on the narration's word timings.
The voice itself is mixed in by render.py. Without the library (local preview), a composed warm pad stands in."""
import json, math, os, subprocess, wave
import numpy as np
import film as F

SR = 48000; N = int(F.DUR * SR); rng = np.random.default_rng(22); t = np.arange(N) / SR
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

# the lakeside cafe terrace: soft water on the shore, air, a far murmur of other tables
n = N; lap = bp(rng.normal(0, 1, n), 120, 700) * (0.6 + 0.4 * np.sin(t * 2 * np.pi * 0.23) ** 2); air = bp(rng.normal(0, 1, n), 900, 4000)
mur = bp(rng.normal(0, 1, n), 250, 1100) * (0.5 + 0.5 * np.sin(t * 2 * np.pi * 0.07) ** 2)
sfx += 0.012 * lap + 0.005 * air + 0.006 * mur
# BEFORE: her profile; "hey" goes out flat (a dull little tap); she scrolls on (thumb flicks); the mood dips
tone(523.25, .25, .018, F.T_FIGHT0 + 0.05, a=.004); tone(659.25, .3, .016, F.T_DUMP + 0.1, a=.004)
put(tick(), F.T_HEY + 0.05, .05); tone(196.0, .35, .022, F.T_HEY + 0.08, a=.004)
for k in range(3): put(tick(), F.T_SCROLL + 0.05 + 0.18 * k, .03)
tone(146.8, 1.4, .026, F.T_NOTH + 0.1, a=.02, f1=130.8)
# AFTER: he straightens; the strong message leaves with a soft swoosh; each bulb a warm pluck as the light travels
rustle(F.T_ANS, .45, .03, 300, 1800)
for k in range(4): put(tick(), F.T_BOLD + 0.2 + 0.32 * k, .022)
m = int(.5 * SR); put(bp(rng.normal(0, 1, m), 800, 5000) * env(m, .12, .5), F.T_SENT - 0.05, .05)
PENT = (523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.5)
ons = []
for i in range(F.NBULB):
    for tt_ in np.arange(F.T_SENT - 0.2, F.T_ARRIVE + 3.0, 1 / 60):
        if F.bulb_on(i, tt_) > 0.05: ons.append(tt_); break
for j, ton in enumerate(sorted(ons)):
    tone(PENT[min(j, len(PENT) - 1)] if j < 8 else PENT[(j * 3) % 8], .45, .02 if j < 8 else .011, ton, a=.003)
# her phone lights: a soft two-note chime; she laughs (a breathy rustle); his phone answers a beat later
tone(1318.5, .35, .03, F.T_ARRIVE, a=.002); tone(1760.0, .45, .024, F.T_ARRIVE + 0.11, a=.002)
rustle(F.T_ARRIVE + 0.3, .3, .05, 200, 1500)
for k in range(4): put(tick(), F.T_SOME + 0.4 + 0.2 * k, .02)
tone(1174.66, .3, .024, F.T_ARRIVE + 1.2, a=.002); tone(1567.98, .4, .02, F.T_ARRIVE + 1.31, a=.002)
# WHY: a shimmer as the camera rises; the dissolve to the date: two cups set down, a clink
shimmer(F.S[6] + 0.2, 0.9, .02)
tone(587.33, .45, .022, F.T_I1, a=.003); tone(783.99, .45, .022, F.T_NOT, a=.003)
clink(F.T_DISS1 - 0.2, .035)
# CLOSE: a warm chord under the law
for f, d in ((261.63, 3.2), (329.63, 3.2), (392.0, 3.2), (493.88, 3.0)): tone(f, d, .028, F.T_OW + 0.05, a=.05)
tone(1046.5, 1.6, .018, F.T_END + 0.8, a=.01)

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
mus, licensed = library(F.META.get("music", "piano-603947"))
print("music:", "library " + F.META.get("music", "") if licensed else "composed fallback")
g = np.full(N, 0.30 if licensed else 1.0)
dip = np.clip((t - (F.T_NOTH + 0.1)) / .5, 0, 1) * (1 - np.clip((t - (F.S[3] + 0.2)) / .6, 0, 1))
g *= 1 - 0.7 * dip                                                        # she scrolls on: the music almost stops
g *= np.clip((F.DUR - t) / 1.2, 0, 1) ** 1.5 * np.clip(t / 0.15, 0, 1)
x = mus * g[:, None] + sfx[:, None]
x = np.clip(x / (np.max(np.abs(x)) + 1e-9) * 0.7, -1, 1)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
