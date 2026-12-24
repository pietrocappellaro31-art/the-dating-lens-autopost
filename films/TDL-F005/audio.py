"""Original procedural soundtrack for LAW 4: LEAD THE PLAN (48 kHz stereo), timed from film.py. Same palette as
The Usual V20: sparse felt piano, pencil-on-paper and fabric foley, a warm window chime, a warm room pad."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(41)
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
def tick(at, g, hi=True):              # a small brass clock tick
    put(noise(0.02, 2500 if hi else 1800, 8000) * env(int(0.02 * SR), 0.0003, 0.004), at, g, 0.05)
def clink(at, g):                      # two glass rims touching: bright inharmonic partials, a long shimmer
    for f, k, r in ((2610, 1.0, 0.9), (3720, 0.55, 0.6), (5230, 0.35, 0.4), (2655, 0.7, 1.1), (6890, 0.2, 0.25)):
        put(tone(f, 2.2, r, 0.0008), at, g * k, 0.25)
    put(noise(0.01, 3000, 9000) * env(int(0.01 * SR), 0.0002, 0.002), at, g * 1.2, 0.25)
def scratch(t0, t1, g, pan=0.0):            # a soft pencil drawing a dashed line on paper
    d = t1 - t0; n = int(d * SR); x = noise(d, 2000, 7000) * (0.6 + 0.4 * np.abs(np.sin(np.arange(n) / SR * 2 * np.pi * 5.5)))
    put(x * np.clip(np.arange(n) / (0.05 * SR), 0, 1) * np.clip((n - np.arange(n)) / (0.1 * SR), 0, 1), t0, g, pan)
def flutter(at, d, g):                     # the awning's fabric unrolling
    n = int(d * SR); x = noise(d, 500, 3500) * (0.5 + 0.5 * np.sin(np.arange(n) / SR * 2 * np.pi * 18)) * np.sin(np.linspace(0, np.pi, n)) ** 2
    put(x, at, g, 0.3)
# BEFORE: an open question; the wandering line, a hesitant figure that never resolves
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
put(piano(hz(E, 5), 3.5, 0.6), 0.6, 0.028)
scratch(U.T_W0, U.T_W1, 0.006, -0.1)
for n_, at in ((D, 1.7), (F, 2.2), (E, 2.7), (D, 3.2), (F, 3.7)): put(piano(hz(n_, 4), 2.5, 0.45), at, 0.026)
chord(U.T_GREY, [(B - 12, 2), (F, 3), (D, 4)], 0.033, 0.1)
# REWIND: the line pulls back, a quick reversed patter
for i in range(18): tick = noise(0.02, 2200, 7000) * env(int(0.02 * SR), 0.0003, 0.004); put(tick, U.T_BACK0 + (U.T_BACK1 - U.T_BACK0) * i / 18, 0.007, -0.1); put(tone(1400 + 60 * i, 0.04, 0.01, 0.0005), U.T_BACK0 + (U.T_BACK1 - U.T_BACK0) * i / 18, 0.003)
# AFTER: one clear line; a confident rising figure, then the window lights and the awning unrolls
chord(5.4, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.05, 0.06)
scratch(U.T_S0, U.T_S1, 0.005, 0.1)
for i, (n_, o) in enumerate(((C_, 4), (E, 4), (G, 4), (C_, 5))): put(piano(hz(n_, o), 3.0, 0.6), U.T_S0 + i * (U.T_S1 - U.T_S0) / 4, 0.03, 0.1)
put(tone(1760, 2.0, 0.7, 0.01) + 0.5 * tone(2637, 2.0, 0.5, 0.01) + 0.3 * tone(3520, 2.0, 0.3, 0.01), U.T_LIT, 0.014, 0.3)
flutter(U.T_LIT + 0.15, 0.6, 0.006)
chord(U.T_LIT + 0.2, [(C_, 3), (G, 3), (E, 4), (B, 4)], 0.05, 0.06)
chord(9.8, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.045, 0.07)
put(piano(hz(E, 5), 3.5, 0.6), 10.95, 0.03)
chord(12.05, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.05, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 12.75, 0.012, 0.3)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - 5.4) / 2.0, 0, 1) * (1 - np.clip((t - 13.3) / 0.8, 0, 1)); L += 0.007 * pad; R += 0.007 * pad
room = noise(DUR, 120, 800); L += 0.006 * room; R += 0.006 * np.roll(room, 4000)
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
