"""Original procedural soundtrack for LAW 14: SAY A TIME, THEN KEEP IT (48 kHz stereo), timed from film.py. Same palette as The
Usual V20: sparse felt piano, soft rain beyond the door, a wall clock ticking (racing, winding back, then the
last seconds), its chime at eight, an umbrella catching its brass hook, and drips landing in the puddles."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(115)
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
def tick(at, g, pan=0.15, f=3200):
    put(noise(0.012, 1500, 9000) * env(int(0.012 * SR), 0.0003, 0.003), at, g, pan); put(tone(f, 0.05, 0.008, 0.0005), at, g * 0.25, pan)
def plink(at, g, pan):
    n = int(0.12 * SR); x = np.arange(n) / SR; f = 1400 * (1 + 0.8 * np.exp(-x * 60))
    put(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.02), at, g, pan)
rain = noise(DUR, 400, 6000); L += 0.006 * rain; R += 0.006 * np.roll(rain, 5000)
rumble = noise(DUR, 60, 300); L += 0.004 * rumble; R += 0.004 * rumble
# the clock: steady seconds, then racing, winding back, and the last seconds before eight
k = 0.0
while k < U.T_RACE0: tick(k, 0.010 + 0.004 * (int(k) % 2)); k += 1.0
n_r = int((U.T_RACE1 - U.T_RACE0) * 22)
for i in range(n_r): tick(U.T_RACE0 + i / 22, 0.006, 0.1, 2800)
n = int((U.T_BACK1 - U.T_BACK0) * SR); x = np.arange(n) / SR
put(noise(n / SR, 1500, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 30 * x))) * np.clip(np.sin(np.pi * x / x[-1]), 0, 1), U.T_BACK0, 0.008, 0.15)
k = U.T_BACK1 + 0.15
while k < U.T_EIGHT - 0.05: tick(k, 0.013, 0.15); k += 0.42
tick(U.T_EIGHT, 0.03, 0.15, 2400)
for i, (f, d) in enumerate(((hz(E, 5), 0), (hz(C_, 5), 0.55))):
    bell = tone(f, 3.0, 0.9, 0.003) + 0.35 * tone(f * 2.76, 3.0, 0.35, 0.003) + 0.2 * tone(f * 5.4, 3.0, 0.15, 0.003)
    put(bell, U.T_EIGHT + 0.05 + d, 0.012, 0.15)
k = U.T_EIGHT + 1.0
while k < DUR - 0.6: tick(k, 0.006, 0.15); k += 1.0
# his umbrella: a soft whoosh in from the right, the crook clicking onto the hook
n = int(0.4 * SR); x = np.arange(n) / SR
put(noise(0.4, 500, 4000) * np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 1.5, U.T_SWING, 0.010, 0.7)
put(noise(0.03, 800, 6000) * env(int(0.03 * SR), 0.0005, 0.006), U.T_SWING + 0.38, 0.03, 0.35); put(tone(1250, 0.6, 0.15, 0.001), U.T_SWING + 0.38, 0.008, 0.35)
# drips landing
g_ = 2400.0
for tf in U.HER_DROPS:
    if 0 < tf + 0.25 + 0.2 < DUR: plink(tf + 0.25 + 0.2, 0.012, -0.25)
for tf in U.HIS_DROPS:
    if tf + 0.45 < DUR: plink(tf + 0.25 + 0.2, 0.010, 0.25)
# music
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
put(piano(hz(A_, 5), 3.0, 0.6), 0.8, 0.018)
chord(3.4, [(B - 12, 2), (F, 3), (B, 3), (E, 4)], 0.03, 0.12)
put(piano(hz(F, 3), 3.0, 0.6), 3.9, 0.02, 0.2)
chord(5.3, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.04, 0.06)
chord(U.T_EIGHT + 0.1, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.035, 0.07)
chord(10.4, [(D, 2), (A_, 2), (F, 3), (C_, 4)], 0.03, 0.07)
chord(12.3, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.045, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 13.0, 0.012, 0.3)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - U.T_EIGHT) / 2.0, 0, 1) * (1 - np.clip((t - 13.7) / 0.8, 0, 1)); L += 0.006 * pad; R += 0.006 * pad
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
