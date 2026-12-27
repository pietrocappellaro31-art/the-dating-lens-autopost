"""LAW 21: OPEN WITH HER, NOT HEY. "Look, a bird." v7 standard (DUSK engine): a lakeside cafe terrace in rose light.

  BEFORE  Two strangers at separate tables on the terrace, each on a phone, a lit screen glowing round each silhouette.
          "Her profile says: I'd fight you for the last dumpling." (her words in the sky)
          "Most men send: hey." (close over his shoulder) A small nod as he sends it; the word lands flat over him.
          "Nothing to answer. She scrolls on." (close on her) Her screen flicks, a little shrug, her head tilts away.
  AFTER   "Answer her profile instead." He straightens, a thinking tilt of the head.
          "Bold claim. Which place is worth the fight?" (medium-wide) He sends it on "fight", and the terrace string
          lights come on bulb by bulb from his table to hers as it travels (the signature moment).
          "Now she has something to answer." Her screen brightens; her head comes up, she laughs and types back;
          his screen lights, his head lifts.
  WHY     The camera cranes up past the lights into the sky: "I noticed you, not just your photos". As it rises the
          scene dissolves: the same terrace, later, the two of them side by side at one table, two cups.
  CLOSE   Down to the couple on the date. "Open with her. Not with hey." Follow for a new law every day, Law 22 is next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import cv2
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, light_figures, layer_fill, grass, fill, tube, catmull, blob,
                  glow_points, ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_FIGHT0 = D.wt(TM, 0, "fight"); T_DUMP = D.wt(TM, 0, "dumpling")
T_HEY = D.wt(TM, 1, "hey"); T_NOTH = S[2]; T_SCROLL = D.wt(TM, 2, "scrolls")
T_ANS = S[3]; T_BOLD = S[4]; T_WHICH = D.wt(TM, 4, "which"); T_FIGHT = D.wt(TM, 4, "fight")
T_NOW = S[5]; T_SOME = D.wt(TM, 5, "something")
T_I1 = LN[6]["words"][2]["start"]; T_NOT = D.wt(TM, 6, "not")
T_OW = S[7]; T_NW = S[8]; T_END = E[8]; T_FOL = S[9]
DUR = round(E[9] + 1.6, 2)
COVER_T = round(S[8] + 0.6, 2)                       # the cover: together on the date, the string lights on
T_SENT = T_FIGHT + 0.25                              # the strong message leaves his phone
T_ARRIVE = T_SENT + 1.1                              # ...and reaches hers
T_DISS0, T_DISS1 = S[6] + 0.95, S[6] + 1.8          # the dissolve to the date, while the camera rises
A0, B0 = (296, 1412), (812, 1412)                    # apart: two tables
A1, B1 = (430, 1412), (652, 1412)                    # together: one table
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 554, 1060, 1.22), (S[1] - 0.01, 556, 1064, 1.28),             # 1 wide: two strangers, two tables
    (S[1], 790, 1186, 2.45), (S[2] - 0.01, 796, 1190, 2.56),              # 2 close over his shoulder: "hey"
    (S[2], 300, 1186, 2.45), (S[3] - 0.01, 296, 1190, 2.55),              # 3 close on her: she scrolls on
    (S[3], 560, 1064, 1.28), (S[4] + 0.6, 556, 1060, 1.22), (S[5] - 0.01, 554, 1058, 1.24),   # 4 medium-wide: the lights
    (S[5], 330, 1104, 1.95), (S[6] - 0.1, 344, 1100, 2.05),                 # 5 medium on her: she has something to answer
    (S[6] + 1.4, 545, 700, 0.62), (S[7] - 0.25, 545, 690, 0.60),          # 6 crane up into the sky
    (S[7] + 0.85, 548, 1150, 1.5), (DUR, 548, 1146, 1.58),                # 7 down to the couple, together
])


def laugh(t, t0):
    if t < t0 - 0.2: return 0.0
    e = cl((t - (t0 - 0.2)) / 0.3) * math.exp(-max(0.0, t - (t0 + 0.6)) / 0.7)
    return e * abs(math.sin((t - t0) * 11.0))


# ---------------------------------------------------------------- poses, apart (before) and together (the date)
def poses_apart(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    # her: head down to her phone, arms in her lap
    A.drop = 1.0; A.slump = 0.35; A.pitch = 0.75; A.yaw = -0.08
    A.pitch -= 0.12 * pulse(t, T_FIGHT0 - 0.1, 0.6)                       # a small lift: she wrote that
    A.shrug = 0.45 * pulse(t, T_NOTH + 0.2, 0.6)                          # "nothing to answer": a little shrug
    A.roll = -6 * io((t - (T_SCROLL - 0.1)) / 0.4) * (1 - io((t - (T_NOW + 0.1)) / 0.5))   # her head tilts away, scrolling
    # "now she has something to answer": her head comes up, she laughs, then leans in to type back
    up = io((t - (T_ARRIVE - 0.05)) / 0.35)
    A.pitch = lerp(A.pitch, 0.25, up) - 0.25 * laugh(t, T_ARRIVE + 0.25)
    A.shrug += 0.8 * laugh(t, T_ARRIVE + 0.25)
    A.slump = lerp(A.slump, 0.0, up)
    A.lean = 5 * io((t - (T_SOME + 0.2)) / 0.6)
    if t > T_SOME + 0.3: A.pitch = lerp(A.pitch, 0.6, io((t - (T_SOME + 0.3)) / 0.5))   # typing back
    # him: on his phone; sends "hey" with a nod, sinks a little; straightens to answer her profile
    B.phone = 1.0; B.pitch = 0.95; B.slump = 0.55; B.yaw = 0.06
    B.pitch += 0.15 * pulse(t, T_HEY - 0.05, 0.4)
    B.slump += 0.35 * io((t - (T_NOTH + 0.3)) / 0.7) * (1 - io((t - (T_ANS - 0.05)) / 0.5))
    B.slump -= 0.5 * io((t - (T_ANS - 0.05)) / 0.5)
    B.roll = 7 * pulse(t, T_ANS + 0.1, 1.1)                               # a thinking tilt
    B.pitch += 0.18 * pulse(t, T_SENT - 0.2, 0.45)                        # a decisive nod as he sends it
    lift = io((t - (T_ARRIVE + 1.2)) / 0.5)                               # her reply: his head lifts, a beat
    B.pitch -= 0.45 * lift; B.roll -= 5 * lift
    return A, B


def talk(t, t0, t1, k=1.0):
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def poses_together(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    g, tg = talk(t, T_DISS1 - 0.2, T_OW + 0.6, 0.7)
    g2, tg2 = talk(t, T_NW + 0.3, DUR, 0.45)
    g, tg = max((g, tg), (g2, tg2), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    A.yaw = 0.9; A.lean = 4 + 3 * io((t - T_OW) / 1.0)
    A.shrug = 0.7 * laugh(t, T_NW + 0.1); A.pitch = -0.2 * laugh(t, T_NW + 0.1)
    B.yaw = -0.82; B.lean = -3 - 2 * io((t - T_OW) / 1.0)
    B.pitch = 0.1 * math.sin((t - T_DISS1) * 4.2) * (0.5 + 0.5 * math.sin(t * 0.9))   # he listens: small nods
    B.roll = 5 * pulse(t, T_NW + 0.05, 0.8)
    return A, B


# ---------------------------------------------------------------- the terrace: parapet, chairs, cups; the string lights
def terrace_at(mask, v, hips, cups, top=1394):
    fill(mask, v.pts([(-900, top), (2000, top), (2000, 4000), (-900, 4000)]))
    fill(mask, v.pts([(-900, top - 8), (2000, top - 8), (2000, top + 2), (-900, top + 2)]))
    for cx_ in cups:
        fill(mask, v.pts(catmull([(cx_ - 14, top - 8), (cx_ - 15, top - 30), (cx_ + 15, top - 30), (cx_ + 14, top - 8)], 3)))
        fill(mask, v.pts(blob(cx_ + 19, top - 19, 6, 7, 0, n=8)))
    for hx in hips:
        for sd in (-1, 1):
            fill(mask, v.pts(tube([(hx + sd * 70, 1430), (hx + sd * 74, 1360), (hx + sd * 62, 1318)], [6, 5, 5])))
        fill(mask, v.pts(tube([(hx - 64, 1322), (hx, 1310), (hx + 64, 1322)], [6, 6, 6])))


WX0, WX1, WY, SAG = -260, 1340, 968, 42
NBULB = 15
BULBS = [(lerp(WX0, WX1, (i + 0.5) / NBULB), 0.0) for i in range(NBULB)]
BULBS = [(x, WY + SAG * (1 - ((x - (WX0 + WX1) / 2) / ((WX1 - WX0) / 2)) ** 2)) for x, _ in BULBS]


def wire(mask, v):
    pts = [(x, WY + SAG * (1 - ((x - (WX0 + WX1) / 2) / ((WX1 - WX0) / 2)) ** 2)) for x in np.linspace(WX0, WX1, 60)]
    sp = v.pts(pts)
    cv2.polylines(mask, [np.round(sp * D.SC).astype(np.int32)], False, 255, max(1, int(2.2 * v.s())), cv2.LINE_AA, shift=D.SH)
    for bx, by in BULBS:
        fill(mask, v.pts(blob(bx, by + 13, 6, 9, 0, n=8)))


def bulb_on(i, t):
    """the message travels from his table to hers: bulbs light in turn from above him toward her, then the rest."""
    bx = BULBS[i][0]
    if B0[0] + 40 >= bx >= A0[0] - 40:                                     # the path between the two tables
        u = (B0[0] + 40 - bx) / (B0[0] - A0[0] + 80)
        t_on = lerp(T_SENT, T_ARRIVE - 0.1, u)
    else:                                                                  # the rest follow when she laughs
        d = min(abs(bx - A0[0]), abs(bx - B0[0]))
        t_on = T_ARRIVE + 0.35 + d / 900
    return ease_out((t - t_on) / 0.25) * (1 + 0.6 * pulse(t, t_on, 0.35))


def screen_glow(base, v, x, y, k, r=130):
    if k <= 0.01: return base
    sx, sy = v.p(x, y); rr = r * v.s()
    m = np.zeros((H // 4, W // 4), np.float32)
    cv2.circle(m, (int(sx / 4), int(sy / 4)), max(1, int(rr / 4)), 1.0, -1, cv2.LINE_AA)
    m = np.clip(cv2.resize(cv2.GaussianBlur(m, (0, 0), rr / 10), (W, H)) * 1.3, 0, 1)[..., None] * 0.62 * min(1.4, k)
    return base * (1 - m) + np.array([214, 226, 255], np.float32) * m


# ---------------------------------------------------------------- captions (lines not shown as typography)
PHR = D.phrases(TM, skip=(0, 1, 4, 6, 7, 8, 9))
PHR += [(S[1] - 0.06, T_HEY - 0.08, "Most men send:"), (S[6] - 0.06, T_I1 - 0.08, "It says:")]
PHR = sorted(PHR)
PHR = [(s0, min(e, PHR[i + 1][0] - 0.08) if i + 1 < len(PHR) else e, x) for i, (s0, e, x) in enumerate(PHR)]   # one at a time


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    k = smooth((t - T_DISS0) / (T_DISS1 - T_DISS0))                       # 0 apart, 1 together on the date
    base = D.sky(PRESET)
    base = D.clouds(base, v, t)
    warm = smooth((t - (T_ARRIVE - 0.1)) / 1.2)
    cool = smooth((t - (T_NOTH + 0.1)) / 0.6) * (1 - smooth((t - (T_ANS - 0.1)) / 0.8))
    sx, sy = v.p(548, 1196 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm), 0.8 * v.s(0.15))
    base = D.lakeside(base, v, t, PRESET, glitter=(1 - 0.5 * cool) * (1 + 0.4 * warm), sun_x=548)
    # the phone screens, a cool light round each silhouette (apart only)
    if k < 1:
        ga = (0.8 + 0.5 * pulse(t, T_HEY + 0.25, 0.5) - 0.25 * cool + 0.8 * pulse(t, T_ARRIVE - 0.05, 0.6)) * (1 - k)
        gb = (0.8 - 0.35 * io((t - (T_NOTH + 0.3)) / 0.7) * (1 - io((t - T_ANS) / 0.5)) + 0.9 * pulse(t, T_ARRIVE + 1.15, 0.6)) * (1 - k)
        base = screen_glow(base, v, A0[0] + 10, 1262, ga); base = screen_glow(base, v, B0[0] - 10, 1262, gb)
    # subject plane: the terrace, the wire and the two of them, one silhouette with the sun on its edges
    def plane(hips, cups, P):
        m = np.zeros((H, W), np.uint8)
        figure(m, v, hips[0], P[0], "A"); figure(m, v, hips[1], P[1], "B")
        terrace_at(m, v, (hips[0][0], hips[1][0]), cups)
        return m
    fig = None
    if k < 1: fig = plane((A0, B0), (), poses_apart(t)).astype(np.float32) * (1 - k)
    if k > 0:
        f1 = plane((A1, B1), (824, 862), poses_together(t)).astype(np.float32) * k
        fig = f1 if fig is None else fig + f1
    fig = np.clip(fig, 0, 255).astype(np.uint8)
    wire(fig, v)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    lit = [(*v.p(bx, by + 14), bulb_on(i, t)) for i, (bx, by) in enumerate(BULBS)]
    base = glow_points(base, lit, (255, 222, 160), r=18 * v.s(), a=0.95)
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
    if t < S[1] + 0.1:                                                     # her profile, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        D.words_line(layer, ["\u201cI'd", "fight", "you"], ws[3:6], 340, 104, TXT, t=t, out=S[1] - 0.2)
        D.words_line(layer, ["for", "the", "last"], ws[6:9], 460, 104, TXT, t=t, out=S[1] - 0.2)
        D.words_line(layer, ["dumpling.\u201d"], ws[9:10], 590, 82, TXT, t=t, out=S[1] - 0.2)
        k = ease_out(t / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "HER PROFILE SAYS", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    if T_HEY - 0.05 <= t < S[2] + 0.1:                                     # "hey", flat, over him
        a = ease_out((t - (T_HEY - 0.05)) / 0.25) * (1 - cl((t - (S[2] - 0.2)) / 0.25))
        D.line(layer, "\u201cHey.\u201d", 520, 82, SOFT, a)
    if T_BOLD - 0.05 <= t < S[6] - 0.2:                                    # the strong message, large
        ws = [w["start"] for w in LN[4]["words"]]
        o = S[6] - 0.5
        D.words_line(layer, ["\u201cBold", "claim."], ws[:2], 330, 82, TXT, t=t, out=o)
        D.words_line(layer, ["Which", "place", "is"], ws[2:5], 440, 104, TXT, t=t, out=o)
        D.words_line(layer, ["worth", "the", "fight?\u201d"], ws[5:8], 560, 104, TXT, t=t, out=o)
        ka = ease_out((t - (T_BOLD - 0.05)) / 0.3) * (1 - cl((t - o) / 0.3))
        D.line(layer, "SEND THIS INSTEAD", 282, 26, LABEL, 0.9 * ka, face=D.F_ISB, track=6)
    la = ease_out((t - (T_I1 - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        ws = [w["start"] for w in LN[6]["words"]]
        D.words_line(layer, ["I", "noticed", "you,"], ws[2:5], 436, 74, TXT, t=t, out=S[7] - 0.45)
        D.words_line(layer, ["not", "just", "your", "photos."], ws[5:9], 520, 74, TXT, t=t, out=S[7] - 0.45)
    if t >= T_OW - 0.05:                                                   # the close
        D.words_line(layer, "Open with her.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "Not with hey.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
