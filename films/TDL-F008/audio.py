"""Original procedural soundtrack for LAW 7: ANSWER THE FEELING (48 kHz stereo), timed from film.py. Same palette as
The Usual V20: sparse felt piano, rain on glass, a fingertip writing in condensation, water drops, a warm room pad."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(71)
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
def write(t0, t1, g, pan):             # a fingertip drawing letters in condensation: a soft, squeaky friction
    d = t1 - t0; n = int(d * SR); x = np.arange(n) / SR
    am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.4 * x + 2 * np.sin(2 * np.pi * 1.1 * x)))
    sq = np.sin(2 * np.pi * (1900 + 260 * np.sin(2 * np.pi * 2.7 * x)) * x) * 0.25
    s = (noise(d, 1500, 6000) + sq) * am * np.clip(x / 0.04, 0, 1) * np.clip((d - x) / 0.06, 0, 1)
    put(s, t0, g, pan)
def plink(at, g, f, pan):              # a drop falling from the frame onto the sill
    put(tone(f, 0.25, 0.05, 0.001) + 0.3 * tone(f * 2.3, 0.25, 0.03, 0.001), at, g, pan)
# rain on the glass: its level follows the weather in the film
rk = np.clip(np.interp(t, np.linspace(0, DUR, 300), [max(0.0, U.rain_k(x)) for x in np.linspace(0, DUR, 300)]), 0, 1)
rain = noise(DUR, 900, 9000) * (0.5 + 0.5 * rk) * rk; rain2 = noise(DUR, 200, 1200) * rk
L += 0.010 * rain + 0.006 * rain2; R += 0.010 * np.roll(rain, 5000) + 0.006 * np.roll(rain2, 7000)
for k in range(60):                    # single drops tapping the pane
    at = rng.uniform(0, DUR); g = 0.010 * max(0.0, U.rain_k(at))
    if g > 0.001: put(noise(0.012, 2000, 8000) * env(int(0.012 * SR), 0.0003, 0.003), at, g, rng.uniform(-0.7, 0.7))
# BEFORE: her two words, his schedule; the rain thickens; the fog creeps back over his words
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
write(U.HER1[3], U.HER1[4], 0.010, -0.3)
for _, _, _, a, b in U.WEAK: write(a, b, 0.009, 0.3)
for n_, at in ((F, 1.7), (E, 2.4), (D, 3.0)): put(piano(hz(n_, 4), 2.5, 0.45), at, 0.024)
chord(3.5, [(B - 12, 2), (F, 3), (D, 4)], 0.034, 0.1)
put(noise(1.6, 3000, 9000) * np.sin(np.linspace(0, np.pi, int(1.6 * SR))) ** 2, U.T_REFOG0, 0.003, 0.3)     # fog breathing back over the glass
# AFTER: one warm reply; the rain eases, warm light, she writes back
chord(5.9, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.05, 0.06)
for _, _, _, a, b in U.STRONG: write(a, b, 0.009, 0.3)
chord(U.T_CLEAR0 + 0.2, [(C_, 3), (G, 3), (E, 4), (B, 4)], 0.05, 0.06)
for i, (n_, o) in enumerate(((C_, 4), (E, 4), (G, 4), (C_, 5))): put(piano(hz(n_, o), 3.0, 0.55), U.T_CLEAR0 + 0.5 + 0.4 * i, 0.027, 0.1)
write(U.HER2[3], U.HER2[4], 0.010, -0.3)
for at, f in ((9.0, 1560), (9.9, 1320), (10.9, 1760), (11.6, 1480)): plink(at, 0.010, f, 0.35)
chord(9.75, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.045, 0.07)
put(piano(hz(E, 5), 3.5, 0.6), 10.75, 0.03)
chord(11.95, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.05, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 12.65, 0.012, 0.3)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - 5.9) / 2.0, 0, 1) * (1 - np.clip((t - 13.3) / 0.8, 0, 1)); L += 0.007 * pad; R += 0.007 * pad
room = noise(DUR, 120, 800); L += 0.005 * room; R += 0.005 * np.roll(room, 4000)
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
