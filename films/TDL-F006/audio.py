"""Original procedural soundtrack for LAW 5: ONE MESSAGE, THEN LIVE YOUR LIFE (48 kHz stereo), timed from film.py. Same palette as
The Usual V20: sparse felt piano, glass-key and paper foley, books and porcelain on wood, a warm room pad."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(53)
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
def tap(at, g, pan):                   # a soft glass key tap
    put(noise(0.03, 1800, 6000) * env(int(0.03 * SR), 0.0005, 0.008), at, g, pan)
def pop(at, g, pan, f=1320):           # a message landing: a soft glass blip
    put(tone(f, 0.5, 0.12, 0.003) + 0.4 * tone(f * 1.5, 0.5, 0.08, 0.003), at, g, pan)
def thud(at, g, f=110):                # something soft set down on the wooden table
    put(tone(f, 0.4, 0.07, 0.002), at, g); put(noise(0.08, 80, 900) * env(int(0.08 * SR), 0.001, 0.02), at, 0.5 * g)
def buzz(at, d, g):                    # a phone vibrating face down on wood
    n = int(d * SR); x = np.sign(np.sin(2 * np.pi * 150 * np.arange(n) / SR)) * np.sin(np.linspace(0, np.pi, n))
    put(bp(x, 80, 700), at, g, -0.4)
def flutter(at, d, g, pan):            # paper turning as it falls
    n = int(d * SR); x = noise(d, 1200, 6000) * (0.5 + 0.5 * np.abs(np.sin(np.arange(n) / SR * 2 * np.pi * 7))) * np.sin(np.linspace(0, np.pi, n)) ** 2
    put(x, at, g, pan)
# BEFORE: her last message, then three chasing sends, each a little flatter
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
put(piano(hz(E, 5), 3.5, 0.6), 0.6, 0.026)
for i, (_, txt, at) in enumerate(U.CHASE):
    for k in range(len(txt)): tap(at - 0.35 + 0.3 * k / len(txt), 0.006, 0.1)
    pop(at, 0.02, 0.3, 1320 - 140 * i); buzz(at, 0.18, 0.006)
put(piano(hz(D, 5), 3.0, 0.5), 2.2, 0.026); put(piano(hz(C_, 5), 3.0, 0.45), 2.8, 0.024)
chord(3.35, [(B - 12, 2), (F, 3), (D, 4)], 0.035, 0.09)
# REWIND: the three bubbles pop back out
for i in range(3): put(tone(1500 + 200 * i, 0.12, 0.03, 0.002), U.T_DEL0 + i * (U.T_DEL1 - U.T_DEL0) / 3, 0.012, 0.3)
# AFTER: one light message; the phone laid down; books, tickets, coffee
chord(5.5, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.05, 0.06)
for k in range(14): tap(U.T_S0 + (U.T_S1 - U.T_S0) * k / 14, 0.007, 0.1)
pop(U.T_S1 + 0.05, 0.022, 0.3, 1480)
thud(U.T_LIE1, 0.03, 120)
for d in (0.32, 0.44, 0.56): thud(U.T_BOOKS + d, 0.03, 95)
put(noise(0.45, 300, 2000) * env(int(0.45 * SR), 0.1, 0.15), U.T_CUP, 0.006, 0.4)
put(tone(2300, 0.6, 0.18, 0.001) + 0.4 * tone(3400, 0.6, 0.1, 0.001), U.T_CUP + 0.45, 0.008, 0.4)       # porcelain settling on its saucer
flutter(U.T_TICK, 0.9, 0.006, -0.1); flutter(U.T_TICK + 0.12, 0.9, 0.005, 0.1)
chord(7.0, [(C_, 3), (G, 3), (E, 4), (B, 4)], 0.05, 0.06)
for i, n_ in enumerate((E, G, A_, C_ + 12)): put(piano(hz(n_, 4 if n_ < 12 else 5), 3.0, 0.55), 7.6 + 0.4 * i, 0.028)
buzz(U.T_GLOW + 0.15, 0.22, 0.008); buzz(U.T_GLOW + 0.75, 0.22, 0.008)
chord(9.3, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.045, 0.07)
put(piano(hz(E, 5), 3.5, 0.6), 10.5, 0.03)
chord(11.9, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.05, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 12.6, 0.012, 0.3)
steam = noise(DUR, 2000, 9000) * np.clip((t - U.T_CUP - 0.5) / 1.5, 0, 1); L += 0.0015 * steam; R += 0.0015 * np.roll(steam, 3000)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - 5.5) / 2.0, 0, 1) * (1 - np.clip((t - 13.4) / 0.8, 0, 1)); L += 0.007 * pad; R += 0.007 * pad
room = noise(DUR, 120, 800); L += 0.006 * room; R += 0.006 * np.roll(room, 4000)
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
