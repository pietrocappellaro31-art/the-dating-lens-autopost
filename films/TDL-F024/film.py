"""LAW 23: LET THE SILENCE SIT. "Look, a bird." v7 standard (DUSK engine): a rooftop terrace over the city at golden hour.

  BEFORE  "The conversation goes quiet." (in the sky) The two of them at the parapet, looking out; a still beat.
          "Most men panic and fill it: so, yeah, anyway, busy week." (close over her shoulder) Quick glances, small jerky
          nods and shrugs; the filler words pile up over him. "It sounds nervous, and she feels it." She looks down at
          her cup and leans away.
  AFTER   "Let the silence sit." (in the sky, held through the pause) He stops, breathes, his shoulders settle, he looks
          out at the view; in the pause the whole city lights up, window by window, from the far towers to the rooftops
          near them (the signature moment).
          "Then share the moment: this is a good spot." He turns to her, one small nod. She smiles, turns to him, leans in.
  WHY     The camera cranes up into the sky over the lit city: "Nerves rush to fill a silence. Ease lets it breathe."
  CLOSE   Back down to the couple leaning in. "Don't fill the silence. Share it." Follow for a new law every day, Law 24 next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import cv2
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, terrace, light_figures, layer_fill, grass,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
W1 = LN[1]["words"]
T_QUIET = D.wt(TM, 0, "quiet"); T_PANIC = D.wt(TM, 1, "panic"); T_SO = W1[6]["start"]; T_BUSY = D.wt(TM, 1, "busy")
T_NERV = D.wt(TM, 2, "nervous"); T_FEELS = D.wt(TM, 2, "feels")
T_LET = S[3]; T_SIT = D.wt(TM, 3, "sit"); T_SIT_END = E[3]
T_THEN = S[4]; T_THIS = LN[4]["words"][4]["start"]; T_SPOT = D.wt(TM, 4, "spot")
T_SMILE = D.wt(TM, 5, "smiles"); T_LEANS = D.wt(TM, 5, "leans")
T_NERVES = S[6]; T_EASE = D.wt(TM, 6, "ease")
T_DONT = S[7]; T_SHARE = S[8]; T_END = E[8]; T_FOL = S[9]
DUR = round(E[9] + 1.6, 2)
COVER_T = round(S[8] + 0.6, 2)                      # the cover: leaning in over the lit city
A_HIP, B_HIP = (430, 1412), (652, 1412)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 556, 1150, 1.36), (S[1] - 0.01, 566, 1160, 1.5),               # 1 medium-wide: it goes quiet
    (S[1], 614, 1176, 2.7), (S[3] - 0.05, 622, 1180, 2.82),                # 2 close over her shoulder: the filler
    (S[3] + 0.6, 552, 1120, 1.22), (S[4] - 0.1, 552, 1130, 1.3),           # 3 wide: the silence, the city lights up
    (S[5] - 0.2, 580, 1160, 1.6), (S[6] - 0.1, 586, 1164, 1.66),           # 4 medium: she smiles, leans in
    (S[6] + 1.3, 545, 700, 0.62), (S[7] - 0.25, 545, 690, 0.60),           # 5 crane up into the sky: why it works
    (S[7] + 0.85, 556, 1150, 1.5), (DUR, 556, 1146, 1.58),                 # 6 down to the couple: resolution
])


def talk(t, t0, t1, k=1.0):
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    gl, tgl = talk(t, T_LEANS + 0.5, DUR, 0.45)
    if gl > 0.01:
        A.reach = 0.55 * gl; A.target = tgl; A.open_hand = 1.0; A.drop = max(0.0, 1 - gl * 1.4)
    else:
        A.drop = 1.0
    # ---- the quiet: both look out at the city, she half turned to him
    A.yaw = 0.35; A.lean = 2
    # ---- the filler: she glances at him, then down at her cup, and leans away
    A.yaw += 0.35 * pulse(t, T_SO - 0.1, 1.2)
    off = io((t - (T_NERV - 0.15)) / 0.6) * (1 - io((t - (T_SPOT - 0.1)) / 0.5))
    A.yaw -= 0.55 * off; A.pitch = 0.45 * off; A.lean -= 5 * off
    A.slump = 0.3 * io((t - T_FEELS) / 0.6) * (1 - io((t - (T_SPOT - 0.1)) / 0.5))
    # ---- in the silence her head lifts to the lights; "this is a good spot": she turns to him and smiles
    A.pitch -= 0.4 * io((t - (T_SIT + 0.4)) / 0.8) * (1 - io((t - (T_SPOT - 0.1)) / 0.5))
    if t > T_SPOT - 0.15:
        back = back_out((t - (T_SPOT - 0.1)) / 0.5, 1.15)
        A.yaw = lerp(A.yaw, 0.95, cl(back))
        A.pitch = -0.18 * pulse(t, T_SMILE - 0.05, 0.6); A.shrug = 0.45 * pulse(t, T_SMILE - 0.05, 0.5)
        A.lean = 2 + 6 * io((t - (T_LEANS - 0.15)) / 0.8) + 2 * io((t - S[7]) / 1.0)
    # ---- him: still at first; the filler is fidgety, quick turns and nods; then he stops and settles
    fid = io((t - (T_PANIC - 0.1)) / 0.3) * (1 - io((t - (T_LET - 0.1)) / 0.4))
    B.yaw = (0.48 * math.sin(t * 7.3) * (0.6 + 0.4 * math.sin(t * 2.9)) - 0.15) * fid
    B.pitch = (0.22 * math.sin(t * 11.0) + 0.1) * fid
    B.shrug = (0.4 * pulse(t, T_SO, 0.35) + 0.35 * pulse(t, W1[8]["start"], 0.35) + 0.4 * pulse(t, T_BUSY, 0.4)) * fid
    B.roll = 5 * math.sin(t * 5.1) * fid
    B.slump = 0.2 * io((t - T_FEELS) / 0.6) * (1 - io((t - T_LET) / 0.5))
    calm = io((t - T_LET) / 0.7)                                           # he stops: a breath, shoulders down, eyes out
    B.shrug -= 0.25 * pulse(t, T_LET + 0.1, 1.2)
    B.pitch -= 0.12 * calm * (1 - io((t - T_THIS) / 0.4))
    if t > T_THIS - 0.2:
        turn = back_out((t - (T_THIS - 0.2)) / 0.5, 1.15)
        B.yaw = -0.82 * cl(turn)
        B.pitch = 0.12 * pulse(t, T_SPOT - 0.05, 0.5)                      # one small nod on "spot"
        if t > T_LEANS: B.pitch += 0.08 * math.sin((t - T_LEANS) * 3.8) * cl((t - T_LEANS) / 0.8)
    B.lean = -3 * io((t - T_THIS) / 0.6) - 3 * io((t - T_LEANS) / 0.8) - 2 * io((t - S[7]) / 1.0)
    return A, B


def hair_lag(t):
    return 0.6 * pulse(t, T_SPOT, 0.6) - 0.4 * pulse(t, T_NERV, 0.8)


# ---------------------------------------------------------------- the city lights up in the silence: the signature
_r = np.random.default_rng(24)
WINS = []
for wins, d, k0 in ((D.WIN_FAR, 0.22, 0.0), (D.WIN_NEAR, 0.4, 0.55)):
    for wx, wy, ph in wins:
        u = k0 + 0.45 * cl(abs(wx - 548) / 900) + _r.uniform(0, 0.12)     # far towers first, from the sun outward
        WINS.append((wx, wy, ph, d, T_SIT_END + 0.1 + 1.25 * u))


def city_lights(base, v, t):
    m = np.zeros((H, W), np.float32)
    for wx, wy, ph, d, t_on in WINS:
        if t < t_on: continue
        a = ease_out((t - t_on) / 0.18) * (0.6 + 0.4 * math.sin(ph + 0.2 * t))
        (x0, y0), (x1, y1) = v.p(wx, wy, d), v.p(wx + 9, wy + 13, d)
        cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), a, -1)
    if m.max() <= 0: return base
    g = cv2.GaussianBlur(m, (0, 0), 12) * 1.3
    base = base + np.array([120, 80, 30], np.float32) * g[..., None]
    return base * (1 - m[..., None]) + np.array([255, 214, 150], np.float32) * m[..., None]


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 1, 3, 4, 6, 7, 8, 9))
PHR = sorted(PHR + [(S[1] - 0.06, T_SO - 0.08, "Most men panic and fill it:"), (S[4] - 0.06, T_THIS - 0.08, "Then share the moment:")])


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    glow = smooth((t - (T_SIT_END + 0.2)) / 1.8)                           # the silence: the evening deepens and warms
    base = D.mix_sky(PRESET, "sunset", 0.4 * glow)
    base = D.clouds(base, v, t)
    warm = smooth((t - (T_SIT_END + 0.2)) / 1.6)
    cool = smooth((t - (T_NERV - 0.1)) / 0.6) * (1 - smooth((t - (T_LET + 0.2)) / 0.8))
    sx, sy = v.p(560, 1200 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm), 0.8 * v.s(0.15))
    base = D.city(base, v, t, PRESET, 0.0)
    base = city_lights(base, v, t)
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
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    D.series_tag(layer, t, META.get("law"), col=LABEL)
    if t < S[1] + 0.1:                                                     # the quiet, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        D.words_line(layer, ["The", "conversation"], ws[:2], 340, 104, TXT, t=t, out=S[1] - 0.2)
        D.words_line(layer, ["goes", "quiet."], ws[2:4], 460, 104, TXT, t=t, out=S[1] - 0.2)
        k = ease_out(t / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "ON A DATE", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    if T_SO - 0.05 <= t < S[3]:                                            # the filler, piling up over him
        ws = [w["start"] for w in W1[6:11]]
        o = S[3] - 0.35
        D.words_line(layer, ["\u201cSo,", "yeah,"], ws[:2], 330, 74, SOFT, t=t, out=o, cx=650)
        D.words_line(layer, ["anyway,"], ws[2:3], 420, 74, SOFT, t=t, out=o, cx=600)
        D.words_line(layer, ["busy", "week.\u201d"], ws[3:5], 510, 74, SOFT, t=t, out=o, cx=680)
    if T_LET - 0.05 <= t < S[4] - 0.1:                                     # the instruction, held through the pause
        ws = [w["start"] for w in LN[3]["words"]]
        o = S[4] - 0.4
        D.words_line(layer, ["Let", "the", "silence"], ws[:3], 340, 104, TXT, t=t, out=o)
        D.words_line(layer, ["sit."], ws[3:4], 460, 104, TXT, t=t, out=o)
    if T_THIS - 0.05 <= t < S[6] - 0.2:                                    # what he says, large
        ws = [w["start"] for w in LN[4]["words"]][4:]
        o = S[6] - 0.5
        D.words_line(layer, ["\u201cThis", "is", "a"], ws[:3], 340, 104, TXT, t=t, out=o)
        D.words_line(layer, ["good", "spot.\u201d"], ws[3:5], 460, 104, TXT, t=t, out=o)
        ka = ease_out((t - (T_THIS - 0.05)) / 0.3) * (1 - cl((t - o) / 0.3))
        D.line(layer, "THEN SAY", 282, 26, LABEL, 0.9 * ka, face=D.F_ISB, track=6)
    la = ease_out((t - (T_NERVES - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_NERVES - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_EASE - 0.1)) / 0.4) * la
        D.line(layer, "Nerves rush to fill a silence.", 436, 74, TXT, k1)
        D.line(layer, "Ease lets it breathe.", 520, 74, TXT, k2)
    if t >= T_DONT - 0.05:                                                 # the close
        D.words_line(layer, "Don't fill the silence.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "Share it.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
