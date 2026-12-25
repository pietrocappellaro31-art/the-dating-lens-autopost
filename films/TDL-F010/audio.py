"""Original procedural soundtrack for LAW 9: TURN THE CHAT INTO A PLAN (48 kHz stereo), timed from film.py. Same palette as
The Usual V20: sparse felt piano, a river at night, soft message pops, the tower's creak and the splashes, the gold bubble's
stretch and settle, lantern chimes, and a warm pad once the cafe lights up."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(91)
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
# the river at night: water lapping, a faint breeze
river = noise(DUR, 150, 900) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.35 * t)); L += 0.006 * river; R += 0.006 * np.roll(river, 7000)
lap = noise(DUR, 900, 3000) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * t + 1) ** 8); L += 0.002 * lap; R += 0.002 * np.roll(lap, 3000)
# BEFORE: the bubbles pop up one after another, each a little higher
chord(0.0, [(D, 3), (A_, 3), (F, 4)], 0.04)
for i, at in enumerate(U.T_POP): pop(at, 0.022, 760 + 70 * i)
# the tower sways (a soft creak), tips, and the bubbles drop into the river
creak = np.sin(2 * np.pi * np.cumsum(220 + 40 * np.sin(2 * np.pi * 5 * np.arange(int(0.5 * SR)) / SR)) / SR) * env(int(0.5 * SR), 0.05, 0.2)
put(bp(creak, 150, 2000), U.T_SWAY, 0.01, -0.2)
put(noise(U.T_TIP1 - U.T_TIP0, 500, 3000) * np.linspace(0, 1, int((U.T_TIP1 - U.T_TIP0) * SR)) ** 2, U.T_TIP0, 0.004, 0.0)
for i in range(U.NB): splash(U.t_water(i), 0.016 * (0.7 + 0.3 * rng.random()), -0.3 + 0.1 * i)
chord(3.0, [(B - 12, 2), (F, 3), (D, 4)], 0.03, 0.1)
# AFTER: one gold bubble, a rising tone as it stretches across, a settle, then the lanterns, one chime each
chord(4.6, [(F, 2), (C_, 3), (A_, 3), (E, 4)], 0.045, 0.06)
pop(U.T_G0, 0.03, 620, -0.2)
n = int((U.T_ST1 - U.T_ST0) * SR); x = np.arange(n) / SR
put(np.sin(2 * np.pi * np.cumsum(330 + 330 * (x / x[-1]) ** 1.5) / SR) * np.sin(np.pi * x / x[-1]) * 0.6, U.T_ST0, 0.008, 0.2)
put(noise(U.T_ST1 - U.T_ST0, 2000, 8000) * np.sin(np.pi * x / x[-1]), U.T_ST0, 0.003, 0.2)
thunk(U.T_ST1, 0.03, 0.35)
for i, at in enumerate(U.T_LAMP): put(piano(hz((A_, C_ + 12, E + 12, A_ + 12)[i], 5), 2.5, 0.6), at, 0.02, -0.3 + 0.2 * i)
chord(U.T_CAFE0, [(F, 2), (C_, 3), (A_, 3), (G, 4)], 0.035, 0.07, 0.2)
# cafe interior, far away: a faint warm murmur of cups (no voices)
for k in range(6): put(tone(rng.uniform(2600, 3800), 0.5, 0.15, 0.001), U.T_CAFE1 + k * 0.7 + rng.uniform(0, 0.3), 0.0025, 0.5)
chord(9.6, [(D, 2), (A_, 2), (F, 3), (C_, 4)], 0.03, 0.07)
chord(12.2, [(C_, 2), (G, 2), (E, 3), (C_, 4), (G, 4)], 0.045, 0.08)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 12.9, 0.012, 0.3)
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (65.41, 98.0, 130.81, 196.0))
pad = pad * np.clip((t - U.T_CAFE0) / 2.0, 0, 1) * (1 - np.clip((t - 13.7) / 0.8, 0, 1)); L += 0.006 * pad; R += 0.006 * pad
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
