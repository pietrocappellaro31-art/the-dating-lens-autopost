"""LAW 2: THE ONE-WORD REPLY — object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, all on one phone standing on the table of The Usual's room):
  BEFORE  She replies "ok". His worried paragraph types itself and grows until it pushes her "ok" off the screen;
          "Read" appears and the screen dims. Nothing comes back.
  REWIND  The paragraph deletes itself line by line and collapses (the film's signature move).
  AFTER   A short, light reply: "Okay, mysterious one." Her typing dots, then two warm replies. The room's light warms.
  CLOSE   "Short and playful beats long and worried."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (16, 24, 48); NIGHT = (14, 20, 40); INK = (40, 46, 74)
DUR = 14.6
GROUND = 1440.0
ARCH = dict(x0=90.0, x1=990.0, top=GROUND + 34 - 280.0 * 900.0 / 270.0, bot=GROUND + 34)
SHOW_TEXT = True


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)


def arch_path(x0, x1, top, bot, inset=0.0):
    x0 += inset; x1 -= inset; top += inset; r = (x1 - x0) / 2
    p = skia.Path(); p.moveTo(x0, bot); p.lineTo(x0, top + r)
    p.arcTo(skia.Rect(x0, top, x1, top + 2 * r), 180, 180, False); p.lineTo(x1, bot); p.close(); return p


def room(cv, warm):
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 1000, 1500, [(*shade(BURG, 1.22), 1), (*BURG, 1), (*BURG_D, 1)], [0, 0.45, 1])))
    ap = arch_path(**ARCH)
    A.fill(cv, ap, (0, 0, 0), 1.0, shader=A.radial(540, 1080, 760, [(*shade(BURG, 1.45), 1), (*shade(BURG, 1.12), 1), (*shade(BURG, 0.92), 1)], [0, 0.6, 1]))
    for r, al in ((520, 0.10), (640, 0.07), (760, 0.05)):
        A.stroke(cv, A.path(A.arc(540, GROUND, r, math.pi, 2 * math.pi, 90), False), GOLD, 1.4, al)
    A.fill(cv, ap, (0, 0, 0), shader=A.radial(540, 1100, 700, [(255, 204, 146, 0.06 + 0.26 * warm), (255, 190, 130, 0.0)]))
    A.stroke(cv, ap, GOLD, 2.6, 0.75); A.stroke(cv, arch_path(**ARCH, inset=-16), GOLD, 1.0, 0.35)
    A.fill(cv, A.rrect(-700, GROUND, W + 1400, 3000, 0), (0, 0, 0), shader=A.linear((0, GROUND), (0, H), [(*shade(BURG, 0.78), 1), (*BURG_D, 1)]))


# ------------------------------------------------------------------ the phone
PX0, PX1, PTOP, PBOT, PR = 300.0, 780.0, 560.0, 1418.0, 66.0
SX0, SX1, STOP, SBOT = PX0 + 18, PX1 - 18, PTOP + 18, PBOT - 18
HEAD_H = 118.0; BAR_H = 96.0
CHAT_TOP, CHAT_BOT = STOP + HEAD_H, SBOT - BAR_H
BUB_MAX = 372.0; PAD_X, PAD_Y = 24.0, 18.0
FS = 33; LH = 42.0

LONG = "Hey, sorry if I said something wrong. I just thought we were having a really good time and I wasn't sure if you were busy or if I did something? Anyway, no worries if you're busy, just let me know."
SHORT = "Okay, mysterious one."
R1, R2 = "haha sorry, long day.", "how was yours?"
T_OK = 0.25
T_L0, T_L1 = 1.35, 3.45          # the worried paragraph types itself
T_READ = 3.6
T_D0, T_D1 = 4.75, 5.45          # ...and deletes itself
T_S0, T_S1 = 5.65, 6.35          # the light reply
T_DOTS0, T_DOTS1 = 6.75, 7.75
T_R1, T_R2 = 7.8, 8.45


def wrap(s, size=FS, face="SemiBold", maxw=BUB_MAX - 2 * PAD_X):
    f = skia.Font(A.TF[face], size); out, cur = [], ""
    for w_ in s.split(" "):
        nxt = (cur + " " + w_).strip()
        if f.measureText(nxt) <= maxw or not cur: cur = nxt
        else: out.append(cur); cur = w_
    if cur: out.append(cur)
    return out


def text_w(s, size=FS, face="SemiBold"): return skia.Font(A.TF[face], size).measureText(s)


def messages(t):
    """(side, text, pop) for every bubble on screen at t; side 'her' (left, ivory) or 'him' (right, gold)."""
    m = []
    if t >= T_OK: m.append(("her", "ok", ss((t - T_OK) / 0.22)))
    if T_L0 <= t < T_D1:
        k = cl((t - T_L0) / (T_L1 - T_L0)) if t < T_D0 else 1 - cl((t - T_D0) / (T_D1 - T_D0))
        n = int(round(len(LONG) * k))
        if n > 0: m.append(("him", LONG[:n], 1.0))
    if t >= T_S0:
        n = int(round(len(SHORT) * cl((t - T_S0) / (T_S1 - T_S0))))
        if n > 0: m.append(("him", SHORT[:n], 1.0))
    if T_DOTS0 <= t < T_DOTS1: m.append(("her", None, ss((t - T_DOTS0) / 0.2)))
    if t >= T_R1: m.append(("her", R1, ss((t - T_R1) / 0.22)))
    if t >= T_R2: m.append(("her", R2, ss((t - T_R2) / 0.22)))
    return m


def bubble_size(text):
    if text is None: return 118.0, 62.0
    lines = wrap(text)
    w = max(text_w(l) for l in lines) + 2 * PAD_X
    return max(76.0, w), len(lines) * LH + 2 * PAD_Y - 8


def draw_bubble(cv, side, text, pop, y_bot, t):
    w, h = bubble_size(text)
    x = SX0 + 26 if side == "her" else SX1 - 26 - w
    s = 0.6 + 0.4 * eo(pop)
    cx = x if side == "her" else x + w
    cv.save(); cv.translate(cx, y_bot); cv.scale(s, s); cv.translate(-cx, -y_bot)
    a = min(1.0, max(0.0, pop * 1.6))
    col = (232, 224, 208) if side == "her" else GOLD
    A.fill(cv, A.rrect(x, y_bot - h, w, h, 26), (0, 0, 0), 0.25 * a, 6)
    A.fill(cv, A.rrect(x, y_bot - h, w, h, 26), col, a)
    A.fill(cv, A.rrect(x, y_bot - h, w, h, 26), (0, 0, 0), shader=A.linear((0, y_bot - h), (0, y_bot), [(255, 255, 255, 0.10 * a), (60, 40, 20, 0.08 * a)]))
    tc = INK if side == "her" else (58, 22, 26)
    if text is None:                                   # her typing dots
        for i in range(3):
            b = 0.5 + 0.5 * math.sin(2 * math.pi * 2.2 * t - i * 0.9)
            A.fill(cv, A.ellipse(x + 34 + 25 * i, y_bot - h / 2 - 6 * b, 8, 8), shade(INK, 1.6), (0.45 + 0.5 * b) * a)
    else:
        for i, l in enumerate(wrap(text)):
            A.text_line(cv, l, x + PAD_X, y_bot - h + PAD_Y + 26 + i * LH, FS, tc, a, face="SemiBold", align="left")
    cv.restore()
    return h


def phone(cv, t):
    body = A.rrect(PX0, PTOP, PX1 - PX0, PBOT - PTOP, PR)
    A.fill(cv, A.rrect(PX0 + 8, PTOP + 26, PX1 - PX0, PBOT - PTOP, PR), (14, 4, 8), 0.45, 26)     # soft shadow on the wall
    A.fill(cv, body, (0, 0, 0), shader=A.linear((PX0, 0), (PX1, 0), [(*shade(NAVY, 1.15), 1), (*NAVY_D, 1), (*shade(NAVY, 0.9), 1)], [0, 0.55, 1]))
    A.stroke(cv, body, GOLD, 2.4, 0.85); A.stroke(cv, A.rrect(PX0 + 6, PTOP + 6, PX1 - PX0 - 12, PBOT - PTOP - 12, PR - 6), GOLD_L, 1.0, 0.25)
    scr = A.rrect(SX0, STOP, SX1 - SX0, SBOT - STOP, PR - 18)
    warm = ss((t - T_R1) / 1.4)
    A.fill(cv, scr, (0, 0, 0), shader=A.linear((0, STOP), (0, SBOT), [(*shade(NIGHT, 1.5 + 0.5 * warm), 1), (*NIGHT, 1)]))
    cv.save(); cv.clipPath(scr, doAntiAlias=True)
    A.fill(cv, A.ellipse(540, SBOT - 120, 300, 260), (255, 196, 140), 0.10 * warm, 60)
    # chat, stacked from the input bar upward (a long message pushes the older ones up and off the screen)
    cv.save(); cv.clipRect(skia.Rect(SX0, CHAT_TOP, SX1, CHAT_BOT))
    y = CHAT_BOT - 26
    msgs = messages(t)
    read_k = ss((t - T_READ) / 0.3) * (1 - ss((t - T_D0) / 0.2))
    for i, (side, text, pop) in enumerate(reversed(msgs)):
        if i == 0 and read_k > 0 and side == "him":
            A.text_line(cv, "Read 9:42 pm", SX1 - 30, y + 2, 20, shade(IVORY, 0.75), 0.8 * read_k, face="Inter", align="right")
            y -= 30 * read_k
        h = draw_bubble(cv, side, text, pop, y, t)
        y -= (h + 16) * (0.6 + 0.4 * eo(pop))
    cv.restore()
    # header: an initial, a name, a gold hairline
    A.fill(cv, A.rrect(SX0, STOP, SX1 - SX0, HEAD_H, 0), (*shade(NAVY_D, 1.1),), 0.96)
    A.fill(cv, A.ellipse(SX0 + 70, STOP + 66, 28, 28), GOLD, 0.95); A.text_line(cv, "S", SX0 + 70, STOP + 78, 32, NAVY_D, 1.0, face="SemiBold")
    A.text_line(cv, "Sofia", SX0 + 116, STOP + 76, 32, IVORY, 0.95, face="SemiBold", align="left")
    A.stroke(cv, A.path([(SX0, STOP + HEAD_H), (SX1, STOP + HEAD_H)], False, False), GOLD, 1.0, 0.4)
    A.fill(cv, A.rrect(540 - 60, STOP + 16, 120, 26, 13), (4, 6, 14), 1.0)     # camera notch
    # input bar
    A.fill(cv, A.rrect(SX0, CHAT_BOT, SX1 - SX0, BAR_H, 0), shade(NAVY_D, 1.1), 0.96)
    A.stroke(cv, A.rrect(SX0 + 22, CHAT_BOT + 20, SX1 - SX0 - 110, 52, 26), shade(IVORY, 0.6), 1.2, 0.5)
    A.text_line(cv, "Message", SX0 + 46, CHAT_BOT + 55, 22, shade(IVORY, 0.55), 0.6, face="Inter", align="left")
    A.fill(cv, A.ellipse(SX1 - 52, CHAT_BOT + 46, 26, 26), GOLD, 0.9)
    A.stroke(cv, A.path([(SX1 - 62, CHAT_BOT + 46), (SX1 - 42, CHAT_BOT + 46), (SX1 - 50, CHAT_BOT + 38)], False, False), NAVY_D, 3.0, 0.9)
    # the screen dims while he waits after the paragraph
    dim = ss((t - T_READ - 0.2) / 0.6) * (1 - ss((t - T_D0) / 0.35))
    if dim > 0: A.fill(cv, scr, (2, 4, 10), 0.38 * dim)
    A.fill(cv, scr, (0, 0, 0), shader=A.linear((SX0, STOP), (SX1, STOP + 500), [(255, 255, 255, 0.035), (255, 255, 255, 0.0)]))   # glass sheen
    cv.restore()
    A.stroke(cv, scr, (0, 0, 0), 2.0, 0.6)
    # brass stand
    A.fill(cv, A.rrect(PX0 + 40, GROUND - 26, PX1 - PX0 - 80, 26, 8), (0, 0, 0), shader=A.linear((0, GROUND - 26), (0, GROUND), [(*GOLD_L, 1), (*GOLD, 1), (120, 84, 40, 1)]))
    A.stroke(cv, A.path([(PX0 + 48, GROUND - 22), (PX1 - 48, GROUND - 22)], False, False), (255, 240, 200), 1.2, 0.6)


def scene(cv, t):
    warm = ss((t - T_R1) / 1.6)
    room(cv, warm)
    cv.save(); cv.clipRect(skia.Rect(0, GROUND + 2, W, H))
    cv.saveLayerAlpha(None, 26); cv.translate(0, 2 * GROUND + 4); cv.scale(1, -1); phone(cv, t); cv.restore()
    cv.drawRect(skia.Rect(0, GROUND, W, H), skia.Paint(Shader=A.linear((0, GROUND), (0, GROUND + 380), [(*shade(BURG, 0.62), 0.0), (*BURG_D, 0.85)])))
    cv.restore()
    A.fill(cv, A.ellipse(540, GROUND + 4, 270, 16), (16, 4, 8), 0.55, 10)
    phone(cv, t)


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.0 + 0.03 * ss(t / DUR)
    cv.save(); cv.translate(540, 1000); cv.scale(z, z); cv.translate(-540, -1000)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 560), skia.Paint(Shader=A.linear((0, 160), (0, 560), [(*BURG_D, 0.0), (*shade(BURG, 0.9), 0.7), (*shade(BURG, 0.95), 0.0)], [0, 0.45, 1])))
        T = A.TYPE
        if t < 2.2:
            headline(cv, ["She replies \u201cok\u201d."], -0.3, t, 330, (T["lead"],), ("SemiBold",), (IVORY,), 0, out=1.9)
            headline(cv, ["What do you send?"], 0.55, t, 430, (T["emphasis"],), ("SemiBoldItalic",), (GOLD_L,), 0, out=1.9)
        if 2.05 < t < 4.75:
            headline(cv, ["The worried paragraph"], 2.15, t, 330, (T["lead"],), ("SemiBold",), (IVORY,), 0, out=4.45)
            headline(cv, ["reads like pressure."], 2.45, t, 430, (T["emphasis"],), ("SemiBoldItalic",), (GOLD_L,), 0, out=4.45)
        if 4.6 < t < 9.35:
            headline(cv, ["Answer light."], 4.8, t, 330, (T["lead"],), ("SemiBold",), (IVORY,), 0, out=9.05)
            headline(cv, ["Give her something fun to answer."], 6.0, t, 430, (T["emphasis"],), ("SemiBoldItalic",), (GOLD_L,), 0, out=9.05)
        if 9.2 < t < 12.1:
            headline(cv, ["Short and playful"], 9.35, t, 330, (T["lead"],), ("SemiBold",), (IVORY,), 0, out=11.75)
            headline(cv, ["beats long and worried."], 9.9, t, 430, (T["emphasis"],), ("SemiBoldItalic",), (GOLD_L,), 0, out=11.75)
        if t > 11.95:
            headline(cv, ["Follow for more", "laws of attraction."], 12.05, t, 330, (T["cta_lead"], T["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
            a = ss((t - 12.75) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 506, 24, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
