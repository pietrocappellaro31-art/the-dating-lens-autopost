"""Sound for Law 36, all placed on the film's own word times. The bed, the foley kit and the mix are films/engine/lens_audio.py."""
from lens_audio import *
bed(drop=S[1], key=1, bpm=96)                             # the first major-leaning key of the LENS films; the beat lands on the cut into the defence
cuts()
for i in range(int(F.T_NB * 3)): tick(.2 + i / 3, .04)                                                              # the big wheel rolling in
[bell(F.T_NB - .35 + i * .14, 91, .05, .5) for i in range(2)]                                                      # ding ding
gr = F.T_GR; add(sfx, glide(520, 180, .5) * np.exp(-T(.5) * 4), gr + .05, .06); pop(gr + .1, .16, 420)            # the wobble
pop(S[1] + .2, .16, 480); thud(S[1] + .25, .25, 160)                                                               # the briefcase lands
thud(w(1, 7) + .12, .3, 120); [pop(w(1, 7) + .12 + i * .11, .1, 360 - 40 * i) for i in range(2)]                 # the cross
for k_ in (w(2, 1), w(2, 5), w(2, 10)): add(sfx, noise(.25, 1500, 6000) * np.exp(-T(.25) * 9), k_ - .05, .05); pop(k_ + .05, .14, 620)   # the marker, each argument
for i in range(3): tick(S[3] + .15 + i * (w(3, 2) - S[3]) / 3, .08); pop(S[3] + .2 + i * (w(3, 2) - S[3]) / 3, .06, 300)   # projector clicks
add(sfx, glide(160, 120, 1.2) * np.exp(-T(1.2) * 2) * .5, S[3] + .4, .04)                                           # a snore
thud(w(3, 4) + .35, .35, 90); [bell(w(3, 4) + .38 + i * .06, m, .03, .4) for i, m in enumerate((84, 79))]       # the bike slumps
bell(w(4, 1), 84, .06, .8); [pop(w(4, 5) + i * .07, .1, 500 + 110 * i) for i in range(4)]; bell(w(4, 5) + .05, 91, .05, 1.2)   # the check, it grows
typing(w(5, 2) - .05, 13, 24, .04); bell(w(5, 3) + .3, 79, .04, .6)
for i in range(3): bell(w(6, 2) + i * .3, 86 + 3 * i, .05, .8); pop(w(6, 2) + i * .3 + .02, .12, 700 + 60 * i)      # the medals
pop(w(6, 6) + .12, .14, 560); add(sfx, noise(.5, 600, 3000) * np.exp(-T(.5) * 4), w(6, 6) + .15, .04)              # the flag
whoosh(w(7, 4) + .2, .2, .6); pop(w(7, 4) + .55, .14, 760)                                                         # the toss, caught
typing(w(8, 0) - .05, 30, 26, .035); thud(w(8, 7) + .05, .3, 140); pop(w(8, 7) + .1, .16, 380)                     # the helmet, on
for i in range(8): pop(w(9, 1) + .05 + i * .11, .06, 900 + 40 * (i % 3))                                          # her laugh, in pops
typing(w(10, 0) - .05, 15, 22, .035); bell(w(10, 2) + .05, 96, .06, 1.2)                                           # the monocle, ting
for i in range(int((e(11) - S[10]) * 3.2)): tick(S[10] + .1 + i / 3.2, .045)                                       # walking beside the bike
[bell(w(11, 2) + .05 + i * .07, m, .035, 1.4) for i, m in enumerate((74, 78, 81, 86))]
thud(w(12, 3) + .4, .3, 110); buzz(w(12, 3) + .42, .06)
[bell(w(13, 3) + i * .06, m, .04, 1.4) for i, m in enumerate((81, 86, 90))]
thud(w(14, 3) - .05, .28, 120); pop(w(14, 4), .16, 520); [pop(w(14, 8) - .1 + i * .09, .1, 600 + 80 * i) for i in range(5)]; [bell(w(14, 8) + i * .06, m, .045, 2) for i, m in enumerate((86, 90, 93, 98))]
x = T(.8); add(sfx, noise(.8, 1500, 9000) * (x / .8) ** 3, S[13] - .8, .13); thud(S[13], .5, 80); [bell(S[13] + .05 + i * .03, m, .05, 2.2) for i, m in enumerate((74, 81, 86))]
pop(w(15, 1) + .12, .2, 460); [pop(w(15, 4) + i * .16, .11, 520 + 70 * i) for i in range(4)]; [bell(w(15, 8) + i * .06, m, .045, 2) for i, m in enumerate((86, 90, 93, 98))]
# ---- balance: weight on the big moments, and the bed drops out under them
[thud(x_, .55, 70) for x_ in (S[1], S[4], S[9])]
finish(dips=[(F.T_GR, F.T_GR + .5, .3), (w(3, 4), w(3, 4) + .6, .25), (w(6, 6), w(6, 6) + .5, .3), (w(10, 2) - .1, w(10, 2) + .5, .3)])
