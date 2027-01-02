"""Sound for Law 38, all placed on the film's own word times. The bed, the foley kit and the mix are films/engine/lens_audio.py."""
from lens_audio import *
bed(drop=S[1], key=2, bpm=94)                             # a step above Law 36, quicker than Law 37; the beat lands on the cut into the hedge
cuts()
pop(.2, .12, 520); [tick(w(0, 2) + i * .09, .04) for i in range(6)]; bell(w(0, 5), 84, .05, .9)                    # her message, my thumbs, the idea
add(sfx, noise(.6, 400, 2500) * np.exp(-T(.6) * 5), S[1] + .2, .08); bell(w(1, 4), 86, .05, .8)                   # the hedge rustles; a yes
thud(w(1, 7) + .12, .3, 120); [pop(w(1, 7) + .12 + i * .11, .1, 360 - 40 * i) for i in range(2)]                  # the cross
typing(w(2, 0) - .05, 16, 24, .04); pop(w(2, 2), .14, 560); typing(w(2, 3) - .05, 11, 24, .04); pop(w(2, 5), .14, 620)   # the hedged text
[pop(w(3, 1) + i * .25, .14, 640 + 60 * i) for i in range(3)]; [pop(w(3, 6) + i * .06, .06, 900 + 30 * (i % 4)) for i in range(14)]   # three more; they spill
thud(S[4] + .2, .25, 150); [pop(w(4, 5) + .1 + i * .2, .12, 1300 + 100 * (i % 2)) for i in range(4)]             # the helmet; bubble wrap pops
bell(w(5, 1), 86, .06, 1); [pop(w(5, 6) + i * .04, .09, 1200 + 90 * i) for i in range(8)]; thud(w(5, 6) + .05, .4, 90)   # out of the wrap
pop(w(6, 2), .12, 520); pop(w(6, 4), .16, 480); bell(w(6, 4) + .05, 91, .04, 1)                                    # ramen
pop(w(7, 2), .12, 520); pop(w(7, 4), .16, 460); [tick(w(7, 4) + .2 + i * .05, .05) for i in range(12)]; bell(w(7, 5) + .05, 88, .06, 1.2)   # calendar, the clock spins to eight
[tick(w(8, 2) + i * .12, .08) for i in range(5)]; thud(w(8, 5) + .25, .4, 110); pop(w(8, 5) + .28, .14, 380)       # delete, delete; the full stop lands
typing(w(9, 0) - .05, 15, 24, .04); typing(w(9, 3) - .05, 18, 24, .04); typing(w(9, 6) - .05, 20, 24, .04); whoosh(e(9), .2, .4)   # the plain text, sent
[tick(S[10] + .2 + i * .25, .04) for i in range(int((w(10, 4) - S[10]) * 4))]; pop(w(10, 5) - .25, .16, 700); [bell(w(10, 5) + i * .07, m, .035, 1.4) for i, m in enumerate((74, 78, 81, 86))]
bell(w(11, 4), 86, .05, 1); [pop(w(11, 5) + i * .15, .08, 1200) for i in range(3)]; buzz(w(11, 8), .06)
add(sfx, noise(.18, 2000, 8000) * np.exp(-T(.18) * 20), w(12, 0) + .1, .12); pop(w(12, 0) + .12, .16, 420)        # snip
pop(w(12, 6), .16, 520); [pop(w(12, 6) - .1 + i * .09, .1, 600 + 80 * i) for i in range(5)]; [bell(w(12, 6) + i * .06, m, .045, 2) for i, m in enumerate((86, 90, 93, 98))]
x = T(.8); add(sfx, noise(.8, 1500, 9000) * (x / .8) ** 3, S[13] - .8, .13); thud(S[13], .5, 80); [bell(S[13] + .05 + i * .03, m, .05, 2.2) for i, m in enumerate((74, 81, 86))]
pop(w(13, 1) + .12, .2, 460); [pop(w(13, 4) + i * .16, .11, 520 + 70 * i) for i in range(4)]; [bell(w(13, 8) + i * .06, m, .045, 2) for i, m in enumerate((86, 90, 93, 98))]
# ---- balance: weight on the big moments, and the bed drops out under them
[thud(x_, .55, 70) for x_ in (S[1], S[5], S[10])]
finish(dips=[(w(1, 7), w(1, 7) + .5, .3), (w(3, 6), w(3, 6) + .6, .3), (w(8, 5), w(8, 5) + .6, .3), (w(10, 5) - .1, w(10, 5) + .5, .3)])
