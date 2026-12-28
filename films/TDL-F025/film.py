"""LAW 24: TAKE THE NO LIGHTLY. "Look, a bird." v7 standard (DUSK engine): a bench on a promenade above the city in rose
light, an unlit street lamp beside it.

  BEFORE  "She says: I can't Saturday." (her words as a quote in the sky) She half turns to him, a small shake of the head.
          "Most men push: Sunday? Monday? Tuesday?" (close over her shoulder) He leans closer with every day; the days
          pile up in the sky over them; she leans away and looks down. "It feels like pressure." The light cools.
  AFTER   "Take the no lightly." (in the sky, held through the pause) The three pushed days lift out of the sky and fly off
          over the city as three birds (the signature moment). He sits back, shoulders down.
          "No worries. If another night works, tell me." He turns to her, easy, one small nod. "Now the choice is hers,
          and it's easy." She turns back to him and smiles.
  WHY     The camera cranes up into the sky, the three birds gliding far off: "Pushing makes her defend her no. Ease lets
          her choose."
  CLOSE   Back down to the couple. "Hear the no. Leave the door open." Follow for a new law every day, Law 25 next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import cv2
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, bench, street_lamp, light_figures, layer_fill,
                  ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp, flap)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
W0 = LN[0]["words"]; W1 = LN[1]["words"]; W4 = LN[4]["words"]
T_CANT = D.wt(TM, 0, "can"); T_SAT = D.wt(TM, 0, "sat")
T_PUSH = D.wt(TM, 1, "push"); DAYS = [D.wt(TM, 1, d) for d in ("sun", "mon", "tue")]
T_PRESS = D.wt(TM, 2, "pressure")
T_TAKE = S[3]; T_LIGHT = D.wt(TM, 3, "lightly"); T_TAKE_END = E[3]
T_NOW0 = S[4]; T_IF = D.wt(TM, 4, "if"); T_TELL = D.wt(TM, 4, "tell")
T_HERS = D.wt(TM, 5, "hers"); T_EASY = D.wt(TM, 5, "easy")
T_PUSHG = S[6]; T_EASE = D.wt(TM, 6, "ease")
T_HEAR = S[7]; T_LEAVE = D.wt(TM, 7, "leave"); T_END = E[7]; T_FOL = S[8]
DUR = round(E[8] + 1.6, 2)
COVER_T = round(T_LEAVE + 0.5, 2)                   # the cover: the two of them turned to each other, close
A_HIP, B_HIP = (430, 1412), (652, 1412)
LAMP = dict(x=900, top=930, ground=1520)
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 70, 62)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 62, 50)

CAM = Cam([
    (0.00, 570, 1170, 1.42), (S[1] - 0.01, 584, 1172, 1.58),               # 1 medium: her no
    (S[1], 548, 1186, 2.05), (S[3] - 0.05, 556, 1190, 2.2),                # 2 close on the two of them: the push
    (S[3] + 0.7, 600, 1130, 1.3), (S[5] - 0.1, 604, 1128, 1.38),           # 3 medium-wide: the days fly off, he sits back
    (S[5] + 0.3, 590, 1160, 1.7), (S[6] - 0.1, 594, 1164, 1.78),           # 4 medium: she turns back and smiles
    (S[6] + 1.3, 560, 700, 0.62), (S[7] - 0.25, 560, 690, 0.60),           # 5 crane up into the sky: why it works
    (S[7] + 0.85, 590, 1150, 1.55), (DUR, 590, 1146, 1.62),                # 6 down to the couple: resolution
])


def poses(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0); A.drop = 1.0
    # ---- her no: half turned to him, a small shake of the head on "can't"
    A.yaw = 0.6 + 0.22 * math.sin((t - T_CANT) * 12.0) * pulse(t, T_CANT - 0.05, 0.75); A.lean = 2
    # ---- the push: with each day she leans further away and looks down
    away = sum(io((t - (d - 0.05)) / 0.35) for d in DAYS) / 3 * (1 - io((t - (T_TELL - 0.2)) / 0.6))
    A.yaw -= 0.95 * away; A.pitch = 0.4 * away; A.lean -= 13 * away
    A.slump = 0.3 * io((t - T_PRESS) / 0.6) * (1 - io((t - T_TELL) / 0.6))
    # ---- in the release her head lifts to the birds; then she turns back to him and smiles
    A.pitch -= 0.55 * pulse(t, T_TAKE + 0.15, 1.6)
    if t > T_HERS - 0.25:
        back = back_out((t - (T_HERS - 0.25)) / 0.55, 1.15)
        A.yaw = lerp(A.yaw, 1.12, cl(back)); A.pitch = lerp(A.pitch, -0.08, cl(back))   # she turns right round to him
        A.pitch -= 0.2 * pulse(t, T_EASY - 0.05, 0.6); A.shrug = 0.55 * pulse(t, T_EASY - 0.05, 0.5)
        A.lean = lerp(A.lean, 5, cl(back)) + 5 * io((t - (T_EASY + 0.05)) / 0.8) + 2 * io((t - S[7]) / 1.0)
    # ---- him: he turns to her and leans in a little more with every day, a nod on each
    B.yaw = -0.55
    push = sum(io((t - (d - 0.08)) / 0.3) for d in DAYS) / 3 * (1 - io((t - (T_TAKE - 0.05)) / 0.6))
    B.yaw -= 0.3 * push; B.lean = -15 * push
    B.pitch = sum(0.16 * pulse(t, d - 0.02, 0.32) for d in DAYS)
    B.shrug = 0.3 * pulse(t, T_PUSH - 0.05, 0.4)
    B.slump = 0.18 * io((t - T_PRESS) / 0.6) * (1 - io((t - T_TAKE) / 0.5))
    # ---- he takes the no lightly: a breath, sits back, looks up at the birds, then turns to her, easy
    rel = io((t - (T_TAKE - 0.05)) / 0.7)
    B.shrug -= 0.3 * pulse(t, T_TAKE + 0.05, 1.2)
    B.lean += 3 * rel
    B.yaw = lerp(B.yaw, 0.15, rel * (1 - io((t - (T_NOW0 - 0.3)) / 0.5)))
    B.pitch -= 0.35 * pulse(t, T_TAKE + 0.2, 1.5)
    if t > T_NOW0 - 0.3:
        turn = back_out((t - (T_NOW0 - 0.3)) / 0.5, 1.15)
        B.yaw = lerp(0.15, -0.82, cl(turn))
        B.pitch = 0.12 * pulse(t, D.wt(TM, 4, "worr") - 0.02, 0.45)          # one small nod on "worries"
        B.shrug = 0.35 * pulse(t, T_TELL - 0.05, 0.5)                       # an easy open shrug on "tell me"
        B.lean = 3 - 4 * io((t - (T_EASY + 0.1)) / 0.9) - 2 * io((t - S[7]) / 1.0)             # and he meets her, a little
    return A, B


def hair_lag(t):
    return -0.5 * pulse(t, DAYS[0], 0.7) - 0.4 * pulse(t, DAYS[2], 0.7) + 0.6 * pulse(t, T_HERS, 0.7)


# ---------------------------------------------------------------- the pushed days: pile up, then fly off as birds
DAY_POS = [(610, 312, "Sunday?"), (468, 414, "Monday?"), (640, 516, "Tuesday?")]
T_FLY = T_TAKE - 0.12                                # they lift as "Take" begins, clear before it lands


def bird_at(i, t):
    """screen position, wing, scale of the bird that was day i. Up and out of the text area fast, then off to the right."""
    x0, y0, _ = DAY_POS[i]; t0 = T_FLY + 0.12 * i
    if t < t0: return None
    u = t - t0
    x0 += 90; y0 += 40                               # from the middle of the word
    if u < 0.55:
        k = ease_out(u / 0.55); return x0 + 120 * k, y0 - (y0 - 150 + 40 * i) * k, flap(t + i * 0.13, 6), 0.42
    k = (u - 0.55) / 1.6
    if k > 1: return None
    return x0 + 120 + 700 * io(k), 150 + 40 * i - 60 * k - 30 * math.sin(k * 3 + i), flap(t + i * 0.13, 5), 0.42 - 0.12 * k


def draw_birds(layer, v, t):
    pts = []
    for i in range(3):
        b = bird_at(i, t)
        if b: pts.append(b)
    if S[6] - 0.4 < t < S[7] + 0.4:                  # the crane: the three of them gliding far off over the city
        for i in range(3):
            k = (t - (S[6] - 0.4)) / (S[7] + 0.8 - S[6])
            wx, wy = lerp(-120, 1180, k) + 70 * i, 640 - 30 * i + 18 * math.sin(t * 1.5 + i)
            x, y = v.p(wx, wy, 0.35); pts.append((x, y, flap(t + i * 0.2, 4), 0.26))
    for x, y, wing, s in pts:
        spr = D.bird(wing, False, round(s, 2), col=INK)
        if -300 < x < W + 300 and -300 < y < H + 300:
            layer.alpha_composite(spr, (int(x - 150 * spr.width / 300), int(y - 160 * spr.width / 300)))


def days_text(layer, t):
    if not (DAYS[0] - 0.05 <= t < T_FLY + 0.4): return
    for (x, y, w), tw in zip(DAY_POS, DAYS):
        k = ease_out((t - tw + 0.04) / 0.25) * (1 - cl((t - T_FLY) / 0.16))
        sc = 1 + 0.12 * pulse(t, tw, 0.3)
        D.line(layer, w, y + 10 * (1 - k), int(82 * sc), SOFT, k, cx=x)


# ---------------------------------------------------------------- frame
PHR = D.phrases(TM, skip=(0, 1, 3, 4, 6, 7, 8))
PHR = sorted(PHR + [(S[1] - 0.06, DAYS[0] - 0.08, "Most men push:")])


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    warm = smooth((t - (T_TAKE + 0.2)) / 1.6)
    cool = smooth((t - (DAYS[1] - 0.1)) / 0.6) * (1 - smooth((t - (T_TAKE + 0.1)) / 0.8))
    base = D.mix_sky(PRESET, "sunset", 0.3 * warm)
    base = D.clouds(base, v, t)
    sx, sy = v.p(548, 1196 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm), 0.8 * v.s(0.15))
    base = D.city(base, v, t, PRESET, 0.0)
    base, _ = layer_fill(base, [[(-1500, 1372), (2600, 1372), (2600, 4000), (-1500, 4000)]], 0.9, v, (70, 50, 40))   # the promenade
    fig = np.zeros((H, W), np.uint8)
    A, B = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); figure(fig, v, B_HIP, B, "B")
    bench(fig, v); street_lamp(fig, v, **LAMP); D.ground(fig, v, 1436)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    if cool > 0.01: base = base * (1 - 0.08 * cool) + np.array([150, 150, 162], np.float32) * (0.08 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    draw_birds(layer, v, t)                          # the birds are part of the picture, so they stay with SHOW_TEXT off
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    D.series_tag(layer, t, META.get("law"), col=LABEL)
    if t < S[1] + 0.1:                                                     # her no, in the sky, with the voice
        ws = [w["start"] for w in W0]
        o = S[1] - 0.2
        D.words_line(layer, ["\u201cI", "can't"], ws[2:4], 340, 104, TXT, t=t, out=o)
        D.words_line(layer, ["Saturday.\u201d"], ws[4:5], 460, 104, TXT, t=t, out=o)
        k = ease_out((t - ws[0]) / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "SHE SAYS", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
    days_text(layer, t)                                                    # the push, piling up over them
    if T_TAKE - 0.05 <= t < S[4] - 0.1:                                    # the law, held through the pause
        ws = [w["start"] for w in LN[3]["words"]]
        o = S[4] - 0.4
        ws[0] += 0.12
        D.words_line(layer, ["Take", "the", "no"], ws[:3], 360, 104, TXT, t=t, out=o)
        D.words_line(layer, ["lightly."], ws[3:4], 480, 104, TXT, t=t, out=o)
    if T_NOW0 - 0.05 <= t < S[5] + 0.3:                                    # what he says
        ws = [w["start"] for w in W4]
        o = S[5] + 0.0
        D.words_line(layer, ["\u201cNo", "worries."], ws[:2], 340, 104, TXT, t=t, out=o)
        D.words_line(layer, ["If", "another", "night", "works,"], ws[2:6], 474, 66, TXT, t=t, out=o)
        D.words_line(layer, ["tell", "me.\u201d"], ws[6:8], 552, 66, TXT, t=t, out=o)
        ka = ease_out((t - (T_NOW0 - 0.05)) / 0.3) * (1 - cl((t - o) / 0.3))
        D.line(layer, "INSTEAD, SAY", 282, 26, LABEL, 0.9 * ka, face=D.F_ISB, track=6)
    la = ease_out((t - (T_PUSHG - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_PUSHG - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_EASE - 0.1)) / 0.4) * la
        D.line(layer, "Pushing makes her defend her no.", 436, 66, TXT, k1)
        D.line(layer, "Ease lets her choose.", 516, 66, TXT, k2)
    if t >= T_HEAR - 0.05:                                                 # the close
        ws = [w["start"] for w in LN[7]["words"]]
        D.words_line(layer, ["Hear", "the", "no."], ws[:3], 300, 74, TXT, t=t)
        D.words_line(layer, ["Leave", "the", "door", "open."], ws[3:7], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT)


if __name__ == "__main__":
    import sys
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
