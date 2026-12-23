"""Original procedural soundtrack for LAW 2: THE ONE-WORD REPLY (48 kHz stereo), timed from film.py. Same palette as The Usual V20:
sparse felt piano, porcelain/paper foley, warm room pad."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(23)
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
def flip(at, g, pan):                    # a page lifting and settling: a soft paper swish and a tiny tap
    n = int(0.22 * SR); put(noise(0.22, 1500, 7000) * np.sin(np.linspace(0, np.pi, n)) ** 2, at, g, pan)
    put(noise(0.04, 400, 2500) * env(int(0.04 * SR), 0.001, 0.012), at + U.FLIP_D * 0.9, g * 1.4, pan)
def tap(at, g, pan):                   # a soft glass key tap
    put(noise(0.03, 1800, 6000) * env(int(0.03 * SR), 0.0005, 0.008), at, g, pan)
def typed(t0, t1, n, g):
    for i in range(n): put(tone(1250 + rng.uniform(-80, 80), 0.05, 0.012, 0.0005), t0 + (t1 - t0) * i / n + rng.uniform(0, .02), g * 0.5, 0.1); tap(t0 + (t1 - t0) * i / n, g, 0.1)
def pop(at, g, pan, f=1320):           # a message landing: a soft glass blip
    put(tone(f, 0.5, 0.12, 0.003) + 0.4 * tone(f * 1.5, 0.5, 0.08, 0.003), at, g, pan)
# BEFORE: her "ok"; a hesitant figure; his paragraph types itself, fast and nervous
pop(U.T_OK, 0.022, -0.3, 1180)
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
put(piano(hz(E, 5), 3.5, 0.6), 0.6, 0.03)
typed(U.T_L0, U.T_L1, 34, 0.010)
put(piano(hz(D, 5), 3.0, 0.5), 2.2, 0.028); put(piano(hz(C_, 5), 3.0, 0.45), 2.9, 0.026)
pop(U.T_READ, 0.012, 0.3, 980)                          # "Read": a low, flat blip
chord(U.T_READ + 0.2, [(B - 12, 2), (F, 3), (D, 4)], 0.035, 0.09)
# REWIND: the paragraph deletes itself, a quick reversed patter rising
for i in range(22): tap(U.T_D0 + (U.T_D1 - U.T_D0) * i / 22, 0.008, 0.1); put(tone(1500 + 40 * i, 0.04, 0.01, 0.0005), U.T_D0 + (U.T_D1 - U.T_D0) * i / 22, 0.004, 0.1)
# AFTER: the light reply, her dots, two warm replies; the figure resolves
chord(4.8, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.05, 0.06)
typed(U.T_S0, U.T_S1, 9, 0.010)
pop(U.T_S1 + 0.05, 0.02, 0.3, 1480)
pop(U.T_R1, 0.024, -0.3, 1320); put(piano(hz(E, 5), 3.5, 0.6), U.T_R1 + 0.02, 0.035)
pop(U.T_R2, 0.024, -0.3, 1560); put(piano(hz(G, 5), 3.5, 0.55), U.T_R2 + 0.02, 0.032)
chord(U.T_R2 + 0.3, [(C_, 3), (G, 3), (E, 4), (B, 4)], 0.05, 0.06)
chord(9.35, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.045, 0.07)
chord(11.15, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.05, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 11.85, 0.014, 0.3)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - 4.8) / 2.0, 0, 1) * (1 - np.clip((t - 12.2) / 0.7, 0, 1)); L += 0.007 * pad; R += 0.007 * pad
room = noise(DUR, 120, 800); L += 0.006 * room; R += 0.006 * np.roll(room, 4000)
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
