"""LAW 26: PICK UP THE THREAD. "Look, a bird." v7 standard (DUSK engine): a long stone wall by the lake at golden hour.

  BEFORE  Two people at the two ends of the wall, each on a phone, a lit screen glowing round each silhouette, and a slack
          golden thread hanging low between their screens: the chat that went quiet.
          "She replies two days later: sorry, crazy week." (her words in the sky) A light runs along the thread to him.
          "Most men send: oh, so you're alive?" (close over his shoulder) On "alive" the thread snaps; the ends fall.
          "Now she has to apologise again." (close on her) She sinks, her head drops.
  AFTER   "Don't mention the wait." (in the sky, held through the pause) He straightens, a breath.
          "Hey you. How was the crazy week?" The thread draws itself across the water from his phone to hers, taut and
          glowing (the signature moment). "Warm, easy, and about her." Her screen brightens; she laughs and types back.
  WHY     The camera cranes up into the sky: "Scolding makes replying a chore. Warmth makes it easy." As it rises the scene
          dissolves: the same wall, later, the two of them side by side.
  CLOSE   Down to the couple. "Don't keep score. Pick up the thread." Follow for a new law every day, Law 27 next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import cv2
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, light_figures, layer_fill, grass, fill, tube, catmull, blob,
                  qbez, ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_SORRY = D.wt(TM, 0, "sorry"); T_WEEK0 = D.wt(TM, 0, "week")
T_OH = D.wt(TM, 1, "oh"); T_ALIVE = D.wt(TM, 1, "alive")
T_NOW = S[2]; T_APOL = D.wt(TM, 2, "apolog")
T_DONT = S[3]; T_WAIT = D.wt(TM, 3, "wait")
T_HEY = S[4]; T_HOW = D.wt(TM, 4, "how"); T_WEEK = D.wt(TM, 4, "week")
T_WARM = S[5]; T_HER = D.wt(TM, 5, "her")
T_SCOLD = S[6]; T_WARMTH = D.wt(TM, 6, "warmth")
T_KEEP = S[7]; T_PICK = D.wt(TM, 7, "pick"); T_END = E[7]; T_FOL = S[8]
DUR = round(E[8] + 1.6, 2)
COVER_T = round(T_PICK + 0.6, 2)                     # the cover: together on the wall, close and lit
T_SENT = T_HOW - 0.05                                # the thread leaves his phone...
T_ARRIVE = min(T_WEEK + 0.45, S[5] - 0.05)           # ...and reaches hers
T_DISS0, T_DISS1 = S[6] + 0.9, S[6] + 1.75          # the dissolve to the two of them together, while the camera rises
A0, B0 = (270, 1412), (838, 1412)                    # apart: the two ends of the wall
A1, B1 = (430, 1412), (652, 1412)                    # together
PA, PB = (A0[0] + 14, 1270), (B0[0] - 14, 1270)     # the two phones (in front of them, so the bodies hide the ends)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)
GOLD = (255, 246, 222)

CAM = Cam([
    (0.00, 554, 1070, 1.2), (S[1] - 0.01, 556, 1074, 1.27),              # 1 wide: the wall, the slack thread
    (S[1], 700, 1160, 1.72), (S[2] - 0.01, 704, 1164, 1.84),              # 2 medium over his shoulder: the thread snaps
    (S[2], 276, 1186, 2.35), (S[3] - 0.01, 272, 1190, 2.45),              # 3 close on her: she sinks
    (S[3], 560, 1070, 1.24), (S[5] + 0.14, 554, 1064, 1.2),               # 4 wide: the thread crosses
    (S[5] + 0.15, 310, 1104, 1.95), (S[6] - 0.1, 324, 1100, 2.05),        # 5 medium on her: she laughs, types back
    (S[6] + 1.4, 545, 700, 0.62), (S[7] - 0.25, 545, 690, 0.60),          # 6 crane up into the sky
    (S[7] + 0.85, 548, 1150, 1.5), (DUR, 548, 1146, 1.58),                # 7 down to the couple, together
])


def laugh(t, t0):
    if t < t0 - 0.2: return 0.0
    e = cl((t - (t0 - 0.2)) / 0.3) * math.exp(-max(0.0, t - (t0 + 0.6)) / 0.7)
    return e * abs(math.sin((t - t0) * 11.0))


# ---------------------------------------------------------------- poses, apart (before) and together
def poses_apart(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    # her: head down to her phone, typing her "sorry"; a small lift as she sends it
    A.drop = 1.0; A.slump = 0.25; A.pitch = 0.75; A.yaw = -0.06
    A.pitch -= 0.15 * pulse(t, T_WEEK0 - 0.05, 0.6)
    # "alive?": a small flinch; then she sinks and her head drops
    A.pitch -= 0.25 * pulse(t, T_ALIVE + 0.1, 0.45); A.shrug = 0.5 * pulse(t, T_ALIVE + 0.1, 0.45)
    sink = io((t - (T_APOL - 0.1)) / 0.6) * (1 - io((t - (T_ARRIVE - 0.2)) / 0.5))
    A.slump += 0.45 * sink; A.pitch += 0.2 * sink; A.roll = -5 * sink
    # the thread reaches her phone: her head comes up, she laughs, then leans in to type back
    up = io((t - (T_ARRIVE - 0.05)) / 0.35)
    A.pitch = lerp(A.pitch, 0.22, up) - 0.25 * laugh(t, T_ARRIVE + 0.2)
    A.shrug += 1.0 * laugh(t, T_ARRIVE + 0.2)
    A.yaw += 0.45 * pulse(t, T_ARRIVE + 0.35, 1.3)                       # a glance along the wall, toward him
    A.slump = lerp(A.slump, 0.0, up)
    A.lean = 5 * io((t - (T_HER - 0.1)) / 0.6)
    if t > T_HER: A.pitch = lerp(A.pitch, 0.6, io((t - T_HER) / 0.5))   # typing back
    # him: on his phone; a sharp nod as he sends "alive?"; then he sinks a little
    B.phone = 1.0; B.pitch = 0.95; B.slump = 0.45; B.yaw = 0.06
    B.pitch -= 0.3 * pulse(t, T_WEEK0 + 0.2, 0.7)                         # her reply: his head lifts
    B.pitch += 0.22 * pulse(t, T_ALIVE - 0.1, 0.35); B.roll = -6 * pulse(t, T_OH - 0.1, 0.9)
    B.slump += 0.3 * io((t - (T_NOW + 0.3)) / 0.7) * (1 - io((t - (T_DONT - 0.05)) / 0.5))
    # "don't mention the wait": a breath, he straightens; a warm, easy nod as he sends
    B.slump -= 0.45 * io((t - (T_DONT - 0.05)) / 0.5)
    B.shrug = -0.35 * pulse(t, T_DONT, 1.1)
    B.pitch -= 0.3 * pulse(t, T_DONT + 0.1, 1.0)
    B.pitch += 0.16 * pulse(t, T_SENT - 0.1, 0.45)
    lift = io((t - (T_ARRIVE + 1.1)) / 0.5)                               # her reply: his head lifts, a beat
    B.pitch -= 0.45 * lift; B.roll += 5 * lift
    return A, B


def talk(t, t0, t1, k=1.0):
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def poses_together(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    g, tg = talk(t, T_DISS1 - 0.2, T_KEEP + 0.6, 0.7)                     # she tells him about the week, hands going
    g2, tg2 = talk(t, T_PICK + 0.3, DUR, 0.45)
    g, tg = max((g, tg), (g2, tg2), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    A.yaw = 0.9; A.lean = 4 + 3 * io((t - T_KEEP) / 1.0)
    A.shrug = 0.7 * laugh(t, T_PICK + 0.05); A.pitch = -0.2 * laugh(t, T_PICK + 0.05)
    B.yaw = -0.82; B.lean = -3 - 2 * io((t - T_KEEP) / 1.0)
    B.pitch = 0.1 * math.sin((t - T_DISS1) * 4.2) * (0.5 + 0.5 * math.sin(t * 0.9))   # he listens: small nods
    B.roll = 5 * pulse(t, T_PICK + 0.05, 0.8)
    return A, B


# ---------------------------------------------------------------- the lake wall: a long low stone wall, one mooring post
WALL = 1418


def wall(mask, v):
    fill(mask, v.pts([(-900, WALL), (2000, WALL), (2000, 4000), (-900, 4000)]))
    fill(mask, v.pts([(-900, WALL - 10), (2000, WALL - 10), (2000, WALL + 4), (-900, WALL + 4)]))      # coping stones
    for bx in (-120, 1240):                                                                           # mooring posts
        fill(mask, v.pts(catmull([(bx - 16, WALL), (bx - 15, WALL - 52), (bx - 8, WALL - 60), (bx + 8, WALL - 60),
                                  (bx + 15, WALL - 52), (bx + 16, WALL)], 4)))


def screen_glow(base, v, x, y, k, r=130):
    if k <= 0.01: return base
    sx, sy = v.p(x, y); rr = r * v.s()
    m = np.zeros((H // 4, W // 4), np.float32)
    cv2.circle(m, (int(sx / 4), int(sy / 4)), max(1, int(rr / 4)), 1.0, -1, cv2.LINE_AA)
    m = np.clip(cv2.resize(cv2.GaussianBlur(m, (0, 0), rr / 10), (W, H)) * 1.3, 0, 1)[..., None] * 0.62 * min(1.4, k)
    return base * (1 - m) + np.array([214, 226, 255], np.float32) * m


# ---------------------------------------------------------------- the thread: slack, snapped, then drawn across, taut
def thread_paths(t):
    """list of (world points, alpha, width) to draw, and the position of a running light (or None)."""
    out, spark = [], None
    mid = ((PA[0] + PB[0]) / 2, 0)
    if t < T_ALIVE + 0.05:                                                # slack and dim, low over the water
        tug = 40 * pulse(t, T_OH, T_ALIVE + 0.05 - T_OH) + 60 * io((t - (T_ALIVE - 0.25)) / 0.3)   # pulled tight on the dig
        c = (mid[0], 1318 - tug)
        a = 0.7 + 0.3 * pulse(t, T_SORRY, 1.6)
        out.append((qbez(PA, c, PB, 56), a, 3.0))
        u = cl((t - (T_SORRY - 0.05)) / 1.3)                              # her reply runs along it to him
        if 0 < u < 1:
            P = qbez(PA, c, PB, 2, u); spark = (tuple(P[-1]), math.sin(math.pi * u))
    elif t < S[3] + 0.4:                                                  # snapped: the two halves fall and fade
        if t < T_ALIVE + 0.45: spark = ((mid[0], 1300), 1.4 * (1 - cl((t - T_ALIVE) / 0.45)))   # a flash at the break
        k = ease_out((t - T_ALIVE) / 0.7); a = 0.75 * (1 - cl((t - (T_ALIVE + 0.6)) / 1.6))
        for p0, sd in ((PA, 1), (PB, -1)):
            tip = (mid[0] - sd * (20 + 60 * k), 1300 + 130 * k)
            c = (lerp(p0[0], tip[0], 0.5), 1320 + 80 * k)
            out.append((qbez(p0, c, tip, 28), a, 2.4))
    if t >= T_SENT:                                                       # drawn across from his phone to hers
        u = io((t - T_SENT) / (T_ARRIVE - T_SENT))
        settle = 1 - math.exp(-max(0.0, t - T_ARRIVE) * 3.0)
        c = (mid[0], lerp(1178, 1150, settle) + 6 * math.sin(t * 2.2))
        P = qbez(PB, c, PA, 60, max(0.02, u))
        fade = 1 - smooth((t - T_DISS0) / (T_DISS1 - T_DISS0))
        out.append((P, (0.95 + 0.25 * pulse(t, T_ARRIVE, 0.6)) * fade, 5.2))
        if u < 1: spark = (tuple(P[-1]), 1.0)
        elif t < T_ARRIVE + 1.4:                                          # a soft light runs back along it: her answer
            w = cl((t - (T_ARRIVE + 0.4)) / 0.9)
            if 0 < w < 1: spark = (tuple(qbez(PA, c, PB, 2, w)[-1]), math.sin(math.pi * w) * fade)
    return out, spark


def draw_thread(base, v, t):
    paths, spark = thread_paths(t)
    m = np.zeros((H, W), np.float32)
    for P, a, wd in paths:
        if a <= 0.01: continue
        sp = v.pts([tuple(p) for p in P])
        cv2.polylines(m, [np.round(sp * D.SC).astype(np.int32).reshape(-1, 1, 2)], False, float(cl(a)),
                      max(1, int(round(wd * v.s()))), cv2.LINE_AA, shift=D.SH)
    if m.max() > 0:
        sh = np.clip(cv2.GaussianBlur(m, (0, 0), 2.5 * v.s()) * 1.4, 0, 1)[..., None] * 0.35       # a soft dark edge, for contrast
        base = base * (1 - sh) + np.array(INK, np.float32) * sh
        glow = cv2.GaussianBlur(m, (0, 0), 9 * v.s()) * 1.2
        mm = np.clip(m + glow, 0, 1)[..., None]
        base = base * (1 - mm) + np.array(GOLD, np.float32) * mm
    if spark:
        (x, y), k = spark; sx, sy = v.p(x, y)
        base = D.glow_points(base, [(sx, sy, cl(k))], (255, 238, 196), r=16 * v.s(), a=0.95)
    return base


# ---------------------------------------------------------------- captions (lines not shown as typography)
PHR = D.phrases(TM, skip=(0, 1, 3, 4, 6, 7, 8))
PHR += [(S[1] - 0.06, T_OH - 0.08, "Most men send:")]
PHR = sorted(PHR)
PHR = [(s0, min(e, PHR[i + 1][0] - 0.08) if i + 1 < len(PHR) else e, x) for i, (s0, e, x) in enumerate(PHR)]   # one at a time


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    k = smooth((t - T_DISS0) / (T_DISS1 - T_DISS0))                       # 0 apart, 1 together
    warm = smooth((t - (T_ARRIVE - 0.1)) / 1.2)
    cool = smooth((t - (T_ALIVE + 0.1)) / 0.6) * (1 - smooth((t - (T_DONT + 0.1)) / 0.9))
    base = D.mix_sky(PRESET, "sunset", 0.3 * warm)
    base = D.clouds(base, v, t)
    sx, sy = v.p(548, 1196 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm), 0.8 * v.s(0.15))
    base = D.lakeside(base, v, t, PRESET, glitter=(1 - 0.5 * cool) * (1 + 0.4 * warm), sun_x=548)
    if k < 1:                                                             # the phone screens (apart only)
        ga = (0.8 + 0.4 * pulse(t, T_WEEK0, 0.5) - 0.3 * cool + 0.9 * pulse(t, T_ARRIVE - 0.05, 0.6)) * (1 - k)
        gb = (0.8 + 0.4 * pulse(t, T_SORRY + 1.2, 0.5) - 0.3 * cool + 0.5 * pulse(t, T_SENT, 0.5) + 0.8 * pulse(t, T_ARRIVE + 1.2, 0.6)) * (1 - k)
        base = screen_glow(base, v, PA[0], 1262, ga); base = screen_glow(base, v, PB[0], 1262, gb)
        base = draw_thread(base, v, t)

    def plane(hips, P):
        m = np.zeros((H, W), np.uint8)
        figure(m, v, hips[0], P[0], "A"); figure(m, v, hips[1], P[1], "B")
        wall(m, v)
        return m
    fig = None
    if k < 1: fig = plane((A0, B0), poses_apart(t)).astype(np.float32) * (1 - k)
    if k > 0:
        f1 = plane((A1, B1), poses_together(t)).astype(np.float32) * k
        fig = f1 if fig is None else fig + f1
    fig = np.clip(fig, 0, 255).astype(np.uint8)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    base, _ = layer_fill(base, grass(t, 17, 36, 1566, 40, 110), 1.3, v, INK, 1.0, blur=max(0.0, (z - 1.7) * 2.2))
    if cool > 0.01: base = base * (1 - 0.08 * cool) + np.array([150, 150, 162], np.float32) * (0.08 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    D.series_tag(layer, t, META.get("law"), col=LABEL)
    if t < S[1] + 0.1:                                                     # her late reply, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        o = S[1] - 0.2
        k = ease_out((t - ws[0]) / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "TWO DAYS LATER, SHE REPLIES", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
        D.words_line(layer, ["\u201cSorry,"], ws[5:6], 370, 104, TXT, t=t, out=o)
        D.words_line(layer, ["crazy", "week!\u201d"], ws[6:8], 490, 104, TXT, t=t, out=o)
    if T_OH - 0.05 <= t < S[2] + 0.1:                                      # the dig, flat, over him
        a = ease_out((t - (T_OH - 0.05)) / 0.25) * (1 - cl((t - (S[2] - 0.2)) / 0.25))
        ws = [w["start"] for w in LN[1]["words"]]
        D.words_line(layer, ["\u201cOh,", "so", "you're", "alive?\u201d"], ws[3:7], 560, 82, SOFT, t=t, out=S[2] - 0.25)
    if T_DONT - 0.05 <= t < S[4] - 0.1:                                    # the law, held through the pause
        ws = [w["start"] for w in LN[3]["words"]]
        o = S[4] - 0.4
        D.words_line(layer, ["Don't", "mention"], ws[:2], 360, 104, TXT, t=t, out=o)
        D.words_line(layer, ["the", "wait."], ws[2:4], 480, 104, TXT, t=t, out=o)
    if T_HEY - 0.05 <= t < S[5] + 0.4:                                     # the warm reply
        ws = [w["start"] for w in LN[4]["words"]]
        o = S[5] + 0.1
        D.words_line(layer, ["\u201cHey", "you."], ws[:2], 340, 82, TXT, t=t, out=o)
        D.words_line(layer, ["How", "was", "the"], ws[2:5], 446, 104, TXT, t=t, out=o)
        D.words_line(layer, ["crazy", "week?\u201d"], ws[5:7], 566, 104, TXT, t=t, out=o)
        ka = ease_out((t - (T_HEY - 0.05)) / 0.3) * (1 - cl((t - o) / 0.3))
        D.line(layer, "SEND THIS INSTEAD", 282, 26, LABEL, 0.9 * ka, face=D.F_ISB, track=6)
    la = ease_out((t - (T_SCOLD - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_SCOLD - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_WARMTH - 0.1)) / 0.4) * la
        D.line(layer, "Scolding makes replying a chore.", 436, 66, TXT, k1)
        D.line(layer, "Warmth makes it easy.", 516, 66, TXT, k2)
    if t >= T_KEEP - 0.05:                                                 # the close
        ws = [w["start"] for w in LN[7]["words"]]
        D.words_line(layer, ["Don't", "keep", "score."], ws[:3], 300, 74, TXT, t=t)
        D.words_line(layer, ["Pick", "up", "the", "thread."], ws[3:7], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
