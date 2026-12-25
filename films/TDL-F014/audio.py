"""Original procedural soundtrack for LAW 13: OPEN WITH THE MOMENT (48 kHz stereo), timed from film.py. Same palette as The
Usual V20: sparse felt piano, a quiet cafe at night, the dull thump of a rubber stamp, paper cards dropping and
fanning, the soft scratch of a fountain pen, and a small warm chime when the words land."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(114)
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
def thump(at, g, pan=0.0):              # a rubber stamp pressed onto card on a wooden table
    put(noise(0.06, 80, 1200) * env(int(0.06 * SR), 0.0008, 0.018), at, g, pan); put(tone(70, 0.35, 0.07, 0.002) + 0.4 * tone(140, 0.35, 0.05, 0.002), at, g * 1.1, pan)
def paper(at, d, g, pan=0.0, lo=900, hi=7000):
    n = int(d * SR); x = np.arange(n) / SR; put(noise(d, lo, hi) * np.clip(np.sin(np.pi * x / x[-1]), 0, 1) ** 1.2, at, g, pan)
cafe = noise(DUR, 90, 900); L += 0.005 * cafe; R += 0.005 * np.roll(cafe, 7000)
for k in range(4): put(tone(2400 + 300 * k, 0.6, 0.2, 0.004), 0.8 + 3.1 * k, 0.0015, 0.6 - 0.4 * k)     # far cups and spoons
# BEFORE: the same line stamped again and again
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
for i, tk in enumerate(U.T_THUNK):
    thump(tk, 0.07, -0.1)
    if i: paper(tk - 0.6, 0.3, 0.008, -0.1)
put(piano(hz(D, 3), 3.0, 0.6), U.T_THUNK[2], 0.02)
paper(U.T_FAN, 0.8, 0.012, -0.3)
chord(3.45, [(B - 12, 2), (F, 3), (B, 3), (E, 4)], 0.03, 0.1)
# AFTER: the copies slide away, a fresh card, the pen writes, the cream bows and the candle warms
paper(U.T_AWAY, 0.7, 0.012, -0.6); paper(U.T_IN, 0.6, 0.010, 0.5)
chord(5.0, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.045, 0.06)
n = int((U.T_W_END - U.T_W1) * SR); x = np.arange(n) / SR
scr = bp(rng.normal(0, 1, n), 2500, 9000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 5.5 * x)) ** 2) * np.clip(x / 0.1, 0, 1) * np.clip((x[-1] - x) / 0.1, 0, 1)
scr[int((U.T_W2 - U.T_W1 - 0.08) * SR):int((U.T_W2 - U.T_W1) * SR)] *= 0.1
put(scr, U.T_W1, 0.010, 0.2)
put(piano(hz(A_, 4), 3.0, 0.5), U.T_W1, 0.018); put(piano(hz(C_, 5), 3.0, 0.5), U.T_W2, 0.018)
put(tone(1320, 2.2, 0.7, 0.01) + 0.5 * tone(1980, 2.2, 0.5, 0.01), U.T_W_END, 0.011, 0.3)
chord(U.T_W_END, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.035, 0.07)
chord(10.5, [(D, 2), (A_, 2), (F, 3), (C_, 4)], 0.03, 0.07)
chord(12.2, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.045, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 12.9, 0.012, 0.3)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - 6.2) / 2.0, 0, 1) * (1 - np.clip((t - 13.7) / 0.8, 0, 1)); L += 0.006 * pad; R += 0.006 * pad
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
