"""Sound for Law 37, all placed on the film's own word times. The bed, the foley kit and the mix are films/engine/lens_audio.py."""
from lens_audio import *
bed(drop=S[1], key=-2, bpm=90)                            # between Laws 35 and 36, slower; the beat lands on the cut into the spy
cuts()
for i in range(int(S[1] * 3)): tick(.15 + i / 3, .035)                                                            # our footsteps, walking
[pop(w(0, 4) + .1 + i * .1, .08, 700 + 50 * i) for i in range(4)]; bell(w(0, 4) + .1, 86, .05, .8)                # the dotted gap
bell(w(0, 7), 79, .04, .8)
for i in range(int((e(1) - S[1]) * 2.6)): tick(S[1] + .1 + i / 2.6, .06)                                          # tiptoeing
bell(w(1, 4), 84, .04, .8); thud(w(1, 7) + .12, .3, 120); [pop(w(1, 7) + .12 + i * .11, .1, 360 - 40 * i) for i in range(2)]   # the cross
for i in range(6): tick(S[2] + .2 + i * .18, .05)                                                                  # the creep, finger by finger
add(sfx, glide(300, 180, .9) * np.exp(-T(.9) * 2) * .5, w(2, 3), .05)                                              # the fake yawn
whoosh(w(2, 6) + .15, .16, .4); pop(w(2, 7) + .1, .12, 420)                                                        # the brush
for i in range(int((e(3) - S[3]) * 4)): tick(S[3] + .1 + i / 4, .05)                                              # pinkie espionage, tiptoe
[pop(S[3] + .3 + i * .5, .05, 1200) for i in range(int((e(3) - S[3]) * 2))]                                        # the minutes ticking up
bell(w(3, 4), 74, .05, .9); bell(w(3, 4) + .08, 73, .04, .9)                                                       # a spy's sting
whoosh(S[4] + .05, .2, .4); thud(S[4] + .2, .35, 130); buzz(w(4, 4), .07); [pop(w(4, 4) + i * .08, .1, 800 + 80 * i) for i in range(3)]   # she's up on the bench
whoosh(w(5, 3) + .1, .18, .6); bell(w(5, 1), 86, .06, 1.2); pop(w(5, 6), .14, 560)                                  # the hat flies, the hand opens
for i in range(3): tick(w(6, 0) + .3 + i * .5, .05)
bell(w(6, 4), 81, .05, .8); pop(w(6, 6), .14, 520); [tick(w(6, 8) + i * .15, .06) for i in range(8)]               # moment, curb, the crowd's steps
bell(w(7, 2) + .1, 86, .05, 1); typing(w(7, 4) - .05, 18, 20, .035)                                                 # palm up; "come on. this way."
[tick(S[7] + i * .5, .07) for i in range(int((e(7) - S[7]) * 2))]                                                  # the crossing's beeper
bell(w(8, 4), 79, .05, 1.2)
[bell(w(9, 4) + i * .06, m, .04, 1.2) for i, m in enumerate((81, 86, 90))]; pop(w(9, 11), .14, 520)
for i in range(int((e(10) - S[10]) * 3)): tick(S[10] + .1 + i / 3, .04)                                           # walking together
[bell(w(10, 1) + .05 + i * .07, m, .035, 1.4) for i, m in enumerate((74, 78, 81, 86))]
bell(w(11, 5), 86, .05, 1); thud(w(11, 11), .22, 140)
thud(w(12, 1) + .05, .28, 120); pop(w(12, 3), .16, 520); [pop(w(12, 8) - .1 + i * .09, .1, 600 + 80 * i) for i in range(5)]; [bell(w(12, 8) + i * .06, m, .045, 2) for i, m in enumerate((86, 90, 93, 98))]
x = T(.8); add(sfx, noise(.8, 1500, 9000) * (x / .8) ** 3, S[13] - .8, .13); thud(S[13], .5, 80); [bell(S[13] + .05 + i * .03, m, .05, 2.2) for i, m in enumerate((74, 81, 86))]
pop(w(13, 1) + .12, .2, 460); [pop(w(13, 4) + i * .16, .11, 520 + 70 * i) for i in range(4)]; [bell(w(13, 8) + i * .06, m, .045, 2) for i, m in enumerate((86, 90, 93, 98))]
# ---- balance: weight on the big moments, and the bed drops out under them
[thud(x_, .55, 70) for x_ in (S[1], S[5], S[10])]
finish(dips=[(w(1, 7), w(1, 7) + .5, .3), (w(4, 4) - .1, w(4, 4) + .5, .25), (w(7, 4), w(7, 4) + .8, .35), (w(10, 1) - .1, w(10, 1) + .5, .3)])
