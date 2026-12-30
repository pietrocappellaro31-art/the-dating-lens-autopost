"""LAW 30: HAVE AN OPINION. "Look, a bird." v7 standard (DUSK engine): a bench on a promenade over the city in rose
light, a row of unlit street lamps along it.

  BEFORE  "She asks: pineapple on pizza, yes or no?" (her words in the sky) She turns to him, half laughing, an open hand.
          "Most men say: I don't mind, either is fine." (close over her shoulder) He shrugs, eyes to the city.
          "Polite. And she learns nothing about you." She nods and turns back to the view; the light cools.
  AFTER   "Have an opinion." (in the sky, held through the pause) He straightens, a breath.
          "No. And I will die on this hill." He turns to her; on "No." a firm small nod, and the lamp beside them clicks
          on. "She says you're wrong." She spins round to him, a hand to his arm; "Now you're both laughing": they laugh,
          and the lamps along the promenade the lamp beside her comes on; as the camera rises the rest come on down the promenade (the signature).
  WHY     The camera cranes up into the sky, the city lighting up below: "Agreeing is polite. A real opinion, said
          lightly, makes you someone to know."
  CLOSE   Back down to the couple under their lamp. "Don't just agree. Have an opinion." Follow for a new law every day,
          Law 31 is next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import cv2
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, bench, street_lamp, light_figures, layer_fill,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_PINE = D.wt(TM, 0, "pine"); T_YES = D.wt(TM, 0, "yes")
T_I = D.wt(TM, 1, "i"); T_MIND = D.wt(TM, 1, "mind"); T_FINE = D.wt(TM, 1, "fine")
T_POL = S[2]; T_NOTHING = D.wt(TM, 2, "nothing")
T_HAVE0 = S[3]
T_NO = S[4]; T_DIE = D.wt(TM, 4, "die"); T_HILL = D.wt(TM, 4, "hill")
T_WRONG0 = S[5]; T_WRONG = D.wt(TM, 5, "wrong"); T_NOW = D.wt(TM, 5, "now"); T_LAUGHING = D.wt(TM, 5, "laugh")
T_AGREE = S[6]; T_REAL = D.wt(TM, 6, "real")
T_DONT = S[7]; T_HAVE = S[8]; T_END = E[8]; T_FOL = S[9]
T_HER_LAUGH = T_NOW - 0.05
DUR = round(E[9] + 1.6, 2)
COVER_T = round(S[8] + 0.5, 2)                       # the cover: the two of them close, under their lit lamp
A_HIP, B_HIP = (430, 1412), (652, 1412)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 70, 62)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 62, 50)

CAM = Cam([
    (0.00, 570, 1170, 1.44), (S[1] - 0.01, 584, 1172, 1.58),               # 1 medium: she asks
    (S[1], 596, 1176, 2.6), (S[2] - 0.05, 604, 1180, 2.72),                # 2 close over her shoulder: the shrug
    (S[2], 600, 1166, 1.7), (S[3] - 0.05, 598, 1166, 1.76),                #   medium on her: she turns back to the view
    (S[3] + 0.7, 640, 1150, 1.3), (S[5] - 0.1, 640, 1150, 1.36),           # 3 medium-wide, their lamp in frame: "No."
    (S[5] + 0.3, 560, 1110, 0.9), (S[6] - 0.1, 560, 1104, 0.94),          # 4 wider: she spins round, the lamps come on
    (S[6] + 1.3, 560, 720, 0.56), (S[7] - 0.25, 560, 710, 0.54),           # 5 crane up into the sky: why it works
    (S[7] + 0.85, 600, 1150, 1.5), (DUR, 600, 1146, 1.58),                 # 6 down to the couple: resolution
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
    g0, tg0 = talk(t, T_PINE - 0.1, E[0] + 0.1, 0.85)
    g1, tg1 = talk(t, T_WRONG0 - 0.1, T_WRONG + 0.4, 0.9)                  # "you're wrong": she argues, hand up
    g, tg = max((g0, tg0), (g1, tg1), key=lambda x: x[0])
    tap = pulse(t, T_HER_LAUGH + 0.1, 0.9)                                 # then a tap on his arm as she laughs
    if tap > g: g, tg = tap, TAP
    if g > 0.01:
        A.reach = (0.55 if tg is not TAP else 0.9) * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    # ---- she asks, turned to him, half laughing, a playful tilt on "yes or no"
    A.yaw = 0.8 * io((t + 0.2) / 0.4); A.lean = 4 * io(t / 0.6)
    A.roll = -6 * pulse(t, T_YES - 0.2, 0.9)
    l0 = laugh(t, S[0] + 0.05, 0.4)
    A.pitch = -0.15 * l0; A.shrug = 0.5 * l0
    # ---- "polite": she nods and turns back to the view
    off = io((t - (T_POL - 0.1)) / 0.7) * (1 - io((t - (T_WRONG0 - 0.25)) / 0.35))
    A.yaw -= 1.0 * off; A.lean -= 6 * off; A.pitch += 0.1 * pulse(t, T_POL, 0.5) + 0.1 * off
    A.slump = 0.35 * io((t - (T_NOTHING - 0.1)) / 0.7) * (1 - io((t - (T_NO - 0.05)) / 0.6))
    # ---- "No.": her head comes up; "you're wrong": she spins round to him; "laughing": she laughs, taps his arm
    A.pitch -= 0.2 * pulse(t, T_NO + 0.05, 0.8)
    if t > T_WRONG0 - 0.25:
        back = back_out((t - (T_WRONG0 - 0.25)) / 0.4, 1.3)
        A.yaw = lerp(A.yaw, 1.0, cl(back)); A.slump = 0.0
        A.roll = 7 * pulse(t, T_WRONG - 0.1, 0.7)                          # mock outrage: a tilt of the head
        lg = laugh(t, T_HER_LAUGH, 1.1)
        A.pitch = -0.1 * pulse(t, T_WRONG, 0.4) - 0.3 * lg; A.shrug = 0.9 * lg
        A.lean = 5 + 5 * tap + 3 * io((t - (T_AGREE - 0.2)) / 0.8) + 2 * io((t - S[7]) / 1.0)
    # ---- him: a glance at her as she asks; the shrug, eyes to the city
    B.yaw = -0.3 * pulse(t, T_PINE - 0.1, 1.5)
    dodge = io((t - (T_I - 0.15)) / 0.3) * (1 - io((t - (T_HAVE0 - 0.1)) / 0.5))
    B.shrug = 0.6 * pulse(t, T_MIND - 0.1, 0.5) + 0.45 * pulse(t, T_FINE - 0.1, 0.5)
    B.yaw += 0.25 * dodge; B.pitch = -0.06 * dodge
    B.slump = 0.25 * io((t - T_NOTHING) / 0.6) * (1 - io((t - (T_HAVE0 - 0.05)) / 0.5))
    # ---- "have an opinion": he straightens, a breath
    B.shrug -= 0.25 * pulse(t, T_HAVE0 + 0.1, 1.1)
    # ---- "No.": he turns to her, one firm small nod; "die on this hill": a slow mock-solemn nod
    if t > T_NO - 0.35:
        turn = back_out((t - (T_NO - 0.35)) / 0.4, 1.2)
        B.yaw = -0.82 * cl(turn)
        B.pitch = 0.16 * pulse(t, T_NO + 0.02, 0.35) + 0.1 * pulse(t, T_HILL - 0.1, 0.7)
        B.roll = 5 * pulse(t, T_DIE - 0.1, 1.0)
        B.shrug = 0.45 * laugh(t, T_HER_LAUGH + 0.15, 0.8) + 0.3 * pulse(t, T_WRONG + 0.05, 0.5)
        if t > T_AGREE: B.pitch += 0.08 * math.sin((t - T_AGREE) * 3.8) * cl((t - T_AGREE) / 0.8)
    B.lean = -3 * io((t - T_NO) / 0.6) - 3 * io((t - T_AGREE) / 0.8) - 2 * io((t - S[7]) / 1.0)
    return A, B


def hair_lag(t):
    return -0.4 * pulse(t, T_POL, 0.8) + 0.75 * pulse(t, T_WRONG0 - 0.25, 0.6) + 0.35 * laugh(t, T_HER_LAUGH, 1.0) \
        + 0.2 * laugh(t, S[0] + 0.05, 0.4)


# ---------------------------------------------------------------- the lamps come on: the signature
LAMPS = [(900, 0), (150, 1), (1500, 2), (-450, 2), (2100, 3), (-1050, 3)]   # (x, ring outward from theirs)
L_TOP, L_GROUND = 930, 1520


def lamp_t0(i, ring):
    """theirs on "No."; the one beside her as they laugh; the rest down the promenade as the camera rises."""
    return (T_NO + 0.04, T_HER_LAUGH + 0.1, S[6] + 0.45, S[6] + 1.0)[ring] + 0.12 * (i % 2)


def halo(base, pts, col, r, a):
    """a wide soft halo (no visible edge): small discs blurred hard at quarter size."""
    m = np.zeros((H // 4, W // 4), np.float32)
    for (x, y, k) in pts:
        if k > 0.01: cv2.circle(m, (int(x / 4), int(y / 4)), max(1, int(r / 12)), k, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), max(1.0, r / 10))
    m = m / max(1e-6, float(m.max()) / max(k for *_, k in pts)) if m.max() > 0 else m
    m = np.clip(cv2.resize(m, (W, H)) * a, 0, 1)[..., None]
    return base * (1 - m) + np.array(col, np.float32) * m


def lamp_k(i, ring, t):
    """how lit lamp i is: theirs clicks on with "No." (a small flicker), the rest ripple on as they laugh."""
    t0 = lamp_t0(i, ring)
    if t < t0: return 0.0
    u = t - t0
    k = ease_out(u / 0.12)
    if u < 0.3: k *= 0.55 + 0.45 * (1 if int(u * 40) % 3 else 0)       # a quick flicker as it catches
    return k


def draw_lamps_light(base, v, t):
    pts = []
    for i, (x, ring) in enumerate(LAMPS):
        k = lamp_k(i, ring, t)
        if k > 0.01:
            pts.append((*v.p(x - 46, L_TOP + 30), k))
    if not pts: return base
    s = v.s(1.0)
    base = halo(base, [(x, y + 40 * s, k) for x, y, k in pts], (255, 196, 128), 220 * s, 0.75)
    base = halo(base, [(x, y, k) for x, y, k in pts], (255, 214, 150), 80 * s, 0.9)
    gy = v.p(0, 1380)[1]                                   # a warm pool of light on the promenade under each lamp
    base = halo(base, [(x, gy, k) for x, y, k in pts], (214, 150, 96), 170 * s, 0.5)
    return base


def draw_bulbs(base, v, t):
    pts = [(*v.p(x - 46, L_TOP + 30), lamp_k(i, ring, t)) for i, (x, ring) in enumerate(LAMPS)]
    pts = [p for p in pts if p[2] > 0.01]
    if not pts: return base
    return D.glow_points(base, pts, col=(255, 244, 214), r=14 * v.s(1.0), a=1.0)


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 1, 3, 4, 6, 7, 8, 9), max_words=8)
PHR = [p for p in PHR if not (S[2] - 0.1 <= p[0] < E[2] + 0.1) and not (S[5] - 0.1 <= p[0] < E[5] + 0.1)]
_w2 = LN[2]["words"]; _w5 = LN[5]["words"]
PHR = sorted(PHR + [(S[1] - 0.06, T_I - 0.08, "Most men say:"),
                    (_w2[0]["start"] - 0.06, _w2[1]["start"] - 0.08, "Polite."),
                    (_w2[1]["start"] - 0.06, _w2[4]["start"] - 0.08, "And she learns"),
                    (_w2[4]["start"] - 0.06, min(E[2] + 0.6, S[3] - 0.1), "nothing about you."),
                    (_w5[0]["start"] - 0.06, _w5[4]["start"] - 0.08, "She says you're wrong."),
                    (_w5[4]["start"] - 0.06, min(E[5] + 0.6, S[6] - 0.1), "Now you're both laughing.")])


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    warm = smooth((t - (T_HER_LAUGH - 0.1)) / 1.6)
    cool = smooth((t - (T_POL - 0.2)) / 0.6) * (1 - smooth((t - (T_NO - 0.1)) / 0.8))
    base = D.mix_sky(PRESET, "sunset", 0.3 * warm)
    base = D.clouds(base, v, t)
    sx, sy = v.p(548, 1196 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.15 * warm), 0.8 * v.s(0.15))
    base = D.city(base, v, t, PRESET, 0.5 * smooth((t - (T_HER_LAUGH + 0.6)) / 2.5))
    base, _ = layer_fill(base, [[(-1500, 1372), (2600, 1372), (2600, 4000), (-1500, 4000)]], 0.9, v, (70, 50, 40))   # the promenade
    base = draw_lamps_light(base, v, t)
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    bench(fig, v)
    for x, _ in LAMPS: street_lamp(fig, v, x=x, top=L_TOP, ground=L_GROUND)
    D.ground(fig, v, 1436)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    base = draw_bulbs(base, v, t)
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
        D.words_line(layer, ["\u201cPineapple", "on", "pizza,"], ws[2:5], 330, 96, TXT, t=t, out=o)
        D.words_line(layer, ["yes", "or", "no?\u201d"], ws[5:8], 446, 96, TXT, t=t, out=o)
        k = ease_out(t / 0.3) * (1 - cl((t - o) / 0.25))
        D.line(layer, "SHE ASKS", 272, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    if T_I - 0.05 <= t < S[3]:                                             # the shrug, flat, over him
        ws = [w["start"] for w in LN[1]["words"]]
        o = S[3] - 0.35
        D.words_line(layer, ["\u201cI", "don't", "mind,"], ws[3:6], 380, 82, SOFT, t=t, out=o, cx=630)
        D.words_line(layer, ["either", "is", "fine.\u201d"], ws[6:9], 476, 82, SOFT, t=t, out=o, cx=630)
    if T_HAVE0 - 0.05 <= t < T_NO - 0.15:                                  # the instruction, held through the pause
        ws = [w["start"] for w in LN[3]["words"]]
        D.words_line(layer, ["Have", "an"], ws[:2], 340, 104, TXT, t=t, out=T_NO - 0.45)
        D.words_line(layer, ["opinion."], ws[2:3], 460, 104, TXT, t=t, out=T_NO - 0.45)
    if T_NO - 0.05 <= t < S[5] - 0.1:                                      # what he says: "No." as the hero
        ws = [w["start"] for w in LN[4]["words"]]
        o = S[5] - 0.4
        D.words_line(layer, ["\u201cNo."], ws[0:1], 318, 112, TXT, t=t, out=o)
        D.words_line(layer, ["And", "I", "will", "die"], ws[1:5], 452, 82, TXT, t=t, out=o)
        D.words_line(layer, ["on", "this", "hill.\u201d"], ws[5:8], 548, 82, TXT, t=t, out=o)
        ka = ease_out((t - (T_NO - 0.05)) / 0.3) * (1 - cl((t - o) / 0.3))
        D.line(layer, "HAVE AN OPINION", 262, 26, LABEL, 0.9 * ka, face=D.F_ISB, track=6)
    la = ease_out((t - (T_AGREE - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        ws6 = LN[6]["words"]
        D.line(layer, "WHY IT WORKS", 352, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_AGREE - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_REAL - 0.3)) / 0.4) * la
        k3 = ease_out((t - (ws6[8]["start"] - 0.2)) / 0.4) * la
        a1, a2, a3 = "Agreeing is polite.", "A real opinion, said lightly,", "makes you someone to know."
        sz = fit(a2, 66)
        D.line(layer, a1, 416, sz, TXT, k1)
        D.line(layer, a2, 500, sz, TXT, k2)
        D.line(layer, a3, 578, sz, TXT, k3)
    if t >= T_DONT - 0.05:                                                 # the close
        D.words_line(layer, "Don't just agree.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "Have an opinion.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
