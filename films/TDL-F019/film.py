"""LAW 18: PLAY WITH WHAT SHE SAYS. "Look, a bird." v7 standard (DUSK engine): the lakeside bench in rose light.

  BEFORE  "I'm a terrible cook."  She turns to him, a small self-mocking shrug, her hand open.
          "Most men reassure her: I'm sure you're not." (close over her shoulder) He turns to her, earnest, nodding;
          the flat words arrive over him. "Kind. Safe. And the spark goes flat": a polite nod, she turns back to the lake.
  AFTER   "Play with it instead." A beat: he looks at the lake, a sly tilt of the head.
          "Then I'm bringing snacks. Just in case." He turns to her, shrugs on "snacks", tilts on "case".
          She laughs and nudges his shoulder (he rocks with it), and two swallows rise from the lake and chase each other
          up across the sun (the signature moment).
  WHY     The camera cranes up into the sky with the swallows while the survey is spoken (Chick et al., 2012), caveat on screen.
  CLOSE   Back down to the couple leaning in, the glitter on the lake. "Don't fix what she says. Play with it."
          Follow for the next law.
Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, bench, light_figures, layer_fill, grass, fill, rot,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_COOK = D.wt(TM, 0, "cook"); T_SURE = D.wt(TM, 1, "sure"); T_IMS = LN[1]["words"][4]["start"]
T_KIND = S[2]; T_FLAT = D.wt(TM, 2, "flat"); T_SPARK = D.wt(TM, 2, "spark")
T_PLAY = S[3]; T_THEN = S[4]; T_SNACK = D.wt(TM, 4, "snacks"); T_CASE = D.wt(TM, 4, "case")
T_LAUGH = S[5]; T_BACK = D.wt(TM, 5, "plays")
T_PLAYF = D.wt(TM, 6, "playful"); T_TOP = D.wt(TM, 6, "top")
T_FIX = S[7]; T_PW = S[8]; T_END = E[8]
DUR = round(T_END + 2.1, 2)
COVER_T = round(S[8] + 0.5, 2)                      # the cover: leaning in after the laugh, the swallows high in the sky
A_HIP, B_HIP = (430, 1412), (652, 1412)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 556, 1170, 1.48), (S[1] - 0.01, 572, 1172, 1.62),              # 1 medium: she jokes about herself
    (S[1], 614, 1176, 2.7), (S[3] - 0.05, 622, 1180, 2.82),                # 2 close over her shoulder: the reassurance
    (S[3] + 0.8, 570, 1140, 1.34), (S[6] - 0.1, 576, 1132, 1.42),          # 3 medium-wide: the playful line, the swallows
    (S[6] + 1.3, 545, 700, 0.62), (S[7] - 0.25, 545, 690, 0.60),           # 4 crane up into the sky: why it works
    (S[7] + 0.85, 556, 1150, 1.5), (DUR, 556, 1146, 1.58),                 # 5 down to the couple
])


def talk(t, t0, t1, k=1.0):
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def laugh(t):
    if t < T_LAUGH - 0.2: return 0.0
    e = cl((t - (T_LAUGH - 0.2)) / 0.3) * math.exp(-max(0.0, t - (T_LAUGH + 0.6)) / 0.7)
    return e * abs(math.sin((t - T_LAUGH) * 11.0))


def nudge(t):
    """her shoulder into his: a quick lean toward him that springs back."""
    return pulse(t, T_LAUGH + 0.15, 0.55)


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    g0, tg0 = talk(t, S[0], E[0] + 0.2, 0.8)
    g5, tg5 = talk(t, T_BACK - 0.1, S[6] + 0.6, 0.9)                       # "plays right back": her hand, mid-joke
    gl, tgl = talk(t, S[7] + 0.4, DUR, 0.4)
    g, tg = max((g0, tg0), (g5, tg5), (gl, tgl), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    A.yaw = 0.72 * io((t + 0.2) / 0.4); A.lean = 4 * io(t / 0.6)
    A.shrug = 0.5 * pulse(t, T_COOK - 0.1, 0.55)                           # a small self-mocking shrug on "cook"
    A.roll = -5 * pulse(t, S[0] + 0.2, 0.9)
    # ---- the reassurance: she nods politely, then turns back to the lake
    A.pitch = 0.16 * pulse(t, T_KIND - 0.05, 0.45)
    off = io((t - (T_SPARK - 0.15)) / 0.6) * (1 - io((t - (T_SNACK - 0.1)) / 0.4))
    A.yaw -= 0.9 * off; A.lean -= 6 * off; A.pitch += 0.14 * off
    A.slump = 0.4 * io((t - T_FLAT) / 0.6) * (1 - io((t - (T_SNACK - 0.1)) / 0.5))
    # ---- "snacks": she turns back to him; she laughs and nudges his shoulder, then stays leaning in
    if t > T_SNACK - 0.15:
        back = back_out((t - (T_SNACK - 0.1)) / 0.5, 1.15)
        A.yaw = lerp(A.yaw, 0.95, cl(back)); A.slump = 0.0
        lg = laugh(t)
        A.pitch = -0.26 * lg - 0.12 * pulse(t, T_SNACK, 0.5); A.shrug = 0.85 * lg
        A.lean = 4 + 9 * nudge(t) + 4 * io((t - (T_LAUGH + 0.5)) / 0.8) + 2 * io((t - S[7]) / 1.0)
    # ---- him: earnest reassurance, a sly beat, then he plays
    earn = io((t - (S[1] + 0.3)) / 0.4) * (1 - io((t - (T_FLAT - 0.1)) / 0.5))
    B.yaw = 0.2 * pulse(t, S[0] + 0.3, 0.9) - 0.65 * earn
    B.lean = -4 * earn
    B.pitch = 0.16 * (pulse(t, T_SURE - 0.05, 0.3) + pulse(t, T_SURE + 0.3, 0.3)) * earn   # two earnest nods
    B.slump = 0.25 * io((t - T_FLAT) / 0.5) * (1 - io((t - (T_PLAY + 0.4)) / 0.5))
    sly = pulse(t, T_PLAY - 0.1, 1.1)
    B.roll = 7 * sly; B.pitch += 0.12 * pulse(t, T_PLAY - 0.1, 0.5) - 0.1 * pulse(t, T_PLAY + 0.4, 0.6)
    if t > T_THEN - 0.15:
        turn = back_out((t - (T_THEN - 0.15)) / 0.45, 1.2)
        B.yaw = -0.82 * cl(turn)
        B.shrug = 0.7 * pulse(t, T_SNACK - 0.05, 0.55)
        B.roll = 8 * pulse(t, T_CASE - 0.1, 0.7)                           # "just in case": a deadpan tilt
        B.lean = -3 * io((t - T_THEN) / 0.6) + 5 * pulse(t, T_LAUGH + 0.23, 0.6) - 3 * io((t - (T_LAUGH + 0.8)) / 0.8) - 2 * io((t - S[7]) / 1.0)
        if t > T_LAUGH: B.pitch = -0.12 * pulse(t, T_LAUGH + 0.2, 0.8) + 0.07 * math.sin((t - T_LAUGH) * 3.8) * cl((t - T_BACK) / 1.0)
    return A, B


def hair_lag(t):
    return 0.6 * pulse(t, T_SNACK, 0.6) - 0.4 * pulse(t, T_SPARK, 0.8) + 0.3 * laugh(t) - 0.5 * nudge(t)


# ---------------------------------------------------------------- two swallows: the signature moment
T_SW = T_LAUGH - 0.05
SW_D = 0.3                                                                 # depth of their plane (between hills and sky)


def swallow(cx, cy, head, flap, s):
    """a swallow seen from below: slim body, swept wings that beat, a forked tail. Local x is the heading."""
    f = 0.45 + 0.55 * abs(math.sin(flap))
    pts = [(16, 0), (9, -3), (6, -6), (-2, -18 * f), (-16, -40 * f), (-9, -24 * f), (-5, -5), (-12, -3), (-30, -10),
           (-17, 0), (-30, 10), (-12, 3), (-5, 5), (-9, 24 * f), (-16, 40 * f), (-2, 18 * f), (6, 6), (9, 3)]   # scythe wings swept back
    return [(cx + s * x2, cy + s * y2) for x2, y2 in (rot(p, head) for p in pts)]


def swallows(t):
    """two birds rise from the lake beside him and spiral round each other up across the sun, then drift high."""
    if t < T_SW: return []
    u = cl((t - T_SW) / 3.6)
    ux, uy = io(u), ease_out(u)                                            # up first, then across: they clear his head
    cx = lerp(990, 560, ux) + 24 * math.sin((t - T_SW) * 0.9) * ux
    cy = lerp(1240, 910, uy)
    gone = io((t - (T_FIX - 0.6)) / 2.6)                                    # the close: they fly off together, high left
    cx -= 1000 * gone; cy -= 320 * gone
    out = []
    for k, ph in ((0, 0.0), (1, math.pi)):
        w = 3.1; a = (t - T_SW) * w + ph; r = 26 + 26 * u
        x = cx + r * math.cos(a); y = cy + 0.6 * r * math.sin(a)
        vx = -r * w * math.sin(a) - 120 * (1 - u); vy = 0.6 * r * w * math.cos(a) - 200 * (1 - u)
        out.append(swallow(x, y, math.atan2(vy, vx), (t - T_SW) * 14 + ph, 1.45 + 0.15 * u))
    return out


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 1, 2, 4, 6, 7, 8))
T_AND = D.wt(TM, 2, "and")
PHR += [(S[2] - 0.06, T_AND - 0.08, "Kind. Safe."), (T_AND - 0.06, E[2] + 0.5, "And the spark goes flat.")]
_w6 = LN[6]["words"]; _g = [(0, 3), (3, 6), (6, 8), (8, 12), (12, len(_w6))]
PHR6 = [(_w6[a]["start"] - 0.06, (_w6[b]["start"] - 0.08) if b < len(_w6) else _w6[-1]["end"] + 0.5, " ".join(w["word"] for w in _w6[a:b])) for a, b in _g]
PHR = sorted(PHR + PHR6 + [(S[1] - 0.06, T_IMS - 0.08, "Most men reassure her:")])


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    base = D.sky(PRESET)
    base = D.clouds(base, v, t)
    warm = smooth((t - (T_SNACK + 0.1)) / 1.2)
    cool = smooth((t - (T_SPARK - 0.1)) / 0.6) * (1 - smooth((t - (T_SNACK - 0.1)) / 0.8))
    sx, sy = v.p(548, 1206 + 24 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.2 * warm), 0.8 * v.s(0.15))
    base = D.lakeside(base, v, t, PRESET, glitter=(1 - 0.5 * cool) * (1 + 0.4 * warm), sun_x=548)
    sw = swallows(t)
    if sw:
        base, swm = layer_fill(base, sw, SW_D, v, (44, 30, 28), 0.95)
        base = light_figures(base, swm, (sx, sy), 0.5)                     # a thin rim of sun on their wings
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
    if t < S[1] + 0.1:                                                     # what she says, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        D.words_line(layer, ["\u201cI'm", "a"], ws[:2], 340, 104, TXT, t=t, out=S[1] - 0.2)
        D.words_line(layer, ["terrible", "cook.\u201d"], ws[2:4], 460, 104, TXT, t=t, out=S[1] - 0.2)
        k = ease_out(t / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "SHE SAYS", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    if T_IMS - 0.05 <= t < S[3]:                                           # the reassurance, flat, over him
        ws = [w["start"] for w in LN[1]["words"]]
        D.words_line(layer, ["\u201cI'm", "sure", "you're", "not.\u201d"], ws[4:8], 520, 82, SOFT, t=t, out=S[3] - 0.35, cx=600)
    if T_THEN - 0.05 <= t < S[6] - 0.2:                                    # the playful line, large
        ws = [w["start"] for w in LN[4]["words"]]
        D.words_line(layer, ["\u201cThen", "I'm"], ws[:2], 330, 104, TXT, t=t, out=S[6] - 0.5)
        D.words_line(layer, ["bringing", "snacks."], ws[2:4], 450, 104, TXT, t=t, out=S[6] - 0.5)
        D.words_line(layer, ["Just", "in", "case.\u201d"], ws[4:7], 580, 82, TXT, t=t, out=S[6] - 0.5)
    la = ease_out((t - (S[6] - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works: the survey, with its caveat
        D.line(layer, "ONE SURVEY", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_PLAYF - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_TOP - 0.05)) / 0.4) * la
        D.line(layer, "Women ranked playful", 436, 74, TXT, k1)
        D.line(layer, "near the top.", 520, 74, TXT, k2)
        fa = la * ease_out((t - (T_TOP + 0.5)) / 0.5)
        D.line(layer, "Chick et al., 2012 \u00b7 one student survey, not a rule", 604, 30, (70, 52, 40), fa, face=D.F_IM)
    if t >= T_FIX - 0.05:                                                  # the close
        D.words_line(layer, "Don't fix what she says.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "Play with it.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
        ca = ease_out((t - (T_END + 0.3)) / 0.5)
        D.line(layer, "Follow for the next law.", 520 + 12 * (1 - ca), 60, (52, 36, 26), ca)
        sa = ease_out((t - (T_END + 0.8)) / 0.5)
        D.line(layer, "THE DATING LENS", 620, 24, (70, 52, 40), 0.85 * sa, face=D.F_ISB, track=8)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
