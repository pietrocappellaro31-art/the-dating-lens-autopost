"""LAW 15: ASK THE FOLLOW-UP. The first law in the "Look, a bird." v7 standard (DUSK engine).

A rooftop terrace above the city at golden hour; the couple seen from behind, two cups on the parapet.
  BEFORE  "I just got back from Lisbon."  She turns to him, talking with her hands. He is on his phone.
          "Most men answer: nice." (close-up over her shoulder) His head lifts for a beat, then drops back to the screen.
          "And the moment dies." Her hand comes down, she looks away at the city, her shoulders settle.
  AFTER   "Ask the second question." He puts the phone away and straightens.
          "What made you go?" He turns to her. She turns back to him, lifts, and starts telling the story with her hands.
  WHY     The camera cranes up into the sky: a stream of small question marks rises from the two of them while the study
          is spoken (Huang et al., 2017), with its caveat on screen.
  CLOSE   Back down to the couple leaning in; the city's windows light up. "Her first answer is the door. The follow-up
          walks through it." Follow for the next law.
Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, terrace, light_figures, glow_points, layer_fill, grass,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
META = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_LIS = D.wt(TM, 0, "lisbon"); T_NICE = D.wt(TM, 1, "nice"); T_DIES = D.wt(TM, 2, "dies")
T_SEC = D.wt(TM, 3, "second"); T_WHAT = S[4]; T_STORY = D.wt(TM, 5, "story")
T_HARV = D.wt(TM, 6, "harvard"); T_FOLLOW = D.wt(TM, 6, "follow"); T_SECOND = D.wt(TM, 6, "second")
T_DOOR = S[7]; T_WALK = S[8]; T_END = E[8]
DUR = round(T_END + 2.1, 2)
COVER_T = round(S[8] + 0.6, 2)                      # the cover: the closing shot, leaning in, the city lights coming on
A_HIP, B_HIP = (430, 1412), (652, 1412)

CAM = Cam([
    (0.00, 556, 1170, 1.48), (S[1] - 0.01, 572, 1172, 1.64),              # 1 medium: she tells him
    (S[1], 614, 1176, 2.7), (S[3] - 0.05, 622, 1180, 2.82),                # 2 close over her shoulder: "nice"
    (S[3] + 0.8, 548, 1150, 1.36), (S[6] - 0.1, 548, 1142, 1.44),          # 3 medium-wide: the second question
    (S[6] + 1.3, 545, 700, 0.62), (S[7] - 0.25, 545, 690, 0.60),           # 4 crane up into the sky: why it works
    (S[7] + 0.85, 552, 1150, 1.5), (DUR, 552, 1146, 1.58),                 # 5 down to the couple: resolution
])


def talk(t, t0, t1, k=1.0):
    """her hands while she talks: an open hand that rises and turns with the phrasing."""
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (600 + 36 * math.sin(t * 5.1), 1150 - 46 * abs(math.sin(t * 3.7)) - 20 * math.sin(t * 1.9))


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    # ---- she tells him, turned to him, talking with her hands
    g0, tg0 = talk(t, S[0], E[0] + 0.3)
    g5, tg5 = talk(t, T_WHAT + 0.7, S[7] + 0.4)
    gl, tgl = talk(t, S[7] + 0.4, DUR, 0.45)
    g, tg = max((g0, tg0), (g5, tg5), (gl, tgl), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    A.shrug = 0.5 * pulse(t, T_LIS - 0.1, 0.45) + 0.35 * pulse(t, T_STORY - 0.1, 0.5)
    A.yaw = 0.72 * io((t + 0.2) / 0.4)
    A.lean = 4 * io(t / 0.6)
    # ---- "nice": it lands, her hand comes down, she looks away at the city, her shoulders settle
    off = io((t - (T_NICE + 0.35)) / 0.6) * (1 - io((t - (T_WHAT + 0.15)) / 0.4))
    A.yaw -= 0.7 * off; A.lean -= 6 * off; A.slump = 0.6 * io((t - (T_DIES - 0.2)) / 0.6) * (1 - io((t - (T_WHAT + 0.1)) / 0.5))
    A.pitch = 0.3 * off
    # ---- "what made you go?": she turns back to him, a small lift of surprise, then leans in to tell it
    back = back_out((t - (T_WHAT + 0.25)) / 0.5, 1.15)
    if t > T_WHAT:
        A.yaw = lerp(A.yaw, 0.95, cl(back)); A.pitch = -0.2 * pulse(t, T_WHAT + 0.3, 0.5)
        A.slump = min(A.slump, 0.0) - 0.15 * io((t - (T_WHAT + 0.3)) / 0.5)
        A.lean = 4 + 3 * io((t - (T_WHAT + 0.6)) / 0.8) + 2 * io((t - S[7]) / 1.0)
    # ---- him: on his phone until he chooses to ask
    away = io((t - (S[3] + 0.15)) / 0.5)
    B.phone = 1 - away; B.slump = 1 - io((t - (S[3] + 0.25)) / 0.55)
    B.pitch = 1.0 * (1 - away) - 0.45 * pulse(t, T_NICE - 0.15, 0.55) * (1 - away)       # the head lifts for a beat at "nice"
    turn = back_out((t - (T_WHAT - 0.15)) / 0.45, 1.2)
    B.yaw = -0.85 * cl(turn) if t > T_WHAT - 0.15 else -0.08 * pulse(t, T_NICE - 0.1, 0.5)
    B.lean = -4 * io((t - T_WHAT) / 0.6) - 3 * io((t - S[7]) / 1.0)
    if t > T_WHAT + 0.8:                                                                  # he listens: small nods
        B.pitch += 0.12 * math.sin((t - T_WHAT) * 4.4) * (0.5 + 0.5 * math.sin(t * 0.9))
    return A, B


def hair_lag(t):
    return 0.6 * pulse(t, T_WHAT + 0.3, 0.6) - 0.4 * pulse(t, T_NICE + 0.4, 0.8)


# ---------------------------------------------------------------- the question marks that rise while the study is spoken
QS = []
_r = np.random.default_rng(16)
for i, w in enumerate(LN[6]["words"]):
    if w["start"] < T_FOLLOW: continue
    QS.append(dict(t0=w["start"], x=545 + _r.uniform(-260, 260), y=_r.uniform(430, 920), sz=_r.uniform(70, 110), ph=_r.uniform(0, 6)))


def qmarks(layer, v, t):
    for q in QS:
        k = cl((t - q["t0"]) / 1.4)
        if k <= 0: continue
        fade = 1 - cl((t - (S[7] - 0.3)) / 0.5)
        x0, y0 = 548, 1110                                            # from between their heads
        x = lerp(x0, q["x"], io(k)) + 10 * math.sin(t * 1.3 + q["ph"]); y = lerp(y0, q["y"], io(k)) - 8 * math.sin(t * 0.9 + q["ph"])
        sx, sy = v.p(x, y); s_ = q["sz"] * (0.6 + 0.4 * io(k))
        D.paste(layer, D.text_sprite("?", D.F_IT, int(s_), (104, 62, 32, 255)), sx - s_ * 0.22, sy - s_ * 0.6, 0.9 * fade * cl(k * 3))


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 4, 7, 8))


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    lights = smooth((t - (S[7] - 0.2)) / 2.0)
    base = D.sky(PRESET)
    base = D.clouds(base, v, t)
    warm = smooth((t - (T_WHAT + 0.3)) / 1.2)
    cool = smooth((t - (T_NICE + 0.3)) / 0.6) * (1 - smooth((t - (T_WHAT + 0.1)) / 0.8))
    sx, sy = v.p(560, 1196 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm), 0.8 * v.s(0.15))
    base = D.city(base, v, t, PRESET, lights)
    # subject plane: parapet, cups, chairs and the couple, one silhouette with sunlight on its edges
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    terrace(fig, v)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    base, _ = layer_fill(base, grass(t, 11, 40, 1566, 40, 120), 1.3, v, INK, 1.0, blur=max(0.0, (z - 1.7) * 2.2))
    if cool > 0.01: base = base * (1 - 0.07 * cool) + np.array([150, 150, 160], np.float32) * (0.07 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    if SHOW_TEXT:
        typography(layer, t, v)
        qmarks(layer, v, t)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    col = INK
    # her line, in the sky above her, arriving with the voice
    if t < S[1] + 0.1:
        a = 1 - cl((t - (S[1] - 0.15)) / 0.25)
        w0 = LN[0]["words"]
        times = [w["start"] for w in w0]                            # "I just got back from Lisbon."
        D.words_line(layer, ["\u201cI", "just", "got", "back"], times[:4], 330, 104, col, t=t, out=S[1] - 0.2)
        D.words_line(layer, ["from", "Lisbon.\u201d"], times[4:6], 450, 104, col, t=t, out=S[1] - 0.2)
        k = ease_out((t - 0.0) / 0.3) * a
        D.line(layer, "SHE TELLS YOU", 282, 26, (96, 66, 44), 0.9 * k, face=D.F_ISB, track=6)
    # "nice": a small, flat word over him
    if T_NICE - 0.05 <= t < S[3]:
        a = ease_out((t - (T_NICE - 0.05)) / 0.25) * (1 - cl((t - (S[3] - 0.35)) / 0.3))
        D.line(layer, "\u201cNice.\u201d", 520, 92, (92, 76, 66), a, cx=700)
    # the second question, large, where her line was
    if T_WHAT - 0.05 <= t < S[5] + 0.6:
        a = 1 - cl((t - (S[5] + 0.3)) / 0.3)
        ws = LN[4]["words"]
        D.words_line(layer, ["\u201cWhat", "made", "you", "go?\u201d"], [w["start"] for w in ws][:4], 360, 112, col, t=t, out=S[5] + 0.3)
    # why it works: the study, with its caveat
    la = ease_out((t - (T_HARV - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:
        D.line(layer, "A HARVARD SPEED-DATING STUDY", 372, 30, (238, 214, 170) if PRESET == "dusk" else (96, 66, 44), la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_FOLLOW - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_SECOND - 0.05)) / 0.4) * la
        D.line(layer, "More follow-up questions,", 436, 74, col, k1)
        D.line(layer, "more second dates.", 520, 74, col, k2)
        fa = la * ease_out((t - (T_SECOND + 0.5)) / 0.5)
        D.line(layer, "Huang et al., 2017 \u00b7 a link, not a guarantee", 1128, 30, (70, 52, 40), fa, face=D.F_IM)
    # the close: the law, and the invitation with it
    if t >= T_DOOR - 0.05:
        D.words_line(layer, "Her first answer is the door.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, col, t=t)
        D.words_line(layer, "The follow-up walks through it.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, col, t=t)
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
