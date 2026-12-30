"""Original music and foley for the sample, all placed on the film's own times. Ends like every TDL audio.py: x = mus * g + sfx."""
import json, os, sys, wave, subprocess
import numpy as np
import film as F
SR = 48000; N = int(F.DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(8); mus = np.zeros((N, 2)); sfx = np.zeros((N, 2)); S = [s.t0 for s in F.SC]; w = F.w
def add(b, sig, at, g=1.0, pan=0.0):
    i = int(at * SR); 
    if i < 0: sig = sig[-i:]; i = 0
    n = min(len(sig), N - i)
    if n > 0: b[i:i + n, 0] += sig[:n] * g * np.sqrt((1 - pan) / 2) * 1.41; b[i:i + n, 1] += sig[:n] * g * np.sqrt((1 + pan) / 2) * 1.41
def T(d): return np.arange(int(d * SR)) / SR
def flt(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(X, len(x))
def noise(d, lo, hi): x = flt(rng.normal(0, 1, int(d * SR)), lo, hi); return x / (np.abs(x).max() + 1e-9)
def glide(f0, f1, d, p=1.0): x = T(d) / d; return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * x ** p) / SR)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def pluck(m, d=.5, br=6): x = T(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * x) * np.exp(-x * (br + 5 * k)) / k ** 1.3 for k in range(1, 7)) * np.minimum(1, x / .002)
# ---- music: an original slowed, dark bed: sliding distorted 808, a detuned cowbell line, choir haze, half-time clap. F minor, 98 bpm in half time
B = 60 / 98; bar = 4 * B; roots = [29, 29, 25, 27]; RIFF = [(0, 65), (.75, 68), (1.5, 72), (2, 70), (2.75, 68), (3.5, 67)]; RIFF2 = [(0, 65), (.75, 68), (1.5, 73), (2, 72), (2.75, 68), (3.25, 70), (3.5, 67)]
def bell808(m, d=.75):                                    # two detuned squares through a band, like a pitched-down drum machine
    x = T(d); f = hz(m - 12) * (1 + .004 * np.sin(2 * np.pi * 4.6 * x)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.tanh(3 * np.sin(ph)) + .7 * np.tanh(3 * np.sin(ph * 1.503)); return flt(y, 260, 2600) * np.exp(-x * 5.2) * np.minimum(1, x / .003)
def sub808(m0, m1, d): x = T(d); f = hz(m0) + (hz(m1) - hz(m0)) * np.clip((x - d * .62) / (d * .2), 0, 1); f = f * (1 + 1.6 * np.exp(-x * 55)); return np.tanh(2.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, x / .004) * np.exp(-x * 1.15) * np.clip((d - x) / .05, 0, 1)
clap = sum(np.pad(noise(.16, 900, 4800) * np.exp(-T(.16) * 30), (int(o * SR), int(.03 * SR) - int(o * SR))) for o in (0, .012, .026)); hat = noise(.04, 7000, 13000) * np.exp(-T(.04) * 100); bl = {m: bell808(m) for m in {n for _, n in RIFF + RIFF2} | {77, 60}}
drop = S[1]; lead = np.zeros((N, 2)); k = 0; t00 = drop - 2 * bar                                  # the beat lands exactly on the cut after "chase her"
while t00 + k * bar < F.DUR:
    b0 = t00 + k * bar; R = roots[k % 4]; hit = b0 >= drop - .01
    if hit: add(mus, sub808(R + 12, R + 12, B * 1.45), b0, .50); add(mus, sub808(R + 12, R + 12 + (3 if k % 2 else -2), B * 2.2), b0 + 1.75 * B, .46)
    if hit:
        add(mus, clap, b0 + 2 * B, .30, .05)
        for q in range(8): add(mus, hat, b0 + q * B / 2, .055 if q % 2 == 0 else .03, .25)
        for q in range(3): add(mus, hat, b0 + 3.5 * B + q * B / 6, .03, -.25)
    for q, m in (RIFF2 if k % 2 else RIFF): add(lead, bl[m], b0 + q * B, .115 if hit else .075, .25 * (-1) ** int(q * 2))
    x = T(bar * 1.15)
    for v_, m in enumerate((R + 36, R + 43, R + 48, R + 51 if k % 4 < 2 else R + 52)): add(mus, flt(sum(np.sin(2 * np.pi * hz(m) * h * x * (1 + .0015 * (v_ - 1)) + 1.1 * np.sin(2 * np.pi * .23 * x + v_)) / h ** 1.6 for h in (1, 2, 3)), 150, 1500) * np.sin(np.pi * np.clip(x / x[-1], 0, 1)) ** .6, b0, .030, .5 * (-1) ** v_)
    k += 1
wet = np.zeros_like(lead)                                 # a long dark room on the lead
for i_, d_ in enumerate((.053, .097, .171, .283, .431, .617, .853, 1.13)): q = int(d_ * SR); wet[q:] += lead[:-q, ::(1 if i_ % 2 else -1)] * .52 * .80 ** i_
mus += lead + np.stack([flt(wet[:, 0], 200, 2200), flt(wet[:, 1], 200, 2200)], 1); mus += np.stack([noise(F.DUR + .01, 400, 5000)[:N], noise(F.DUR + .01, 400, 5000)[:N]], 1) * .010
mus = np.stack([flt(mus[:, 0], 32, 7000), flt(mus[:, 1], 32, 7000)], 1); mus /= np.percentile(np.abs(mus), 99.5) / .55
# ---- foley
def whoosh(at, g=.22, d=.5, up=True): x = T(d); e = np.sin(np.pi * np.clip(x / d, 0, 1)) ** 2.2; add(sfx, (noise(d, 250, 1500) * (1 - x / d) + noise(d, 1200, 6000) * (x / d)) * e, at - d * .5, g, 0)
def pop(at, g=.16, f=520): add(sfx, glide(f, f * 1.9, .07) * np.exp(-T(.07) * 38), at, g)
def tick(at, g=.05): add(sfx, noise(.018, 2200, 9000) * np.exp(-T(.018) * 190), at, g, rng.uniform(-.2, .2))
def typing(at, n, cps, g=.05): [tick(at + i / cps + rng.uniform(0, .01), g) for i in range(n)]
def bell(at, m, g=.09, d=1.2): x = T(d); add(sfx, sum(np.sin(2 * np.pi * hz(m) * r * x) * np.exp(-x * (8 + 4 * r)) / r for r in (1, 2.76, 5.4)), at, g * .7)
def thud(at, g=.5, f=95): add(sfx, glide(f, 38, .22, .4) * np.exp(-T(.22) * 17) + .25 * noise(.22, 150, 900) * np.exp(-T(.22) * 34), at, g)
def buzz(at, g=.12): x = T(.3); add(sfx, np.sign(np.sin(2 * np.pi * 116 * x)) * .5 * np.exp(-x * 7) + np.sign(np.sin(2 * np.pi * 123 * x)) * .5 * np.exp(-x * 7), at, g)
for s, sc in zip(S[1:], F.SC[1:]):
    if sc.into == "lens": bell(s, 88, .035, .7); add(sfx, glide(300, 1500, .4, 2) * np.sin(np.pi * T(.4) / .4), s, .035); whoosh(s + .2, .13)
    elif sc.into != "flash": whoosh(s, .24)
for i in range(4): pop(.25 + i * .62, .13, 400 + 60 * i)                                  # bubbles stacking up
pop(w(0, 5), .12, 700); c = F.T_CH; add(sfx, glide(900, 160, .7, .7) * np.exp(-T(.7) * 1.8), c + .05, .09); [thud(c + .05 + i * .075, .34 * (1 - i * .07), 100 + 23 * (i % 4)) for i in range(9)]; pop(c + .16, .2, 300)
n = 0
while S[1] + .1 + n / 6.5 < S[2] - .1: bell(S[1] + .1 + n / 6.5, 84 + [0, 3, 7, 0, 5][n % 5], .026, .25); n += 1
for i, x in enumerate([w(3, 0), w(3, 1), w(3, 3), w(3, 3) + .22, w(3, 4), w(3, 7), w(3, 7) + .2]): tick(x + .12, .14); bell(x + .14, [69, 72, 74, 76, 79, 84, 81][i], .05, .5)
pop(w(4, 0)); add(sfx, noise(S[4] - S[3], 3000, 11000) * (.6 + .4 * np.sin(T(S[4] - S[3])[:int((S[4] - S[3]) * SR)] * 21)), S[3], .022); [add(sfx, noise(.16, 400, 2600) * np.exp(-T(.16) * 26), w(4, 1) + i / 1.35, .12) for i in range(3)]; [bell(w(4, 4) + .12 + i * .07, 93 + i * 2, .05, .8) for i in range(3)]; pop(w(4, 4) + .1, .12, 640)
pop(w(5, 0)); pop(S[4] + .25, .1); fall = w(6, 0); add(sfx, glide(1100, 260, .38, .8) * np.exp(-T(.38) * 2), fall, .10); x = T(.8); add(sfx, np.sin(2 * np.pi * (150 * x + 9 * np.sin(2 * np.pi * 9 * x) * np.exp(-3 * x) / 9)) * np.exp(-x * 5), fall + .36, .34); bell(fall + .3, 79, .04, .5)
typing(w(7, 5), 20, 20 / max(.3, w(7, 10) - w(7, 5)), .07); buzz(w(7, 10) + .02, .15); thud(w(7, 10) + .02, .3); pop(w(7, 10) + .24, .14)
sh = w(8, 3); tick(sh, .3); tick(sh + .07, .26); add(sfx, noise(.12, 800, 6000) * np.exp(-T(.12) * 40), sh, .16); whoosh(sh + .2, .12, .4)
for x in (w(9, 0), w(9, 3)): add(sfx, glide(420, 980, .13, .6) * np.sin(np.pi * T(.13) / .13), x, .13)
[bell(w(9, 4) + .15 + i * .09, 76 + [0, 3, 7, 12, 15, 19][i], .03, .6) for i in range(6)]
pop(w(10, 2) - .1, .16, 600); typing(w(10, 2), 18, 30); pop(w(11, 0) - .05, .14, 380); typing(w(11, 0) + .06, 21, 26); pop(w(12, 0), .16, 620); typing(w(12, 0) + .1, 11, 26); bell(w(12, 0) + .25, 81, .05, .7)
g0 = w(12, 2); [thud(g0 + .05 + i * .33, .13, 120) for i in range(6)]; pop(w(12, 4), .14)
pop(w(13, 1)); [add(sfx, noise(.09, 500, 2600) * np.exp(-T(.09) * 40), w(13, 1) + .1 + i * .19, .10, .3) for i in range(7)]; tp = w(13, 7); [bell(tp + i * .055, m, .075, 1.6) for i, m in enumerate((81, 85, 88, 93))]; pop(tp + .05, .13, 700)
x = T(S[11] - S[10]); add(sfx, np.sin(2 * np.pi * 220 * x + 4 * np.sin(2 * np.pi * 1.1 * x)) * np.sin(np.pi * x / x[-1]), S[10], .03); pop(w(14, 5), .13); buzz(w(14, 6) + .28, .13); thud(w(14, 6) + .28, .3)
d = w(15, 0) - .1; x = T(.6); add(sfx, np.sin(2 * np.pi * np.cumsum(170 + 60 * np.sin(2 * np.pi * 3 * x)) / SR) * noise(.6, 200, 1500) * np.sin(np.pi * x / .6), d, .10); [bell(d + .12 + i * .07, m, .035, 1.8) for i, m in enumerate((72, 76, 79, 84, 88))]; [thud(w(15, 2) - .25 + i * .34, .10, 130) for i in range(5)]
x = T(.8); add(sfx, noise(.8, 1500, 9000) * (x / .8) ** 3, S[12] - .8, .13); thud(S[12], .5, 80); [bell(S[12] + .05 + i * .03, m, .05, 2.2) for i, m in enumerate((72, 79, 84))]
pop(w(16, 1) + .12, .2, 460); [pop(w(16, 4) + i * .16, .11, 520 + 70 * i) for i in range(4)]; [bell(w(16, 8) + i * .06, m, .045, 2) for i, m in enumerate((84, 88, 91, 96))]
# ---- balance
# more weight on the big moments
[thud(x_, .55, 70) for x_ in (S[1], S[4], S[9])]; g = np.ones(N); seg = lambda a, b, v: np.interp(t, [a - .06, a, b, b + .25], [1, v, v, 1]); g *= seg(c + .02, S[1] - .08, .05) * seg(fall, fall + .62, .15) * seg(tp - .28, tp - .02, .2) * seg(w(14, 6) + .28, S[11] - .1, .3); g *= np.clip((F.DUR - t) / 1.0, 0, 1)
vw = wave.open(os.path.join(F.HERE, "voice.wav")); v = np.frombuffer(vw.readframes(-1), np.int16) / 32768; v = np.interp(np.arange(int(len(v) * 2)) / 2, np.arange(len(v)), v); V = np.zeros(N); V[:min(N, len(v))] = v[:N]; V = flt(V, 75, 11500); V = V + .22 * flt(V, 2200, 6500); V = np.tanh(V * 1.5) / 1.35
e = np.zeros(N)
for ln in F.LN: e[int(ln["start"] * SR):int((ln["end"] + .08) * SR)] = 1
e = np.convolve(np.pad(e, 3000), np.ones(6000) / 6000, "same")[3000:-3000]; duck = 1 - .78 * e; sd = 1 - .64 * e
bed = (mus * g[:, None] * duck[:, None]) * .62 + sfx * sd[:, None] * .95; x = bed + V[:, None] * .95
r = lambda a: 20 * np.log10(np.sqrt(np.mean(a[e > .9] ** 2)) + 1e-9); sb = lambda a: flt(a.mean(1), 250, 4500)[:, None]; print("voice over bed while speaking, speech band: %.1f dB, all: %.1f dB" % (r(sb(np.stack([V * .95] * 2, 1))) - r(sb(bed)), r(np.stack([V * .95] * 2, 1)) - r(bed)))
nb = sfx * sd[:, None] * .95 + V[:, None] * .95; k_ = .9 / np.abs(x).max(); x = x * k_; nb = nb * k_; out = sys.argv[1]
with wave.open(out.replace(".wav", "_nobed.wav"), "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(nb, -1, 1) * 32767).astype(np.int16).tobytes())   # for an Instagram song
with wave.open(out, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes())
