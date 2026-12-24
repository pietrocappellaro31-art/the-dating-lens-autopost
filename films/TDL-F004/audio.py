"""Original procedural soundtrack for LAW 3: LEAVE WHILE IT'S STILL GREAT (48 kHz stereo), timed from film.py. Same palette as
The Usual V20: sparse felt piano, a small wall clock, candle and glass foley, a warm room pad."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(31)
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
# the warm high point: a gentle figure, the clock ticking at its normal pace
chord(0.0, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.045, 0.07)
put(piano(hz(A_, 4), 3.5, 0.6), 0.7, 0.028)
for k in range(2): tick(0.4 + k, 0.012, k % 2 == 0)
# time-lapse: the ticks accelerate, a descending figure, the room cools
ts = []; x = U.T_LAPSE0; dt = 0.5
while x < U.T_LAPSE1: ts.append(x); x += dt; dt = max(0.06, dt * 0.86)
for i, x in enumerate(ts): tick(x, 0.011, i % 2 == 0)
for n_, at in ((E, 1.6), (D, 2.3), (C_, 3.0), (B - 12, 3.7)): put(piano(hz(n_, 4), 3.0, 0.5), at, 0.03)
chord(3.4, [(D, 2), (A_, 2), (F, 3)], 0.035, 0.1)
put(noise(1.2, 300, 1600) * np.sin(np.linspace(0, np.pi, int(1.2 * SR))) ** 2, 3.6, 0.006, -0.2)        # the flame guttering: a soft breath
# rewind: a quick rising patter of ticks, time running back
for i in range(18): tick(U.T_REW0 + (U.T_REW1 - U.T_REW0) * i / 18, 0.008, True); put(tone(1400 + 60 * i, 0.04, 0.01, 0.0005), U.T_REW0 + (U.T_REW1 - U.T_REW0) * i / 18, 0.003, 0.05)
# the high point again: the glasses meet
chord(U.T_REW1, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.05, 0.06)
put(noise(0.5, 200, 1200) * env(int(0.5 * SR), 0.15, 0.2), U.T_CLINK0, 0.005, 0.2)                     # glass sliding on wood
clink(U.T_CLINK, 0.02)
put(piano(hz(E, 5), 3.5, 0.6), U.T_CLINK + 0.4, 0.032); put(piano(hz(G, 5), 3.5, 0.55), U.T_CLINK + 1.0, 0.03)
chord(9.0, [(C_, 3), (G, 3), (E, 4), (B, 4)], 0.05, 0.06)
chord(10.5, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.045, 0.07)
chord(12.0, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.05, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 12.7, 0.012, 0.3)
for k in range(4): tick(9.2 + k, 0.007, k % 2 == 0)
# the candle: a faint crackle all through; a warm pad after the rewind
for x in rng.uniform(0, DUR, 26): put(noise(0.012, 1200, 6000) * env(int(0.012 * SR), 0.0004, 0.003), x, 0.004, -0.35)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - 5.6) / 2.0, 0, 1) * (1 - np.clip((t - 13.5) / 0.8, 0, 1)); L += 0.007 * pad; R += 0.007 * pad
room = noise(DUR, 120, 800); L += 0.006 * room; R += 0.006 * np.roll(room, 4000)
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
