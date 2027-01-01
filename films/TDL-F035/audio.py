"""Sound for Law 34, all placed on the film's own word times. The bed, the foley kit and the mix are films/engine/lens_audio.py."""
from lens_audio import *
bed(drop=S[1], key=-3, bpm=92)                            # between Laws 32 and 33, lower under the voice; the beat lands on the cut into the word storm
cuts()
for i in range(8): tick(.3 + i * .32, .05)                                                                        # my footsteps to the bar
db = F.T_DB; pop(db, .16, 900); add(sfx, glide(300, 1400, .35) * np.exp(-T(.35) * 4), db, .06)                   # fast-forward
for i in range(int((e(2) - S[1]) * 14)): tick(S[1] + .05 + i / 14, .04)                                          # words, rattling out of me
for i in range(9): pop(w(2, 0) + i * .07, .06, 700 + 40 * i)
for i in range(2): bell(w(2, 2) + i * .12, 72 + 4 * i, .04, .5)
add(sfx, noise(.6, 300, 2500) * np.exp(-T(.6) * 5), w(2, 4) + .3, .12); thud(w(2, 4) + .3, .3, 90)                 # I run out of air
[pop(w(3, 2) + i * .05, .05, 400 + 20 * i) for i in range(12)]; pop(w(3, 5), .14, 880)                           # the pile grows; one word reaches her
typing(w(4, 2) - .05, 12, 26, .04); buzz(w(4, 2) + .3, .08)
add(sfx, glide(1400, 300, .5) * np.exp(-T(.5) * 3), w(5, 2) - .1, .08); thud(w(5, 2) + .3, .45, 80); [tick(w(5, 2) + i * .04, .06) for i in range(8)]   # the knob turns down
pop(w(6, 0), .12, 600); pop(w(6, 3) + .1, .18, 480); bell(w(6, 3) + .3, 84, .05, .9)
x = T(.4); add(sfx, glide(500, 120, .4) * np.exp(-x * 3), w(7, 1), .08)                                            # the pause falls
[tick(w(7, 1) + i * .25, .07) for i in range(int((w(7, 4) - w(7, 1)) / .25))]; bell(w(7, 4), 79, .05, .8)
[pop(w(8, 0) + .2 + i * .09, .05, 800 + 40 * i) for i in range(12)]
add(sfx, noise(1.2, 200, 1400) * np.sin(np.pi * T(1.2) / 1.2), w(9, 0), .07)                                       # a slow breath in
t0 = S[7]
for i in range(int((e(11) - t0) / (1 / 1.1))): tick(t0 + .3 + i / 1.1, .09)                                       # the metronome
typing(w(10, 0), 28, 16, .035); bell(w(11, 1), 84, .06, 1.2); [bell(w(11, 1) + .1 + i * .07, m, .04, 1.4) for i, m in enumerate((76, 80, 83, 88))]
pop(w(12, 1), .14, 420); typing(w(13, 0), 16, 24, .035); [bell(w(13, 2) + .05 + i * .07, m, .04, 1.6) for i, m in enumerate((72, 76, 79, 84))]
pop(w(14, 1), .14, 520); buzz(w(14, 5) + .1, .1); bell(w(14, 5) + .15, 88, .05, 1.2)
for i in range(int((w(16, 0) - w(15, 0)) * 6.4)): tick(w(15, 0) + i / 6.4, .06)                                 # the metronome, rushed
for i in range(4): tick(w(16, 0) + .1 + i, .09)                                                                  # and slow
bell(w(16, 0) + .1, 79, .06, 1.6); thud(w(16, 0) + .1, .4, 80)
x = T(.8); add(sfx, noise(.8, 1500, 9000) * (x / .8) ** 3, S[11] - .8, .13); thud(S[11], .5, 80); [bell(S[11] + .05 + i * .03, m, .05, 2.2) for i, m in enumerate((72, 79, 84))]
pop(w(17, 1) + .12, .2, 460); [pop(w(17, 4) + i * .16, .11, 520 + 70 * i) for i in range(4)]; [bell(w(17, 8) + i * .06, m, .045, 2) for i, m in enumerate((84, 88, 91, 96))]
# ---- balance: weight on the big moments, and the bed drops out under them
[thud(x_, .55, 70) for x_ in (S[1], S[3], S[7])]
finish(dips=[(w(2, 4) + .25, w(2, 4) + .9, .25), (w(7, 1), w(7, 4), .35), (e(10), w(11, 1) + .3, .3), (w(16, 0), w(16, 0) + .6, .25)])
