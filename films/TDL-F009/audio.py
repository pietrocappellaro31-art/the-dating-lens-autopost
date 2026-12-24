"""Original procedural soundtrack for LAW 8: COMPLIMENT HER CHOICES (48 kHz stereo), timed from film.py. Same palette as
The Usual V20: sparse felt piano, coin and jukebox mechanics, vinyl crackle, a little original song from the jukebox, a warm room pad."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(83)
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
def clink(at, g, f=3100, pan=0.4):     # a coin touching brass
    for ff, k, r in ((f, 1.0, 0.25), (f * 1.47, 0.5, 0.18), (f * 2.13, 0.3, 0.1)): put(tone(ff, 0.5, r, 0.0005), at, g * k, pan)
def rattle(t0, d, g, pan=0.35):        # the coin running down through the mechanism
    n = 9
    for i in range(n): clink(t0 + d * i / n + rng.uniform(-0.01, 0.01), g * (0.5 + 0.5 * rng.random()), 2400 + 900 * rng.random(), pan)
def clunk(at, g, pan=0.3):             # metal latch, button
    put(noise(0.03, 300, 3000) * env(int(0.03 * SR), 0.0005, 0.008), at, g, pan); put(tone(160, 0.12, 0.03, 0.001), at, g * 0.6, pan)
# the bar: a soft murmur of a room (no voices), glasses far away
bar = noise(DUR, 200, 1500); L += 0.004 * bar; R += 0.004 * np.roll(bar, 9000)
for k in range(5): put(tone(rng.uniform(2800, 4200), 0.6, 0.2, 0.001), rng.uniform(0.5, 12), 0.002, rng.uniform(-0.8, 0.8))
# BEFORE: a generic line; the coin goes in, rattles, and is returned
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
put(piano(hz(E, 5), 3.5, 0.6), 0.6, 0.024)
clink(U.T_IN1 - 0.02, 0.02); rattle(U.T_IN1 + 0.05, 0.42, 0.008)
clink(U.T_OUT1, 0.03, 2600, 0.3); clink(U.T_OUT1 + 0.11, 0.015, 2700, 0.3); clink(U.T_OUT1 + 0.19, 0.008, 2800, 0.3)
put(tone(110, 0.8, 0.25, 0.005) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(int(0.8 * SR)) / SR)), U.T_OUT1 + 0.05, 0.012, 0.0)   # the lights buzzing down
chord(3.0, [(B - 12, 2), (F, 3), (D, 4)], 0.034, 0.1)
# REWIND: the coin hops back out and up
put(noise(0.45, 1500, 7000) * np.linspace(0, 1, int(0.45 * SR)) ** 2, U.T_BACK0, 0.004, 0.3); clink(U.T_BACK0, 0.012, 3300, 0.3)
# AFTER: the right compliment; coin accepted, button, tone arm, needle, and the song plays
chord(5.1, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.045, 0.06)
clink(U.T_IN2 - 0.02, 0.02); rattle(U.T_IN2 + 0.03, 0.18, 0.006); clunk(U.T_IN2 + 0.2, 0.02)
clunk(U.T_BTN, 0.018, 0.0)
put(noise(U.T_ARM1 - U.T_ARM0, 400, 2000) * 0.3, U.T_ARM0, 0.003, 0.2); clunk(U.T_ARM1, 0.012, 0.2)
n0 = int(U.T_ARM1 * SR)
crackle = np.zeros(N); idx = rng.integers(n0, N, 900); crackle[idx] = rng.normal(0, 1, len(idx)); crackle = bp(crackle, 1500, 8000)
L += 0.05 * crackle; R += 0.05 * np.roll(crackle, 50)
song = [(C_, 4, 0.0), (E, 4, 0.33), (G, 4, 0.66), (A_, 4, 1.0), (G, 4, 1.5), (E, 4, 1.83), (F, 4, 2.33), (A_, 4, 2.66), (C_, 5, 3.0),
        (B, 4, 3.5), (G, 4, 3.83), (E, 4, 4.33), (D, 4, 4.66), (E, 4, 5.0), (C_, 4, 5.5)]
s0 = U.T_ARM1 + 0.15
for n_, o, d in song: put(piano(hz(n_, o), 2.5, 0.65), s0 + d, 0.03, 0.15)
for i, (n_, o) in enumerate(((C_, 2), (A_ - 12, 2), (F, 2), (G, 2), (C_, 2), (A_ - 12, 2))):
    put(piano(hz(n_, o), 3.0, 0.7), s0 + i * 1.0, 0.03, -0.1)
for k in range(int((DUR - s0 - 0.8) / 0.333)):                 # brushes on a snare, very soft
    at = s0 + k * 0.333; put(noise(0.12, 2500, 9000) * env(int(0.12 * SR), 0.004, 0.05), at, 0.0035 if k % 2 else 0.002, 0.25)
chord(9.55, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.03, 0.07)
chord(12.35, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.045, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 13.05, 0.012, 0.3)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - 5.1) / 2.0, 0, 1) * (1 - np.clip((t - 13.7) / 0.8, 0, 1)); L += 0.006 * pad; R += 0.006 * pad
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
