"""Original procedural soundtrack for THE USUAL V20 (48 kHz stereo), timed from usual3.py."""
import numpy as np, wave, os
OUT_WAV = os.environ.get("FILM_RAW_WAV", "raw.wav")
import film as U
SR = 48000; DUR = U.DUR; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(7)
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
def hz(n, o): return 440 * 2 ** ((n + 12 * (o - 4)) / 12)    # n: semitones from A
A_, B, C_, D, E, F, G = 0, 2, -9, -7, -5, -4, -2
def chord(at, notes, g=0.05, sp=0.05, pan=0.0):
    for i, (n, o) in enumerate(notes): put(piano(hz(n, o), 4.5, 1 - 0.1 * i), at + i * sp, g, pan + (i - 1) * 0.12)
# the close-up: a porcelain glint on the untouched cube; sparse piano from the first frame
chord(0.0, [(F, 3), (C_, 4), (A_, 4)], 0.045)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 0.25, 0.02, 0.4)
# light finds his cup: a low warm swell, a soft ceramic touch, "He remembered."
n = int(1.0 * SR); put(bp(rng.normal(0, 1, n), 150, 900) * np.sin(np.linspace(0, np.pi, n)) ** 2, 0.85, 0.02, -0.4)
put(tone(2450, 0.6, 0.09) + 0.6 * tone(3690, 0.6, 0.05), 0.85, 0.025, -0.3)
chord(0.9, [(D, 3), (A_, 3), (F, 4), (E, 5)], 0.05)
# the café gathers around the window: wood and fabric settling into place from four sides; rain arrives with it
put(piano(hz(F, 3), 5.0, 0.7) + piano(hz(C_, 5), 5.0, 0.5), U.T_CUT - 0.02, 0.04)   # one held chord carries us across the cut
rain = noise(DUR, 2500, 11000) * 0.6 + noise(DUR, 600, 2500) * 0.4
for k in range(300): i = int(rng.uniform(2.0, 6.3) * SR); rain[i:i + 400] += rng.normal(0, 3, 400) * np.exp(-np.arange(400) / 60)
renv = np.clip((t - U.T_CUT) / 0.12, 0, 1) * (1 - np.clip((t - 3.6) / 1.0, 0, 1) * 0.4) * (1 - np.clip((t - U.T_RET) / 0.35, 0, 1))
L += 0.032 * rain * renv; R += 0.032 * np.roll(rain, 911) * renv
chord(2.6, [(B - 12, 3), (F, 3), (D, 4), (A_, 4)], 0.05, 0.08)
for k in range(10): put(tone(rng.uniform(2200, 3200), 0.25, 0.06), 2.1 + k * 0.07, 0.004, rng.uniform(-.6, .6))        # windows lighting
for k in range(8): put(tone(rng.uniform(900, 1500), 0.15, 0.03), 3.0 + k * 0.38 + rng.uniform(0, .1), 0.010, rng.uniform(-.5, .5))
chord(3.1, [(G, 3), (D, 4), (B, 4)], 0.045, 0.08)
mur = noise(DUR, 200, 1200) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 0.8 * t))); menv = np.clip((t - 3.2) / 0.8, 0, 1) * (1 - np.clip((t - U.T_RET) / 0.3, 0, 1))
L += 0.007 * mur * menv; R += 0.007 * mur * menv
put(noise(0.5, 300, 2400) * env(int(0.5 * SR), 0.15, 0.2), U.T_FOG0 - 0.1, 0.02)
put(piano(hz(C_, 5), 4, 0.8), U.T_FOG0 + 0.02, 0.05); put(piano(hz(A_, 4), 4, 0.6), U.T_FOG0 + 0.45, 0.04); put(piano(hz(E, 5), 4, 0.5), U.T_FOG0 + 0.9, 0.03)
put(tone(1760, 1.4, 0.45, 0.008) + 0.5 * tone(2637, 1.4, 0.35, 0.008), U.T_FOG0 + 0.65, 0.018, 0.3)        # the cube, seen through the cleared glass
for k in range(32):
    at = U.T_CLEAR0 + 0.4 * k / 32 + rng.uniform(0, .02); put(tone(3600 - 1800 * k / 32, 0.5, 0.1, 0.002), at, 0.005, rng.uniform(-.5, .5))
put(piano(hz(A_, 3), 5.0, 0.7) + piano(hz(E, 5), 5.0, 0.5), U.T_RET - 0.02, 0.04)   # and one carries us back
chord(U.T_RET + 0.15, [(A_, 2), (E, 3), (C_, 4)], 0.03, 0.1)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008) + 0.3 * tone(3520, 1.6, 0.3, 0.008), U.T_RET + 0.85, 0.022, 0.35)
chord(5.5, [(F, 2), (C_, 3), (A_, 3), (E, 4), (G, 4)], 0.06, 0.05)
put(piano(hz(A_, 5), 4, 0.6), 6.3, 0.035)
put(tone(2600, 0.6, 0.1) + 0.5 * tone(3900, 0.6, 0.06), 7.1, 0.016, -0.2); put(tone(2750, 0.6, 0.1), 7.17, 0.014, 0.2)   # saucers touch
pad = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) for f in (87.31, 130.81, 174.61, 261.63))
pad = pad * np.clip((t - 5.6) / 1.6, 0, 1) * (1 - np.clip((t - 10.2) / 0.6, 0, 1)); L += 0.008 * pad; R += 0.008 * pad
chord(8.35, [(D, 3), (A_, 3), (F, 4), (C_, 5)], 0.045, 0.06)
put(tone(1760, 1.6, 0.5, 0.008) + 0.5 * tone(2637, 1.6, 0.4, 0.008), 8.5, 0.016, 0.4)
chord(9.6, [(B - 12, 2), (F, 3), (D, 4), (A_, 4)], 0.04, 0.07)
room = noise(DUR, 120, 800); L += 0.006 * room; R += 0.006 * np.roll(room, 4000)
fade = np.clip((DUR - t) / 0.6, 0, 1) * np.clip(t / 0.05, 0, 1); L *= fade; R *= fade
for d, g in ((0.029, 0.25), (0.053, 0.18), (0.087, 0.12), (0.14, 0.08), (0.21, 0.05)):
    k = int(d * SR); L[k:] += g * R[:-k].copy(); R[k:] += g * L[:-k].copy() * 0.9
x = np.stack([L, R], 1); x /= np.max(np.abs(x)) + 1e-9; x *= 0.6
with wave.open(OUT_WAV, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
