"""Sound for Law 33, all placed on the film's own word times. The bed, the foley kit and the mix are films/engine/lens_audio.py."""
from lens_audio import *
bed(drop=S[1], key=3, bpm=86)                             # a step up and slower than Law 32; the beat lands on the cut into the band
cuts()
gi = F.T_GI
for i in range(int(gi * 3.5)): add(sfx, noise(.09, 120, 900) * np.exp(-T(.09) * 20), .2 + i / 3.5, .08)          # the box's wheels, rolling
for i in range(6): pop(w(0, 5) + i * .14, .06, 700 + 60 * i)                                                     # hearts as I think of her
thud(gi + .02, .6, 80); add(sfx, noise(.5, 200, 3000) * np.exp(-T(.5) * 9), gi + .02, .22); [tick(gi + .05 + i * .05, .07) for i in range(10)]; pop(w(1, 5) + .4, .12, 420)
pop(w(2, 1), .15, 400); [thud(w(2, 1) + .1 + i * .35, .22, 70) for i in range(3)]                # the band strikes up
for i in range(8): bell(w(2, 1) + .15 + i * .2, [60, 64, 67, 72, 67, 64, 60, 55][i], .05, .5)
x = T(2.0); add(sfx, np.sin(2 * np.pi * (140 + 12 * np.sin(2 * np.pi * 9 * x)) * x) * noise(2.0, 300, 2000) * .5 * np.sin(np.pi * x / 2), w(2, 3) - .3, .07)   # the plane
for i in range(14): pop(w(2, 4) - .05 + i * .08, .07, 500 + 30 * (i % 5))                                       # roses, landing
pop(w(3, 1), .16, 520); add(sfx, noise(.35, 800, 6000) * np.exp(-T(.35) * 6), F.T_TWO + .02, .14); thud(F.T_TWO + .35, .4, 90)   # the banner lands on me
add(sfx, glide(500, 180, .5) * np.exp(-T(.5) * 4), F.T_TWO + .4, .06)
pop(w(4, 2), .16, 900); bell(w(4, 2) + .05, 88, .05, .8)
for i in range(1, 7): pop(w(4, 4) + i * .12, .12, 520 + 60 * i); tick(w(4, 4) + i * .12 + .02, .06)
bell(w(5, 1), 84, .04, .8); pop(w(5, 3) - .1, .14, 600)
x = T(1.0); add(sfx, noise(1.0, 2000, 9000) * np.sin(np.pi * x) * .6, w(5, 3) + .1, .05)                        # the steam wand
typing(w(6, 0) + .12, 30, 24, .04); [bell(w(6, 5) + .1 + i * .08, m, .04, 1.4) for i, m in enumerate((76, 80, 83, 88))]
typing(w(7, 1) + .1, 22, 28, .035); pop(w(7, 4) - .1, .14, 500); add(sfx, noise(.45, 1500, 7000) * np.exp(-T(.45) * 5), w(7, 6), .06); tick(w(7, 6) + .4, .12)
bell(w(8, 0), 86, .05, .6); bell(w(8, 0) + .15, 86, .05, .6); pop(w(8, 3), .15, 560)
for x_ in (w(9, 0), w(9, 3)): add(sfx, glide(420, 980, .13, .6) * np.sin(np.pi * T(.13) / .13), x_, .13)
buzz(w(9, 0) + .2, .1); [bell(w(9, 7) + .1 + i * .07, m, .035, 1.4) for i, m in enumerate((72, 76, 79, 84))]
pop(w(10, 1), .14, 460); add(sfx, glide(420, 980, .13, .6) * np.sin(np.pi * T(.13) / .13), w(11, 0), .13)
rp = w(11, 3) + .35; buzz(rp, .14); thud(rp, .3)
[add(sfx, noise(.05, 900, 6000) * np.exp(-T(.05) * 60), rp + .05 + i * .045 + rng.uniform(0, .03), .07, rng.uniform(-.6, .6)) for i in range(40)]   # applause
buzz(rp + .5, .12); pop(rp + .5, .12, 640)
typing(w(12, 4) - .05, 26, 30, .035); pop(w(12, 5) + .1, .16, 380); thud(w(12, 5) + .62, .25, 140)               # the croissant drops
[pop(w(12, 5) + .2 + i * .12, .07, 760 + 50 * i) for i in range(6)]
x = T(.3); add(sfx, np.sign(np.sin(2 * np.pi * 60 * x)) * .3 * np.exp(-x * 3), w(13, 4) - .05, .05); bell(w(13, 4), 67, .06, .8)   # the neon hums on
[add(sfx, noise(.03, 3000, 9000), w(13, 6) + .1 + i * .07, .06) for i in range(5)]
x = T(.8); add(sfx, noise(.8, 400, 3000) * np.sin(np.pi * x / .8), S[9] + .05, .05)
[pop(S[9] + .15 + i * .18, .09, 600 + 80 * i) for i in range(4)]; [bell(w(14, 4) + .05 + i * .07, m, .04, 1.8) for i, m in enumerate((72, 76, 79, 84, 88))]
x = T(.8); add(sfx, noise(.8, 1500, 9000) * (x / .8) ** 3, S[10] - .8, .13); thud(S[10], .5, 80); [bell(S[10] + .05 + i * .03, m, .05, 2.2) for i, m in enumerate((72, 79, 84))]
pop(w(15, 1) + .12, .2, 460); [pop(w(15, 4) + i * .16, .11, 520 + 70 * i) for i in range(4)]; [bell(w(15, 8) + i * .06, m, .045, 2) for i, m in enumerate((84, 88, 91, 96))]
# ---- balance: weight on the big moments, and the bed drops out under them
[thud(x_, .55, 70) for x_ in (S[1], S[3], S[8])]
finish(dips=[(gi + .02, gi + .5, .25), (F.T_TWO + .02, F.T_TWO + .6, .2), (rp - .05, rp + .5, .3), (w(13, 6) + .1, S[9] - .1, .3)])
