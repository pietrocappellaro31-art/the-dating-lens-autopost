"""Original procedural soundtrack for LAW 6: DON'T INTERVIEW HER (48 kHz stereo), timed from film.py. Same palette as
The Usual V20: sparse felt piano, card-on-cloth and paper foley, a candle breathing, glass, a warm room pad."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(67)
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
def card_up(at, g, pan):               # a stiff card flicked upright onto a tablecloth
    put(noise(0.05, 900, 5000) * env(int(0.05 * SR), 0.001, 0.012), at, g, pan)
    put(tone(180, 0.2, 0.04, 0.002), at + 0.01, g * 0.6, pan)
def card_down(at, g, pan):             # a card falling flat: air, then a soft slap
    n = int(0.25 * SR); put(noise(0.25, 600, 3000) * np.sin(np.linspace(0, np.pi, n)) ** 2, at, g * 0.25, pan)
    put(noise(0.04, 400, 3500) * env(int(0.04 * SR), 0.0008, 0.01), at + 0.24, g, pan)
def tick(at, g):                       # a small clock on the wall
    put(noise(0.02, 2500, 8000) * env(int(0.02 * SR), 0.0003, 0.004), at, g, -0.3)
def breath(at, d, g):                  # the flame drawing air and rising
    n = int(d * SR); put(noise(d, 150, 1400) * np.sin(np.linspace(0, np.pi, n)) ** 1.5, at, g, 0.0)
# BEFORE: one question after another, each a flatter note
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
for i, at in enumerate(U.T_Q):
    card_up(at + 0.05, 0.05, -0.5 + 0.33 * i)
    put(piano(hz((A_, G, F, E)[i], 4), 2.4, 0.5), at + 0.05, 0.026, -0.3 + 0.2 * i)
chord(U.T_INT, [(B - 12, 2), (F, 3), (D, 4)], 0.033, 0.1)
for k in range(9): tick(U.T_INT + 0.2 + 0.5 * k, 0.012)
put(noise(1.2, 2500, 7000) * np.sin(np.linspace(0, np.pi, int(1.2 * SR))) ** 2, U.T_INT + 0.3, 0.002, 0.1)    # a little hiss as the flame gutters
# REWIND: the cards topple backwards, left to right
for i in range(4): card_down(U.T_FALL0 + 0.12 * i + 0.42 - 0.24, 0.05, -0.5 + 0.33 * i)
# AFTER: one playful guess; the flame breathes and blooms, the glasses come closer
chord(5.3, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.05, 0.06)
card_up(U.T_GUESS + 0.05, 0.05, 0.0)
for i, (n_, o) in enumerate(((C_, 4), (E, 4), (G, 4), (C_, 5))): put(piano(hz(n_, o), 3.0, 0.6), U.T_GUESS + 0.3 + i * 0.35, 0.028, 0.1)
breath(U.T_BLOOM0, U.T_BLOOM1 - U.T_BLOOM0 + 0.4, 0.010)
chord(U.T_BLOOM0 + 0.3, [(C_, 3), (G, 3), (E, 4), (B, 4)], 0.05, 0.06)
put(tone(2610, 2.0, 0.8, 0.002) + 0.5 * tone(3720, 2.0, 0.5, 0.002), U.T_BLOOM1 + 0.5, 0.004, 0.2)          # glass singing faintly
chord(9.45, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.045, 0.07)
put(piano(hz(E, 5), 3.5, 0.6), 10.65, 0.03)
chord(11.95, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.05, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 12.65, 0.012, 0.3)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - 5.3) / 2.0, 0, 1) * (1 - np.clip((t - 13.3) / 0.8, 0, 1)); L += 0.007 * pad; R += 0.007 * pad
room = noise(DUR, 120, 800); L += 0.006 * room; R += 0.006 * np.roll(room, 4000)
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
