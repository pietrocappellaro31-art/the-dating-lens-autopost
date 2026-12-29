"""LAW 27: TAKE THE COMPLIMENT. "Look, a bird." v7 standard (DUSK engine): a café terrace over the city at rose dusk,
a string of unlit bulbs hung between two posts above the couple.

  BEFORE  "She laughs: you're actually really funny." (her words in the sky) She turns to him, a laugh in her shoulders,
          an open hand; on "funny" one bulb in the middle of the string glows: her compliment, in the air between them.
          "Most men say: haha, not really." (close over her shoulder) He shrugs, a small shake of the head, eyes down;
          the bulb flickers. "Now her compliment has nowhere to land." The bulb goes out; she turns back to the view.
  AFTER   "Take it, and smile." (in the sky, held through the pause) He stops, straightens, a breath.
          "Thank you. You make it easy." He turns to her, one small nod: the bulb comes back and the whole string
          lights up bulb by bulb, from the middle out to both posts (the signature moment). She laughs and leans in.
  WHY     The camera cranes up into the sky, the lit string below over the city: "Brushing it off pushes her away.
          Taking it shows you're at ease."
  CLOSE   Back down to the couple under the lights. "Don't argue with a compliment. Take it." Follow for a new law every
          day (spoken), Law 28 is next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import cv2
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, terrace, light_figures, layer_fill, grass, fill, tube, blob,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_YOURE = D.wt(TM, 0, "you"); T_FUNNY = D.wt(TM, 0, "funny")
T_HAHA = D.wt(TM, 1, "haha"); T_NOT = D.wt(TM, 1, "not"); T_REALLY = D.wt(TM, 1, "really")
T_NOWHERE = D.wt(TM, 2, "nowhere"); T_LANDW = D.wt(TM, 2, "land")
T_TAKE = S[3]; T_SMILE = D.wt(TM, 3, "smile")
T_THANK = S[4]; T_MAKE = D.wt(TM, 4, "make"); T_EASY = D.wt(TM, 4, "easy")
T_CONF = S[5]; T_CRED = D.wt(TM, 5, "credit")
T_BRUSH = S[6]; T_TAKING = D.wt(TM, 6, "taking")
T_DONT = S[7]; T_TAKE2 = D.wt(TM, 7, "take"); T_END = E[7]; T_FOL = S[8]
DUR = round(E[8] + 1.6, 2)
COVER_T = round(S[7] + 1.2, 2)                      # the cover: leaning in under the lit string
A_HIP, B_HIP = (430, 1412), (652, 1412)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 556, 1166, 1.46), (S[1] - 0.01, 568, 1170, 1.6),               # 1 medium: she says it
    (S[1], 614, 1176, 2.7), (S[3] - 0.05, 620, 1178, 2.8),                 # 2 close over her shoulder: the shrug, the bulb dies
    (S[3] + 0.6, 548, 1110, 1.2), (S[4] - 0.1, 548, 1112, 1.24),           # 3 wide: he takes it
    (S[5] - 0.1, 552, 1100, 1.42),                                         #   a slow push-in as the string lights up
    (S[5] + 0.4, 580, 1156, 1.58), (S[6] - 0.1, 586, 1160, 1.64),          # 4 medium: she laughs, leans in
    (S[6] + 1.3, 545, 700, 0.62), (S[7] - 0.25, 545, 690, 0.60),           # 5 crane up into the sky: why it works
    (S[7] + 0.85, 556, 1150, 1.5), (DUR, 556, 1146, 1.58),                 # 6 down to the couple: resolution
])


def talk(t, t0, t1, k=1.0):
    """her hand while she speaks: an open hand that rises and turns with the phrasing."""
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def laugh(t, t0, d=0.8):
    """a laugh: a quick bounce of head and shoulders that settles."""
    if t < t0 - 0.2: return 0.0
    e = cl((t - (t0 - 0.2)) / 0.3) * math.exp(-max(0.0, t - (t0 + d)) / 0.6)
    return e * abs(math.sin((t - t0) * 11.0))


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    g0, tg0 = talk(t, T_YOURE - 0.1, E[0] + 0.1, 0.85)
    gl, tgl = talk(t, T_CONF + 0.3, DUR, 0.45)
    g, tg = max((g0, tg0), (gl, tgl), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    # ---- she says it, turned to him, laughing
    A.yaw = 0.8 * io((t + 0.2) / 0.4); A.lean = 4 * io(t / 0.6)
    l0 = laugh(t, S[0] + 0.1, 0.6)
    A.pitch = -0.2 * l0; A.shrug = 0.7 * l0
    # ---- "not really": the compliment has nowhere to land; she turns back to the view and settles
    off = io((t - (T_NOWHERE - 0.3)) / 0.7) * (1 - io((t - (T_MAKE - 0.1)) / 0.5))
    A.yaw -= 1.0 * off; A.lean -= 6 * off; A.pitch += 0.14 * off
    A.slump = 0.4 * io((t - (T_LANDW - 0.1)) / 0.7) * (1 - io((t - (T_MAKE - 0.1)) / 0.5))
    A.pitch += 0.12 * pulse(t, T_REALLY, 0.5)                              # a small drop of the head at "really"
    # ---- "you make it easy": she turns back to him, laughs, leans in
    if t > T_MAKE - 0.15:
        back = back_out((t - (T_MAKE - 0.15)) / 0.5, 1.15)
        A.yaw = lerp(A.yaw, 0.95, cl(back)); A.slump = 0.0
        lg = laugh(t, T_EASY + 0.15)
        A.pitch = -0.08 * pulse(t, T_MAKE, 0.5) - 0.28 * lg; A.shrug = 0.85 * lg
        A.lean = 4 + 4 * io((t - (T_CONF - 0.2)) / 0.7) + 2 * io((t - S[7]) / 1.0)
    # ---- him: a glance as she says it; the shrug and a small shake of the head; eyes down
    B.yaw = -0.3 * pulse(t, T_YOURE - 0.1, 1.4)
    dodge = io((t - (T_HAHA - 0.15)) / 0.3) * (1 - io((t - (T_TAKE - 0.1)) / 0.5))
    B.shrug = 0.7 * pulse(t, T_HAHA - 0.05, 0.45) + 0.5 * pulse(t, T_NOT - 0.05, 0.5)
    B.yaw += 0.16 * math.sin((t - T_NOT) * 2 * math.pi * 3.2) * pulse(t, T_NOT - 0.05, 0.7) + 0.25 * dodge
    B.pitch = 0.3 * dodge * io((t - T_NOT) / 0.4)
    B.slump = 0.3 * io((t - T_NOWHERE) / 0.6) * (1 - io((t - (T_TAKE - 0.05)) / 0.5))
    # ---- "take it, and smile": he stops, a breath, straightens, head up
    B.shrug -= 0.25 * pulse(t, T_TAKE + 0.1, 1.1)
    B.pitch -= 0.1 * pulse(t, T_SMILE - 0.1, 1.0)
    # ---- "thank you": he turns to her, one small nod; "you make it easy"
    if t > T_THANK - 0.25:
        turn = back_out((t - (T_THANK - 0.25)) / 0.45, 1.2)
        B.yaw = -0.82 * cl(turn)
        B.pitch = 0.13 * pulse(t, T_THANK, 0.45) + 0.06 * pulse(t, T_EASY - 0.05, 0.45)
        if t > T_CONF: B.pitch += 0.08 * math.sin((t - T_CONF) * 3.8) * cl((t - T_CONF) / 0.8)
    B.lean = -3 * io((t - T_THANK) / 0.6) - 3 * io((t - T_CONF) / 0.8) - 2 * io((t - S[7]) / 1.0)
    return A, B


def hair_lag(t):
    return 0.6 * pulse(t, T_MAKE, 0.6) - 0.4 * pulse(t, T_NOWHERE, 0.8) + 0.3 * laugh(t, T_EASY + 0.15) + 0.2 * laugh(t, S[0] + 0.1, 0.6)


# ---------------------------------------------------------------- the string of café lights: the signature
POSTS = (150, 930); TOP = 958; SAG = 92
NB = 13
BX = np.linspace(196, 884, NB)
MID = NB // 2                                        # the bulb between them: her compliment


def wire_y(x):
    u = (x - 540) / ((POSTS[1] - POSTS[0]) / 2)
    return TOP + SAG * (1 - u * u)


def bulb_k(i, t):
    """brightness of bulb i at time t (0 off .. 1 lit)."""
    if i == MID:
        on = ease_out((t - (T_FUNNY + 0.05)) / 0.35)
        fl = 1.0
        if t > T_NOT - 0.1:                                              # it flickers at "not really" and dies at "land"
            fl = 0.55 + 0.45 * (0.5 + 0.5 * math.sin((t - T_NOT) * 37)) * (0.5 + 0.5 * math.sin((t - T_NOT) * 13))
            fl *= 1 - io((t - (T_LANDW - 0.15)) / 0.45)
        k = on * fl
        if t > T_THANK - 0.02:
            k = max(k, ease_out((t - (T_THANK - 0.02)) / 0.25))
        return k
    t_on = T_THANK + 0.18 + 0.13 * abs(i - MID) + 0.02 * ((i * 7) % 3)    # from the middle out to both posts
    return ease_out((t - t_on) / 0.22) * (1 - 0.06 * math.sin(t * 2.3 + i))


def string_shape(mask, v):
    for px in POSTS:
        fill(mask, v.pts(tube([(px, 1430), (px, 1180), (px + (6 if px < 540 else -6), TOP - 6)], [6, 5, 4.5])))
        fill(mask, v.pts(blob(px, TOP - 8, 8, 6, n=8)))
    xs = np.linspace(POSTS[0], POSTS[1], 60)
    P = v.pts(np.stack([xs, [wire_y(x) for x in xs]], 1))
    cv2.polylines(mask, [np.round(P * D.SC).astype(np.int32).reshape(-1, 1, 2)], False, 255,
                  max(1, int(round(2.2 * v.s()))), lineType=cv2.LINE_AA, shift=D.SH)
    for x in BX:                                                         # the bulbs, unlit: small dark glass
        y = wire_y(x)
        fill(mask, v.pts(tube([(x, y), (x, y + 10)], [1.6, 1.6])))
        fill(mask, v.pts(blob(x, y + 18, 7, 9, n=10)))


def string_lights(base, v, t):
    pts = []
    for i, x in enumerate(BX):
        k = bulb_k(i, t)
        if k > 0.01:
            sx, sy = v.p(x, wire_y(x) + 18); pts.append((sx, sy, k))
    if not pts: return base
    r = 10 * v.s()
    solo = 1 - cl((t - T_THANK - 0.2) / 0.6)                            # alone, her bulb carries a wide warm halo
    m = BX[MID]; k0 = bulb_k(MID, t)
    if solo > 0.01 and k0 > 0.01:
        hx, hy = v.p(m, wire_y(m) + 18)
        base = D.glow_points(base, [(hx, hy, k0 * solo)], col=(255, 190, 110), r=r * 7, a=0.45)
    base = D.glow_points(base, [(x, y, k * 0.7) for x, y, k in pts], col=(255, 196, 120), r=r * 3.2, a=0.7)
    return D.glow_points(base, pts, col=(255, 238, 192), r=r * 1.15, a=1.0)


def lit(t):
    return float(np.mean([bulb_k(i, t) for i in range(NB)]))


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 1, 3, 4, 5, 6, 7, 8), max_words=8)
PHR = sorted(PHR + [(S[1] - 0.06, T_HAHA - 0.08, "Most men say:"),
                    (S[5] - 0.06, min(E[5] + 0.6, S[6] - 0.1), "Confident, warm, and it gives her credit too.")])


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    L = lit(t)
    glow = smooth((t - (T_THANK + 0.3)) / 1.8)
    base = D.mix_sky(PRESET, "sunset", 0.35 * glow)
    base = D.clouds(base, v, t)
    cool = smooth((t - (T_NOWHERE - 0.2)) / 0.6) * (1 - smooth((t - (T_THANK - 0.1)) / 0.8))
    sx, sy = v.p(560, 1200 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.12 * glow), 0.8 * v.s(0.15))
    base = D.city(base, v, t, PRESET, 0.35 * glow)
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    string_shape(fig, v)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    terrace(fig, v)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.3 * glow))
    base, _ = layer_fill(base, grass(t, 11, 40, 1566, 40, 120), 1.3, v, INK, 1.0, blur=max(0.0, (z - 1.7) * 2.2))
    if cool > 0.01: base = base * (1 - 0.08 * cool) + np.array([150, 150, 160], np.float32) * (0.08 * cool)
    if L > 0.01: base = base + np.array([12, 6, -3], np.float32) * L
    base = string_lights(base, v, t)
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    D.series_tag(layer, t, META.get("law"), col=LABEL)
    if t < S[1] + 0.1:                                                     # her compliment, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        o = S[1] - 0.2
        D.words_line(layer, ["\u201cYou're", "actually"], ws[2:4], 330, 104, TXT, t=t, out=o)
        D.words_line(layer, ["really", "funny.\u201d"], ws[4:6], 450, 104, TXT, t=t, out=o)
        k = ease_out(t / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "SHE SAYS", 272, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    if T_HAHA - 0.05 <= t < S[3]:                                          # the dodge, flat, over him
        ws = [w["start"] for w in LN[1]["words"]]
        D.words_line(layer, ["\u201cHaha,", "not", "really.\u201d"], ws[3:6], 400, 82, SOFT, t=t, out=S[3] - 0.35, cx=640)
    if T_TAKE - 0.05 <= t < T_THANK - 0.15:                                # the instruction, held through the pause
        ws = [w["start"] for w in LN[3]["words"]]
        D.words_line(layer, ["Take", "it,", "and", "smile."], ws[:4], 380, 104, TXT, t=t, out=T_THANK - 0.45)
    if T_THANK - 0.05 <= t < S[6] - 0.2:                                   # what he says, large
        ws = [w["start"] for w in LN[4]["words"]]
        o = S[6] - 0.5
        D.words_line(layer, ["\u201cThank", "you."], ws[:2], 330, 104, TXT, t=t, out=o)
        D.words_line(layer, ["You", "make", "it", "easy.\u201d"], ws[2:6], 450, 104, TXT, t=t, out=o)
        ka = ease_out((t - (T_THANK - 0.05)) / 0.3) * (1 - cl((t - o) / 0.3))
        D.line(layer, "TAKE IT INSTEAD", 272, 26, LABEL, 0.9 * ka, face=D.F_ISB, track=6)
    la = ease_out((t - (T_BRUSH - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_BRUSH - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_TAKING - 0.1)) / 0.4) * la
        D.line(layer, "Brushing it off pushes her away.", 436, 70, TXT, k1)
        D.line(layer, "Taking it shows you're at ease.", 520, 70, TXT, k2)
    if t >= T_DONT - 0.05:                                                 # the close
        D.words_line(layer, "Don't argue with a compliment.".split(), [w["start"] for w in LN[7]["words"]][:5], 300, 70, TXT, t=t)
        D.words_line(layer, "Take it.".split(), [w["start"] for w in LN[7]["words"]][5:7], 390, 70, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT, y=500)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
