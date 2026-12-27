"""LAW 19: ANSWER IT CALMLY. "Look, a bird." v7 standard (DUSK engine): a cafe terrace above the city at dusk.

  BEFORE  "So, what are you looking for?"  She turns to him, a curious tilt of the head, her hand open.
          "Most men dodge it: just seeing where it goes." (close over her shoulder) He shrugs and looks off at the city;
          the flat words arrive over him. "It sounds safe. It says nothing": a polite nod, she turns back to the city.
  AFTER   "Answer it calmly instead." A beat: he breathes, his shoulders settle, he turns to her.
          "Something real. No rush to get there." Steady, one small nod on "real", no shrug.
          She turns to him and smiles, and the string of lights over the terrace comes on bulb by bulb, from her to him
          and out along the wire (the signature moment).
  WHY     The camera cranes up past the lights into the sky: "you know what you want, and you don't need it tonight".
  CLOSE   Back down to the couple leaning in under the lights. "Vague keeps her guessing. Clear lets her choose you." Follow for a new law every day (spoken), Law 20 is next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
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
T_LOOK = D.wt(TM, 0, "looking"); T_JUST = D.wt(TM, 1, "just"); T_GOES = D.wt(TM, 1, "goes")
T_SAFE = D.wt(TM, 2, "safe"); T_NOTH = D.wt(TM, 2, "nothing")
T_CALM = S[3]; T_SOME = S[4]; T_REAL = D.wt(TM, 4, "real"); T_RUSH = D.wt(TM, 4, "rush")
T_SMILE = S[5]; T_KNOWS = D.wt(TM, 5, "knows")
T_YOU1 = LN[6]["words"][4]["start"]
T_VAG = S[7]; T_CC = S[8]; T_END = E[8]; T_FOL = S[9]
DUR = round(E[9] + 1.6, 2)
COVER_T = round(S[8] + 0.6, 2)                      # the cover: leaning in under the lit string of lights
A_HIP, B_HIP = (430, 1412), (652, 1412)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 556, 1170, 1.48), (S[1] - 0.01, 572, 1172, 1.62),              # 1 medium: she asks
    (S[1], 614, 1176, 2.7), (S[3] - 0.05, 622, 1180, 2.82),                # 2 close over her shoulder: the dodge
    (S[3] + 0.8, 560, 1140, 1.34), (S[6] - 0.1, 566, 1132, 1.42),          # 3 medium-wide: the calm answer, the lights
    (S[6] + 1.3, 545, 700, 0.62), (S[7] - 0.25, 545, 690, 0.60),           # 4 crane up past the lights into the sky
    (S[7] + 0.85, 556, 1150, 1.5), (DUR, 556, 1146, 1.58),                 # 5 down to the couple under the lights
])


def talk(t, t0, t1, k=1.0):
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    g0, tg0 = talk(t, S[0], E[0] + 0.2, 0.8)
    gl, tgl = talk(t, S[7] + 0.4, DUR, 0.4)
    g, tg = max((g0, tg0), (gl, tgl), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    A.yaw = 0.72 * io((t + 0.2) / 0.4); A.lean = 4 * io(t / 0.6)
    A.roll = -6 * pulse(t, T_LOOK - 0.15, 0.9)                             # a curious tilt on "looking for"
    # ---- the dodge: a polite nod on "safe", then she turns back to the city
    A.pitch = 0.16 * pulse(t, T_SAFE - 0.05, 0.45)
    off = io((t - (T_NOTH - 0.1)) / 0.6) * (1 - io((t - (T_SMILE - 0.15)) / 0.4))
    A.yaw -= 0.9 * off; A.lean -= 6 * off; A.pitch += 0.14 * off
    A.slump = 0.4 * io((t - T_NOTH) / 0.6) * (1 - io((t - (T_SMILE - 0.1)) / 0.5))
    # ---- "she smiles": she turns back to him, a small lift of the head, and leans in
    if t > T_SMILE - 0.2:
        back = back_out((t - (T_SMILE - 0.15)) / 0.5, 1.15)
        A.yaw = lerp(A.yaw, 0.95, cl(back)); A.slump = 0.0
        A.pitch = -0.2 * pulse(t, T_SMILE + 0.1, 0.7)
        A.lean = 4 + 4 * io((t - (T_SMILE + 0.3)) / 0.8) + 2 * io((t - S[7]) / 1.0)
    # ---- him: the shrug and the look away, a breath, then the calm answer, turned to her
    dodge = io((t - (T_JUST - 0.2)) / 0.4) * (1 - io((t - (T_CALM + 0.2)) / 0.5))
    B.yaw = 0.2 * pulse(t, S[0] + 0.3, 0.9) * (1 - dodge) + 0.22 * dodge  # glances to her as she asks; looks off as he dodges
    B.shrug = 0.75 * pulse(t, T_JUST - 0.1, 0.6)
    B.roll = 5 * pulse(t, T_GOES - 0.2, 0.8)
    B.pitch = 0.1 * dodge
    B.slump = 0.25 * io((t - T_NOTH) / 0.5) * (1 - io((t - (T_CALM + 0.3)) / 0.5))
    breath = pulse(t, T_CALM + 0.1, 1.0)                                   # the beat: a breath, the shoulders settle
    B.pitch -= 0.1 * breath; B.breath += 2.5 * breath
    if t > T_SOME - 0.2:
        turn = back_out((t - (T_SOME - 0.2)) / 0.5, 1.12)
        B.yaw = lerp(0.22 * (1 - io((t - T_CALM) / 0.6)), -0.82, cl(turn))
        B.pitch = 0.14 * pulse(t, T_REAL - 0.05, 0.45)                     # one small, steady nod on "real"
        B.lean = -3 * io((t - T_SOME) / 0.6) - 2 * io((t - T_SMILE) / 0.8) - 2 * io((t - S[7]) / 1.0)
    return A, B


def hair_lag(t):
    return 0.6 * pulse(t, T_SMILE, 0.6) - 0.4 * pulse(t, T_NOTH, 0.8)


# ---------------------------------------------------------------- the string of lights: the signature moment
WIRE_L, WIRE_R = (-140, 1004), (1240, 996)
SAG = 46


def wire_y(x):
    u = (x - WIRE_L[0]) / (WIRE_R[0] - WIRE_L[0])
    return lerp(WIRE_L[1], WIRE_R[1], u) + SAG * 4 * u * (1 - u)


BULBS = [(x, wire_y(x) + 16) for x in range(-100, 1240, 76)]
T_LIT = T_SMILE + 0.15


def bulb_on(t, x):
    """they come on from above her head, along the wire to him and outward, one by one."""
    d = abs(x - 470) / 76.0
    return ease_out((t - (T_LIT + 0.11 * d)) / 0.25)


def lights_plane(mask, v):
    xs = np.linspace(WIRE_L[0], WIRE_R[0], 40)
    pts = [(x, wire_y(x)) for x in xs]
    fill(mask, v.pts(tube(pts, [1.6] * len(pts), 2)))
    for x, y in BULBS:
        fill(mask, v.pts(tube([(x, y - 16), (x, y - 6)], [1.2, 1.2], 2)))
        fill(mask, v.pts(blob(x, y, 6, 8, 0, n=8)))
    for px, top in ((WIRE_L[0] + 10, WIRE_L[1] - 10), (WIRE_R[0] - 10, WIRE_R[1] - 10)):   # the two poles
        fill(mask, v.pts([(px - 6, 1500), (px - 5, top), (px + 5, top), (px + 6, 1500)]))


def bulbs_glow(base, v, t):
    pts = []
    for x, y in BULBS:
        k = bulb_on(t, x)
        if k > 0.01:
            sx, sy = v.p(x, y)
            pts.append((sx, sy, k * (0.85 + 0.15 * math.sin(t * 2.3 + x))))
    if not pts: return base
    return D.glow_points(base, pts, (255, 214, 150), r=17 * v.s(), a=1.0)


# ---------------------------------------------------------------- captions (lines not shown as typography)
PHR = D.phrases(TM, skip=(0, 1, 4, 6, 7, 8, 9))
_w6 = LN[6]["words"]
PHR += [(S[1] - 0.06, T_JUST - 0.08, "Most men dodge it:"),
        (S[6] - 0.06, T_YOU1 - 0.08, "It reads as confident:")]
PHR = sorted(PHR)
PHR = [(s0, min(e, PHR[i + 1][0] - 0.08) if i + 1 < len(PHR) else e, x) for i, (s0, e, x) in enumerate(PHR)]   # one caption at a time


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    lights = smooth((t - (T_LIT + 0.4)) / 2.4)
    base = D.sky(PRESET)
    base = D.clouds(base, v, t)
    warm = smooth((t - (T_SMILE + 0.1)) / 1.2)
    cool = smooth((t - (T_NOTH - 0.1)) / 0.6) * (1 - smooth((t - (T_SMILE - 0.1)) / 0.8))
    sx, sy = v.p(560, 1200 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm), 0.8 * v.s(0.15))
    base = D.city(base, v, t, PRESET, lights)
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    terrace(fig, v)
    lights_plane(fig, v)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    base = bulbs_glow(base, v, t)
    base, _ = layer_fill(base, grass(t, 11, 40, 1566, 40, 120), 1.3, v, INK, 1.0, blur=max(0.0, (z - 1.7) * 2.2))
    if cool > 0.01: base = base * (1 - 0.07 * cool) + np.array([150, 150, 160], np.float32) * (0.07 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    D.series_tag(layer, t, META.get("law"), col=LABEL)
    if t < S[1] + 0.1:                                                     # her question, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        D.words_line(layer, ["\u201cSo,", "what", "are", "you"], ws[:4], 340, 104, TXT, t=t, out=S[1] - 0.2)
        D.words_line(layer, ["looking", "for?\u201d"], ws[4:6], 460, 104, TXT, t=t, out=S[1] - 0.2)
        k = ease_out(t / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "SHE ASKS", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    if T_JUST - 0.05 <= t < S[3]:                                          # the dodge, flat, over him
        ws = [w["start"] for w in LN[1]["words"]][4:]
        D.words_line(layer, ["\u201cJust", "seeing"], ws[:2], 330, 82, SOFT, t=t, out=S[3] - 0.35, cx=620)
        D.words_line(layer, ["where", "it", "goes.\u201d"], ws[2:5], 420, 82, SOFT, t=t, out=S[3] - 0.35, cx=620)
    if T_SOME - 0.05 <= t < S[6] - 0.2:                                    # the calm answer, large
        ws = [w["start"] for w in LN[4]["words"]]
        D.words_line(layer, ["\u201cSomething", "real."], ws[:2], 330, 104, TXT, t=t, out=S[6] - 0.5)
        D.words_line(layer, ["No", "rush"], ws[2:4], 450, 104, TXT, t=t, out=S[6] - 0.5)
        D.words_line(layer, ["to", "get", "there.\u201d"], ws[4:7], 580, 82, TXT, t=t, out=S[6] - 0.5)
    la = ease_out((t - (T_YOU1 - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        ws = [w["start"] for w in _w6]
        D.words_line(layer, ["You", "know", "what", "you", "want."], ws[4:9], 436, 74, TXT, t=t, out=S[7] - 0.45)
        D.words_line(layer, ["You", "don't", "need", "it", "tonight."], ws[10:15], 520, 74, TXT, t=t, out=S[7] - 0.45)
    if t >= T_VAG - 0.05:                                                  # the close
        D.words_line(layer, "Vague keeps her guessing.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "Clear lets her choose you.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=LABEL)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
