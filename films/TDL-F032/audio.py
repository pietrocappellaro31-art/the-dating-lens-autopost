"""Sound for Law 31, all placed on the film's own word times. The bed, the foley kit and the mix are films/engine/lens_audio.py."""
from lens_audio import *
bed(drop=S[1])                                            # the beat lands exactly on the cut after "chase her"
cuts()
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
# ---- balance: more weight on the big moments, and the bed drops out under them
[thud(x_, .55, 70) for x_ in (S[1], S[4], S[9])]
finish(dips=[(c + .02, S[1] - .08, .05), (fall, fall + .62, .15), (tp - .28, tp - .02, .2), (w(14, 6) + .28, S[11] - .1, .3)])
