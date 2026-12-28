"""LAW 22: GIVE HER ONE MOMENT. "Look, a bird." v7 standard (DUSK engine), the lakeside bench at golden hour.

  BEFORE  "She asks: how was your day?"  She turns to him on the bench and asks with her hand (her words in the sky).
          "Most men say: good, you?" (close over her shoulder) A small polite nod, his head stays on the lake; the flat
          words land over him. "Polite. And the moment is gone." She turns back to the lake, her shoulders settle.
  AFTER   "Give her one small moment instead." He straightens, a thinking tilt of the head.
          "A pigeon stole my croissant." He turns to her, and a little bird flies in and lands on the end of the bench
          beside him as he says it (the signature moment, after v7's bird). "It was a fair fight." he shrugs; the bird
          tilts its head at him. She laughs, turns back to him and leans in, asking with her hand.
  WHY     The bird takes off and the camera cranes up with it into the sky: "A report gives her facts. A moment lets her
          picture your day."
  CLOSE   Back down to the couple, leaning in; the bird lands back on the bench, unnoticed. "Don't report your day.
          Give her one moment." Follow for a new law every day (spoken), Law 23 is next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, bench, light_figures, layer_fill, grass, fill,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp, flap, arc)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_GOOD = D.wt(TM, 1, "good"); T_POL = S[2]; T_GONE = D.wt(TM, 2, "gone")
T_SMALL = D.wt(TM, 3, "small"); T_PIG = D.wt(TM, 4, "pigeon"); T_CROI = D.wt(TM, 4, "croissant")
T_FAIR = D.wt(TM, 4, "fair"); T_FIGHT = D.wt(TM, 4, "fight")
T_LAUGH = D.wt(TM, 5, "laughing"); T_STORY = D.wt(TM, 5, "story")
T_REP = S[6]; T_FACTS = D.wt(TM, 6, "facts"); T_MOM = LN[6]["words"][5]["start"]; T_PIC = D.wt(TM, 6, "picture")
T_DONT = S[7]; T_GIVE = S[8]; T_END = E[8]; T_FOL = S[9]
DUR = round(E[9] + 1.6, 2)
COVER_T = round(S[8] + 0.6, 2)                      # the cover: leaning in, the bird back on the bench
A_HIP, B_HIP = (430, 1412), (652, 1412)
PERCH = (812, 1318)                                  # the end of the bench back, beside him (v7's perch)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 556, 1170, 1.48), (S[1] - 0.01, 572, 1172, 1.64),              # 1 medium: she asks
    (S[1], 614, 1176, 2.7), (S[3] - 0.05, 622, 1180, 2.82),                # 2 close over her shoulder: "good, you?"
    (S[3] + 0.8, 640, 1160, 1.62), (S[6] - 0.1, 646, 1154, 1.72),          # 3 medium, toward him: the moment, the bird lands
    (S[6] + 1.3, 560, 700, 0.62), (S[7] - 0.25, 560, 690, 0.60),           # 4 crane up with the bird: why it works
    (S[7] + 0.85, 580, 1150, 1.5), (DUR, 580, 1146, 1.58),                 # 5 down to the couple: resolution
])


def talk(t, t0, t1, k=1.0):
    """her hand while she speaks: an open hand that rises and turns with the phrasing."""
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def laugh(t):
    """her laugh: a quick bounce of head and shoulders that settles."""
    t0 = T_FIGHT + 0.15
    if t < t0 - 0.2: return 0.0
    e = cl((t - (t0 - 0.2)) / 0.3) * math.exp(-max(0.0, t - (t0 + 0.8)) / 0.7)
    return e * abs(math.sin((t - t0) * 11.0))


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    # ---- she asks, turned to him; later she asks for the story
    g0, tg0 = talk(t, S[0] + 0.3, E[0] + 0.2, 0.8)
    g5, tg5 = talk(t, T_STORY - 0.2, S[6] + 0.8, 0.9)
    gl, tgl = talk(t, S[7] + 0.4, DUR, 0.4)
    g, tg = max((g0, tg0), (g5, tg5), (gl, tgl), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    A.yaw = 0.72 * io((t + 0.2) / 0.4); A.lean = 4 * io(t / 0.6)
    A.roll = -5 * pulse(t, S[0] + 0.5, 0.9)                                # a warm tilt as she asks
    # ---- "good, you?": the moment goes; she turns back to the lake and settles
    off = io((t - (T_POL - 0.1)) / 0.7) * (1 - io((t - (T_CROI - 0.05)) / 0.4))
    A.yaw -= 0.9 * off; A.lean -= 6 * off; A.pitch = 0.16 * off
    A.slump = 0.45 * io((t - (T_GONE - 0.1)) / 0.7) * (1 - io((t - (T_CROI - 0.1)) / 0.5))
    # ---- "croissant": she turns back; "fair fight": she laughs, then leans in for the story
    if t > T_CROI - 0.1:
        back = back_out((t - (T_CROI - 0.1)) / 0.5, 1.15)
        A.yaw = lerp(A.yaw, 0.95, cl(back)); A.slump = 0.0
        lg = laugh(t)
        A.pitch = -0.08 * pulse(t, T_CROI, 0.5) - 0.28 * lg; A.shrug = 0.9 * lg
        A.lean = 4 + 4 * io((t - (T_STORY - 0.3)) / 0.7) + 2 * io((t - S[7]) / 1.0)
    # ---- him: a polite nod at the lake; a beat of thought; then he turns to her and tells it
    B.yaw = 0.22 * pulse(t, S[0] + 0.4, 1.0)                               # a glance to her as she asks
    B.pitch = 0.14 * pulse(t, T_GOOD - 0.05, 0.4) + 0.12 * pulse(t, T_GOOD + 0.35, 0.35)
    B.slump = 0.3 * io((t - T_GONE) / 0.6) * (1 - io((t - (T_SMALL - 0.1)) / 0.5))
    B.roll = 6 * pulse(t, T_SMALL - 0.1, 1.0)                              # a thinking tilt: which moment?
    if t > T_PIG - 0.25:
        turn = back_out((t - (T_PIG - 0.25)) / 0.45, 1.2)
        B.yaw = -0.82 * cl(turn)
        B.shrug = 0.75 * pulse(t, T_FAIR - 0.05, 0.6)                      # "it was a fair fight": a mock-grave shrug
        B.pitch = 0.12 * pulse(t, T_FAIR - 0.05, 0.6)
        if t > T_LAUGH: B.pitch += -0.1 * laugh(t) + 0.09 * math.sin((t - T_LAUGH) * 3.9) * cl((t - T_STORY) / 0.8)
    B.lean = -3 * io((t - T_PIG) / 0.6) - 3 * io((t - T_STORY) / 0.8) - 2 * io((t - S[7]) / 1.0)
    return A, B


def hair_lag(t):
    return 0.6 * pulse(t, T_CROI, 0.6) - 0.4 * pulse(t, T_POL, 0.8) + 0.3 * laugh(t)


# ---------------------------------------------------------------- the bird: the signature moment
T_IN0 = T_PIG - 1.0                                  # it flies in from the right and lands on "croissant"
T_LAND = T_CROI + 0.15
T_OFF = S[6] + 0.25                                  # it takes off with the crane
T_BACK = S[7] + 1.1                                  # and comes back to the bench, unnoticed
UP = (520, 520)                                      # high in the sky at the top of the crane


def bird_state(t):
    """(x, y, wing or None, world scale); after v7's bird_state."""
    if t < T_IN0: return None
    if t < T_LAND:
        u = io((t - T_IN0) / (T_LAND - T_IN0)); x, y = arc((1320, 1060), PERCH, u, 90); return x, y, flap(t), 0.74
    if t < T_OFF:
        hop = -16 * pulse(t, T_FAIR + 0.1, 0.28) - 10 * pulse(t, T_LAUGH + 0.3, 0.25)
        return PERCH[0], PERCH[1] + hop, None, 0.74
    if t < T_BACK:
        u = io((t - T_OFF) / (S[7] - 0.2 - T_OFF)); x, y = arc(PERCH, UP, u, 120)
        if t > S[7] - 0.2:
            w = t - (S[7] - 0.2); x, y = UP[0] + 90 * math.sin(w * 1.6), UP[1] - 40 * math.sin(w * 2.4)
        return x, y, flap(t, 6), 0.74
    w0 = T_BACK - (S[7] - 0.2); p0 = (UP[0] + 90 * math.sin(w0 * 1.6), UP[1] - 40 * math.sin(w0 * 2.4))
    if t < T_BACK + 1.3:
        u = io((t - T_BACK) / 1.3); x, y = arc(p0, PERCH, u, 60); return x, y, flap(t, 5), 0.74
    return PERCH[0], PERCH[1] - 6 * pulse(t, T_BACK + 1.9, 0.5), None, 0.74


def draw_bird(layer, v, t):
    st = bird_state(t)
    if st is None: return
    bxw, byw, wing, bs = st
    bxs, bys = v.p(bxw, byw); sc = bs * v.s() / 1.55
    spr = D.bird(wing, wing is None, round(min(1.6, sc), 2), col=INK)
    if -300 < bxs < W + 300 and -300 < bys < H + 300:
        layer.alpha_composite(spr, (int(bxs - 150 * spr.width / 300), int(bys - 232 * spr.width / 300)))


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 1, 4, 6, 7, 8, 9))
PHR = sorted(PHR + [(S[1] - 0.06, T_GOOD - 0.08, "Most men say:")])
PHR = [(s0, min(e, T_PIG - 0.4) if s0 < T_PIG else e, x) for s0, e, x in PHR]   # clear before the moment arrives in the sky


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    base = D.sky(PRESET)
    base = D.clouds(base, v, t)
    warm = smooth((t - (T_FIGHT + 0.1)) / 1.2)
    cool = smooth((t - (T_POL - 0.2)) / 0.6) * (1 - smooth((t - (T_CROI - 0.1)) / 0.8))
    sx, sy = v.p(548, 1206 + 24 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm), 0.8 * v.s(0.15))
    base = D.lakeside(base, v, t, PRESET, glitter=(1 - 0.5 * cool) * (1 + 0.4 * warm), sun_x=548)
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    bench(fig, v); fill(fig, v.pts(D.KNOLL))
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    base, _ = layer_fill(base, grass(t, 11), 1.3, v, INK, 1.0, blur=max(0.0, (z - 1.7) * 2.2))
    if cool > 0.01: base = base * (1 - 0.07 * cool) + np.array([150, 150, 160], np.float32) * (0.07 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    draw_bird(layer, v, t)
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    D.series_tag(layer, t, META.get("law"), col=LABEL)
    if t < S[1] + 0.1:                                                     # her question, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        D.words_line(layer, ["\u201cHow", "was", "your"], ws[2:5], 340, 104, TXT, t=t, out=S[1] - 0.2)
        D.words_line(layer, ["day?\u201d"], ws[5:6], 460, 104, TXT, t=t, out=S[1] - 0.2)
        k = ease_out(t / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "SHE ASKS", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    if T_GOOD - 0.05 <= t < S[3]:                                          # the report, flat, over him
        ws = [w["start"] for w in LN[1]["words"]]
        D.words_line(layer, ["\u201cGood,", "you?\u201d"], ws[3:5], 520, 82, SOFT, t=t, out=S[3] - 0.35, cx=660)
    if T_PIG - 0.3 <= t < S[6] - 0.2:                                      # the moment, large
        ws = [w["start"] for w in LN[4]["words"]]
        o = S[6] - 0.5
        D.words_line(layer, ["\u201cA", "pigeon", "stole"], ws[:3], 330, 104, TXT, t=t, out=o)
        D.words_line(layer, ["my", "croissant."], ws[3:5], 450, 104, TXT, t=t, out=o)
        D.words_line(layer, ["It", "was", "a", "fair", "fight.\u201d"], ws[5:10], 580, 74, TXT, t=t, out=o)
        ka = ease_out((t - (T_PIG - 0.3)) / 0.3) * (1 - cl((t - o) / 0.3))
        D.line(layer, "GIVE HER THIS INSTEAD", 282, 26, LABEL, 0.9 * ka, face=D.F_ISB, track=6)
    la = ease_out((t - (T_REP - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_REP - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_MOM - 0.1)) / 0.4) * la
        D.line(layer, "A report gives her facts.", 436, 74, TXT, k1)
        D.line(layer, "A moment lets her", 520, 74, TXT, k2)
        D.line(layer, "picture your day.", 604, 74, TXT, ease_out((t - (T_PIC - 0.15)) / 0.4) * la)
    if t >= T_DONT - 0.05:                                                 # the close
        D.words_line(layer, "Don't report your day.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "Give her one moment.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
