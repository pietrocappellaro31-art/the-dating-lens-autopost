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
# ---- music: a sly minor groove, 96 bpm; it opens into the relative major when the door opens
B = 60 / 96; bar = 4 * B; chords = [(45, [57, 60, 64, 67]), (41, [57, 60, 65, 69]), (38, [57, 62, 65, 69]), (40, [56, 59, 64, 68])]; major = [(41, [57, 60, 65, 69]), (43, [59, 62, 67, 71]), (48, [60, 64, 67, 72]), (48, [60, 64, 67, 71])]
kick = glide(120, 42, .28, .35) * np.exp(-T(.28) * 14); snap = noise(.12, 1100, 5200) * np.exp(-T(.12) * 42); hat = noise(.05, 6500, 14000) * np.exp(-T(.05) * 90)
k = 0
while k * bar < F.DUR:
    b0 = k * bar; root, ch = (major if b0 >= S[11] - .4 else chords)[k % 4]; full = b0 > S[2] - bar / 2
    for q in (0, 1.5, 2.5): x = T(.42); add(mus, (np.sin(2 * np.pi * hz(root) * x) + .35 * np.sin(4 * np.pi * hz(root) * x) + .12 * np.sin(6 * np.pi * hz(root) * x)) * np.exp(-x * 5) * np.minimum(1, x / .006), b0 + q * B, .30)
    for j, n in enumerate([0, 2, 1, 3, 2, 1, 3, 2]): add(mus, pluck(ch[n] + (12 if j in (3, 6) else 0)), b0 + j * B / 2, .085 if j % 2 else .11, .45 * (-1) ** j)
    for j in range(4): add(mus, kick, b0 + j * B, .42 if j % 2 == 0 else (.28 if full else 0))
    for j in (1, 3): add(mus, snap, b0 + j * B, .13, .1)
    if full:
        for j in range(8): add(mus, hat, b0 + (j + (.12 if j % 2 else 0)) * B / 2, .028 if j % 2 else .045, .3)
    x = T(bar + .4); pad = sum(np.sin(2 * np.pi * hz(n) * x + .5 * np.sin(2 * np.pi * .2 * x + n)) for n in ch) * np.minimum(1, x / .5) * np.minimum(1, (bar + .4 - x) / .4); add(mus, pad, b0, .016, -.3); add(mus, np.roll(pad, 700), b0, .016, .3); k += 1
# ---- foley
def whoosh(at, g=.22, d=.5, up=True): x = T(d); e = np.sin(np.pi * np.clip(x / d, 0, 1)) ** 2.2; add(sfx, (noise(d, 250, 1500) * (1 - x / d) + noise(d, 1200, 6000) * (x / d)) * e, at - d * .5, g, 0)
def pop(at, g=.16, f=520): add(sfx, glide(f, f * 1.9, .07) * np.exp(-T(.07) * 38), at, g)
def tick(at, g=.05): add(sfx, noise(.018, 2200, 9000) * np.exp(-T(.018) * 190), at, g, rng.uniform(-.2, .2))
def typing(at, n, cps, g=.05): [tick(at + i / cps + rng.uniform(0, .01), g) for i in range(n)]
def bell(at, m, g=.09, d=1.2): x = T(d); add(sfx, sum(np.sin(2 * np.pi * hz(m) * r * x) * np.exp(-x * (3.5 + 3 * r)) / r for r in (1, 2.76, 5.4)), at, g)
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
g = np.ones(N); seg = lambda a, b, v: np.interp(t, [a - .06, a, b, b + .25], [1, v, v, 1]); g *= seg(c + .02, S[1] - .05, .12) * seg(fall, fall + .62, .15) * seg(tp - .28, tp - .02, .2) * seg(w(14, 6) + .28, S[11] - .1, .3); g *= np.clip((F.DUR - t) / 1.0, 0, 1)
vw = wave.open(os.path.join(F.HERE, "voice.wav")); v = np.frombuffer(vw.readframes(-1), np.int16) / 32768; v = np.interp(np.arange(int(len(v) * 2)) / 2, np.arange(len(v)), v); V = np.zeros(N); V[:min(N, len(v))] = v[:N]; V = flt(V, 75, 11500); V = V + .22 * flt(V, 2200, 6500); V = np.tanh(V * 1.5) / 1.35
e = np.zeros(N)
for ln in F.LN: e[int(ln["start"] * SR):int((ln["end"] + .08) * SR)] = 1
e = np.convolve(np.pad(e, 3000), np.ones(6000) / 6000, "same")[3000:-3000]; duck = 1 - .74 * e; sd = 1 - .64 * e
bed = (mus * g[:, None] * duck[:, None]) * .74 + sfx * sd[:, None] * .95; x = bed + V[:, None] * .95
r = lambda a: 20 * np.log10(np.sqrt(np.mean(a[e > .9] ** 2)) + 1e-9); print("voice over bed while speaking: %.1f dB" % (r(np.stack([V * .95] * 2, 1)) - r(bed)))
x = x / np.abs(x).max() * .9; out = sys.argv[1]
with wave.open(out, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype(np.int16).tobytes())
