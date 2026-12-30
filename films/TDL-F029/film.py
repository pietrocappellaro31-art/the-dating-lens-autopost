"""LAW 28: LAUGH OFF THE SLIP. "Look, a bird." v7 standard (DUSK engine): the lakeside bench at dusk.

  BEFORE  "Your joke falls flat." (in the sky) He has just told it, turned to her, shoulders up, waiting; she gives a
          small polite nod and looks back at the lake. On "flat" a small dull ring opens on the water.
          "Most men say: sorry, that was dumb. I'm bad at this." (close over her shoulder) His head drops, a shake of
          the head, shoulders fall; the ring spreads grey. "Now she has to comfort you." She turns to him, an open hand.
  AFTER   "Laugh at it instead." (in the sky, held through the pause) He straightens, a breath, a little laugh in his
          shoulders. "Okay, that one died. Moment of silence." He turns to her; on "moment of silence" he bows his head
          in mock mourning, and she laughs: the dull ring turns gold and spreads across the lake in rings of light
          (the signature moment). She leans in.
  WHY     The camera cranes up into the sky, the lake below full of light: "Apologising makes the slip bigger.
          Laughing at it makes it charming."
  CLOSE   Back down to the couple. "Laugh off the slip. Then keep going." Follow for a new law every day, Law 29 is next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import cv2
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, bench, light_figures, layer_fill, grass, fill,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_JOKE = D.wt(TM, 0, "joke"); T_FLAT = D.wt(TM, 0, "flat")
T_SORRY = D.wt(TM, 1, "sorry"); T_DUMB = D.wt(TM, 1, "dumb"); T_BAD = D.wt(TM, 1, "bad")
T_COMF = D.wt(TM, 2, "comfort")
T_LAUGH = S[3]
T_OKAY = S[4]; T_DIED = D.wt(TM, 4, "died"); T_MOM = D.wt(TM, 4, "moment"); T_SIL = D.wt(TM, 4, "silence")
T_SHE = S[5]; T_YOURS = D.wt(TM, 5, "yours")
T_APO = S[6]; T_LAUGHING = D.wt(TM, 6, "laughing"); T_CHARM = D.wt(TM, 6, "charming")
T_OFF = S[7]; T_KEEP = S[8]; T_END = E[8]; T_FOL = S[9]
T_HER_LAUGH = E[4] + 0.12                            # she laughs as he finishes the mock eulogy
DUR = round(E[9] + 1.6, 2)
COVER_T = round(S[7] + 0.9, 2)                       # the cover: leaning in, the lake full of light
A_HIP, B_HIP = (430, 1412), (652, 1412)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 556, 1170, 1.46), (S[1] - 0.01, 570, 1172, 1.6),               # 1 medium: the joke lands flat
    (S[1], 616, 1176, 2.7), (S[2] - 0.05, 624, 1180, 2.82),                # 2 close over her shoulder: the apology
    (S[2], 548, 1168, 1.72), (S[3] - 0.05, 544, 1168, 1.78),               #   medium on her: she has to comfort him
    (S[3] + 0.7, 556, 1150, 1.3), (S[4] - 0.1, 556, 1150, 1.34),           # 3 medium-wide: he laughs it off, the lake
    (S[5] - 0.1, 560, 1160, 1.48),                                         #   a slow push-in as the rings spread
    (S[5] + 0.4, 584, 1164, 1.6), (S[6] - 0.1, 590, 1166, 1.66),           # 4 medium: she laughs, leans in
    (S[6] + 1.3, 556, 700, 0.62), (S[7] - 0.25, 556, 690, 0.60),           # 5 crane up into the sky: why it works
    (S[7] + 0.85, 566, 1150, 1.5), (DUR, 566, 1146, 1.58),                 # 6 down to the couple: resolution
])


def talk(t, t0, t1, k=1.0):
    """her hand: an open hand that rises and turns with the phrasing."""
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def laugh(t, t0, d=0.9):
    """a laugh: a quick bounce of head and shoulders that settles."""
    if t < t0 - 0.2: return 0.0
    e = cl((t - (t0 - 0.2)) / 0.3) * math.exp(-max(0.0, t - (t0 + d)) / 0.7)
    return e * abs(math.sin((t - t0) * 11.0))


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    # ---- her hand: comforting him on "comfort you"; at ease at the close
    gc, tgc = talk(t, T_COMF - 0.5, S[3] - 0.1, 0.8)
    gl, tgl = talk(t, T_YOURS + 0.2, DUR, 0.4)
    g, tg = max((gc, tgc), (gl, tgl), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    # ---- the joke: turned half to him; on "flat" a small polite nod, and she looks back at the lake
    A.yaw = 0.7 * io((t + 0.2) / 0.4) * (1 - 0.85 * io((t - (T_FLAT + 0.15)) / 0.6))
    A.pitch = 0.1 * pulse(t, T_FLAT, 0.5)
    A.lean = 3 * io(t / 0.6)
    # ---- "comfort you": she has to turn back to him, a sympathetic tilt
    cm = io((t - (T_COMF - 0.6)) / 0.6) * (1 - io((t - (T_OKAY - 0.1)) / 0.6))
    A.yaw += 0.8 * cm; A.roll = -7 * cm; A.lean += 3 * cm
    A.slump = 0.25 * cm
    # ---- "okay, that one died": she turns to him; she laughs on the eulogy; leans in
    if t > T_OKAY - 0.2:
        k = cl(back_out((t - (T_OKAY - 0.2)) / 0.5, 1.15))
        A.yaw = lerp(A.yaw, 0.95, k); A.roll = lerp(A.roll, 0.0, k); A.slump = lerp(A.slump, 0.0, k)
        lg = laugh(t, T_HER_LAUGH, 1.1)
        A.pitch = -0.06 * pulse(t, T_DIED, 0.5) - 0.3 * lg; A.shrug = 0.95 * lg
        A.lean = 4 + 4 * io((t - (T_SHE - 0.1)) / 0.7) + 2 * io((t - S[7]) / 1.0)
    # ---- him: turned to her after the joke, shoulders up, waiting; it falls flat
    wait = 1 - io((t - (T_FLAT + 0.3)) / 0.5)
    B.yaw = -0.7 * wait; B.shrug = 0.35 * wait
    # ---- "sorry, that was dumb. I'm bad at this": head drops, a shake of the head, shoulders fall
    sorry = io((t - (T_SORRY - 0.15)) / 0.35) * (1 - io((t - (T_LAUGH - 0.1)) / 0.5))
    B.pitch = 0.32 * sorry
    B.yaw += 0.15 * math.sin((t - T_SORRY) * 2 * math.pi * 2.6) * pulse(t, T_SORRY - 0.05, 0.8)
    B.yaw += 0.12 * math.sin((t - T_BAD) * 2 * math.pi * 2.8) * pulse(t, T_BAD - 0.05, 0.6)
    B.slump = 0.45 * io((t - T_DUMB) / 0.6) * (1 - io((t - (T_LAUGH - 0.05)) / 0.5))
    # ---- "laugh at it instead": he straightens, a breath, a little laugh in his shoulders
    B.shrug += -0.25 * pulse(t, T_LAUGH + 0.05, 1.0) + 0.45 * laugh(t, T_LAUGH + 0.9, 0.35)
    B.pitch -= 0.1 * pulse(t, T_LAUGH + 0.3, 1.0)
    # ---- "okay, that one died": he turns to her; "moment of silence": a mock-solemn bow, held
    if t > T_OKAY - 0.25:
        turn = cl(back_out((t - (T_OKAY - 0.25)) / 0.45, 1.2))
        B.yaw = lerp(B.yaw, -0.8, turn)
        bow = io((t - (T_MOM - 0.05)) / 0.35) * (1 - io((t - (T_HER_LAUGH + 0.25)) / 0.45))
        B.pitch = 0.1 * pulse(t, T_OKAY, 0.4) + 0.75 * bow
        B.roll = 4 * bow
        B.slump = 0.0
        B.shrug = 0.6 * laugh(t, T_HER_LAUGH + 0.3, 0.6)
        if t > T_SHE: B.pitch += 0.08 * math.sin((t - T_SHE) * 3.8) * cl((t - T_SHE) / 0.8)
    B.lean = 5 * bow if t > T_OKAY - 0.25 else 0.0
    B.lean += -2 * io((t - T_OKAY) / 0.6) - 3 * io((t - T_SHE) / 0.8) - 2 * io((t - S[7]) / 1.0)
    return A, B


def hair_lag(t):
    return 0.5 * pulse(t, T_COMF - 0.5, 0.7) - 0.4 * pulse(t, T_FLAT + 0.15, 0.8) + 0.6 * pulse(t, T_OKAY - 0.2, 0.6) \
        + 0.35 * laugh(t, T_HER_LAUGH, 1.1)


# ---------------------------------------------------------------- the rings on the lake: the signature
RING = (872, 1298)                                   # where the joke "fell": on the lake, between him and the far shore
DEPTH = 0.5                                          # the lake's layer depth in dusk.lakeside()


def rings(t):
    """(radius in world px, alpha, gold 0..1) for each ring on the water."""
    out = []
    if t > T_FLAT:                                    # the flat joke: one dull ring that widens and fades
        u = t - T_FLAT
        gold = smooth((t - (T_HER_LAUGH - 0.1)) / 0.4)
        a = (0.95 * math.exp(-u / 4.0)) * (1 - gold) + gold
        out.append((18 + 46 * u ** 0.6, a, gold, 1.3))
        if u > 0.25: out.append((10 + 34 * (u - 0.25) ** 0.6, a * 0.8, gold, 1.1))
    if t > T_HER_LAUGH - 0.1:                        # her laugh: rings of light spread across the lake
        for j in range(6):
            t0 = T_HER_LAUGH - 0.1 + 0.32 * j
            if t < t0: continue
            u = t - t0
            r = 20 + 150 * u ** 0.75
            a = ease_out(u / 0.3) * math.exp(-u / 6.0) * (1 - 0.1 * j)
            out.append((r, a, 1.0, 1.0 + 0.15 * j))
    return out


def draw_rings(base, v, t):
    R = rings(t)
    if not R: return base
    dull = np.zeros((H, W), np.float32); gold = np.zeros((H, W), np.float32)
    cx, cy = v.p(RING[0], RING[1], DEPTH); s = v.s(DEPTH)
    for r, a, gk, wk in R:
        rx = r * s; ry = r * 0.1 * s
        if rx < 1: continue
        th = max(1, int(round(2.2 * s * wk)))
        if (1 - gk) * a > 0.01:
            cv2.ellipse(dull, (int(cx), int(cy)), (int(rx), max(1, int(ry))), 0, 0, 360, (1 - gk) * a, th, cv2.LINE_AA)
        if gk * a > 0.01:
            cv2.ellipse(gold, (int(cx), int(cy)), (int(rx), max(1, int(ry))), 0, 0, 360, gk * a, th, cv2.LINE_AA)
    # only on the water: the lake band at its layer depth
    y0 = v.p(0, 1238, DEPTH)[1]; y1 = v.p(0, 1318, DEPTH)[1]
    band = np.zeros((H, 1), np.float32); band[max(0, int(y0)):max(0, min(H, int(y1)))] = 1
    dull *= band; gold *= band
    if dull.max() > 0:
        dm = np.clip(dull + cv2.GaussianBlur(dull, (0, 0), 2.0) * 0.5, 0, 1)[..., None] * 0.7
        base = base * (1 - dm) + np.array([196, 190, 200], np.float32) * dm
    if gold.max() > 0:
        halo = cv2.GaussianBlur(gold, (0, 0), 5.0) * 0.8
        m = np.clip(gold + halo, 0, 1)[..., None]
        base = base * (1 - m) + np.array([255, 224, 168], np.float32) * m
    return base


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 1, 3, 4, 6, 7, 8, 9), max_words=8)
PHR = sorted(PHR + [(S[1] - 0.06, T_SORRY - 0.08, "Most men say:")])


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    warm = smooth((t - (T_HER_LAUGH - 0.1)) / 1.4)
    cool = smooth((t - (T_FLAT - 0.1)) / 0.7) * (1 - smooth((t - (T_OKAY - 0.1)) / 0.9))
    base = D.mix_sky(PRESET, "sunset", 0.3 * warm)
    base = D.clouds(base, v, t)
    sx, sy = v.p(548, 1206 + 24 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.15 * warm), 0.8 * v.s(0.15))
    base = D.lakeside(base, v, t, PRESET, glitter=(1 - 0.5 * cool) * (1 + 0.6 * warm), sun_x=548)
    base = draw_rings(base, v, t)
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    bench(fig, v); fill(fig, v.pts(D.KNOLL))
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    base, _ = layer_fill(base, grass(t, 11), 1.3, v, INK, 1.0, blur=max(0.0, (z - 1.7) * 2.2))
    if cool > 0.01: base = base * (1 - 0.08 * cool) + np.array([150, 150, 160], np.float32) * (0.08 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    D.series_tag(layer, t, META.get("law"), col=LABEL)
    if t < T_SORRY:                                                        # the hook, in the sky, with the voice
        ws = [w["start"] for w in LN[0]["words"]]
        o = T_SORRY - 0.3
        D.words_line(layer, ["Your", "joke"], ws[0:2], 330, 112, TXT, t=t, out=o)
        D.words_line(layer, ["falls", "flat."], ws[2:4], 456, 112, TXT, t=t, out=o)
    if T_SORRY - 0.05 <= t < S[3]:                                         # the apology, flat, over him
        ws = [w["start"] for w in LN[1]["words"]]
        o = S[3] - 0.35
        D.words_line(layer, ["\u201cSorry,", "that", "was", "dumb."], ws[3:7], 380, 74, SOFT, t=t, out=o, cx=620)
        D.words_line(layer, ["I'm", "bad", "at", "this.\u201d"], ws[7:11], 470, 74, SOFT, t=t, out=o, cx=620)
    if T_LAUGH - 0.05 <= t < T_OKAY - 0.15:                                # the instruction, held through the pause
        ws = [w["start"] for w in LN[3]["words"]]
        D.words_line(layer, ["Laugh", "at", "it"], ws[:3], 340, 104, TXT, t=t, out=T_OKAY - 0.45)
        D.words_line(layer, ["instead."], ws[3:4], 460, 104, TXT, t=t, out=T_OKAY - 0.45)
    if T_OKAY - 0.05 <= t < S[6] - 0.2:                                    # what he says, large
        ws = [w["start"] for w in LN[4]["words"]]
        o = S[6] - 0.5
        D.words_line(layer, ["\u201cOkay,", "that", "one", "died."], ws[:4], 330, 96, TXT, t=t, out=o)
        D.words_line(layer, ["Moment", "of", "silence.\u201d"], ws[4:7], 448, 96, TXT, t=t, out=o)
        ka = ease_out((t - (T_OKAY - 0.05)) / 0.3) * (1 - cl((t - o) / 0.3))
        D.line(layer, "LAUGH AT IT INSTEAD", 272, 26, LABEL, 0.9 * ka, face=D.F_ISB, track=6)
    la = ease_out((t - (T_APO - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_APO - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_LAUGHING - 0.1)) / 0.4) * la
        D.line(layer, *D_fit("Apologising makes the slip bigger.", 66), TXT, k1)
        D.line(layer, *D_fit("Laughing at it makes it charming.", 66, 520), TXT, k2)
    if t >= T_OFF - 0.05:                                                  # the close
        D.words_line(layer, "Laugh off the slip.".split(), [w["start"] for w in LN[7]["words"]], 300, 74, TXT, t=t)
        D.words_line(layer, "Then keep going.".split(), [w["start"] for w in LN[8]["words"]], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT)


def D_fit(s, size, y=436, maxw=820):
    """(text, y, size) with the size shrunk so the line stays inside 820 px."""
    f = D.font(D.F_IT, size)
    while f.getlength(s) > maxw and size > 40:
        size -= 2; f = D.font(D.F_IT, size)
    return s, y, size


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
