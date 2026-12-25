import json, math, subprocess, numpy as np, wave
import render7 as R
SR = 48000; N = int(R.DUR * SR); rng = np.random.default_rng(3)
sfx = np.zeros(N)
def put(sig, at, g):
    i = int(at * SR); n = min(len(sig), N - i)
    if i >= 0 and n > 0: sfx[i:i + n] += sig[:n] * g
def env(n, a=0.005, r=None):
    t = np.arange(n) / SR; r = r or n / SR
    return np.minimum(1, t / a) * np.exp(-t / (r / 4))
def sweep(f0, f1, d, shape=1.0):
    n = int(d * SR); f = f0 + (f1 - f0) * (np.linspace(0, 1, n) ** shape)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def bp(x, lo, hi):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); X[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(X, len(x))
def chirp():
    a = sweep(3600, 5400, .06) * env(int(.06 * SR), .003, .06)
    b = sweep(4300, 6200, .075) * env(int(.075 * SR), .003, .075)
    return np.concatenate([a, np.zeros(int(.035 * SR)), b, np.zeros(int(.03 * SR)), a * .6])
def flap(): return bp(rng.normal(0, 1, int(.06 * SR)), 300, 1800) * env(int(.06 * SR), .004, .06)
def pencil():
    n = int(.11 * SR); x = bp(rng.normal(0, 1, n), 2500, 7500); am = 0.6 + 0.4 * np.abs(np.sin(np.arange(n) / SR * 2 * np.pi * 70))
    return x * am * np.minimum(1, np.arange(n) / (.01 * SR)) * np.linspace(1, .3, n)
def paper():
    n = int(.22 * SR); return bp(rng.normal(0, 1, n), 1800, 9000) * env(n, .004, .22) + 0.6 * np.sin(2 * np.pi * 85 * np.arange(n) / SR) * env(n, .002, .08)
def whoosh(d, lo, hi, up=True):
    n = int(d * SR); x = rng.normal(0, 1, n); out = np.zeros(n); seg = 2048
    for k in range(0, n, seg):
        p = k / n if up else 1 - k / n; c = lo + (hi - lo) * p
        out[k:k + seg] = bp(x[k:k + seg], c * .7, c * 1.4)
    return out * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5
def tock(f=140, d=.14): n = int(d * SR); return np.sin(2 * np.pi * f * np.arange(n) / SR) * env(n, .002, d)
def tick(): n = int(.03 * SR); return bp(rng.normal(0, 1, n), 3000, 9000) * env(n, .001, .03)

def breeze(t0, t1, g):
    n = int((t1 - t0) * SR); br = bp(rng.normal(0, 1, n), 150, 900)
    br *= np.clip(np.arange(n) / (.6 * SR), 0, 1) * (0.7 + 0.3 * np.sin(np.arange(n) / SR * 2 * np.pi * 0.31)) * np.clip((n - np.arange(n)) / (.6 * SR), 0, 1)
    put(br, t0, g)
def tone(f, d, g, at, a=.005, f1=None):
    n = int(d * SR); ff = np.full(n, f) if f1 is None else np.linspace(f, f1, n)
    sig = np.sin(2 * np.pi * np.cumsum(ff) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(ff) / SR)
    put(sig * env(n, a, d), at, g)
def shimmer(t0, d, g, up=True):
    n = int(d * SR); out = np.zeros(n)
    for k in range(14):
        f = (1200 + 160 * k) if up else (3400 - 160 * k); s0 = int(k / 14 * n * 0.8); m = int(0.25 * SR)
        seg = np.sin(2 * np.pi * f * np.arange(m) / SR) * env(m, .004, .25)
        out[s0:s0 + m] += seg[:max(0, min(m, n - s0))]
    put(out, t0, g)
P = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]
def rustle(at, d=.4, g=.045, lo=500, hi=3200):
    n = int(d * SR); put(bp(rng.normal(0, 1, n), lo, hi) * env(n, .06, d), at, g)
def dissolve(t0, d, g):                                                  # fine motes falling away: descending grains, thinning out
    for k in range(int(d * 40)):
        u = k / (d * 40); f = 3600 - 2200 * u + rng.uniform(-200, 200)
        if rng.random() < 1 - 0.6 * u: tone(f, .05, g * (1 - u), t0 + u * d + rng.uniform(0, .02), a=.002)
breeze(0, R.DUR, .033)
t = 0.0
while t < R.DUR:                                                          # wingbeats where the drawn wing strokes down
    x, y, wing, _ = R.bird_state(t)
    if wing is not None:
        cx_, cy_, z_ = R.CAM.at(t); sx_, sy_ = R.View(cx_, cy_, z_).p(x, y)
        if -100 < sx_ < R.W + 100 and -100 < sy_ < R.H + 100: put(flap(), t, .05)
    t += 0.1
put(chirp(), 0.35, .1)
for tt in [(math.pi / 2 + k * math.pi) / 7.0 for k in range(80)]:
    if tt < R.T_UP - 0.05: put(tick(), tt, .02)
# the meaning appears under the line: one soft bell
tone(1046.5, 1.6, .028, 0.62, a=.02); tone(1318.5, 1.6, .018, 0.66, a=.02)
rustle(R.T_HE - 0.35, .3, .02)                                            # the hesitation
rustle(R.T_HE + 0.08, .6)                                                 # her arm comes down
rustle(R.T_PSY + 0.1, .4, .03)
# S3 the ignored bid: travels, knocks softly, dissolves
t0 = R.T_PSY + 0.1; T_TOUCH = R.T_TOUCH
shimmer(t0, 0.8, .028)
tone(784, .25, .03, T_TOUCH); put(tick(), T_TOUCH, .03)
dissolve(T_TOUCH + 0.45, 1.0, .018)
put(chirp(), R.T_PSY + 0.62, .07)
# S4 the lab: answered = a note and its answer; unanswered = a note that dissolves
for i, b in enumerate(R.BIDS):
    if b["ok"]: tone(P[i % 4], .35, .04, b["t0"] + .28); tone(P[i % 4 + 2], .45, .036, b["t0"] + .68); rustle(b["t0"] + .3, .3, .016)
    else: tone(P[i % 4 + 1], .5, .036, b["t0"] + .28, f1=P[i % 4 + 1] * 0.86); dissolve(b["t0"] + .66, .45, .012)
put(whoosh(1.2, 250, 1100, up=True), R.T_LAB + 0.05, .03)
for c in R.CELLS:
    land = c["launch"] + 0.55
    if c["ok"]: tone(rng.choice(P[2:]) * 2, .12, .011, land)
    else: put(tick(), land, .009)
tone(196, 1.8, .05, R.T_86 - 0.02, a=.02); tone(293.66, 1.8, .035, R.T_86 - 0.02, a=.02)
dissolve(R.T_DIV - 0.1, 1.2, .008)                                        # the unanswered cells fade further
shimmer(R.T_SO - 0.25, 0.9, .026, up=False)
# S6-S7 the acknowledged bid
put(chirp(), R.T_LOOK6 + 0.1, .09)
rustle(R.T_LOOK6 - 0.4, .25, .03); rustle(R.T_LOOK6 - 0.12, .45, .045)
put(tick(), R.T_UP + 0.12, .05); rustle(R.T_UP + 0.12, .35, .03, 300, 2000)
put(chirp(), R.T_UP + 0.35, .09)
rustle(R.T_UP + 0.52, .5, .035, 300, 2200); rustle(R.T_UP + 0.6, .5, .03)
t1 = R.T_UP + 0.55
shimmer(t1, 0.45, .03); tone(392, 1.4, .05, t1 + 0.45, a=.01)            # her bid arrives
shimmer(R.T_T1, 0.55, .03); tone(493.88, 1.6, .046, R.T_T2, a=.01)      # his answer reaches her
tone(392, 2.8, .036, R.T_T2 + 0.05, a=.05); tone(493.88, 2.8, .03, R.T_T2 + 0.07, a=.05); tone(587.33, 2.8, .024, R.T_T2 + 0.09, a=.05)
k = 0
while R.T_T2 + 1.6 * (k + 1) < R.DUR:                                     # the light keeps travelling between them
    tone(587.33 if k % 2 == 0 else 493.88, 1.0, .014, R.T_T2 + 1.6 * (k + 1), a=.02); k += 1
put(chirp(), R.T_NEVER + 0.9 + 1.32, .07)
# narration
nar = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"narration_{R.VAR}.wav", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout
nar = np.frombuffer(nar, np.float32).astype(np.float64); nar = np.pad(nar, (0, max(0, N - len(nar))))[:N]
nar *= 0.5 / np.percentile(np.abs(nar), 99.9)
# music: library track, warm mood, fresh section
mus = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "14", "-i", "/home/claude/The Dating Lens/04_Audio/Music_Library/prepared/warm-636136.opus",
                      "-t", str(R.DUR), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True).stdout
mus = np.frombuffer(mus, np.float32).reshape(-1, 2).astype(np.float64); mus = np.pad(mus, ((0, max(0, N - len(mus))), (0, 0)))[:N]
t = np.arange(N) / SR
g = np.full(N, 0.30)
rms = np.sqrt(np.convolve(nar ** 2, np.ones(4800) / 4800, "same")); speech = np.clip(rms / 0.05, 0, 1)
speech = np.convolve(speech, np.ones(4800) / 4800, "same")
g *= 1 - 0.62 * np.clip(speech * 1.6, 0, 1)                                                # duck under the voice
dip = np.clip((t - (R.T_DIV - .2)) / .5, 0, 1) * (1 - np.clip((t - (R.T_SO - .3)) / .6, 0, 1))
g *= 1 - 0.85 * dip
sil = np.clip((t - (R.T_TOUCH + 0.35)) / .4, 0, 1) * (1 - np.clip((t - (R.T_LAB + 0.2)) / .6, 0, 1))
g *= 1 - 0.6 * sil                                                   # the music almost stops for "divorced? ... thirty-three."
g *= np.clip((R.DUR - t) / 1.2, 0, 1) ** 1.5                         # resolve
g *= np.clip(t / 0.15, 0, 1)
mix = mus * g[:, None] + (nar + sfx)[:, None]
mix = np.clip(mix * 0.7, -1, 1).astype(np.float32)
with wave.open("mix7_raw.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok")
