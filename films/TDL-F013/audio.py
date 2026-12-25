"""Original procedural soundtrack for LAW 12: MATCH HER ENERGY (48 kHz stereo), timed from film.py. Same palette as The
Usual V20: sparse felt piano, a quiet room at night, the soft flop of paper cards landing on brass, the scale's heavy
clunk when the paragraph lands, a papery flutter as it blows away, and a small clear chime when the beam settles level."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(113)
L = np.zeros(N); R = np.zeros(N)
def put(sig, at, g, pan=0.0):
    i = int(at * SR); n = min(len(sig), N - i)
    if n <= 0 or i < 0: return
    L[i:i + n] += g * sig[:n] * (1 - max(0, pan)); R[i:i + n] += g * sig[:n] * (1 + min(0, pan))
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def noise(d, lo, hi): return bp(rng.normal(0, 1, int(d * SR)), lo, hi)
def env(n, a, r): e = np.exp(-np.arange(n) / (r * SR)); na = max(1, int(a * SR)); e[:na] *= np.linspace(0, 1, na); return e
def tone(f, d, r, a=0.001): n = int(d * SR); return np.sin(2 * np.pi * f * np.arange(n) / SR) * env(n, a, r)
def piano(f, d=4.0, vel=1.0):
    n = int(d * SR); x = np.arange(n) / SR; s = np.zeros(n)
    for k in range(1, 9): s += (1 / k ** 1.25) * np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * x) * np.exp(-x * (0.8 + 0.5 * k))
    s += 0.05 * bp(rng.normal(0, 1, n), 800, 4000) * np.exp(-x * 60); return s * np.minimum(1, x / 0.004) * vel
def hz(n, o): return 440 * 2 ** ((n + 12 * (o - 4)) / 12)
A_, B, C_, D, E, F, G = 0, 2, -9, -7, -5, -4, -2
def chord(at, notes, g=0.05, sp=0.05, pan=0.0):
    for i, (n, o) in enumerate(notes): put(piano(hz(n, o), 4.5, 1 - 0.1 * i), at + i * sp, g, pan + (i - 1) * 0.12)
def flop(at, g, pan):                   # a paper card landing on brass: a soft papery pat and a faint metal ring
    n = int(0.12 * SR); put(noise(0.12, 400, 5000) * env(n, 0.001, 0.02), at, g, pan)
    put(tone(1850 + rng.uniform(-60, 60), 0.5, 0.12, 0.002) + 0.4 * tone(2960, 0.5, 0.08, 0.002), at, g * 0.12, pan)
def clunk(at, g, pan=0.0):              # the scale's lever hitting its stop
    put(noise(0.08, 150, 2500) * env(int(0.08 * SR), 0.0005, 0.02), at, g, pan); put(tone(98, 0.5, 0.12, 0.002) + 0.5 * tone(196, 0.5, 0.08, 0.002), at, g * 0.9, pan)
    put(tone(620, 1.0, 0.3, 0.002) + 0.4 * tone(1310, 1.0, 0.2, 0.002), at, g * 0.12, pan)
# a quiet room at night
room = noise(DUR, 80, 600); L += 0.0045 * room; R += 0.0045 * np.roll(room, 9000)
# BEFORE: her one line lands softly (left); his paragraph lands card after card (right) and the scale clunks down
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
flop(U.T_HER + U.FALL, 0.05, -0.5)
put(piano(hz(A_, 5), 3.0, 0.6), 1.3, 0.02)
chord(3.1, [(B - 12, 2), (F, 3), (B, 3), (E, 4)], 0.03, 0.05)
for k, at in enumerate(U.T_HIS): flop(at + U.FALL, 0.04 + 0.004 * k, 0.5)
clunk(U.T_HIS[3] + U.FALL + 0.12, 0.05, 0.4)
clunk(U.T_HIS[-1] + U.FALL + 0.2, 0.06, 0.4)
put(piano(hz(F, 3), 3.0, 0.7), 4.5, 0.028, 0.2)
# AFTER: a draught takes the paragraph (papery flutter moving right), one card lands, the beam settles and chimes
chord(6.1, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.045, 0.06)
n = int(1.6 * SR); x = np.arange(n) / SR
flutter = noise(1.6, 1500, 8000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 11 * x))) * np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 1.3
put(flutter, U.T_FLY[0], 0.010, 0.2); put(flutter[::-1].copy(), U.T_FLY[0] + 0.15, 0.006, 0.7)
for j, at in enumerate(U.T_FLY): put(noise(0.09, 1200, 6000) * env(int(0.09 * SR), 0.004, 0.03), at, 0.012, 0.5)
flop(U.T_MATCH + U.FALL, 0.05, 0.5)
put(tone(1320, 2.2, 0.7, 0.01) + 0.5 * tone(1980, 2.2, 0.5, 0.01), U.T_LEVEL, 0.012, 0.0)
chord(U.T_LEVEL - 0.05, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.035, 0.07)
chord(10.6, [(D, 2), (A_, 2), (F, 3), (C_, 4)], 0.03, 0.07)
chord(12.2, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.045, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 12.9, 0.012, 0.3)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - 7.6) / 2.0, 0, 1) * (1 - np.clip((t - 13.7) / 0.8, 0, 1)); L += 0.006 * pad; R += 0.006 * pad
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
