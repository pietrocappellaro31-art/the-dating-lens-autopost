"""Sound for Law 32, all placed on the film's own word times. The bed, the foley kit and the mix are films/engine/lens_audio.py."""
from lens_audio import *
bed(drop=S[1], key=-2, bpm=92)                            # a step down from Law 31; the beat lands on the cut into the essay
cuts()
typing(.25, int((F.T_ES - .3) * 14), 14, .06)                                               # he types, and types
es = F.T_ES; add(sfx, noise(1.2, 300, 5000) * np.exp(-T(1.2) * 2.2), es, .16); whoosh(es + .1, .3, .7); pop(es + .02, .2, 380); [tick(es + .05 + i * .06, .08) for i in range(14)]
x = T(e(1) - w(1, 0)); add(sfx, np.sin(2 * np.pi * (70 + 30 * x / x[-1]) * x) * .5 * np.minimum(1, x / .3), w(1, 0), .05)   # the taxi pulls away
pop(w(1, 7), .14, 620)
for k, x_ in enumerate((w(2, 1), w(2, 3), w(2, 5))): pop(x_ - .05, .16, 480 + 120 * k); thud(x_, .22, 120 - 15 * k)
[add(sfx, noise(.12, 1500, 7000) * np.exp(-T(.12) * 30), w(2, 3) + i * .25, .08) for i in range(2)]; [bell(w(2, 5) + .1 + i * .08, m, .03, .7) for i, m in enumerate((79, 76, 72))]
for i in range(int((S[3] - S[2]) * 6)): buzz(S[2] + .1 + i / 6, .05)                         # her phone in the taxi
for i in range(7): pop(S[2] + .1 + i * .3, .07, 560 + 40 * i)
pop(w(3, 3), .16, 300); thud(w(3, 3), .25)
whoosh(w(4, 1), .12, .6); bell(w(4, 2) + .05, 84, .06, 1.2); [buzz(w(4, 3) + .2 + abs(i - 2) * .06, .05) for i in range(5) if i != 2]
for i in range(6): bell(w(5, 2) + i * .2, [72, 72, 74, 72, 77, 76][i], .045, .5)          # the waiter's song (wrong table)
pop(w(5, 6), .16, 300); thud(w(5, 6) + .02, .3, 90)
whoosh(w(6, 4) - .1, .14, .5); tick(w(6, 4) + .35, .2)
for x_ in (w(7, 0), w(7, 2)): add(sfx, glide(420, 980, .13, .6) * np.sin(np.pi * T(.13) / .13), x_, .13)
typing(w(7, 0) - .4, 9, 26); pop(w(7, 6), .14, 560)
for i in range(3): add(sfx, noise(.14, 900, 5000) * np.exp(-T(.14) * 22), w(8, 1) + i * (w(9, 2) - w(8, 1)) / 3, .12)   # pages flip
x = T(.45); add(sfx, noise(.45, 2000, 8000) * .6 * np.sin(np.pi * x / .45), w(9, 2), .05); bell(w(9, 2) + .4, 81, .05, .8)
for x_ in (w(9, 0), w(9, 3)): add(sfx, glide(420, 980, .13, .6) * np.sin(np.pi * T(.13) / .13), x_, .12)
buzz(w(9, 4) + .05, .12); thud(w(9, 4) + .05, .25)
x = T(1.0); add(sfx, np.sign(np.sin(2 * np.pi * 9 * x)) * noise(1.0, 600, 2500) * .5, S[7] + .2, .03)   # the decoder grinds
buzz(w(10, 4) + .05, .13); thud(w(10, 4) + .05, .3)
pop(w(11, 2), .16, 640); pop(w(11, 2) + .45, .14, 700); [bell(w(11, 2) + .2 + i * .1, 76 + [0, 4, 7, 12, 16, 19, 24][i], .03, .6) for i in range(7)]
pop(w(12, 2), .15, 500); [bell(w(12, 5) + i * .18, [72, 72, 74, 72, 77, 76][i], .05, .5) for i in range(6)]
tp = w(12, 7); [bell(tp + i * .055, m, .075, 1.6) for i, m in enumerate((81, 85, 88, 93))]; pop(tp + .05, .13, 700)
[add(sfx, noise(.06, 1200, 6000) * np.exp(-T(.06) * 50), S[9] + .1 + i * .07, .06) for i in range(18)]; pop(w(13, 2), .14); buzz(w(13, 4) + .05, .13); thud(w(13, 4) + .05, .3)
x = T(.8); add(sfx, noise(.8, 400, 3000) * np.sin(np.pi * x / .8), S[10] + .05, .05); [bell(w(14, 4) + .1 + i * .07, m, .035, 1.8) for i, m in enumerate((72, 76, 79, 84, 88))]
x = T(.8); add(sfx, noise(.8, 1500, 9000) * (x / .8) ** 3, S[11] - .8, .13); thud(S[11], .5, 80); [bell(S[11] + .05 + i * .03, m, .05, 2.2) for i, m in enumerate((72, 79, 84))]
pop(w(15, 1) + .12, .2, 460); [pop(w(15, 4) + i * .16, .11, 520 + 70 * i) for i in range(4)]; [bell(w(15, 8) + i * .06, m, .045, 2) for i, m in enumerate((84, 88, 91, 96))]
# ---- balance: weight on the big moments, and the bed drops out under them
[thud(x_, .55, 70) for x_ in (S[1], S[4], S[8])]
finish(dips=[(es + .02, es + .5, .25), (w(5, 6), w(5, 6) + .5, .2), (tp - .28, tp - .02, .2), (w(13, 4) + .05, S[10] - .1, .3)])
