"""LAW 16: TELL HER WHAT YOU LOVE. "Look, a bird." v7 standard (DUSK engine), the lakeside bench at dusk.

  BEFORE  "So, what do you do?"  She turns to him on the bench and asks with her hand.
          "Most men answer with their CV" (close over her shoulder): the flat words "Analyst. Logistics. Nine to six."
          arrive over him while he recites, head down. "Her eyes drift to the lake": she turns away, shoulders settle.
  AFTER   "Tell her what you love instead." He straightens.
          "I'm learning to sail." He turns to her, lifts; a small sailboat glides into the sun's path on the lake
          (the signature moment). She turns back to him and starts asking, her hand moving.
  WHY     The camera cranes up into the dusk sky while "excitement is contagious" is spoken; at "light up" the sun flares
          and the whole sky warms.
  CLOSE   Back down to the couple leaning in, the boat still crossing the glitter. "Your job is what you do. What you love
          is who you are." Follow for the next law.
Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, bench, light_figures, layer_fill, grass, fill,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
W1 = LN[1]["words"]
T_CV = D.wt(TM, 1, "cv"); T_AN = D.wt(TM, 1, "analyst"); T_NINE = D.wt(TM, 1, "nine")
T_DRIFT = D.wt(TM, 2, "drift"); T_LOVE = D.wt(TM, 3, "love"); T_SAIL = D.wt(TM, 4, "sail"); T_IM = S[4]
T_ASK = D.wt(TM, 5, "asking"); T_EXC = S[6]; T_LIGHT = D.wt(TM, 6, "light"); T_FEEL = D.wt(TM, 6, "feels")
T_JOB = S[7]; T_WHO = S[8]; T_END = E[8]
DUR = round(T_END + 2.1, 2)
COVER_T = round(S[8] + 0.6, 2)                      # the cover: leaning in, the boat on the glitter
A_HIP, B_HIP = (430, 1412), (652, 1412)
TXT = CREAM if PRESET == "dusk" else INK             # type in the sky: cream on the dusk sky, ink on the warm ones
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 556, 1170, 1.48), (S[1] - 0.01, 572, 1172, 1.64),              # 1 medium: she asks
    (S[1], 614, 1176, 2.7), (S[3] - 0.05, 622, 1180, 2.82),                # 2 close over her shoulder: the CV
    (S[3] + 0.8, 560, 1150, 1.36), (S[6] - 0.1, 570, 1142, 1.44),          # 3 medium-wide: what he loves, the boat
    (S[6] + 1.3, 545, 700, 0.62), (S[7] - 0.25, 545, 690, 0.60),           # 4 crane up into the sky: why it works
    (S[7] + 0.85, 556, 1150, 1.5), (DUR, 556, 1146, 1.58),                 # 5 down to the couple: resolution
])


def talk(t, t0, t1, k=1.0):
    """her hand while she asks: an open hand that rises and turns with the phrasing."""
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    # ---- she asks, turned to him
    g0, tg0 = talk(t, S[0], E[0] + 0.2, 0.8)
    g5, tg5 = talk(t, T_SAIL + 0.9, S[7] + 0.3)
    gl, tgl = talk(t, S[7] + 0.3, DUR, 0.4)
    g, tg = max((g0, tg0), (g5, tg5), (gl, tgl), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    A.shrug = 0.4 * pulse(t, S[0] + 0.2, 0.5) + 0.35 * pulse(t, T_ASK - 0.1, 0.5)
    A.yaw = 0.72 * io((t + 0.2) / 0.4)
    A.lean = 4 * io(t / 0.6)
    # ---- the CV: she listens politely, then her eyes drift to the lake and her shoulders settle
    off = io((t - (T_DRIFT - 0.25)) / 0.7) * (1 - io((t - (T_SAIL - 0.05)) / 0.4))
    A.yaw -= 0.95 * off; A.lean -= 6 * off; A.pitch = 0.18 * off
    A.slump = 0.5 * io((t - (T_NINE + 0.2)) / 0.8) * (1 - io((t - (T_SAIL - 0.1)) / 0.5))
    # ---- "I'm learning to sail": she turns back to him, a small lift of surprise, then leans in to ask
    back = back_out((t - (T_SAIL - 0.05)) / 0.5, 1.15)
    if t > T_SAIL - 0.1:
        A.yaw = lerp(A.yaw, 0.95, cl(back)); A.pitch = -0.22 * pulse(t, T_SAIL, 0.55)
        A.slump = min(A.slump, 0.0) - 0.15 * io((t - T_SAIL) / 0.5)
        A.lean = 4 + 3 * io((t - (T_SAIL + 0.4)) / 0.8) + 2 * io((t - S[7]) / 1.0)
    # ---- him: facing the lake, head down, reciting; then he straightens and turns to her
    rec = io((t - (S[1] - 0.1)) / 0.4) * (1 - io((t - (T_LOVE - 0.2)) / 0.5))
    B.pitch = 0.35 * rec + 0.08 * math.sin(t * 5.0) * rec                  # small mechanical nods while he lists
    B.slump = 0.45 * rec
    B.yaw = 0.25 * pulse(t, S[0] + 0.3, 0.9) * (1 - rec)                 # a glance to her as she asks
    turn = back_out((t - (T_IM - 0.1)) / 0.45, 1.2)
    if t > T_IM - 0.1:
        B.yaw = -0.85 * cl(turn)
        B.shrug = 0.7 * pulse(t, T_SAIL - 0.05, 0.6)                       # he lights up: shoulders lift on "sail"
        B.pitch = -0.15 * pulse(t, T_SAIL - 0.05, 0.6)
    B.lean = -2 * io((t - T_LOVE) / 0.5) - 3 * io((t - T_IM) / 0.6) - 3 * io((t - S[7]) / 1.0)
    if t > T_SAIL + 0.9:                                                   # he answers her questions: small nods
        B.pitch += 0.1 * math.sin((t - T_SAIL) * 4.2) * (0.5 + 0.5 * math.sin(t * 0.8))
    return A, B


def hair_lag(t):
    return 0.6 * pulse(t, T_SAIL, 0.6) - 0.4 * pulse(t, T_DRIFT, 0.8)


# ---------------------------------------------------------------- the sailboat: the signature moment
def boat_x(t):
    return lerp(1040, 880, io((t - (T_SAIL - 0.4)) / 3.6))                  # glides in and stays clear of him


def sailboat(base, v, t, col):
    a = smooth((t - (T_SAIL - 0.4)) / 0.6)
    if a <= 0.01: return base
    x = boat_x(t); y = 1272; bob = 2.0 * math.sin(t * 2.3); k = 1.7          # large enough to read beside him
    P = lambda pts: [(x + k * dx, y + k * dy + bob) for dx, dy in pts]
    hull = P([(-30, 0), (34, 0), (24, 9), (-22, 9)])
    main = P([(2, -3), (2, -74), (30, -4)])
    jib = P([(-3, -3), (-3, -64), (-26, -4)])
    base, _ = layer_fill(base, [hull], 0.5, v, col, a)
    base, _ = layer_fill(base, [main, jib], 0.5, v, (236, 196, 150), 0.92 * a)   # pale sails catching the last sun
    # the sun catches the edge of the mainsail
    edge = np.zeros((H, W), np.uint8)
    p0, p1 = v.p(x + 3 * k, y - 72 * k + bob, 0.5), v.p(x + 29 * k, y - 6 * k + bob, 0.5)
    import cv2
    cv2.line(edge, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), 255, max(1, int(1.4 * v.s(0.5))), cv2.LINE_AA)
    ea = edge[..., None].astype(np.float32) / 255 * 0.75 * a
    return base * (1 - ea) + np.array([255, 232, 190], np.float32) * ea


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 1, 4, 6, 7, 8))
PHR = sorted(PHR + [(S[1] - 0.06, T_AN - 0.08, "Most men answer with their CV:")])


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    flare = smooth((t - (T_LIGHT - 0.1)) / 0.8)                            # "when you light up": the sky warms
    base = D.mix_sky(PRESET, "sunset", 0.45 * flare)
    base = D.clouds(base, v, t)
    warm = smooth((t - (T_SAIL - 0.1)) / 1.2)
    cool = smooth((t - (T_DRIFT - 0.2)) / 0.6) * (1 - smooth((t - (T_SAIL - 0.1)) / 0.8))
    sx, sy = v.p(548, 1206 + 24 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm + 0.25 * flare), 0.8 * v.s(0.15))
    base = D.lakeside(base, v, t, PRESET, glitter=(1 - 0.5 * cool) * (1 + 0.4 * warm), sun_x=548)
    base = sailboat(base, v, t, D.LAND[PRESET][1])
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    bench(fig, v); fill(fig, v.pts(D.KNOLL))
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    base, _ = layer_fill(base, grass(t, 11), 1.3, v, INK, 1.0, blur=max(0.0, (z - 1.7) * 2.2))
    if cool > 0.01: base = base * (1 - 0.07 * cool) + np.array([150, 150, 160], np.float32) * (0.07 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    # her question, in the sky, arriving with the voice
    if t < S[1] + 0.1:
        w0 = LN[0]["words"]
        D.words_line(layer, ["\u201cSo,", "what", "do", "you", "do?\u201d"], [w["start"] for w in w0][:5], 340, 104, TXT, t=t, out=S[1] - 0.2)
        k = ease_out(t / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "SHE ASKS", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    # the CV: flat, grey, over him, one item at a time
    if T_AN - 0.05 <= t < S[3]:
        ws = W1[6:11]
        a = 1 - cl((t - (S[3] - 0.35)) / 0.3)
        D.words_line(layer, ["\u201cAnalyst.", "Logistics.", "Nine", "to", "six.\u201d"], [w["start"] for w in ws], 470, 64, SOFT, t=t, out=S[3] - 0.35)
    # what he loves, large, where her question was
    if T_IM - 0.05 <= t < S[6] - 0.2:
        ws = LN[4]["words"]
        D.words_line(layer, ["\u201cI'm", "learning", "to", "sail.\u201d"], [w["start"] for w in ws][:4], 360, 112, TXT, t=t, out=S[6] - 0.5)
    # why it works
    la = ease_out((t - (T_EXC - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:
        D.line(layer, "EXCITEMENT IS CONTAGIOUS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_LIGHT - 0.25)) / 0.4) * la; k2 = ease_out((t - (T_FEEL - 0.2)) / 0.4) * la
        D.line(layer, "When you light up,", 436, 74, TXT, k1)
        D.line(layer, "she feels it too.", 520, 74, TXT, k2)
    # the close: the law, and the invitation with it
    if t >= T_JOB - 0.05:
        D.words_line(layer, "Your job is what you do.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "What you love is who you are.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
        ca = ease_out((t - (T_END + 0.3)) / 0.5)
        D.line(layer, "Follow for the next law.", 520 + 12 * (1 - ca), 60, SOFT, ca)
        sa = ease_out((t - (T_END + 0.8)) / 0.5)
        D.line(layer, "THE DATING LENS", 620, 24, LABEL, 0.85 * sa, face=D.F_ISB, track=8)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
