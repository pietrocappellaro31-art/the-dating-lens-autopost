"""LAW 13: OPEN WITH THE MOMENT. An object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on a cafe table at night):
  BEFORE  "Don't open with a line." A rubber stamp thumps "Are you a magician?" onto card after card; the pile fans out
          into identical copies. "She's heard it before."
  AFTER   "Notice the moment." The copies slide away and a fresh card slides in; a fountain pen writes, in gold ink,
          about what is actually on the table: "That's a brave amount of cream." (the tall whipped-cream tower on her
          cup). As the words land, the cream tower gives a little bow, steam rises and the candle burns warm (the
          signature: live handwriting that the scene answers).
  CLOSE   "A line is about you. A moment is about you both."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (14, 21, 44); INK = (58, 62, 92); WOOD = (74, 40, 30); COFFEE = (92, 52, 34)
DUR = 14.6
SHOW_TEXT = True

TOP_Y = 1010.0                         # the back edge of the table top
CX, CY = 470.0, 1190.0                 # where the card lies
CARD_W, CARD_H, SQ = 400.0, 240.0, 0.6 # card size, and how flat it lies (y squash)
CUPX, CUPY = 780.0, 1112.0             # the cup's base
CANX, CANY = 250.0, 1095.0             # the candle
T_THUNK = [1.3, 2.05, 2.75, 3.35]      # the stamp comes down
T_FAN = 3.6                            # the identical copies fan out
T_AWAY = 5.0                           # the copies slide away and the stamp lifts out
T_IN = 5.35                            # a fresh card slides in
T_W1, T_W2, T_W_END = 6.15, 7.2, 8.25  # the pen writes line 1, line 2
LINE1, LINE2 = "That\u2019s a brave", "amount of cream."
STAMPED = "Are you a magician?"


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mixc(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))
def warm(t): return ss((t - T_W_END + 0.2) / 1.0)
def bow(t):                            # the cream tower's bow once the words land: a damped wobble
    u = t - (T_W_END - 0.1)
    return 0.0 if u < 0 else 0.11 * math.exp(-u * 2.2) * math.sin(u * 7.0)


# ------------------------------------------------------------------ room and table
def room(cv, t):
    wk = warm(t)
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 760, 1300, [(*shade(BURG, 1.05), 1), (*shade(BURG, 0.72), 1), (*BURG_D, 1)], [0, 0.5, 1])))
    for x in (150, 540, 930):                                     # a window of night beyond, three tall panes
        A.fill(cv, A.rrect(x - 130, 300, 260, 640, 130 if x == 540 else 14), (0, 0, 0), shader=A.linear((0, 300), (0, 940), [(*NAVY_D, 1), (*shade(NAVY, 0.9), 1)]))
        A.stroke(cv, A.rrect(x - 130, 300, 260, 640, 130 if x == 540 else 14), shade(GOLD, 0.7), 3.0, 0.55)
    _r = np.random.default_rng(5)
    for i in range(26):                                           # far city lights, soft
        x = _r.uniform(30, 1050); y = _r.uniform(620, 930)
        A.fill(cv, A.circle(x, y, _r.uniform(3, 7)), (255, 206, 140), 0.18 + 0.1 * math.sin(t * 0.8 + i), 4)
    A.fill(cv, A.rrect(0, 300, W, 640, 0), BURG_D, 0.25)
    cv.drawPaint(skia.Paint(Shader=A.radial(CANX + 40, CANY - 80, 700, [(255, 196, 120, 0.12 + 0.14 * wk), (255, 180, 110, 0.0)])))


def table(cv, t):
    wk = warm(t)
    A.fill(cv, A.rrect(-40, TOP_Y, W + 80, H - TOP_Y + 40, 0), (0, 0, 0), shader=A.linear((0, TOP_Y), (0, H), [(*shade(WOOD, 0.8), 1), (*shade(WOOD, 1.1), 1), (*shade(WOOD, 0.55), 1)], [0, 0.3, 1]))
    _r = np.random.default_rng(9)
    for i in range(46):                                           # grain running away from us, in perspective
        x0 = _r.uniform(-200, 1280); y = TOP_Y
        pts = [(540 + (x0 - 540) * (1 + 1.8 * k), TOP_Y + k * 920 + 6 * math.sin(k * 9 + i)) for k in np.linspace(0, 1, 14)]
        A.stroke(cv, A.path(pts, False), (36, 18, 12) if i % 3 else (120, 74, 52), _r.uniform(0.8, 2.0), _r.uniform(0.08, 0.2))
    A.stroke(cv, A.path([(-40, TOP_Y), (W + 40, TOP_Y)], False, False), shade(GOLD, 0.7), 1.6, 0.35)
    A.fill(cv, A.ellipse(CANX + 60, CANY + 120, 360, 120), (255, 190, 120), 0.06 + 0.12 * wk, 60)


def candle(cv, t):
    wk = warm(t); x, y = CANX, CANY
    A.fill(cv, A.ellipse(x + 10, y + 6, 70, 14), (10, 5, 4), 0.5, 10)
    A.fill(cv, A.rrect(x - 52, y - 120, 104, 124, 18), (0, 0, 0), shader=A.linear((x - 52, 0), (x + 52, 0), [(220, 210, 200, 0.18), (255, 250, 240, 0.34), (220, 210, 200, 0.14)], [0, 0.35, 1]))
    A.fill(cv, A.rrect(x - 34, y - 86, 68, 86, 8), (0, 0, 0), shader=A.linear((x - 34, 0), (x + 34, 0), [(*shade(IVORY, 0.75), 1), (*IVORY, 1), (*shade(IVORY, 0.7), 1)]))
    fl = 0.62 + 0.38 * wk; fk = 1 + 0.06 * math.sin(t * 17) * math.sin(t * 6.1)
    A.fill(cv, A.circle(x, y - 118, 90 * fl), (255, 196, 120), 0.16 * fl, 40)
    flame = skia.Path(); fh = 46 * fl * fk; fw = 13 * fl
    flame.moveTo(x, y - 92 - fh); flame.cubicTo(x + fw * 1.4, y - 92 - fh * 0.45, x + fw, y - 90, x, y - 90); flame.cubicTo(x - fw, y - 90, x - fw * 1.4, y - 92 - fh * 0.45, x, y - 92 - fh); flame.close()
    A.fill(cv, flame, (255, 214, 140), 0.95, 2); A.fill(cv, A.ellipse(x, y - 100, fw * 0.45, fh * 0.25), (255, 250, 230), 0.9, 2)
    A.stroke(cv, A.path(A.arc(x, y - 120, 52, math.pi + 0.15, 2 * math.pi - 0.15, 20, ry=10), False), (255, 250, 240), 1.6, 0.45)


def cup(cv, t):
    wk = warm(t); x, y = CUPX, CUPY
    A.fill(cv, A.ellipse(x + 18, y + 8, 150, 24), (10, 5, 4), 0.5, 12)
    A.fill(cv, A.ellipse(x, y, 140, 26), (0, 0, 0), shader=A.linear((x - 140, 0), (x + 140, 0), [(*shade(NAVY, 0.8), 1), (*shade(NAVY, 1.3), 1), (*shade(NAVY, 0.7), 1)]))
    A.stroke(cv, A.ellipse(x, y - 3, 120, 20), GOLD, 1.6, 0.7)
    # a tall glass: coffee below, milk above
    gx0, gx1, gt = x - 70, x + 70, y - 240
    glass = skia.Path(); glass.moveTo(gx0, gt); glass.lineTo(gx0 + 8, y - 10); glass.quadTo(x, y + 4, gx1 - 8, y - 10); glass.lineTo(gx1, gt); glass.close()
    cv.save(); cv.clipPath(glass, doAntiAlias=True)
    A.fill(cv, A.rrect(gx0 - 10, y - 110, 160, 130, 0), (0, 0, 0), shader=A.linear((gx0, 0), (gx1, 0), [(*shade(COFFEE, 0.8), 1), (*shade(COFFEE, 1.25), 1), (*shade(COFFEE, 0.75), 1)]))
    A.fill(cv, A.rrect(gx0 - 10, gt + 14, 160, 136, 0), (0, 0, 0), shader=A.linear((0, gt), (0, y - 100), [(*shade(IVORY, 0.92), 1), (*shade((214, 178, 140), 1.0), 1)]))
    cv.restore()
    A.fill(cv, glass, (255, 255, 255), 0.08)
    A.stroke(cv, A.path([(gx0 + 14, gt + 20), (gx0 + 20, y - 30)], False, False), (255, 255, 255), 5, 0.3, 2)
    A.stroke(cv, glass, (255, 250, 240), 1.6, 0.4)
    hd = skia.Path(); hd.moveTo(gx1 - 2, gt + 50); hd.cubicTo(gx1 + 64, gt + 50, gx1 + 64, gt + 150, gx1 - 4, gt + 150)
    A.stroke(cv, hd, (255, 250, 240), 7, 0.3); A.stroke(cv, hd, (255, 250, 240), 2, 0.4)
    # the brave tower of cream: soft swirls, leaning, with a little bow once it is noticed
    b = bow(t); lean = 0.07 + b
    cv.save(); cv.translate(x, gt + 6); cv.rotate(math.degrees(lean))
    tiers = [(0, 84, 34), (-40, 70, 32), (-78, 56, 30), (-112, 42, 26), (-140, 28, 22), (-160, 14, 16)]
    for i, (dy, rx, ry) in enumerate(tiers):
        sx = 4 * i + 3 * math.sin(t * 1.1 + i) * (1 - 0.5 * wk)
        A.fill(cv, A.ellipse(sx + 6, dy + 8, rx, ry), (170, 146, 128), 0.35, 4)
        A.fill(cv, A.ellipse(sx, dy, rx, ry), (0, 0, 0), shader=A.radial(sx - rx * 0.4, dy - ry * 0.6, rx * 1.6, [(255, 252, 244, 1), (*IVORY, 1), (*shade(IVORY, 0.8), 1)], [0, 0.5, 1]))
        A.stroke(cv, A.path(A.arc(sx, dy, rx * 0.8, math.pi + 0.3, 2 * math.pi - 0.4, 12, ry=ry * 0.5), False), shade(IVORY, 0.74), 1.6, 0.6)
    A.fill(cv, A.ellipse(28, -178, 6, 14), (255, 252, 244), 1.0)
    for k in range(5):                                            # a dusting of cinnamon
        A.fill(cv, A.circle(-30 + 14 * k + 2 * (k % 2), -60 - 16 * k, 2.2), (150, 84, 48), 0.75)
    cv.restore()
    # steam once the moment is noticed
    sk = ss((t - T_W1) / 1.2) * (0.6 + 0.4 * wk)
    for j in range(3):
        if sk < 0.01: break
        pts = [(x - 40 + 40 * j + 16 * math.sin(t * 1.3 + j * 2 + v * 5), gt - 190 - v * 220) for v in np.linspace(0, 1, 14)]
        A.stroke(cv, A.path(pts, False), (255, 246, 232), 14, 0.07 * sk, 9)


# ------------------------------------------------------------------ the cards, the stamp and the pen
def card_xf(cv, cx, cy, rot):
    cv.translate(cx, cy); cv.scale(1, SQ); cv.rotate(rot)


def card(cv, cx, cy, rot, stamped=0.0, w1=0.0, w2=0.0, glow=0.0, fresh=False):
    cv.save(); card_xf(cv, cx, cy, rot)
    A.fill(cv, A.rrect(-CARD_W / 2 + 10, -CARD_H / 2 + 18, CARD_W, CARD_H, 12), (8, 4, 2), 0.45, 14)
    A.fill(cv, A.rrect(-CARD_W / 2, -CARD_H / 2 + 7, CARD_W, CARD_H, 12), shade(IVORY, 0.62), 1.0)
    A.fill(cv, A.rrect(-CARD_W / 2, -CARD_H / 2, CARD_W, CARD_H, 12), (0, 0, 0), shader=A.linear((0, -CARD_H / 2), (0, CARD_H / 2), [(*IVORY, 1), (*shade(IVORY, 0.9), 1)]))
    if glow > 0: A.fill(cv, A.rrect(-CARD_W / 2, -CARD_H / 2, CARD_W, CARD_H, 12), (255, 214, 150), 0.18 * glow)
    if fresh: A.stroke(cv, A.rrect(-CARD_W / 2 + 16, -CARD_H / 2 + 16, CARD_W - 32, CARD_H - 32, 6), GOLD, 1.4, 0.7)
    if stamped > 0:                                               # a rubber-stamp impression: flat, grey-blue, a little uneven
        a = stamped
        A.stroke(cv, A.rrect(-166, -50, 332, 100, 6), INK, 4.0, 0.55 * a)
        for dx, dy, k in ((0.8, 0.6, 0.35), (0, 0, 0.75)):
            A.text_line(cv, STAMPED, dx, 14 + dy, 38, INK, k * a, face="SemiBold")
        _r = np.random.default_rng(int(cx * 7) % 97)
        for i in range(16):
            A.fill(cv, A.circle(_r.uniform(-160, 160), _r.uniform(-44, 44), _r.uniform(2, 5)), IVORY, 0.5 * a)
    for (s_, y_, k) in ((LINE1, -26, w1), (LINE2, 50, w2)):       # handwriting in gold ink, revealed as the pen moves
        if k <= 0: continue
        f = skia.Font(A.TF["SemiBoldItalic"], 50); wdt = f.measureText(s_); x0 = -wdt / 2
        cv.save(); cv.clipRect(skia.Rect(x0 - 10, y_ - 60, x0 + wdt * k + 2, y_ + 20))
        A.text_line(cv, s_, 0, y_, 50, shade(GOLD, 0.78), 1.0, face="SemiBoldItalic")
        cv.restore()
    cv.restore()


def card_point(cx, cy, rot, px, py):
    """card-space point -> screen."""
    r = math.radians(rot); x = px * math.cos(r) - py * math.sin(r); y = px * math.sin(r) + py * math.cos(r)
    return cx + x, cy + y * SQ


def pen_tip(t):
    f = skia.Font(A.TF["SemiBoldItalic"], 50)
    if t < T_W2: s_, y_, k = LINE1, -26, cl((t - T_W1) / (T_W2 - T_W1 - 0.1))
    else: s_, y_, k = LINE2, 50, cl((t - T_W2) / (T_W_END - T_W2))
    wdt = f.measureText(s_)
    return -wdt / 2 + wdt * k, y_ - 8 + 7 * math.sin(k * 40)


def pen(cv, t):
    if t < T_IN + 0.2: return
    k_in = eo((t - T_IN - 0.2) / 0.6); k_out = ss((t - T_W_END - 0.3) / 0.8)
    px, py = pen_tip(min(t, T_W_END))
    tx, ty = card_point(CX, CY, -3, px, py)
    tx += 420 * (1 - k_in) + 300 * k_out; ty += 420 * (1 - k_in) + 260 * k_out; lift = 10 * k_out
    ang = math.radians(-128)                                      # the pen lies along this direction from the nib
    cv.save(); cv.translate(tx, ty - lift); cv.rotate(math.degrees(ang) + 180)
    A.fill(cv, A.rrect(30, -10 + 40, 330, 26, 13), (8, 4, 2), 0.35, 12)                       # shadow
    nib = skia.Path(); nib.moveTo(0, 0); nib.lineTo(44, -10); nib.lineTo(52, 0); nib.lineTo(44, 10); nib.close()
    A.fill(cv, nib, (0, 0, 0), shader=A.linear((0, -10), (0, 10), [(*GOLD_L, 1), (*shade(GOLD, 0.6), 1)]))
    A.stroke(cv, A.path([(6, 0), (40, 0)], False, False), shade(GOLD, 0.4), 1.2, 0.9)
    A.fill(cv, A.rrect(50, -14, 60, 28, 8), (0, 0, 0), shader=A.linear((0, -14), (0, 14), [(*GOLD_L, 1), (*GOLD, 1), (*shade(GOLD, 0.5), 1)]))
    A.fill(cv, A.rrect(106, -17, 250, 34, 16), (0, 0, 0), shader=A.linear((0, -17), (0, 17), [(*shade(NAVY, 1.6), 1), (*NAVY, 1), (*NAVY_D, 1)]))
    A.stroke(cv, A.path([(116, -10), (340, -10)], False, False), (200, 210, 240), 2, 0.3)
    for x in (150, 162): A.fill(cv, A.rrect(x, -18, 6, 36, 2), GOLD, 1.0)
    A.fill(cv, A.rrect(200, -24, 130, 6, 3), GOLD, 1.0)                                         # clip
    cv.restore()
    if T_W1 < t < T_W_END: A.fill(cv, A.circle(tx, ty, 6), (255, 220, 160), 0.5, 4)              # a fleck of wet ink catching light


def stamp_y(t):
    """height of the stamp's rubber above the card (0 = pressed)."""
    y = 150.0
    for tk in T_THUNK:
        u = t - tk
        if -0.22 < u < 0: y = min(y, 150 * (1 - eio((u + 0.22) / 0.22)))
        elif 0 <= u < 0.1: y = 0.0
        elif 0.1 <= u < 0.45: y = min(y, 150 * eo((u - 0.1) / 0.35))
    if t > T_AWAY: y += 1400 * eio((t - T_AWAY) / 0.6)
    return y


def stamp(cv, t):
    y = stamp_y(t)
    if y > 1300: return
    x, base = CX, CY - 22 - y
    if y < 150: A.fill(cv, A.ellipse(x + 20, CY + 30, 150 - 0.4 * y, 30), (8, 4, 2), 0.25 * (1 - y / 150), 14)
    A.fill(cv, A.rrect(x - 136, base - 30, 272, 30, 6), shade(NAVY, 0.7), 1.0)                  # rubber
    A.fill(cv, A.rrect(x - 146, base - 70, 292, 44, 8), (0, 0, 0), shader=A.linear((x - 146, 0), (x + 146, 0), [(*shade(GOLD, 0.5), 1), (*GOLD_L, 1), (*GOLD, 1), (*shade(GOLD, 0.45), 1)], [0, 0.3, 0.6, 1]))
    A.stroke(cv, A.path([(x - 140, base - 68), (x + 140, base - 68)], False, False), (255, 248, 220), 1.4, 0.6)
    neck = skia.Path(); neck.moveTo(x - 30, base - 70); neck.cubicTo(x - 30, base - 120, x - 18, base - 140, x - 22, base - 170)
    neck.lineTo(x + 22, base - 170); neck.cubicTo(x + 18, base - 140, x + 30, base - 120, x + 30, base - 70); neck.close()
    A.fill(cv, neck, (0, 0, 0), shader=A.linear((x - 30, 0), (x + 30, 0), [(*shade(WOOD, 0.8), 1), (*shade(WOOD, 1.6), 1), (*shade(WOOD, 0.7), 1)]))
    A.fill(cv, A.circle(x, base - 210, 54), (0, 0, 0), shader=A.radial(x - 18, base - 230, 70, [(*shade(BURG, 1.7), 1), (*BURG, 1), (*BURG_D, 1)], [0, 0.5, 1]))
    A.fill(cv, A.ellipse(x - 18, base - 232, 16, 9), (255, 230, 220), 0.35, 4)


FAN = [-16.0, -6.0, 4.0, 14.0]


def cards(cv, t):
    away = eio((t - T_AWAY) / 0.7)
    n = max(1, sum(1 for tk in T_THUNK if t >= tk - 0.6))                  # each new card drops in just before its thunk
    fan = eio((t - T_FAN) / 0.8)
    for i in range(min(n, 4)):
        tk = T_THUNK[i]; drop = 1.0 if i == 0 else eo((t - tk + 0.6) / 0.35)
        rot = -3 + (i - 1.5) * 1.2 + FAN[i] * fan
        cx = CX - 30 * fan + (i - 1.5) * 62 * fan - 900 * away; cy = CY - 260 * (1 - drop) + 30 * fan
        a = 1.0 if i == 0 else drop
        if a > 0.01: card(cv, cx, cy, rot, stamped=1.0 if t >= tk else 0.0)
    if t >= T_IN:
        k = eo((t - T_IN) / 0.6)
        w1 = cl((t - T_W1) / (T_W2 - T_W1 - 0.1)); w2 = cl((t - T_W2) / (T_W_END - T_W2))
        card(cv, CX + 700 * (1 - k), CY + 120 * (1 - k), -3 + 8 * (1 - k), w1=w1, w2=w2, glow=warm(t), fresh=True)


def scene(cv, t):
    room(cv, t); table(cv, t)
    candle(cv, t); cup(cv, t)
    cards(cv, t)
    stamp(cv, t)
    pen(cv, t)


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.33 + 0.04 * ss(t / DUR)
    cv.save(); cv.translate(540, 1140); cv.scale(z, z); cv.translate(-540, -1120)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 640), skia.Paint(Shader=A.linear((0, 160), (0, 640), [(*BURG_D, 0.0), (*shade(BURG_D, 1.0), 0.75), (*shade(BURG_D, 1.0), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L_, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 3.35:
            headline(cv, ["Don\u2019t open with a line:"], 0.1, t, 330, (T["lead"],), L_, (IVORY,), 0, out=3.1)
            headline(cv, ["\u201cAre you a magician?\u201d"], 1.3, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=3.1)
        if 3.3 < t < 4.95:
            headline(cv, ["She\u2019s heard it before."], 3.45, t, 330, (T["lead"],), L_, (IVORY,), 0, out=4.7)
        if 4.85 < t < 9.05:
            headline(cv, ["Notice the moment:"], 5.0, t, 330, (T["lead"],), L_, (IVORY,), 0, out=8.8)
            headline(cv, ["\u201cThat\u2019s a brave amount of cream.\u201d"], 6.1, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=8.8)
        if 9.0 < t < 12.25:
            headline(cv, ["A line is about you."], 9.2, t, 330, (T["lead"],), L_, (IVORY,), 0, out=11.95)
            headline(cv, ["A moment is about you both."], 10.5, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=11.95)
        if t > 12.1:
            headline(cv, ["Follow for more", "laws of attraction."], 12.2, t, 330, (T["cta_lead"], T["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
            a = ss((t - 12.9) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 506, 24, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
