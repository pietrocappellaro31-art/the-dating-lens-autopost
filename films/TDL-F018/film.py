"""LAW 17: SHOW ONE HONEST FLAW. "Look, a bird." v7 standard (DUSK engine): a bench above the city at golden hour,
an unlit street lamp beside it.

  BEFORE  "What are you terrible at?"  She turns to him, playful, asking with her hand.
          "Most men say: nothing, really." (close over her shoulder) His chin lifts, a small proud shrug; the flat words
          arrive over him. "It sounds perfect, and it keeps her out": she turns back to the view, leans away.
  AFTER   "Tell her one small, true thing." A beat of hesitation: his head drops, then lifts.
          "I failed my driving test. Twice." He turns to her and shrugs on "Twice". She laughs (her head and shoulders
          bounce), turns to him and leans in, and the street lamp flickers on above them (the signature moment).
  WHY     The camera cranes up into the sky while the pratfall study is spoken (Aronson et al., 1966), caveat on screen.
  CLOSE   Back down to the couple leaning in under the lamp, the city's windows lighting up. "Perfect keeps her at a
          distance. Honest lets her in." Follow for the next law.
Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, bench, street_lamp, light_figures, glow_points, layer_fill,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_NOTH = D.wt(TM, 1, "nothing"); T_PERF = D.wt(TM, 2, "perfect"); T_OUT = D.wt(TM, 2, "out")
T_TRUE = D.wt(TM, 3, "true"); T_FAIL = S[4]; T_TWICE = D.wt(TM, 4, "twice")
T_LAUGH = D.wt(TM, 5, "laughing"); T_LEAN = D.wt(TM, 5, "leaning")
T_HIGH = D.wt(TM, 6, "highly"); T_SPILL = D.wt(TM, 6, "spilled"); T_LIKED = D.wt(TM, 6, "liked")
T_PERF2 = S[7]; T_HON = S[8]; T_END = E[8]
DUR = round(T_END + 2.1, 2)
COVER_T = round(S[8] + 0.6, 2)                      # the cover: leaning in under the lit lamp
A_HIP, B_HIP = (430, 1412), (652, 1412)
LAMP = dict(x=900, top=930, ground=1520)
LAMP_HEAD = (LAMP["x"] - 46, LAMP["top"] + 24)
YY, XX = np.mgrid[0:H, 0:W]
TXT = INK; SOFT = (92, 76, 66); LABEL = (96, 66, 44)

CAM = Cam([
    (0.00, 570, 1170, 1.42), (S[1] - 0.01, 584, 1172, 1.58),              # 1 medium: she asks
    (S[1], 614, 1176, 2.7), (S[3] - 0.05, 622, 1180, 2.82),                # 2 close over her shoulder: "nothing, really"
    (S[3] + 0.8, 600, 1130, 1.3), (S[6] - 0.1, 610, 1122, 1.38),           # 3 medium-wide with the lamp: the honest thing
    (S[6] + 1.3, 560, 700, 0.62), (S[7] - 0.25, 560, 690, 0.60),           # 4 crane up into the sky: why it works
    (S[7] + 0.85, 600, 1140, 1.4), (DUR, 600, 1136, 1.48),                 # 5 down to the couple under the lamp
])


def talk(t, t0, t1, k=1.0):
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (602 + 34 * math.sin(t * 4.9), 1150 - 44 * abs(math.sin(t * 3.5)) - 18 * math.sin(t * 2.0))


def laugh(t):
    """her laugh: a quick bounce of head and shoulders that settles."""
    if t < T_LAUGH - 0.25: return 0.0
    e = cl((t - (T_LAUGH - 0.25)) / 0.3) * math.exp(-max(0.0, t - (T_LAUGH + 0.6)) / 0.7)
    return e * abs(math.sin((t - T_LAUGH) * 11.0))


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    g0, tg0 = talk(t, S[0], E[0] + 0.2, 0.85)
    gl, tgl = talk(t, T_LEAN + 0.4, DUR, 0.4)
    g, tg = max((g0, tg0), (gl, tgl), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    A.yaw = 0.72 * io((t + 0.2) / 0.4); A.lean = 4 * io(t / 0.6)
    A.roll = -5 * pulse(t, S[0] + 0.3, 0.9)                                # a playful tilt as she asks
    # ---- "nothing, really": it closes the door; she turns back to the view and leans away
    off = io((t - (T_PERF - 0.1)) / 0.6) * (1 - io((t - (T_TWICE - 0.1)) / 0.4))
    A.yaw -= 0.85 * off; A.lean -= 7 * off; A.pitch = 0.12 * off
    A.slump = 0.35 * io((t - T_OUT) / 0.6) * (1 - io((t - (T_TWICE - 0.1)) / 0.5))
    # ---- "Twice.": she laughs and turns back to him, then leans in
    if t > T_TWICE - 0.15:
        back = back_out((t - (T_TWICE - 0.1)) / 0.5, 1.15)
        A.yaw = lerp(A.yaw, 0.95, cl(back))
        A.slump = 0.0
        lg = laugh(t)
        A.pitch = -0.28 * lg; A.shrug = 0.9 * lg
        A.lean = 4 + 5 * io((t - (T_LEAN - 0.1)) / 0.7) + 2 * io((t - S[7]) / 1.0)
    # ---- him: chin up on "nothing, really"; a beat of hesitation; then he turns to her and owns it
    proud = pulse(t, T_NOTH - 0.1, 1.2)
    B.pitch = -0.25 * proud; B.shrug = 0.45 * proud
    B.yaw = 0.2 * pulse(t, S[0] + 0.3, 0.9)
    hes = pulse(t, T_TRUE - 0.2, 1.0)
    B.pitch += 0.35 * hes; B.slump = 0.25 * hes
    if t > T_FAIL - 0.15:
        turn = back_out((t - (T_FAIL - 0.15)) / 0.45, 1.2)
        B.yaw = -0.8 * cl(turn)
        B.shrug = 0.75 * pulse(t, T_TWICE - 0.05, 0.6)                    # "Twice.": a small, owning shrug
        B.pitch = 0.1 * pulse(t, T_TWICE - 0.05, 0.6)
        if t > T_LAUGH: B.pitch += -0.12 * laugh(t) + 0.08 * math.sin((t - T_LAUGH) * 3.8) * cl((t - T_LEAN) / 1.0)
    B.lean = -3 * io((t - T_FAIL) / 0.6) - 3 * io((t - T_LEAN) / 0.8) - 2 * io((t - S[7]) / 1.0)
    return A, B


def hair_lag(t):
    return 0.6 * pulse(t, T_TWICE, 0.6) - 0.4 * pulse(t, T_PERF, 0.8) + 0.3 * laugh(t)


def lamp_on(t):
    """the signature moment: the street lamp flickers twice and comes on as she laughs."""
    t0 = T_LAUGH - 0.1
    if t < t0: return 0.0
    u = t - t0
    if u < 0.5: return (0.7 if (0.0 < u < 0.08 or 0.18 < u < 0.26) else 0.1)
    return 0.4 + 0.6 * smooth((u - 0.5) / 0.4)


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 1, 4, 6, 7, 8))
_w6 = LN[6]["words"]; _g = [(0, 4), (4, 8), (8, 12), (12, len(_w6))]           # the study, in natural phrases
PHR6 = [(_w6[a]["start"] - 0.06, (_w6[b]["start"] - 0.08) if b < len(_w6) else _w6[-1]["end"] + 0.5, " ".join(w["word"] for w in _w6[a:b])) for a, b in _g]
PHR = sorted(PHR + PHR6 + [(S[1] - 0.06, T_NOTH - 0.08, "Most men say:")])


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    lights = smooth((t - (S[7] - 0.2)) / 2.0)
    lamp = lamp_on(t)
    base = D.sky(PRESET)
    base = D.clouds(base, v, t)
    warm = smooth((t - (T_TWICE + 0.1)) / 1.2)
    cool = smooth((t - (T_PERF - 0.1)) / 0.6) * (1 - smooth((t - (T_TWICE - 0.1)) / 0.8))
    sx, sy = v.p(548, 1196 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm), 0.8 * v.s(0.15))
    base = D.city(base, v, t, PRESET, lights)
    base, _ = layer_fill(base, [[(-1500, 1372), (2600, 1372), (2600, 4000), (-1500, 4000)]], 0.9, v, (70, 50, 40))   # the promenade
    lx, ly = v.p(*LAMP_HEAD)
    if lamp > 0.01:                                                        # a soft warm pool round the lamp, behind them
        sg = 280 * v.s()
        g2 = np.exp(-(((XX - lx) ** 2 + (YY - ly - 0.5 * sg) ** 2) / (2 * sg * sg))).astype(np.float32)[..., None]
        base = base + np.array([44, 28, 8], np.float32) * g2 * lamp
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    bench(fig, v); street_lamp(fig, v, **LAMP); people = fig.copy(); D.ground(fig, v, 1436)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    if lamp > 0.01:                                                        # lamplight: a second rim and the lamp's glow
        rim2 = D.rim_mask(fig, (lx, ly), 0.55 * lamp)
        base = base * (1 - rim2[..., None]) + np.array([255, 214, 150], np.float32) * rim2[..., None]
        gx, gy = v.p(LAMP["x"] - 70, 1478)                                 # its pool of light on the promenade
        sgx, sgy = 330 * v.s(), 70 * v.s()
        g3 = np.exp(-(((XX - gx) / sgx) ** 2 + ((YY - gy) / sgy) ** 2) / 2).astype(np.float32)[..., None]
        base = base + np.array([96, 62, 24], np.float32) * g3 * lamp * (1 - 0.85 * people[..., None].astype(np.float32) / 255)
        base = glow_points(base, [(lx, ly + 8 * v.s(), lamp)], col=(255, 204, 124), r=int(40 * v.s()), a=0.95)
    if cool > 0.01: base = base * (1 - 0.07 * cool) + np.array([150, 150, 160], np.float32) * (0.07 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    if t < S[1] + 0.1:                                                     # her question, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        D.words_line(layer, ["\u201cWhat", "are", "you"], ws[:3], 330, 104, TXT, t=t, out=S[1] - 0.2)
        D.words_line(layer, ["terrible", "at?\u201d"], ws[3:5], 450, 104, TXT, t=t, out=S[1] - 0.2)
        k = ease_out(t / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "SHE ASKS", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    if T_NOTH - 0.05 <= t < S[3]:                                          # the closed door, flat, over him
        ws = [w["start"] for w in LN[1]["words"]]
        D.words_line(layer, ["\u201cNothing,", "really.\u201d"], ws[3:5], 520, 82, SOFT, t=t, out=S[3] - 0.35, cx=660)
    if T_FAIL - 0.05 <= t < S[6] - 0.2:                                    # the honest thing, large
        ws = [w["start"] for w in LN[4]["words"]]
        D.words_line(layer, ["\u201cI", "failed", "my"], ws[:3], 330, 104, TXT, t=t, out=S[6] - 0.5)
        D.words_line(layer, ["driving", "test.\u201d"], ws[3:5], 450, 104, TXT, t=t, out=S[6] - 0.5)
        D.words_line(layer, ["Twice."], ws[5:6], 580, 82, TXT, t=t, out=S[6] - 0.5)
    la = ease_out((t - (S[6] - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works: the study, with its caveat
        D.line(layer, "A CLASSIC STUDY", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_SPILL - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_LIKED - 0.05)) / 0.4) * la
        D.line(layer, "Capable, then spilled coffee:", 436, 74, TXT, k1)
        D.line(layer, "liked more, not less.", 520, 74, TXT, k2)
        fa = la * ease_out((t - (T_LIKED + 0.5)) / 0.5)
        D.line(layer, "Aronson et al., 1966 \u00b7 one lab study, not a rule", 604, 30, (70, 52, 40), fa, face=D.F_IM)
    if t >= T_PERF2 - 0.05:                                                # the close
        D.words_line(layer, "Perfect keeps her at a distance.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "Honest lets her in.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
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
