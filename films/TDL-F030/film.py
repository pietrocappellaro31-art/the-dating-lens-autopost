"""LAW 29: ANSWER WITH A WINK. "Look, a bird." v7 standard (DUSK engine): a bench on a promenade over the city at
golden hour.

  BEFORE  "She asks: so, what's your type?" (her words in the sky) She turns to him, half laughing, an open hand.
          "Most men say: I don't really have one." (close over her shoulder) He shrugs, eyes to the city.
          "Safe, and it gives her nothing to play with." She nods and turns back to the view; the light cools.
  AFTER   "Answer with a wink." (in the sky, held through the pause) He straightens, a breath, a sideways look.
          "People who laugh at their own jokes. So far, so good." He turns to her; on "so far, so good" a small tilt of
          the head, and one window across the city catches the sun and winks (a four-point glint). She laughs, taps his
          arm, and a ripple of glints runs across the skyline from that window outward (the signature moment).
  WHY     The camera cranes up into the sky, the city glittering below: "A blank answer ends the topic. A playful one
          invites her in."
  CLOSE   Back down to the couple. "Don't dodge the question. Answer with a wink." Follow for a new law every day,
          Law 30 is next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import cv2
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, bench, light_figures, layer_fill, fill,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_SO0 = D.wt(TM, 0, "so"); T_TYPE = D.wt(TM, 0, "type")
T_I = D.wt(TM, 1, "i"); T_REALLY = D.wt(TM, 1, "really"); T_ONE = D.wt(TM, 1, "one")
T_SAFE = S[2]; T_NOTHING = D.wt(TM, 2, "nothing")
T_WINK0 = S[3]
T_PEOPLE = S[4]; T_LAUGH = D.wt(TM, 4, "laugh"); T_JOKES = D.wt(TM, 4, "jokes")
_w4 = LN[4]["words"]
T_SOFAR = _w4[7]["start"] if len(_w4) > 10 else E[4] - 1.0     # "So far, so good."
T_GOOD = _w4[-1]["start"]
T_HON = S[5]; T_COMP = D.wt(TM, 5, "compliment")
T_BLANK = S[6]; T_PLAY = D.wt(TM, 6, "playful", LN[6]["words"][5]["start"])
T_DONT = S[7]; T_ANS = S[8]; T_END = E[8]; T_FOL = S[9]
T_HER_LAUGH = T_GOOD + 0.2
DUR = round(E[9] + 1.6, 2)
COVER_T = round(S[8] + 0.5, 2)                       # the cover: leaning in, the city glittering
A_HIP, B_HIP = (430, 1412), (652, 1412)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 560, 1168, 1.46), (S[1] - 0.01, 574, 1170, 1.6),               # 1 medium: she asks
    (S[1], 616, 1176, 2.7), (S[2] - 0.05, 624, 1180, 2.82),                # 2 close over her shoulder: the dodge
    (S[2], 552, 1166, 1.7), (S[3] - 0.05, 548, 1166, 1.76),                #   medium on her: she turns back to the view
    (S[3] + 0.7, 600, 1130, 1.28), (S[4] - 0.1, 600, 1130, 1.32),          # 3 medium-wide with the city: he answers
    (S[5] - 0.1, 604, 1140, 1.46),                                         #   a slow push-in as the glints run
    (S[5] + 0.4, 588, 1164, 1.6), (S[6] - 0.1, 592, 1166, 1.66),           # 4 medium: she laughs, leans in
    (S[6] + 1.3, 560, 700, 0.62), (S[7] - 0.25, 560, 690, 0.60),           # 5 crane up into the sky: why it works
    (S[7] + 0.85, 576, 1150, 1.5), (DUR, 576, 1146, 1.58),                 # 6 down to the couple: resolution
])


def talk(t, t0, t1, k=1.0):
    """her hand: an open hand that rises and turns with the phrasing."""
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def laugh(t, t0, d=0.9):
    """a laugh: a quick bounce of head and shoulders that settles."""
    if t < t0 - 0.2: return 0.0
    e = cl((t - (t0 - 0.2)) / 0.3) * math.exp(-max(0.0, t - (t0 + d)) / 0.7)
    return e * abs(math.sin((t - t0) * 11.0))


TAP = (566, 1268)                                    # his upper arm, nearest her


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    g0, tg0 = talk(t, T_SO0 - 0.1, E[0] + 0.1, 0.85)
    gl, tgl = talk(t, T_COMP + 0.3, DUR, 0.4)
    g, tg = max((g0, tg0), (gl, tgl), key=lambda x: x[0])
    # her tap on his arm as she laughs: the hand goes to his arm and back
    tap = pulse(t, T_HER_LAUGH + 0.1, 0.9)
    if tap > g: g, tg = tap, TAP
    if g > 0.01:
        A.reach = (0.55 if tg is not TAP else 0.9) * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    # ---- she asks, turned to him, half laughing, a playful tilt
    A.yaw = 0.8 * io((t + 0.2) / 0.4); A.lean = 4 * io(t / 0.6)
    A.roll = -6 * pulse(t, T_TYPE - 0.3, 1.0)
    l0 = laugh(t, S[0] + 0.05, 0.4)
    A.pitch = -0.15 * l0; A.shrug = 0.5 * l0
    # ---- "safe": nothing to play with; she nods and turns back to the view
    off = io((t - (T_SAFE - 0.1)) / 0.7) * (1 - io((t - (T_PEOPLE - 0.1)) / 0.5))
    A.yaw -= 1.0 * off; A.lean -= 6 * off; A.pitch += 0.1 * pulse(t, T_SAFE, 0.5) + 0.1 * off
    A.slump = 0.35 * io((t - (T_NOTHING - 0.1)) / 0.7) * (1 - io((t - (T_PEOPLE - 0.1)) / 0.5))
    # ---- "people who laugh at their own jokes": she turns back; "so far, so good": she laughs, taps his arm, leans in
    if t > T_PEOPLE - 0.15:
        back = back_out((t - (T_PEOPLE - 0.15)) / 0.5, 1.15)
        A.yaw = lerp(A.yaw, 0.95, cl(back)); A.slump = 0.0
        lg = laugh(t, T_HER_LAUGH, 1.0)
        A.pitch = -0.08 * pulse(t, T_JOKES, 0.5) - 0.3 * lg; A.shrug = 0.9 * lg
        A.lean = 4 + 5 * tap + 4 * io((t - (T_HON - 0.2)) / 0.7) + 2 * io((t - S[7]) / 1.0)
    # ---- him: a glance at her as she asks; the shrug, eyes to the city
    B.yaw = -0.3 * pulse(t, T_SO0 - 0.1, 1.5)
    dodge = io((t - (T_I - 0.15)) / 0.3) * (1 - io((t - (T_WINK0 - 0.1)) / 0.5))
    B.shrug = 0.7 * pulse(t, T_REALLY - 0.1, 0.55)
    B.yaw += 0.25 * dodge; B.pitch = -0.06 * dodge
    B.slump = 0.25 * io((t - T_NOTHING) / 0.6) * (1 - io((t - (T_WINK0 - 0.05)) / 0.5))
    # ---- "answer with a wink": he straightens, a breath, a sideways look
    B.shrug -= 0.25 * pulse(t, T_WINK0 + 0.1, 1.1)
    B.yaw += -0.3 * pulse(t, T_WINK0 + 0.6, 1.2)
    # ---- "people who laugh...": he turns to her; "so far, so good": a small tilt of the head
    if t > T_PEOPLE - 0.25:
        turn = back_out((t - (T_PEOPLE - 0.25)) / 0.45, 1.2)
        B.yaw = -0.82 * cl(turn)
        B.roll = -8 * pulse(t, T_SOFAR - 0.05, 1.2)
        B.pitch = 0.1 * pulse(t, T_PEOPLE, 0.45) + 0.08 * pulse(t, T_GOOD - 0.05, 0.5)
        B.shrug = 0.4 * laugh(t, T_HER_LAUGH + 0.3, 0.5)
        if t > T_HON: B.pitch += 0.08 * math.sin((t - T_HON) * 3.8) * cl((t - T_HON) / 0.8)
    B.lean = -3 * io((t - T_PEOPLE) / 0.6) - 3 * io((t - T_HON) / 0.8) - 2 * io((t - S[7]) / 1.0)
    return A, B


def hair_lag(t):
    return 0.6 * pulse(t, T_PEOPLE - 0.15, 0.6) - 0.4 * pulse(t, T_SAFE, 0.8) + 0.35 * laugh(t, T_HER_LAUGH, 1.0) \
        + 0.2 * laugh(t, S[0] + 0.05, 0.4)


# ---------------------------------------------------------------- the city winks: the signature
_rng = np.random.default_rng(30)
WINK = (910, 1171, 0.22)                             # a far window just right of his shoulder (CITY_FAR, depth 0.22)
GLINTS = [(x, y, 0.22) for x, y, _ in D.WIN_FAR if -400 < x < 1500] + [(x, y, 0.4) for x, y, _ in D.WIN_NEAR if -400 < x < 1500 and y < 1270]
GLINTS = [GLINTS[i] for i in _rng.choice(len(GLINTS), min(90, len(GLINTS)), replace=False)] if GLINTS else []


def glint_k(t):
    """[(world x, y, depth, k, star)]: the one wink, then a ripple of glints outward from it as she laughs."""
    out = []
    if t > T_SOFAR - 0.05:
        u = t - (T_SOFAR - 0.05)
        k = ease_out(u / 0.18) * (1 - 0.5 * smooth((u - 0.6) / 0.8)) * (1 - smooth((t - T_HON) / 1.2))
        out.append((WINK[0] + 4, WINK[1] + 6, WINK[2], k, True))
    t0 = T_HER_LAUGH
    if t > t0:
        for (x, y, d_) in GLINTS:
            d = math.hypot(x - WINK[0], (y - WINK[1]) * 3)
            ta = t0 + d / 700.0
            if t < ta: continue
            u = t - ta
            k = math.exp(-u / 0.4) * ease_out(u / 0.08) + 0.4 * smooth(u / 0.6)
            out.append((x + 4, y + 6, d_, min(1.0, k), False))
    return out


def draw_glints(base, v, t):
    G = glint_k(t)
    if not G: return base
    pts = [(*v.p(x, y, d_), k) for x, y, d_, k, star in G]
    base = D.glow_points(base, [(x, y, k * 0.8) for x, y, k in pts], col=(255, 210, 140), r=26 * v.s(0.3), a=0.7)
    base = D.glow_points(base, pts, col=(255, 242, 210), r=9 * v.s(0.3), a=1.0)
    for x, y, d_, k, star in G:                       # the wink: a soft four-point star
        if not star or k < 0.02: continue
        sx, sy = v.p(x, y, d_); L = 70 * k * v.s(d_)
        m = np.zeros((H, W), np.float32)
        cv2.line(m, (int(sx - L), int(sy)), (int(sx + L), int(sy)), 1.0, 3, cv2.LINE_AA)
        cv2.line(m, (int(sx), int(sy - L * 0.8)), (int(sx), int(sy + L * 0.8)), 1.0, 3, cv2.LINE_AA)
        m = np.clip(cv2.GaussianBlur(m, (0, 0), 2.0) * 2.4 * k, 0, 1)[..., None]
        base = base * (1 - m) + np.array([255, 246, 220], np.float32) * m
    return base


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 1, 3, 4, 6, 7, 8, 9), max_words=8)
PHR = [p for p in PHR if not (S[2] - 0.1 <= p[0] < E[2] + 0.1) and not (S[5] - 0.1 <= p[0] < E[5] + 0.1)]
_w5 = LN[5]["words"]
_w2 = LN[2]["words"]
PHR = sorted(PHR + [(S[1] - 0.06, T_I - 0.08, "Most men say:"),
                    (_w2[0]["start"] - 0.06, _w2[1]["start"] - 0.08, "Safe,"),
                    (_w2[1]["start"] - 0.06, _w2[5]["start"] - 0.08, "and it gives her"),
                    (_w2[5]["start"] - 0.06, min(E[2] + 0.6, S[3] - 0.1), "nothing to play with."),
                    (_w5[0]["start"] - 0.06, _w5[2]["start"] - 0.08, "Honest, playful,"),
                    (_w5[2]["start"] - 0.06, min(E[5] + 0.6, S[6] - 0.1), "and she hears the compliment.")])


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    warm = smooth((t - (T_HER_LAUGH - 0.1)) / 1.6)
    cool = smooth((t - (T_SAFE - 0.2)) / 0.6) * (1 - smooth((t - (T_PEOPLE - 0.1)) / 0.8))
    base = D.mix_sky(PRESET, "sunset", 0.3 * warm)
    base = D.clouds(base, v, t)
    sx, sy = v.p(548, 1196 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.15 * warm), 0.8 * v.s(0.15))
    base = D.city(base, v, t, PRESET, 0.0)
    base = draw_glints(base, v, t)
    base, _ = layer_fill(base, [[(-1500, 1372), (2600, 1372), (2600, 4000), (-1500, 4000)]], 0.9, v, (70, 50, 40))   # the promenade
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    bench(fig, v); D.ground(fig, v, 1436)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    if cool > 0.01: base = base * (1 - 0.08 * cool) + np.array([150, 150, 162], np.float32) * (0.08 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def fit(s, size, maxw=820, face=None):
    face = face or D.F_IT; f = D.font(face, size)
    while f.getlength(s) > maxw and size > 40:
        size -= 2; f = D.font(face, size)
    return size


def typography(layer, t, v):
    D.series_tag(layer, t, META.get("law"), col=LABEL)
    if t < T_I:                                                            # her question, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        o = T_I - 0.3
        D.words_line(layer, ["\u201cSo,", "what's", "your"], ws[2:5], 330, 104, TXT, t=t, out=o)
        D.words_line(layer, ["type?\u201d"], ws[5:6], 450, 104, TXT, t=t, out=o)
        k = ease_out(t / 0.3) * (1 - cl((t - o) / 0.25))
        D.line(layer, "SHE ASKS", 272, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    if T_I - 0.05 <= t < S[3]:                                             # the dodge, flat, over him
        ws = [w["start"] for w in LN[1]["words"]]
        o = S[3] - 0.35
        D.words_line(layer, ["\u201cI", "don't", "really"], ws[3:6], 380, 82, SOFT, t=t, out=o, cx=630)
        D.words_line(layer, ["have", "one.\u201d"], ws[6:8], 476, 82, SOFT, t=t, out=o, cx=630)
    if T_WINK0 - 0.05 <= t < T_PEOPLE - 0.15:                              # the instruction, held through the pause
        ws = [w["start"] for w in LN[3]["words"]]
        D.words_line(layer, ["Answer", "with"], ws[:2], 340, 104, TXT, t=t, out=T_PEOPLE - 0.45)
        D.words_line(layer, ["a", "wink."], ws[2:4], 460, 104, TXT, t=t, out=T_PEOPLE - 0.45)
    if T_PEOPLE - 0.05 <= t < S[6] - 0.2:                                  # what he says, large
        ws = [w["start"] for w in LN[4]["words"]]
        o = S[6] - 0.5
        D.words_line(layer, ["\u201cPeople", "who", "laugh"], ws[0:3], 320, 88, TXT, t=t, out=o)
        D.words_line(layer, ["at", "their", "own", "jokes."], ws[3:7], 424, 88, TXT, t=t, out=o)
        D.words_line(layer, ["So", "far,", "so", "good.\u201d"], ws[7:11], 552, 96, TXT, t=t, out=o)
        ka = ease_out((t - (T_PEOPLE - 0.05)) / 0.3) * (1 - cl((t - o) / 0.3))
        D.line(layer, "ANSWER WITH A WINK", 262, 26, LABEL, 0.9 * ka, face=D.F_ISB, track=6)
    la = ease_out((t - (T_BLANK - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_BLANK - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_PLAY - 0.3)) / 0.4) * la
        a1, a2 = "A blank answer ends the topic.", "A playful one invites her in."
        D.line(layer, a1, 436, fit(a1, 68), TXT, k1)
        D.line(layer, a2, 520, fit(a1, 68), TXT, k2)
    if t >= T_DONT - 0.05:                                                 # the close
        D.words_line(layer, "Don't dodge the question.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "Answer with a wink.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
    print("sofar", round(T_SOFAR, 2), "good", round(T_GOOD, 2))
