"""LAW 20: TEASE UP, NEVER DOWN. "Look, a bird." v7 standard (DUSK engine): a bench on the promenade above the city, golden.

  BEFORE  "I already picked the place. And dessert."  She turns to him, talking with her hand, a proud little shrug.
          "Most men tease down: bossy much?" (close over her shoulder) He leans back with a smirk; the words arrive over him.
          "It stings. Now she's defending herself": her shoulders come up, she sits back and turns half away.
  AFTER   "Tease up instead." A beat: he looks out at the city, a sly tilt of the head.
          "So you're the trouble here. Noted." He turns to her; a mock-serious nod on "Noted".
          She laughs and nudges his shoulder, then owns it with a little shrug, and a murmuration of starlings swirls up
          from behind the city into the golden sky (the signature moment).
  WHY     The camera cranes up with the starlings: "I see you, and I like what I see".
  CLOSE   Back down to the couple leaning in. "Tease what you like about her. Never what she's unsure of."
          Follow for a new law every day (spoken), Law 21 is next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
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
T_PLACE = D.wt(TM, 0, "place"); T_DESS = D.wt(TM, 0, "dessert")
T_BOSSY = D.wt(TM, 1, "bossy"); T_STING = D.wt(TM, 2, "stings"); T_DEF = D.wt(TM, 2, "defending")
T_UP = S[3]; T_SO = S[4]; T_TROUB = D.wt(TM, 4, "trouble"); T_NOTED = D.wt(TM, 4, "noted")
T_LAUGH = S[5]; T_OWNS = D.wt(TM, 5, "owns")
T_I1 = LN[6]["words"][5]["start"]; T_AND = LN[6]["words"][8]["start"]
T_TW = S[7]; T_NEV = S[8]; T_END = E[8]; T_FOL = S[9]
DUR = round(E[9] + 1.6, 2)
COVER_T = round(S[8] + 0.6, 2)                      # the cover: leaning in, the starlings high over the city
A_HIP, B_HIP = (430, 1412), (652, 1412)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 556, 1170, 1.48), (S[1] - 0.01, 572, 1172, 1.62),              # 1 medium: she tells him
    (S[1], 614, 1176, 2.7), (S[3] - 0.05, 622, 1180, 2.82),                # 2 close over her shoulder: the tease that stings
    (S[3] + 0.8, 570, 1140, 1.34), (S[6] - 0.1, 576, 1132, 1.42),          # 3 medium-wide: the tease up, the starlings
    (S[6] + 1.3, 545, 700, 0.62), (S[7] - 0.25, 545, 690, 0.60),           # 4 crane up into the sky with them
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
    return pulse(t, T_LAUGH + 0.15, 0.55)


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    g0, tg0 = talk(t, S[0], E[0] + 0.2, 0.85)
    g5, tg5 = talk(t, T_OWNS - 0.15, S[6] + 0.4, 0.7)                     # "owns it": her open hand
    gl, tgl = talk(t, S[7] + 0.4, DUR, 0.4)
    g, tg = max((g0, tg0), (g5, tg5), (gl, tgl), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    A.yaw = 0.72 * io((t + 0.2) / 0.4); A.lean = 4 * io(t / 0.6)
    A.pitch = -0.1 * pulse(t, T_PLACE - 0.05, 0.5)                         # chin up on "place"
    A.shrug = 0.5 * pulse(t, T_DESS - 0.05, 0.55)                          # a proud little shrug on "dessert"
    A.roll = -5 * pulse(t, T_DESS, 0.8)
    # ---- the sting: her shoulders come up, she sits back and turns half away
    guard = io((t - (T_STING - 0.05)) / 0.35) * (1 - io((t - (T_TROUB - 0.1)) / 0.5))
    A.shrug += 0.35 * guard; A.lean -= 7 * guard
    off = io((t - (T_DEF - 0.1)) / 0.6) * (1 - io((t - (T_TROUB - 0.1)) / 0.4))
    A.yaw -= 0.75 * off; A.pitch += 0.08 * off
    # ---- "the trouble here": she turns back; she laughs and nudges him, then owns it with a shrug
    if t > T_TROUB - 0.15:
        back = back_out((t - (T_TROUB - 0.1)) / 0.5, 1.15)
        A.yaw = lerp(A.yaw, 0.95, cl(back))
        lg = laugh(t)
        A.pitch = -0.26 * lg - 0.12 * pulse(t, T_NOTED, 0.5)
        A.shrug = 0.85 * lg + 0.55 * pulse(t, T_OWNS - 0.05, 0.6) + 0.35 * guard
        A.lean = 4 + 9 * nudge(t) + 4 * io((t - (T_LAUGH + 0.5)) / 0.8) + 2 * io((t - S[7]) / 1.0) - 7 * guard
    # ---- him: the smirk that stings, a sly beat, then the tease up
    smirk = io((t - (S[1] + 0.3)) / 0.4) * (1 - io((t - (T_UP - 0.1)) / 0.5))
    B.yaw = 0.2 * pulse(t, S[0] + 0.3, 0.9) - 0.6 * smirk
    B.lean = 4 * smirk                                                     # he leans back as he says it
    B.roll = 6 * pulse(t, T_BOSSY - 0.1, 0.8)
    B.slump = 0.25 * io((t - T_DEF) / 0.5) * (1 - io((t - (T_UP + 0.4)) / 0.5))
    sly = pulse(t, T_UP - 0.1, 1.1)
    B.roll += 7 * sly; B.pitch = 0.12 * pulse(t, T_UP - 0.1, 0.5) - 0.1 * pulse(t, T_UP + 0.4, 0.6)
    if t > T_SO - 0.15:
        turn = back_out((t - (T_SO - 0.15)) / 0.45, 1.2)
        B.yaw = -0.82 * cl(turn)
        B.pitch = 0.18 * pulse(t, T_NOTED - 0.05, 0.45)                    # a mock-serious nod on "Noted"
        B.roll = 6 * pulse(t, T_TROUB - 0.1, 0.7)
        B.lean = -3 * io((t - T_SO) / 0.6) + 5 * pulse(t, T_LAUGH + 0.23, 0.6) - 3 * io((t - (T_LAUGH + 0.8)) / 0.8) - 2 * io((t - S[7]) / 1.0)
        if t > T_LAUGH: B.pitch += -0.12 * pulse(t, T_LAUGH + 0.2, 0.8)
    return A, B


def hair_lag(t):
    return 0.6 * pulse(t, T_TROUB, 0.6) - 0.4 * pulse(t, T_DEF, 0.8) + 0.3 * laugh(t) - 0.5 * nudge(t)


# ---------------------------------------------------------------- the murmuration: the signature moment
T_MU = T_LAUGH - 0.1
MU_D = 0.3
_r = np.random.default_rng(21)
NB = 260
_TH = _r.uniform(0, 2 * math.pi, NB); _PH = np.arccos(_r.uniform(-1, 1, NB)); _RR = _r.uniform(0.55, 1.0, NB) ** 0.5
_FL = _r.uniform(0, 6.3, NB)


def murmuration(t):
    """starlings pour up from behind the city on the right, gather into a turning, breathing cloud over the couple,
    then stream away high to the left at the close."""
    if t < T_MU: return []
    u = cl((t - T_MU) / 3.2)
    cx = lerp(1040, 560, io(u)) + 40 * math.sin((t - T_MU) * 0.7)
    cy = lerp(1230, 860, ease_out(u)) - 30 * math.sin((t - T_MU) * 0.5)
    gone = io((t - (T_TW - 0.4)) / 3.0)
    cx -= 1500 * gone; cy -= 420 * gone
    gather = ease_out(cl((t - T_MU) / 1.4))
    rot = (t - T_MU) * 0.9
    wx, wy = 400 + 90 * math.sin((t - T_MU) * 1.1), 165 + 50 * math.sin((t - T_MU) * 0.8 + 1)
    x = _RR * np.sin(_PH) * np.cos(_TH + rot); y = _RR * np.cos(_PH); z = _RR * np.sin(_PH) * np.sin(_TH + rot)
    px = cx + wx * (x * gather + (1 - gather) * 0.15 * x) + 40 * np.sin(y * 3 + (t - T_MU) * 2.4)
    py = cy + wy * (y * gather + (1 - gather) * 0.15 * y) + 25 * np.sin(x * 4 + (t - T_MU) * 1.7) + (1 - gather) * 180 * (z + 1)
    out = []
    for i in range(NB):
        s = 1.25 + 0.6 * (z[i] + 1) * 0.5
        f = 0.4 + 0.6 * abs(math.sin((t - T_MU) * 13 + _FL[i]))
        bx, by = px[i], py[i]
        out.append([(bx - 9 * s, by - 5 * s * f), (bx - 2 * s, by), (bx, by + 2 * s), (bx + 2 * s, by), (bx + 9 * s, by - 5 * s * f), (bx, by - 1 * s)])
    return out


# ---------------------------------------------------------------- captions (lines not shown as typography)
PHR = D.phrases(TM, skip=(0, 1, 4, 6, 7, 8, 9))
PHR += [(S[1] - 0.06, T_BOSSY - 0.08, "Most men tease down:"),
        (S[6] - 0.06, T_I1 - 0.08, "A tease that flatters says:")]
PHR = sorted(PHR)
PHR = [(s0, min(e, PHR[i + 1][0] - 0.08) if i + 1 < len(PHR) else e, x) for i, (s0, e, x) in enumerate(PHR)]   # one caption at a time


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    lights = smooth((t - (S[7] - 0.2)) / 2.0)
    base = D.sky(PRESET)
    base = D.clouds(base, v, t)
    warm = smooth((t - (T_TROUB + 0.1)) / 1.2)
    cool = smooth((t - (T_STING - 0.1)) / 0.6) * (1 - smooth((t - (T_TROUB - 0.1)) / 0.8))
    sx, sy = v.p(548, 1196 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm), 0.8 * v.s(0.15))
    base = D.city(base, v, t, PRESET, lights)
    mu = murmuration(t)
    if mu: base, _ = layer_fill(base, mu, MU_D, v, (40, 28, 24), 0.92)
    base, _ = layer_fill(base, [[(-1500, 1372), (2600, 1372), (2600, 4000), (-1500, 4000)]], 0.9, v, (70, 50, 40))   # the promenade
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    bench(fig, v); D.ground(fig, v, 1436)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    if cool > 0.01: base = base * (1 - 0.07 * cool) + np.array([150, 150, 160], np.float32) * (0.07 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    D.series_tag(layer, t, META.get("law"), col=LABEL)
    if t < S[1] + 0.1:                                                     # what she says, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        D.words_line(layer, ["\u201cI", "already", "picked"], ws[:3], 340, 104, TXT, t=t, out=S[1] - 0.2)
        D.words_line(layer, ["the", "place."], ws[3:5], 460, 104, TXT, t=t, out=S[1] - 0.2)
        D.words_line(layer, ["And", "dessert.\u201d"], ws[5:7], 590, 82, TXT, t=t, out=S[1] - 0.2)
        k = ease_out(t / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "SHE SAYS", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    if T_BOSSY - 0.05 <= t < S[3]:                                         # the tease that stings, flat, over him
        ws = [w["start"] for w in LN[1]["words"]][4:]
        D.words_line(layer, ["\u201cBossy", "much?\u201d"], ws[:2], 420, 82, SOFT, t=t, out=S[3] - 0.35, cx=640)
    if T_SO - 0.05 <= t < S[6] - 0.2:                                      # the tease up, large
        ws = [w["start"] for w in LN[4]["words"]]
        D.words_line(layer, ["\u201cSo", "you're"], ws[:2], 330, 104, TXT, t=t, out=S[6] - 0.5)
        D.words_line(layer, ["the", "trouble", "here."], ws[2:5], 450, 104, TXT, t=t, out=S[6] - 0.5)
        D.words_line(layer, ["Noted.\u201d"], ws[5:6], 580, 82, TXT, t=t, out=S[6] - 0.5)
    la = ease_out((t - (T_I1 - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        ws = [w["start"] for w in LN[6]["words"]]
        D.words_line(layer, ["I", "see", "you,"], ws[5:8], 436, 74, TXT, t=t, out=S[7] - 0.45)
        D.words_line(layer, ["and", "I", "like", "what", "I", "see."], ws[8:14], 520, 74, TXT, t=t, out=S[7] - 0.45)
    if t >= T_TW - 0.05:                                                   # the close
        D.words_line(layer, "Tease what you like about her.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "Never what she's unsure of.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
