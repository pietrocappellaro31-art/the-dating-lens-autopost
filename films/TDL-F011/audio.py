"""Original procedural soundtrack for LAW 10: BRING BACK WHAT SHE TOLD YOU (48 kHz stereo), timed from film.py. Same palette
as The Usual V20: sparse felt piano, a quiet room at night, a leaf's flutter, the brass can, a thin stream of water, the stems
springing up, a soft chime as the flower opens, and a few far-off birds at dawn."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(101)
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
def pop(at, g, f=900, pan=-0.3):        # a soft message bubble appearing
    n = int(0.09 * SR); x = np.arange(n) / SR; ff = f * (1 + 0.6 * np.exp(-x * 40))
    put(np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, 0.002, 0.025), at, g, pan)
def splash(at, g, pan=0.0):
    n = int(0.7 * SR); put(noise(0.7, 300, 6000) * env(n, 0.004, 0.12), at, g, pan); put(noise(0.4, 120, 600) * env(int(0.4 * SR), 0.01, 0.1), at, g * 0.8, pan)
def thunk(at, g, pan=0.0):              # wood settling on stone
    put(noise(0.05, 200, 2000) * env(int(0.05 * SR), 0.0005, 0.012), at, g, pan); put(tone(130, 0.25, 0.06, 0.002), at, g * 0.8, pan)
# a quiet room at night: low room tone, a slow clock far away
room = noise(DUR, 80, 500); L += 0.004 * room; R += 0.004 * np.roll(room, 9000)
for k in range(int(DUR / 1.0)): put(noise(0.02, 2500, 6000) * env(int(0.02 * SR), 0.0005, 0.004), 0.4 + k * 1.0, 0.0025, 0.6)
# SET UP and BEFORE
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
put(piano(hz(E, 5), 3.5, 0.6), 1.25, 0.022)
chord(3.0, [(B - 12, 2), (F, 3), (D, 4)], 0.032, 0.1)
n = int(1.05 * SR); x = np.arange(n) / SR                       # the leaf flutters down: papery, in little swishes
put(noise(1.05, 1500, 7000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 3.2 * x))) * np.exp(-x * 1.2), U.T_LEAF0, 0.004, -0.3)
put(noise(0.06, 800, 4000) * env(int(0.06 * SR), 0.002, 0.02), U.T_LEAF0 + 1.05, 0.006, -0.35)
put(piano(hz(D, 3), 3.0, 0.5), 4.3, 0.02, -0.1)
# AFTER: the can tips (a soft brass knock), water pours and soaks in, the stems spring up, the flower opens
chord(5.4, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.045, 0.06)
put(tone(520, 0.6, 0.18, 0.001) + 0.5 * tone(1310, 0.6, 0.1, 0.001), U.T_TILT0, 0.01, 0.3)
n = int((U.T_POUR1 - U.T_POUR0) * SR); x = np.arange(n) / SR; e = np.minimum(1, x / 0.08) * np.minimum(1, (x[-1] - x) / 0.15)
pour = noise(U.T_POUR1 - U.T_POUR0, 400, 5000) * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * x)) * e
put(pour, U.T_POUR0, 0.012, 0.1)
for k in range(14):                                             # little gurgles as the soil drinks
    at = U.T_POUR0 + 0.1 + k * 0.065; f0 = 500 + 400 * rng.random(); m = int(0.05 * SR); xx = np.arange(m) / SR
    put(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.8 * xx / xx[-1])) / SR) * env(m, 0.002, 0.015), at, 0.004, 0.05)
put(noise(0.8, 200, 1500) * np.exp(-np.arange(int(0.8 * SR)) / SR * 4), U.T_POUR1, 0.004, 0.0)
for i, at in enumerate(U.T_REV):
    m = int(0.35 * SR); xx = np.arange(m) / SR
    put(noise(0.35, 1200, 6000) * np.sin(np.pi * xx / xx[-1]) ** 2, at, 0.004, -0.2 + 0.2 * i)
    put(piano(hz((A_, C_ + 12, E + 12)[i], 4), 2.5, 0.6), at + 0.05, 0.018, -0.2 + 0.2 * i)
put(tone(1760, 1.8, 0.6, 0.01) + 0.5 * tone(2637, 1.8, 0.5, 0.01) + 0.3 * tone(3520, 1.8, 0.4, 0.01), U.T_OPEN0 + 0.1, 0.012, 0.0)
chord(U.T_OPEN0, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.035, 0.07)
def chirp(at, g, pan):                                          # a far-off bird at dawn
    m = int(0.09 * SR); xx = np.arange(m) / SR; f = 3600 + 1400 * np.sin(np.pi * xx / xx[-1])
    put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * xx / xx[-1]) ** 2, at, g, pan)
for k in range(7): chirp(U.T_DAWN0 + 1.6 + k * 0.55 + rng.uniform(0, 0.2), 0.0035, rng.uniform(-0.8, 0.8))
chord(9.8, [(D, 2), (A_, 2), (F, 3), (C_, 4)], 0.03, 0.07)
chord(12.2, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.045, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 12.9, 0.012, 0.3)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - U.T_DAWN0) / 2.0, 0, 1) * (1 - np.clip((t - 13.7) / 0.8, 0, 1)); L += 0.006 * pad; R += 0.006 * pad
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
