"""Sound for Law 35, all placed on the film's own word times. The bed, the foley kit and the mix are films/engine/lens_audio.py."""
from lens_audio import *
bed(drop=S[1], key=-1, bpm=100)                           # brighter and quicker than Law 34; the beat lands on the cut into the dinner
cuts()
for i in range(7): tick(.3 + i * .32, .05)                                                                        # footsteps to the stand
h4 = F.T_4H; pop(h4, .16, 700); bell(h4 + .05, 76, .05, .8); thud(h4 + .1, .3, 110)
for i in range(3): pop(w(2, 0) + i * .22, .14, 500 + 80 * i); tick(w(2, 0) + i * .22 + .03, .07)                  # plates land
for i in range(6): add(sfx, glide(4200, 4600, .06) * np.exp(-T(.06) * 30), w(2, 2) + .1 + i * .3, .03)             # the cricket
x = T(.9); add(sfx, noise(.9, 1500, 7000) * np.exp(-x * 3), w(2, 4), .08); thud(w(2, 4) + .9, .2, 160)             # the bill unrolls
for i in range(int((e(3) - S[2]) * 6)): tick(S[2] + i / 6, .06)                                                  # the clock, spinning
add(sfx, glide(220, 90, .6) * np.exp(-T(.6) * 3), w(3, 5), .07); pop(w(3, 5) + .1, .12, 320)
bell(w(4, 2) - .05, 84, .05, .9); pop(w(4, 2) + .35, .16, 560); pop(w(4, 2) + .8, .16, 700)                      # the pins
[bell(w(5, 3) + i * .05, m, .03, .6) for i, m in enumerate((88, 91))]                                              # glasses clink
typing(w(6, 1) - .05, 24, 22, .04); add(sfx, noise(.5, 300, 2000) * np.exp(-T(.5) * 5), w(6, 4), .05)
for i in range(int((e(7) - S[6]) * 3.3)): tick(S[6] + .1 + i / 3.3, .05)                                           # walking
x = T(.3); add(sfx, np.sign(np.sin(2 * np.pi * 60 * x)) * .3 * np.exp(-x * 3), w(7, 2) - .05, .05); bell(w(7, 2), 71, .05, .8)   # neon hums on
tk = S[7] + .45; add(sfx, noise(.05, 800, 5000) * np.exp(-T(.05) * 50), tk, .15); thud(w(8, 1) - .05, .3, 240); pop(w(8, 1), .14, 900)   # putt, bonk
[bell(w(8, 1) + .1 + i * .1, 96 - 3 * i, .03, .4) for i in range(4)]
typing(S[8] + .35, 18, 24, .035); [pop(w(9, 3) + .1 + i * .12, .07, 760 + 50 * i) for i in range(6)]
for i in range(3): add(sfx, noise(.08, 2000, 9000) * np.exp(-T(.08) * 40), S[9] + .2 + i * (w(10, 4) - S[9] - .2) / 3, .12); pop(S[9] + .25 + i * (w(10, 4) - S[9] - .2) / 3, .1, 600 + 90 * i)   # camera shutter
bell(w(11, 4) - .1, 86, .05, .6); bell(w(11, 4) + .05, 86, .05, .6); pop(w(11, 4) + .6, .14, 560); [bell(w(11, 4) + .1 + i * .07, m, .035, 1.4) for i, m in enumerate((72, 76, 79, 84))]
for i in range(int((e(12) - S[11]) * 2.5)): thud(S[11] + .2 + i / 2.5, .12, 140)                                  # the tied couple, stomping
bell(w(12, 4), 79, .05, 1.2)
buzz(w(13, 5) + .4, .1); [pop(w(14, 0) + .2 + i * .08, .05, 700 + 30 * i) for i in range(12)]; [bell(w(14, 4) + i * .07, m, .04, 1.8) for i, m in enumerate((72, 76, 79, 84, 88))]
x = T(.8); add(sfx, noise(.8, 1500, 9000) * (x / .8) ** 3, S[13] - .8, .13); thud(S[13], .5, 80); [bell(S[13] + .05 + i * .03, m, .05, 2.2) for i, m in enumerate((72, 79, 84))]
pop(w(15, 1) + .12, .2, 460); [pop(w(15, 4) + i * .16, .11, 520 + 70 * i) for i in range(4)]; [bell(w(15, 8) + i * .06, m, .045, 2) for i, m in enumerate((84, 88, 91, 96))]
# ---- balance: weight on the big moments, and the bed drops out under them
[thud(x_, .55, 70) for x_ in (S[1], S[3], S[7])]
finish(dips=[(w(2, 2), w(2, 4), .3), (w(3, 5), w(3, 5) + .6, .25), (w(8, 1) - .05, w(8, 1) + .5, .3), (w(11, 4) - .1, w(11, 4) + .5, .3)])
