"""LAW 6: DON'T INTERVIEW HER — object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on a candle-lit table for two in The Usual's room):
  BEFORE  First date. Question cards pop up across the table one after another ("So, what do you do?", "Where are you
          from?", "Any siblings?", "Hobbies?"). With every card the candle flame shrinks; then it gutters, smokes, the room dims.
  REWIND  The cards topple backwards like dominoes and are gone.
  AFTER   One gold-edged card: "You look like you'd be ruthless at board games." The flame blooms tall and calm, the room
          warms and the two glasses drift closer (the film's signature move).
  CLOSE   "Questions ask for facts. A guess invites a story."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (16, 24, 48); INK = (40, 46, 74); CARD = (240, 232, 216)
DUR = 14.2
GROUND = 1440.0
ARCH = dict(x0=90.0, x1=990.0, top=GROUND + 34 - 280.0 * 900.0 / 270.0, bot=GROUND + 34)
SHOW_TEXT = True

TABLE_Y = 1228.0                       # where the objects stand
CANDLE_X, CANDLE_TOP = 540.0, 860.0
QUESTIONS = [(("So, what", "do you do?"), 222.0, 1214.0), (("Where are", "you from?"), 432.0, 1232.0),
             (("Any", "siblings?"), 648.0, 1214.0), (("Hobbies?",), 858.0, 1232.0)]
T_Q = [0.45, 1.1, 1.75, 2.4]           # each question card pops up
T_INT = 3.05                           # ...and it feels like an interview
T_FALL0 = 5.0                          # the cards topple backwards, left to right
T_GUESS = 6.75                         # the playful guess
T_BLOOM0, T_BLOOM1 = 7.25, 8.6
GUESS = ("\u201cYou look like you\u2019d be", "ruthless at board games.\u201d")


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def backout(x): x = cl(x); c1 = 1.5; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def arch_path(x0, x1, top, bot, inset=0.0):
    x0 += inset; x1 -= inset; top += inset; r = (x1 - x0) / 2
    p = skia.Path(); p.moveTo(x0, bot); p.lineTo(x0, top + r)
    p.arcTo(skia.Rect(x0, top, x1, top + 2 * r), 180, 180, False); p.lineTo(x1, bot); p.close(); return p


# ------------------------------------------------------------------ timing curves
def flame_h(t):
    """flame height in px: steady, shrinking with every question, guttering, recovering, then blooming."""
    h = 112.0
    for i, tq in enumerate(T_Q): h -= 17.0 * eo((t - tq - 0.1) / 0.45)
    h -= 22.0 * ss((t - T_INT) / 0.8)                             # gutters to ~22 px
    h += 46.0 * ss((t - T_FALL0 - 0.3) / 1.0)                     # breathes again once the cards are gone
    h += 100.0 * eio((t - T_BLOOM0) / (T_BLOOM1 - T_BLOOM0))       # blooms tall and calm
    return max(18.0, h)


def dim_k(t): return ss((t - T_INT) / 0.9) * (1 - ss((t - T_FALL0 - 0.2) / 0.8))
def warm_k(t): return ss((t - T_BLOOM0) / 1.4)
def smoke_k(t): return ss((t - T_INT - 0.4) / 0.6) * (1 - ss((t - T_FALL0 - 0.4) / 0.6))
def drift(t): return 46.0 * eio((t - T_BLOOM0 - 0.2) / 1.8)


# ------------------------------------------------------------------ the room and the table
def room(cv, t):
    k = 1.0 - 0.16 * dim_k(t); w = warm_k(t); fh = flame_h(t)
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 1000, 1500, [(*shade(BURG, 1.2 * k), 1), (*shade(BURG, k), 1), (*BURG_D, 1)], [0, 0.45, 1])))
    ap = arch_path(**ARCH)
    A.fill(cv, ap, (0, 0, 0), 1.0, shader=A.radial(540, 900, 780, [(*shade(BURG, 1.42 * k), 1), (*shade(BURG, 1.1 * k), 1), (*shade(BURG, 0.9 * k), 1)], [0, 0.6, 1]))
    for r, al in ((520, 0.10), (640, 0.07), (760, 0.05)):
        A.stroke(cv, A.path(A.arc(540, GROUND, r, math.pi, 2 * math.pi, 90), False), GOLD, 1.4, al)
    # candlelight on the wall: its reach follows the flame
    fy = CANDLE_TOP - fh * 0.45
    A.fill(cv, ap, (0, 0, 0), shader=A.radial(CANDLE_X, fy, 260 + fh * 3.0, [(255, 200, 130, 0.10 + 0.0011 * fh + 0.08 * w), (255, 180, 110, 0.0)]))
    A.stroke(cv, ap, GOLD, 2.6, 0.75); A.stroke(cv, arch_path(**ARCH, inset=-16), GOLD, 1.0, 0.35)
    A.fill(cv, A.rrect(-700, GROUND, W + 1400, 3000, 0), (0, 0, 0), shader=A.linear((0, GROUND), (0, H), [(*shade(BURG, 0.7), 1), (*BURG_D, 1)]))


def table(cv, t):
    fh = flame_h(t)
    top = A.path([(118, 1180), (962, 1180), (1012, 1250), (68, 1250)], True, False)
    A.fill(cv, top, (0, 0, 0), shader=A.linear((0, 1180), (0, 1250), [(*shade(BURG, 0.62), 1), (*shade(BURG, 0.86), 1)]))
    A.fill(cv, A.ellipse(CANDLE_X, 1216, 220 + fh * 1.4, 34), (255, 200, 130), 0.05 + 0.0016 * fh, 18)       # light pooled on the cloth
    # the cloth falls to the floor, a gold hem near the bottom
    drape = A.path([(68, 1250), (1012, 1250), (1040, 1600), (40, 1600)], True, False)
    A.fill(cv, drape, (0, 0, 0), shader=A.linear((0, 1250), (0, 1600), [(*shade(BURG, 0.8), 1), (*shade(BURG, 0.5), 1)]))
    for x in (190, 340, 540, 740, 890):                                                   # soft folds
        A.stroke(cv, A.path([(x, 1258), (x + (x - 540) * 0.03, 1596)], False, False), BURG_D, 10, 0.28, 8)
    A.stroke(cv, A.path([(52, 1560), (1028, 1560)], False, False), GOLD, 2.0, 0.55)
    A.stroke(cv, A.path([(68, 1250), (1012, 1250)], False, False), GOLD_L, 1.6, 0.45)
    A.fill(cv, A.ellipse(CANDLE_X, 1262, 300 + fh * 1.2, 40), (255, 196, 126), 0.035 + 0.0011 * fh, 26)    # candlelight spilling over the edge
    A.fill(cv, A.rrect(-100, 1600, W + 200, 400, 0), BURG_D, 1.0)


# ------------------------------------------------------------------ candle and flame
def flame(cv, x, yw, h, t):
    """a soft teardrop flame above the wick; it sways a little and flickers with a slow, smooth noise."""
    fl = 1 + 0.035 * math.sin(t * 13.1) + 0.025 * math.sin(t * 21.7 + 1.3)
    h = h * fl; w0 = 15 + h * 0.13
    sway = 3.0 * math.sin(t * 2.3) + 1.6 * math.sin(t * 5.9)
    us = np.linspace(0, 1, 26); L, R = [], []
    for u in us:
        hw = w0 * (1 - u) ** 1.15 * (1 - (1 - min(1, u / 0.26)) ** 2) + 0.6
        cx = x + sway * u ** 2; y = yw + 4 - h * u
        L.append((cx - hw, y)); R.append((cx + hw, y))
    tip = (x + sway, yw + 4 - h)
    pts = [(x, yw + 6)] + L[1:] + [tip] + R[::-1][:-1]
    P = A.path(pts, True)
    A.fill(cv, A.circle(x + sway * 0.3, yw - h * 0.45, h * 1.1 + 30), (255, 186, 100), 0.16, 30)
    A.fill(cv, P, (0, 0, 0), blur=1.2, shader=A.linear((0, yw + 6), (0, yw - h), [(120, 120, 210, 0.85), (255, 238, 196, 1.0), (255, 196, 96, 1.0), (240, 130, 50, 0.9)], [0, 0.18, 0.55, 1]))
    A.fill(cv, A.ellipse(x + sway * 0.2, yw - h * 0.26, w0 * 0.42, h * 0.24), (255, 252, 236), 0.85, 3)
    A.stroke(cv, A.path([(x, yw + 6), (x + 1.5, yw - 6)], False, False), (40, 24, 18), 3.0, 0.95)      # the wick


def smoke(cv, x, y, t, k):
    if k <= 0.01: return
    for j in range(3):
        us = np.linspace(0, 1, 30); ph = t * 1.7 + j * 2.1
        pts = [(x + 26 * u * math.sin(ph + u * 6.5) + 10 * j * u, y - 260 * u - 10 * j) for u in us]
        A.stroke(cv, A.path(pts, False), (200, 190, 186), 5 - j, 0.18 * k * (1 - 0.25 * j), 3)


def candle(cv, t):
    fh = flame_h(t); x = CANDLE_X; wv = 46.0
    A.fill(cv, A.ellipse(x + 10, TABLE_Y - 4, 120, 18), (16, 4, 8), 0.5, 10)
    body = A.rrect(x - wv, CANDLE_TOP, 2 * wv, TABLE_Y - 40 - CANDLE_TOP, 6)
    A.fill(cv, body, (0, 0, 0), shader=A.linear((x - wv, 0), (x + wv, 0), [(*shade(IVORY, 0.82), 1), (*IVORY, 1), (*shade(IVORY, 0.74), 1)], [0, 0.38, 1]))
    A.fill(cv, A.rrect(x - wv, CANDLE_TOP, 2 * wv, 90, 6), (255, 210, 150), 0.10 + 0.0014 * fh, 6)      # wax glowing under the flame
    A.fill(cv, A.ellipse(x, CANDLE_TOP + 2, wv - 3, 9), shade(IVORY, 0.9), 1.0)
    A.fill(cv, A.ellipse(x, CANDLE_TOP + 3, wv - 12, 6), (255, 214, 160), 0.55)
    drip = A.path([(x + wv - 12, CANDLE_TOP + 2), (x + wv - 4, CANDLE_TOP + 4), (x + wv - 4, CANDLE_TOP + 70), (x + wv - 10, CANDLE_TOP + 78), (x + wv - 14, CANDLE_TOP + 40)])
    A.fill(cv, drip, shade(IVORY, 0.92), 1.0)
    # brass holder
    A.fill(cv, A.ellipse(x, TABLE_Y - 14, 98, 18), (0, 0, 0), shader=A.linear((x - 98, 0), (x + 98, 0), [(120, 84, 40, 1), (*GOLD_L, 1), (*GOLD, 1), (110, 76, 36, 1)], [0, 0.35, 0.6, 1]))
    A.fill(cv, A.rrect(x - 60, TABLE_Y - 46, 120, 34, 10), (0, 0, 0), shader=A.linear((x - 60, 0), (x + 60, 0), [(120, 84, 40, 1), (*GOLD_L, 1), (*GOLD, 1), (110, 76, 36, 1)], [0, 0.35, 0.6, 1]))
    A.fill(cv, A.ellipse(x, TABLE_Y - 46, 60, 8), shade(GOLD, 0.8), 1.0)
    flame(cv, x, CANDLE_TOP - 2, fh, t)
    smoke(cv, x, CANDLE_TOP - fh - 10, t, smoke_k(t))


def glass(cv, cx, t, side):
    """a wine glass standing on the table: stem, foot, bowl with a little red wine; candlelight on the rim."""
    fh = flame_h(t); w = warm_k(t)
    by0, by1, rx = 900.0, 1070.0, 84.0                 # bowl top, bowl bottom, bowl half width
    A.fill(cv, A.ellipse(cx + 8, TABLE_Y - 2, 70, 12), (16, 4, 8), 0.45, 8)
    A.fill(cv, A.ellipse(cx, TABLE_Y - 6, 62, 11), (230, 222, 214), 0.42)
    A.stroke(cv, A.ellipse(cx, TABLE_Y - 6, 62, 11), (255, 246, 230), 1.4, 0.5)
    A.fill(cv, A.rrect(cx - 4, by1 + 10, 8, TABLE_Y - 6 - by1 - 10, 4), (236, 228, 220), 0.42)
    bowl = skia.Path(); bowl.moveTo(cx - rx, by0)
    bowl.cubicTo(cx - rx - 6, by0 + 110, cx - 40, by1 + 6, cx, by1 + 12)
    bowl.cubicTo(cx + 40, by1 + 6, cx + rx + 6, by0 + 110, cx + rx, by0); bowl.close()
    cv.save(); cv.clipPath(bowl, doAntiAlias=True)
    wy = 1000.0
    A.fill(cv, A.rrect(cx - rx - 20, wy, 2 * rx + 40, 200, 0), (0, 0, 0), shader=A.linear((0, wy), (0, by1 + 12), [(150, 34, 52, 0.95), (78, 12, 26, 0.98)]))
    A.fill(cv, A.ellipse(cx + side * -18, wy + 26, 30, 12), (255, 170, 120), 0.12 + 0.0012 * fh + 0.12 * w, 8)
    cv.restore()
    A.fill(cv, bowl, (230, 224, 220), 0.10)
    A.stroke(cv, bowl, (255, 246, 232), 1.8, 0.55)
    A.fill(cv, A.ellipse(cx, wy, rx - 6, 9), (186, 50, 68), 0.9); A.stroke(cv, A.ellipse(cx, wy, rx - 6, 9), (255, 190, 150), 1.2, 0.35 + 0.3 * w)
    A.stroke(cv, A.ellipse(cx, by0, rx, 10), (255, 246, 232), 1.8, 0.6)
    # candlelight caught on the side of the bowl nearest the flame
    hx = cx - side * rx * 0.62
    A.stroke(cv, A.path([(hx, by0 + 24), (hx - side * 6, by0 + 100)], False), (255, 236, 200), 4.0, 0.18 + 0.0018 * fh + 0.25 * w, 2)


# ------------------------------------------------------------------ tent cards
def card(cv, cx, bottom, w, h, lines, fs, up, fall, gold=False):
    """a folded tent card standing on the table. up: 0..1 pops it up from flat; fall: 0..1 topples it backwards."""
    if up <= 0.001: return
    ang = fall * math.pi / 2; sy = backout(up) * math.cos(ang)
    if sy <= 0.01: return
    dark = 1 - 0.35 * fall; fade = 1 - ss((fall - 0.65) / 0.35)          # a fallen card lies flat and slips out of sight
    A.fill(cv, A.ellipse(cx + 8, bottom + 2, w * 0.56, 12 + 10 * fall), (16, 4, 8), 0.45 * min(1, up * 2) * fade, 8)
    cv.save(); cv.saveLayerAlpha(None, int(255 * fade)); cv.translate(cx, bottom); cv.scale(1, sy)
    face = A.rrect(-w / 2, -h, w, h, 8)
    A.fill(cv, face, (0, 0, 0), shader=A.linear((0, -h), (0, 0), [(*shade(CARD, 1.03 * dark), 1), (*shade(CARD, 0.9 * dark), 1)]))
    A.stroke(cv, A.path([(-w / 2 + 6, -h + 3), (w / 2 - 6, -h + 3)], False, False), (255, 255, 250), 2.0, 0.6)   # the fold catches the light
    if gold:
        A.stroke(cv, A.rrect(-w / 2 + 10, -h + 10, w - 20, h - 20, 5), GOLD, 2.2, 0.95)
    else:
        A.stroke(cv, A.rrect(-w / 2 + 10, -h + 10, w - 20, h - 20, 5), shade(INK, 1.6), 1.0, 0.35)
    tc = (90, 24, 36) if gold else INK
    n = len(lines); gap = fs * 1.22; y0 = -h / 2 - (n - 1) * gap / 2 + fs * 0.34
    for i, s_ in enumerate(lines):
        A.text_line(cv, s_, 0, y0 + i * gap, A.fit(s_, fs, "SemiBoldItalic" if gold else "SemiBold", w - 40), shade(tc, dark), 1.0,
                    face="SemiBoldItalic" if gold else "SemiBold")
    cv.restore(); cv.restore()


def cards(cv, t):
    order = sorted(range(4), key=lambda i: QUESTIONS[i][2])      # back row first
    for i in order:
        lines, cx, bot = QUESTIONS[i]
        up = cl((t - T_Q[i]) / 0.42); fall = eio((t - T_FALL0 - 0.12 * i) / 0.42)
        if fall >= 0.999: continue
        card(cv, cx, bot, 198, 150, lines, 36, up, fall)
    card(cv, 540, 1236, 560, 156, GUESS, 38, cl((t - T_GUESS) / 0.5), 0.0, gold=True)


def scene(cv, t):
    room(cv, t)
    table(cv, t)
    d = drift(t)
    glass(cv, 262 + d, t, -1)
    glass(cv, 818 - d, t, 1)
    candle(cv, t)
    cards(cv, t)
    if dim_k(t) > 0: cv.drawPaint(skia.Paint(Color=C((10, 8, 20), 0.18 * dim_k(t))))


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.17 * (1.0 + 0.03 * ss(t / DUR))
    cv.save(); cv.translate(540, 1060); cv.scale(z, z); cv.translate(-540, -1060)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 560), skia.Paint(Shader=A.linear((0, 160), (0, 560), [(*BURG_D, 0.0), (*shade(BURG, 0.9), 0.7), (*shade(BURG, 0.95), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 3.0:
            headline(cv, ["First date."], -0.3, t, 330, (T["lead"],), L, (IVORY,), 0, out=2.75)
            headline(cv, ["You ask question after question."], 0.95, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=2.75)
        if 2.85 < t < 5.15:
            headline(cv, ["It starts to feel"], 2.95, t, 330, (T["lead"],), L, (IVORY,), 0, out=4.9)
            headline(cv, ["like an interview."], 3.7, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=4.9)
        if 5.1 < t < 9.45:
            headline(cv, ["Make a playful guess instead."], 5.25, t, 330, (T["lead"],), L, (IVORY,), 0, out=9.15)
        if 9.3 < t < 11.95:
            headline(cv, ["Questions ask for facts."], 9.45, t, 330, (T["lead"],), L, (IVORY,), 0, out=11.65)
            headline(cv, ["A guess invites a story."], 10.65, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=11.65)
        if t > 11.85:
            headline(cv, ["Follow for more", "laws of attraction."], 11.95, t, 330, (T["cta_lead"], T["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
            a = ss((t - 12.65) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 506, 24, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
