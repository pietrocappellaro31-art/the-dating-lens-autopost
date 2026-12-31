"""Law 32: After the date, send one line. LENS standard (founder, 2026-12-30), built from films/TDL-F032.

12 short scenes, first person, 16:9. w(i, k) is the second word k of line i starts, e(i) the second line i ends.
Every camera key and cue comes from those, never from a fixed second.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../engine")]
import numpy as np, cv2, skia
from lens import *
import lens as L

TM = L.timing(HERE); LN = TM["lines"]; w, e = L.clock(TM)
DUR = round(e(15) + 1.5, 2); PAGES = pages_from(TM); SHOW_TEXT = True
L.PUNCH[:] = L.key_times(TM, skip=(15,))
INK = "#2A2430"                                                         # dark text on paper

# ================================================================== props of this film
def note(c, x, y, s=1.0, p=None):
    p = p or F(GOLD)
    with at(c, x, y, s): c.drawOval(skia.Rect.MakeLTRB(-16, -8, 10, 12), p); c.drawRect(skia.Rect.MakeLTRB(5, -58, 11, 4), p); c.drawPath(path([(5, -58), (34, -44), (34, -30), (11, -40)]), p)
def cake(c, x, y, s, t, lit=True):
    with at(c, x, y, s):
        c.drawOval(skia.Rect.MakeLTRB(-120, -12, 120, 18), F(G4)); c.drawOval(skia.Rect.MakeLTRB(-120, -12, 120, 18), S(IVORY, 4))
        rr(c, -86, -96, 172, 92, 16, F(IVORY)); rr(c, -86, -96, 172, 92, 16, S(G5, 4)); c.drawPath(path([(-86, -66), (-60, -50), (-30, -66), (0, -50), (30, -66), (60, -50), (86, -66), (86, -96), (-86, -96)]), F("#E9C9C9"))
        for k in range(3):
            xx = -44 + k * 44; rr(c, xx - 6, -140, 12, 46, 4, F(GOLDHI)); fl = 1 + .18 * osc(t, 7, k)
            c.drawCircle(xx, -152, 40, radial(xx, -152, 40, GOLD, .45 if lit else 0)); c.drawOval(skia.Rect.MakeLTRB(xx - 8 * fl, -172 * fl + 20 * (fl - 1), xx + 8 * fl, -144), F(GOLD if lit else G3))
def table(c, x, y, wd=420):
    c.drawPath(path([(x - wd / 2, y), (x + wd / 2, y), (x + wd / 2 + 26, y + 150), (x - wd / 2 - 26, y + 150)]), F("#E7DED0")); c.drawPath(path([(x - wd / 2, y), (x + wd / 2, y), (x + wd / 2 + 26, y + 150), (x - wd / 2 - 26, y + 150)]), S(G5, 4))
    rr(c, x - wd / 2 - 10, y - 12, wd + 20, 24, 10, F(IVORY)); rr(c, x - wd / 2 - 10, y - 12, wd + 20, 24, 10, S(G5, 4))
def glass(c, x, y, s=1.0):
    with at(c, x, y, s): c.drawPath(path([(-22, -70), (22, -70), (12, -26), (-12, -26)]), F(WINE, .9)); c.drawPath(path([(-24, -96), (24, -96), (14, -24), (-14, -24)]), S(IVORY, 4)); line(c, 0, -24, 0, 0, S(IVORY, 4)); line(c, -18, 0, 18, 0, S(IVORY, 4))
def chat2(c, rows, x, y, t, t0, side="r", hot=False, size=40):
    """a message of several rows inside a phone; x is the edge it hangs from"""
    k = pop(t, t0, .28)
    if k <= .01: return
    wd = max(tw(r, size, "bold") for r in rows) + size * 1.3; h = size * 1.3 * len(rows) + size * .6
    with at(c, x, y, k):
        x0 = 0 if side == "l" else -wd
        rr(c, x0, -h / 2, wd, h, size * .5, F(WINE if hot else IVORY if side == "r" else G2))
        if hot: rr(c, x0, -h / 2, wd, h, size * .5, S(GOLD, 4))
        for i, r in enumerate(rows): text(c, r, x0 + size * .65, -h / 2 + size * (1.18 + 1.3 * i), size, "#15111A" if side == "r" and not hot else IVORY, "bold", "l")
def sofa(c, x, y, wd=760):
    rr(c, x - wd / 2, y - 230, wd, 200, 60, F(G2)); rr(c, x - wd / 2, y - 230, wd, 200, 60, S(G5, 5))
    rr(c, x - wd / 2 - 20, y - 60, wd + 40, 150, 40, F(G1)); rr(c, x - wd / 2 - 20, y - 60, wd + 40, 150, 40, S(G5, 5))
    for q in (-1, 1): rr(c, x + q * (wd / 2 + 10) - 55, y - 140, 110, 230, 46, F(G2)); rr(c, x + q * (wd / 2 + 10) - 55, y - 140, 110, 230, 46, S(G5, 5))
def lamp(c, x, y, h=320, glow=.3):
    c.drawRect(skia.Rect.MakeLTRB(x - 7, y - h, x + 7, y), F(G3)); c.drawPath(path([(x - 80, y - h), (x + 80, y - h), (x + 52, y - h - 120), (x - 52, y - h - 120)]), F(G5)); c.drawCircle(x, y - h, 360, radial(x, y - h, 360, IVORY, glow))

# ================================================================== 1. the essay chases her taxi
T_ES = w(1, 5)                                                        # "essay"
def bg1(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 1000), "#17131A", "#0B090C")); stars(c, 41, 120, 380)
    c.drawCircle(1210, 150, 80, F(G2, .9)); c.drawCircle(1210, 150, 80, S(G4, 4)); skyline(c, 42, 860, 120, 460, "#110E13"); skyline(c, 43, 880, 60, 240, "#0C0A0D", wa=.7)
    c.drawRect(skia.Rect.MakeLTRB(-700, 860, 2700, 1700), F("#0E0C10")); line(c, -700, 860, 2700, 860, S(G4, 6)); [line(c, x, 990, x + 120, 990, S(G2, 8)) for x in range(-600, 2600, 300)]
    # the restaurant
    c.drawRect(skia.Rect.MakeLTRB(-400, 120, 360, 860), F("#1E1921")); c.drawRect(skia.Rect.MakeLTRB(-400, 120, 360, 860), S(G3, 4))
    rr(c, -260, 430, 360, 330, 10, F("#6B4A2E")); rr(c, -260, 430, 360, 330, 10, S(G5, 5)); c.drawCircle(-80, 600, 380, radial(-80, 600, 380, "#F1C98A", .25)); bulbs(c, -260, 470, 100, 470, 40, 7)
    for k in range(9): c.drawPath(path([(-360 + k * 80, 330), (-280 + k * 80, 330), (-290 + k * 80, 400), (-350 + k * 80, 400)]), F([IVORY, WINE][k % 2], .55 if k % 2 == 0 else .9))
    text(c, "TRATTORIA", -20, 270, 52, G5, track=6); rr(c, 160, 520, 150, 340, 8, F("#120F14")); rr(c, 160, 520, 150, 340, 8, S(G3, 4))
def ribbon_pts(t):
    TX = taxi_x(t); P0 = (548, 700); P2 = (TX - 205, 640); P1 = ((P0[0] + P2[0]) / 2, 150 - 120 * u(t, T_ES, .5))
    f = key(t, [(.25, .04), (T_ES - .05, .30), (T_ES + .55, 1.0)], lambda x: x); n = 70; pts = []
    for i in range(n + 1):
        s = f * i / n; x = (1 - s) ** 2 * P0[0] + 2 * (1 - s) * s * P1[0] + s * s * P2[0]; y = (1 - s) ** 2 * P0[1] + 2 * (1 - s) * s * P1[1] + s * s * P2[1]
        y += (10 + 46 * u(t, T_ES, .3)) * math.sin(i * .45 - t * 9) * math.sin(math.pi * i / n); pts.append((x, y))
    return pts
def taxi_x(t): return 1330 + 820 * ei(u(t, w(1, 0), e(1) - w(1, 0) + .4))
def ribbon(c, t):
    pts = ribbon_pts(t); A, B = [], []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + [pts[-1]]):
        dx, dy = x1 - x0, y1 - y0; d = math.hypot(dx, dy) or 1; nx, ny = -dy / d * 40, dx / d * 40; A.append((x0 + nx, y0 + ny)); B.append((x0 - nx, y0 - ny))
    if len(A) > 2: A[-1], B[-1] = A[-2], B[-2]
    c.drawPath(path(A + B[::-1]), F(IVORY)); c.drawPath(path(A + B[::-1]), S(G4, 3))
    for i, ((ax, ay), (bx, by)) in enumerate(zip(A[:-1], B[:-1])):
        if i % 2: line(c, lerp(ax, bx, .22), lerp(ay, by, .22), lerp(ax, bx, .78 - .3 * (i % 3 == 0)), lerp(ay, by, .78 - .3 * (i % 3 == 0)), S(G4, 5))
    x, y = pts[-1]; c.drawCircle(x, y, 44, F(IVORY)); c.drawCircle(x, y, 44, S(G4, 4)); c.drawCircle(x, y, 14, S(G4, 4))
def taxi(c, X, t, her_t):
    Y = 860; b = 4 * abs(osc(t, 2.2))
    c.drawPath(path([(X - 220, 700 - b), (X - 160, 585 - b), (X + 120, 585 - b), (X + 200, 700 - b)]), F("#3A343F")); c.drawPath(path([(X - 220, 700 - b), (X - 160, 585 - b), (X + 120, 585 - b), (X + 200, 700 - b)]), S(IVORY, 5))
    c.save(); c.clipPath(path([(X - 196, 692 - b), (X - 150, 602 - b), (X - 28, 602 - b), (X - 28, 692 - b)]), doAntiAlias=True); c.drawRect(skia.Rect.MakeLTRB(X - 220, 580, X, 700), F("#0D0B10"))
    fig(c, "her", X - 96, 650 - b + 448 * .72, .72, her_t, arm="phone", eyes="wide" if t > T_ES + .1 else "happy", mouth="o" if t > T_ES + .1 else "smile", brow="up", look=(-1, -.2), hold=held_phone); c.restore()
    c.drawPath(path([(X - 196, 692 - b), (X - 150, 602 - b), (X - 28, 602 - b), (X - 28, 692 - b)]), S(G5, 4)); c.drawPath(path([(X - 4, 692 - b), (X - 4, 602 - b), (X + 104, 602 - b), (X + 170, 692 - b)]), F("#0D0B10")); c.drawPath(path([(X - 4, 692 - b), (X - 4, 602 - b), (X + 104, 602 - b), (X + 170, 692 - b)]), S(G5, 4))
    rr(c, X - 300, 690 - b, 600, 150, 40, F("#D9CFBD")); rr(c, X - 300, 690 - b, 600, 150, 40, S(IVORY, 5)); line(c, X - 300, 760 - b, X + 300, 760 - b, S(G4, 4))
    for k in range(8): rr(c, X - 250 + k * 64, 770 - b, 30, 30, 4, F(G2 if k % 2 else "#D9CFBD"))
    rr(c, X - 70, 545 - b, 140, 42, 10, F(GOLD)); text(c, "TAXI", X, 576 - b, 30, "#15111A")
    for q in (-1, 1): wx = X + q * 190; c.drawCircle(wx, Y - 10, 58, F("#0B090C")); c.drawCircle(wx, Y - 10, 58, S(G4, 6)); a = -t * 9; line(c, wx, Y - 10, wx + 30 * math.cos(a), Y - 10 + 30 * math.sin(a), S(G4, 5))
    c.drawCircle(X + 290, 730 - b, 90, radial(X + 290, 730 - b, 90, GOLD, .5)); c.drawCircle(X - 290, 730 - b, 70, radial(X - 290, 730 - b, 70, WINE, .6))
def dr1(c, t):
    spot(c, 560, -300, 1100, 60, 420, .14); lamp(c, 760, 860, 560, .22)
    X = taxi_x(t); taxi(c, X, t, t)
    for i in range(7):                                                # loose pages fly off after "essay"
        a = t - T_ES - .1 - i * .11
        if a > 0: g = np.random.default_rng(60 + i); x = 700 + i * 140 + 260 * a; y = 330 + g.uniform(-60, 120) + 160 * a * a - 140 * a;
        if a > 0:
            with at(c, x, y, .9, 200 * a * (1 if i % 2 else -1)): rr(c, -36, -46, 72, 92, 4, F(IVORY)); [line(c, -22, -26 + k * 16, 20, -26 + k * 16, S(G4, 4)) for k in range(4)]
    ribbon(c, t)
    ty = 1080; k = 1 - u(t, T_ES, .3)
    fig(c, "him", 520, ty, 1.15, t, arm=((-14 + 8 * osc(t, 6.5), 62 + 6 * osc(t, 8.1)), (14 + 8 * osc(t, 7.3, 1), 62 - 6 * osc(t, 9)), 1, -1), eyes="wide" if t < T_ES else "happy", mouth="grin", brow="up", look=(.5, .6), hold=held_phone, headrot=2 * osc(t, 3))
    ring(c, 548, 700, t, T_ES, 300); burst(c, 548, 700, t, T_ES + .02, 18, 380, .6, seed=5)
    words = key(t, [(.2, 12.0), (T_ES, 180.0), (e(1), 1240.0)], lambda x: x); counter(c, "WORDS", f"{int(words):,}", 1560, 210, t, .3, 120, bump=.3 + int(t * 5) / 5)
    pill(c, "11:58 PM", 300, 330, t, w(1, 7), 44, hot=True, rot=-4)
S1 = Scene(0, bg1, dr1, [(0, (800, 540, 1.06, -1.8)), (T_ES - .2, (880, 520, 1.0, .6)), (T_ES + .3, (960, 500, .9, 2.0)), (e(1) + .3, (1060, 520, .92, -.8))], depth=.4, fg=lambda c, t: near_leaves(c, -40, 1180, 1.0, t))

# ================================================================== 2. nine paragraphs, two apologies, one poem
def bg2(c):
    wall(c, "#1A161C", BG0, 920); bricks(c, y1=920, a=.6); spot(c, 760, -350, 1000, 100, 760, .14)
def dr2(c, t):
    t0 = S2.t0; sc = (t - t0) * 140; X0, X1 = 230, 1280
    c.save(); c.translate(0, 0); c.rotate(-2.5); sh = path([(X0, -400), (X1, -400), (X1 + 20 * osc(t, .7), 880), (X0 - 10, 900)])
    c.drawPath(sh, F(IVORY)); c.drawPath(sh, S(G5, 5)); c.save(); c.clipPath(sh, doAntiAlias=True)
    for i in range(40):
        y = -380 + i * 52 - sc % 52 * 0 - sc
        y = (y + 2000) % 1300 - 400
        if i % 5 == 4: continue                                       # a paragraph break
        line(c, X0 + 70 + (36 if i % 5 == 0 else 0), y, X1 - 80 - (i * 97) % 260, y, S("#B9B0A8", 12))
    c.restore()
    for k, (row, tt, yy) in enumerate((("sorry if I talked too much", w(2, 3), 300), ("sorry again lol", w(2, 3) + .25, 380))):
        q = pop(t, tt)
        if q > .01:
            with at(c, 300, yy, q): wd = tw(row, 40, "bold") + 50; rr(c, -20, -42, wd, 62, 14, F(GOLD, .35)); text(c, row, 5, 0, 40, INK, "bold", "l")
    q = u(t, w(2, 5), .5)
    if q > 0:
        for i, row in enumerate(("roses are red,", "the pasta was too...")): text(c, row[:int(q * 2.2 * len(row) - i * 14)], 320, 560 + i * 74, 60, WINE, "it", "l")
        c.save(); c.translate(860, 760); c.scale(.9, .9); c.drawPath(L.heart(1.2), S(WINE, 6)); c.restore()
    c.restore()
    pill(c, "9 PARAGRAPHS", 1050, 300, t, w(2, 1) - .05, 46, rot=3); pill(c, "2 APOLOGIES", 1140, 440, t, w(2, 3) - .05, 46, rot=-3); pill(c, "1 POEM", 1060, 590, t, w(2, 5) - .05, 56, hot=True, rot=4)
    # him, proud, knee-deep in his own essay
    def quill(c, q, x, y):
        if q > 0:
            with at(c, x, y, 1, -30 + 14 * osc(t, 3)): p = skia.Path(); p.moveTo(0, 30); p.cubicTo(30, -40, 10, -120, -6, -150); p.cubicTo(-30, -90, -24, -20, 0, 30); c.drawPath(p, F(IVORY)); c.drawPath(p, S(GOLD, 4)); line(c, 0, 30, -4, -130, S(GOLD, 3))
    fig(c, "him", 1600, 1150, 1.24, t, arm="hips", arm2=((-46, 128), (110, -60), 1, 1), k=u(t, w(2, 4), .3), eyes="smug" if t < w(2, 5) else "happy", mouth="smirk" if t < w(2, 5) else "grin", brow="cocky", look=(-.8, -.3), hold=quill, talk=False)
    for i in range(14):
        g = np.random.default_rng(300 + i); x = 1600 + g.uniform(-330, 330); y = 930 + g.uniform(-60, 80) + 6 * osc(t, 1.3, i)
        with at(c, x, y, 1, g.uniform(-40, 40)): c.drawPath(path([(-70, -30), (-10, -48), (66, -26), (74, 26), (0, 44), (-64, 30)]), F(IVORY)); c.drawPath(path([(-70, -30), (-10, -48), (66, -26), (74, 26), (0, 44), (-64, 30)]), S(G4, 4))
    burst(c, 1060, 590, t, w(2, 5) + .05, 18, 300, .55, seed=7)
S2 = Scene(e(1) + .3, bg2, dr2, [(e(1) + .25, (760, 380, 1.14, 1.6)), (w(2, 3), (880, 440, 1.08, -.8)), (w(2, 5), (1120, 520, 1.0, 1.0)), (e(2) + .3, (1340, 560, 1.12, -1.4))], into="whip", fg=lambda c, t: near_leaves(c, 1990, 1220, .9, t, 1))

# ================================================================== 3. not even home yet
def bg3(c):
    c.clear(col("#0E0C10")); rr(c, 160, 150, 1600, 520, 60, F("#1B1720"))
    for x0, x1 in ((230, 930), (1000, 1690)): rr(c, x0, 210, x1 - x0, 400, 40, F("#08070A")); rr(c, x0, 210, x1 - x0, 400, 40, S(G4, 6))
    c.drawRect(skia.Rect.MakeLTRB(-700, 670, 2700, 1700), F("#141117")); line(c, -700, 670, 2700, 670, S(G3, 5))
    rr(c, 560, 640, 900, 360, 70, F(G1)); rr(c, 560, 640, 900, 360, 70, S(G4, 5)); rr(c, 520, 460, 110, 520, 50, F(G1)); rr(c, 520, 460, 110, 520, 50, S(G4, 5))
def dr3(c, t):
    t0 = S3.t0; tn = w(3, 3)
    for (x0, x1) in ((230, 930), (1000, 1690)):
        c.save(); p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(x0 + 4, 214, x1 - 4, 606), 36, 36); c.clipPath(p, doAntiAlias=True)
        for i in range(14): x = x0 + ((i * 263 - (t - t0) * 1600) % 1400) - 200; c.drawCircle(x, 300 + (i * 71) % 260, 10 + i % 3 * 6, F([IVORY, GOLD, G5][i % 3], .5)); line(c, x, 300 + (i * 71) % 260, x + 140, 300 + (i * 71) % 260, S([IVORY, GOLD, G5][i % 3], 6, .25))
        c.restore()
    jit = 7 * osc(t, 23) * (1 if t > t0 + .15 else 0)
    def ph(c, q, x, y):
        if q > 0: rr(c, x - 38 + jit, y - 54, 46, 74, 9, F(IVORY)); rr(c, x - 38 + jit, y - 54, 46, 74, 9, S("#15111A", 4))
    fig(c, "her", 960, 960, 1.3, t, arm="phone", legs="sit", eyes="wide" if t > t0 + .35 else "open", mouth="flat" if t < tn else "o", brow="up" if t < tn else "sad", look=(.3, .8), hold=ph, headrot=-3)
    hx, hy = 960 + 16 * 1.3 + jit, 960 - 310 * 1.3
    for k in range(3):
        a = ((t - t0) * 3 + k / 3) % 1; c.drawArc(skia.Rect.MakeLTRB(hx - 40 - 90 * a, hy - 40 - 90 * a, hx + 40 + 90 * a, hy + 40 + 90 * a), -60, 120, False, S(GOLD, 6, 1 - a)); c.drawArc(skia.Rect.MakeLTRB(hx - 40 - 90 * a, hy - 40 - 90 * a, hx + 40 + 90 * a, hy + 40 + 90 * a), 120, 120, False, S(GOLD, 6, 1 - a))
    MS = ["(2/9)", "...and another thing", "(4/9)", "PS", "PPS", "(7/9)", "P.P.P.S."]
    for i, m in enumerate(MS):
        k0 = t0 + .1 + i * .3; q = u(t, k0, 1.4)
        if 0 < q < 1: bubble(c, m, hx + (-380 if i % 2 else 360) + 40 * math.sin(i), hy - 60 - 330 * q, t, k0, 38, typed=False, out=k0 + 1.2, tail=(-60 if i % 2 else 60))
    fig(c, "f5", 300, 1000, 1.15, t, arm=((-60, 40), (60, 40), 1, -1), legs="sit", eyes="wide" if t > t0 + .5 else "open", mouth="flat", brow="up", look=(1, 0), seed=3, dim=.8, flip=False, headrot=6)
    rr(c, 60, 700, 300, 40, 16, F(G3)); c.drawOval(skia.Rect.MakeLTRB(120, 640, 250, 700), S(G4, 12))
    counter(c, "BUZZ", str(int(key(t, [(t0, 14), (e(3) + .3, 31)], lambda x: x))), 1640, 760, t, t0 + .2, 120, bump=t0 + int((t - t0) * 6) / 6)
    pill(c, "NOT HOME YET", 1340, 150, t, tn, 50, hot=True, rot=-3)
S3 = Scene(e(2) + .3, bg3, dr3, [(e(2) + .25, (960, 520, 1.16, -1.8)), (w(3, 3), (1000, 480, 1.04, .8)), (e(3) + .3, (1020, 470, 1.12, 1.8))], into="up", depth=.7)

# ================================================================== 4. one moment from the night
def photo(c, kind, t):
    rr(c, -110, -130, 220, 262, 6, F(IVORY)); c.drawRect(skia.Rect.MakeLTRB(-94, -114, 94, 80), F("#1C1820"))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-94, -114, 94, 80))
    if kind == 0: glass(c, -30, 50, 1.2); glass(c, 34, 50, 1.2)
    elif kind == 1: c.drawOval(skia.Rect.MakeLTRB(-74, 10, 74, 56), F(G5)); [c.drawArc(skia.Rect.MakeLTRB(-50 + k * 14, -20, 10 + k * 14, 40), 200, 140, False, S(GOLDHI, 6)) for k in range(4)]
    elif kind == 2: cake(c, 0, 66, .55, t); fig(c, "f1", -56, 210, .42, 1.3, arm="cheer", eyes="happy", mouth="o", dim=.9); note(c, 52, -60, .7)
    elif kind == 3: line(c, 0, -100, 0, 80, S(G4, 8)); c.drawCircle(0, -100, 18, F(IVORY)); c.drawCircle(0, -100, 90, radial(0, -100, 90, IVORY, .4)); fig(c, "him", -44, 96, .3, 1, arm="down", eyes="happy", mouth="grin"); fig(c, "her", 36, 96, .3, 1, arm="down", eyes="happy", mouth="grin")
    else: rr(c, -80, -10, 160, 60, 14, F("#D9CFBD")); c.drawCircle(-46, 52, 16, F(G1)); c.drawCircle(46, 52, 16, F(G1)); rr(c, -20, -30, 40, 20, 4, F(GOLD))
    c.restore()
PX = [360 + i * 300 for i in range(5)]
def bg4(c):
    wall(c, "#18141B", BG0, 930); spot(c, 960, -300, 900, 120, 900, .14); bulbs(c, 80, 250, 1840, 250, 70, 18)
    line(c, 120, 290, 1800, 290, S(G3, 4)); text(c, "LAST NIGHT", 960, 190, 46, G5, track=8)
def dr4(c, t):
    t1, tm = w(4, 2), w(4, 3); px = key(t, [(S4.t0, PX[0] - 160), (t1, PX[2])], lambda x: io(x)); big = eo(u(t, tm, .35))
    for i, x in enumerate(PX):
        if i == 2: continue
        with at(c, x, 470 + 6 * osc(t, .5, i), 1, 4 * math.sin(i * 2.3) + 2 * osc(t, .4, i), 1 - .6 * big): photo(c, (0, 1, 2, 3, 4)[i], t)
    with at(c, lerp(PX[2], 960, big), lerp(470, 470, big), 1 + .55 * big, lerp(-3, 0, big)): photo(c, 2, t)
    if big > 0: c.drawCircle(960, 470, 520, radial(960, 470, 520, GOLD, .16 * big))
    lens(c, px + 40, 470 + 30 * osc(t, 1.2) * (1 - big), 150 + 40 * big, 45 + 8 * osc(t, .8), .12, 1 - big)
    fig(c, "him", 170, 1150, 1.1, t, arm="point", eyes="smug" if t < t1 else "happy", mouth="smirk" if t < t1 else "grin", brow="cocky", look=(.9, -.6), talk=S4.t0 < t < e(4))
    for i, x in enumerate(PX):
        if i != 2: cross(c, x, 470, 70, t, tm + .2 + abs(i - 2) * .06, 14)
    pill(c, "ONE MOMENT", 960, 770, t, tm + .1, 52, hot=True)
S4 = Scene(e(3) + .3, bg4, dr4, [(e(3) + .2, (760, 520, 1.12, 2.0)), (w(4, 2), (960, 520, 1.0, -.6)), (e(4) + .3, (960, 500, 1.12, -1.6))], into="lens", fg=lambda c, t: near_leaves(c, 1960, 1210, .9, t, 1))

# ================================================================== 5. the waiter who sang to the wrong table
def bg5(c):
    wall(c, "#1E181C", BG0, 900)
    for x in range(-600, 2600, 150): line(c, x, 380, x, 900, S(G1, 4, .8))
    line(c, -600, 380, 2600, 380, S(G2, 6))
    for x, y in ((240, 170), (760, 120), (1500, 150)): rr(c, x, y, 220, 160, 6, F("#0F0C11")); rr(c, x, y, 220, 160, 6, S(G4, 5)); c.drawPath(path([(x + 30, y + 130), (x + 90, y + 60), (x + 130, y + 100), (x + 170, y + 50), (x + 200, y + 130)]), F(G3))
    for x in (520, 1360): line(c, x, -400, x, 120, S(G3, 4)); c.drawPath(path([(x - 80, 190), (x + 80, 190), (x + 30, 120), (x - 30, 120)]), F(G4)); spot(c, x, 190, 920, 70, 300, .2, "#F1C98A")
def dr5(c, t):
    t0, tw_ = S5.t0, w(5, 6)
    # the old couple
    fig(c, "f2", 230, 880, 1.1, t, arm="hips", legs="sit", eyes="open" if t < tw_ else "wide", mouth="smile" if t < tw_ else "o", brow="up", look=(1, -.3), seed=1, dim=.85)
    fig(c, "f3", 560, 880, 1.1, t, arm="hips", arm2="shrug", k=u(t, tw_, .3), legs="sit", eyes="open" if t < tw_ else "wide", mouth="flat" if t < tw_ else "o", brow="flat" if t < tw_ else "up", look=(.9, -.3), seed=2, dim=.85, flip=True)
    table(c, 395, 860, 360); glass(c, 305, 848, .8); glass(c, 485, 848, .8)
    # us, at the next table
    lf = t > w(5, 3)
    fig(c, "her", 1260, 880, 1.1, t, arm="hips", arm2=((-40, -60), (60, 120), -1, -1), k=u(t, tw_ + .1, .3), legs="sit", eyes="happy" if lf else "open", mouth="grin" if lf else "smile", brow="up", look=(-.9, -.2), headrot=6 * osc(t, 2.4) * lf)
    fig(c, "him", 1580, 880, 1.1, t, arm="hips", arm2=((-46, 128), (40, -64), 1, 1), k=u(t, tw_ + .1, .3), legs="sit", eyes="happy" if lf else "open", mouth="grin" if lf else "smile", brow="up", look=(-1, -.1), headrot=6 * osc(t, 2.3, 1) * lf)
    table(c, 1420, 860, 360); glass(c, 1345, 848, .8); glass(c, 1495, 848, .8)
    # the waiter, singing his heart out to the wrong people
    wx = key(t, [(t0, 1120.0), (w(5, 3), 840.0)], eo); st = (t - t0) * 8; walking = t < w(5, 3)
    def hold(c, q, x, y):
        if q > 0: cake(c, x - 20, y - 4, .62, t)
    fig(c, "f1", wx, 1000, 1.18, t, arm=((-50, 128), (40, -10 + 6 * osc(t, 2)), 1, -1), legs="walk" if walking else "stand", step=st, eyes="closed" if not walking else "happy", mouth="o" if t > w(5, 2) else "grin", brow="up", look=(-1, -.4), hold=hold, seed=5, flip=True, headrot=8 * osc(t, 1.1))
    for i in range(5):
        k0 = w(5, 2) + i * .2; q = u(t, k0, 1.2)
        if 0 < q < 1: note(c, wx - 60 - 90 * q - 40 * i, 420 - 260 * q + 20 * math.sin(i * 3 + 6 * q), .9 + .2 * (i % 2), F(GOLD, 1 - q * q))
    bubble(c, "happy birthday, GERALD!", wx - 70, 330, t, w(5, 2), 40, tail=-60, out=tw_ - .05, cps=42)
    bubble(c, "...who's Gerald?", 560, 400, t, tw_ + .05, 42, tail=-40)
    pill(c, "WRONG TABLE", 400, 200, t, tw_, 52, hot=True, rot=-4); burst(c, 1420, 430, t, tw_ + .2, 16, 300, .5, IVORY, 13)
S5 = Scene(e(4) + .3, bg5, dr5, [(e(4) + .25, (1060, 560, 1.0, 1.6)), (w(5, 3), (800, 560, 1.04, -1.0)), (w(5, 6), (900, 560, .96, .6)), (e(5) + .35, (1080, 560, 1.0, 1.8))], into="zoom", fg=lambda c, t: near_crowd(c, (-80,), t, 1180))

# ================================================================== 6. send her that: home safe? still laughing about that waiter.
def bg6(c):
    wall(c, "#16121A", BG0, 920); rr(c, 1420, 120, 380, 420, 14, F("#0D0B10")); c.save(); c.clipRect(skia.Rect.MakeLTRB(1420, 120, 1800, 540)); stars(c, 61, 70, 540); c.drawCircle(1700, 230, 50, F(G4)); c.restore()
    rr(c, 1420, 120, 380, 420, 14, S(G4, 7)); line(c, 1610, 120, 1610, 540, S(G4, 5)); lamp(c, 200, 900, 380, .28); plant(c, 1760, 900, 1.1)
def dr6(c, t):
    t0, tt, ts = S6.t0, w(6, 4), w(7, 0); fly = eo(u(t, tt - .15, .55)); y = 560
    sofa(c, 520, 960, 640)
    fig(c, "him", 520, 900, 1.2, t, arm="phone", legs="sit", eyes="happy" if t > ts else "smug", mouth="grin" if t > e(7) - .3 else "smirk", brow="cocky", look=(.9, -.3), hold=held_phone, talk=w(6, 0) < t < e(6) or w(7, 0) < t < e(7))
    phone(c, 1150, y, 560, 900)
    c.drawCircle(1000, 196, 30, F(IVORY)); c.drawCircle(1000, 188, 11, F(G2)); text(c, "her", 1046, 200, 38, align="l"); line(c, 900, 240, 1400, 240, S(G2, 4))
    if fly < 1:                                                        # the photo of the moment flies into the phone
        with at(c, lerp(780, 1150, fly), lerp(300, 500, fly), lerp(1.0, .15, fly), lerp(-8, 10, fly), 1 - fly * fly): photo(c, 2, t)
    chat2(c, ["home safe?"], 1390, 380, t, ts, "r", True, 42)
    chat2(c, ["still laughing", "about that waiter."], 1390, 520, t, w(7, 2), "r", True, 42)
    a = u(t, w(7, 5), .3)
    if a > 0: text(c, "delivered", 1386, 620, 26, G4, "bold", "r", a)
    burst(c, 1150, 380, t, ts + .05, 14, 300, .5, seed=12)
    counter(c, "WORDS", "8" if t > w(7, 2) else "2", 1580, 620, t, ts + .1, 130, bump=w(7, 2))
    pill(c, "ONE LINE", 1150, 900 - 70, t, w(7, 6), 50, hot=True, rot=2)
S6 = Scene(e(5) + .35, bg6, dr6, [(e(5) + .3, (800, 520, 1.12, -2.0)), (w(7, 0), (1080, 500, 1.06, .8)), (w(7, 6), (1150, 520, 1.18, -.4)), (e(7) + .35, (1180, 530, 1.24, 1.2))], into="whip", fg=lambda c, t: near_leaves(c, -40, 1200, .9, t))

# ================================================================== 7. then one plan: round two, Thursday? no singing.
DAYS = ["MON", "TUE", "WED", "THU"]
def bg7(c):
    wall(c, "#1B171E", BG0, 900)
    for y in range(80, 900, 90): line(c, -600, y, 2600, y, S(G1, 3, .7))
    spot(c, 900, -300, 900, 100, 700, .16); rr(c, 380, 880, 1160, 40, 12, F(G2)); rr(c, 380, 880, 1160, 40, 12, S(IVORY, 4))
def dr7(c, t):
    t1, th, ts = w(8, 1), w(9, 2), w(9, 4); X, Y = 900, 500
    f = key(t, [(t1, 0.0), (th - .1, 3.0)], lambda x: x); i = int(f); fr = f - i
    rr(c, X - 290, Y - 330, 580, 690, 30, F(IVORY)); rr(c, X - 290, Y - 330, 580, 690, 30, S(G5, 5)); rr(c, X - 290, Y - 330, 580, 140, 30, F(WINE)); c.drawRect(skia.Rect.MakeLTRB(X - 290, Y - 240, X + 290, Y - 190), F(WINE))
    for k in range(5): c.drawCircle(X - 200 + k * 100, Y - 330, 16, F(G4)); c.drawCircle(X - 200 + k * 100, Y - 330, 16, S(IVORY, 3))
    nd = DAYS[min(3, i + 1)] if fr > .5 and i < 3 else DAYS[min(3, i)]
    text(c, DAYS[min(3, i)] if i >= 3 or fr <= .5 else DAYS[i + 1], X, Y + 120, 210, INK)
    text(c, "8 PM", X, Y + 240, 64, G3)
    if i < 3 and t > t1:                                              # the page flips up
        q = math.sin(math.pi * fr); hh = 520 * (1 - 2 * fr) if fr < .5 else 0
        if fr < .5:
            c.save(); c.drawRect(skia.Rect.MakeLTRB(X - 290, Y - 190, X + 290, Y - 190 + hh), F("#EFE7DA")); c.clipRect(skia.Rect.MakeLTRB(X - 290, Y - 190, X + 290, Y - 190 + hh)); text(c, DAYS[i], X, Y + 120, 210, INK); c.restore(); line(c, X - 290, Y - 190 + hh, X + 290, Y - 190 + hh, S(G4, 4, q))
    text(c, "ROUND TWO", X, Y - 240, 54, IVORY, track=4)
    k = u(t, th, .45)
    if k > 0:
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(X - 230, Y - 90, X + 230, Y + 180), -120, 350 * k); c.drawPath(p, S(GOLD, 14)); c.drawPath(p, S(GOLDHI, 5))
    chat2(c, ["round two,", "thursday?"], 1640, 260, t, w(9, 0), "r", True, 44)
    chat2(c, ["no singing."], 1640, 450, t, w(9, 3), "r", True, 44)
    nk = pop(t, w(9, 3) + .1)
    if nk > .01:
        with at(c, 1400, 610, nk): note(c, 0, 0, 1.4, F(GOLD))
    cross(c, 1410, 590, 70, t, ts + .05, 16)
    def marker(c, q, x, y):
        if q > 0:
            with at(c, x, y, 1, 35): rr(c, -18, -110, 36, 140, 10, F(GOLD)); rr(c, -18, -110, 36, 140, 10, S(IVORY, 4)); c.drawPath(path([(-14, 30), (14, 30), (0, 58)]), F(GOLDHI))
    aim = th < t < th + .5
    fig(c, "him", 430, 1150, 1.18, t, arm="hips", arm2=((-46, 128), (190, -170 + 60 * math.sin(math.pi * 2 * u(t, th, .45))), 1, 1), k=u(t, w(8, 0), .3), eyes="happy" if t > th else "smug", mouth="grin" if t > ts else "smirk", brow="cocky", look=(.9, -.6), talk=w(8, 0) < t < e(8) or w(9, 0) < t < e(9), hold=marker)
    pill(c, "ONE PLAN", 1420, 700, t, t1, 50, hot=True, rot=-2)
S7 = Scene(e(7) + .35, bg7, dr7, [(e(7) + .3, (900, 500, 1.18, 2.0)), (w(9, 0), (1000, 500, 1.0, -.6)), (w(9, 3), (1080, 500, 1.04, .8)), (e(9) + .4, (1080, 510, 1.1, -1.2))], into="whip", d=-1, fg=lambda c, t: near_leaves(c, 1990, 1200, .9, t, 1))

# ================================================================== 8. no decoding: she just replies
def bg8(c):
    wall(c, "#18141C", BG0, 930)
    for i in range(5): rr(c, 1420, 160 + i * 130, 380, 14, 5, F(G3)); [rr(c, 1440 + k * 50, 160 + i * 130 - 70 - (k * 29 + i * 13) % 40, 36, 70 + (k * 29 + i * 13) % 40, 4, F([G2, G1, G3, "#4A1A26"][(k + i) % 4])) for k in range(7)]
    lamp(c, 260, 930, 420, .3); rr(c, 600, 90, 520, 380, 14, F("#0D0B10")); rr(c, 600, 90, 520, 380, 14, S(G4, 7))
def gears(c, x, y, t, a=1.0):
    for k, (dx, dy, r, d) in enumerate(((-60, 0, 70, 1), (70, -40, 50, -1.4), (50, 70, 38, 1.8))):
        with at(c, x + dx, y + dy, 1, d * t * 120, a):
            for j in range(8): c.save(); c.rotate(j * 45); rr(c, -12, -r - 18, 24, 26, 5, F(G4)); c.restore()
            c.drawCircle(0, 0, r, F(G4)); c.drawCircle(0, 0, r * .4, F("#0E0C10"))
def dr8(c, t):
    td, tr = w(10, 4), w(11, 2)
    sofa(c, 960, 980, 760)
    rep = t > tr - .2
    fig(c, "her", 960, 920, 1.3, t, arm="phone", legs="sit", eyes="happy" if rep else "open", mouth="grin" if rep else "smile", brow="up", look=(.2, .6), hold=held_phone, headrot=5 * osc(t, 2.2) * rep)
    # the cat on the arm of the sofa, who has seen it all
    with at(c, 1450, 860, 1): c.drawOval(skia.Rect.MakeLTRB(-70, -50, 70, 30), F(G3)); c.drawCircle(-60, -60, 40, F(G3)); c.drawPath(path([(-92, -84), (-84, -126), (-62, -96)]), F(G3)); c.drawPath(path([(-56, -98), (-36, -128), (-30, -88)]), F(G3)); c.drawCircle(-72, -62, 5, F(IVORY) if t < tr else S(IVORY, 3)); c.drawCircle(-48, -62, 5, F(IVORY) if t < tr else S(IVORY, 3)); p = skia.Path(); p.moveTo(68, 0); p.cubicTo(140, -10, 120, -90 + 20 * osc(t, .8), 150, -110); c.drawPath(p, S(G3, 14))
    # a thought: the decoder she doesn't need
    a = pop(t, S8.t0 + .15) * (1 - u(t, tr - .3, .3))
    if a > .01:
        with at(c, 520, 290, a):
            p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(-230, -150, 230, 150), 120, 120); c.drawPath(p, F(BG0)); c.drawPath(p, S(IVORY, 5)); c.drawCircle(150, 200, 22, S(IVORY, 5)); c.drawCircle(110, 250, 12, S(IVORY, 4))
            gears(c, -30, 0, t); text(c, "?!", 150, -40, 70, GOLD)
            text(c, "DECODER", 0, 120, 30, G5, track=4)
    cross(c, 520, 290, 190, t, td + .05, 28)
    chat2(c, ["HAHA poor Gerald."], 1240, 380, t, tr, "l", False, 44)
    chat2(c, ["thursday works."], 1240, 500, t, tr + .45, "l", False, 44)
    for i in range(7):
        k_ = u(t, tr + .2 + i * .1, 1.1)
        if 0 < k_ < 1:
            with at(c, 960 + (240 + 40 * (i % 3)) * (1 if i % 2 else -1), 560 - 320 * k_, .6 + .2 * (i % 2), 10 * math.sin(i), 1 - k_): c.drawPath(L.heart(), F(GOLD))
    pill(c, "NO DECODING", 520, 530, t, td, 46, hot=True, out=tr - .1)
S8 = Scene(e(9) + .4, bg8, dr8, [(e(9) + .35, (900, 480, 1.14, -2.0)), (w(10, 4), (900, 460, 1.04, .6)), (w(11, 2), (1080, 500, 1.06, -1.0)), (e(11) + .4, (1120, 520, 1.14, 1.6))], into="up", depth=.6)

# ================================================================== 9. Thursday: the waiter sings to us
def bg9(c):
    wall(c, "#20181C", BG0, 900)
    for x in range(-600, 2600, 180): rr(c, x + 40, 420, 100, 480, 50, S(G1, 4, .8))
    bulbs(c, -400, 120, 2300, 120, 160, 26); spot(c, 960, -300, 960, 90, 600, .2, "#F1C98A")
def dr9(c, t):
    t0, tth, tsi, tus = S9.t0, w(12, 2), w(12, 5), w(12, 7)
    fig(c, "her", 700, 880, 1.16, t, arm="hips", arm2=((-40, -60), (60, 120), -1, -1), k=u(t, tsi, .3), legs="sit", eyes="happy", mouth="grin", brow="up", look=(.9, -.4), headrot=7 * osc(t, 2.4) * (t > tsi))
    shr = u(t, tsi + .1, .3)
    fig(c, "him", 1180, 880, 1.16, t, arm="hips", arm2=((-46, 128), (-10, 70), 1, -1), k=shr, eyes="wide" if t < tus else "happy", mouth="o" if tsi < t < tus else "grin", brow="up", look=(.7, -.5) if t < tus else (-.6, -.2), talk=False)
    table(c, 960, 860, 520); glass(c, 860, 848, .85); glass(c, 1060, 848, .85)
    cake(c, 960, 840, .8, t, t > tsi - .2) if t > tsi - .2 else None
    wx = key(t, [(t0, 1950.0), (tsi - .2, 1580.0)], eo); walking = t < tsi - .2
    def hold(c, q, x, y):
        if q > 0 and walking: cake(c, x - 20, y - 4, .62, t)
    fig(c, "f1", wx, 1000, 1.18, t, arm=((-50, 128), (40, -10), 1, -1) if walking else "cheer", legs="walk" if walking else "stand", step=(t - t0) * 8, eyes="closed" if not walking else "happy", mouth="o", brow="up", look=(-1, -.4), hold=hold, seed=5, flip=True, headrot=8 * osc(t, 1.1))
    for i in range(6):
        k0 = tsi + i * .17; q = u(t, k0, 1.2)
        if 0 < q < 1: note(c, wx - 70 - 70 * q - 30 * i, 420 - 260 * q + 20 * math.sin(i * 3 + 6 * q), .9 + .2 * (i % 2), F(GOLD, 1 - q * q))
    bubble(c, "happy birthday, GERALD!", wx - 40, 360, t, w(12, 3), 40, tail=0, cps=42)
    bubble(c, "...that's me now.", 1130, 320, t, tsi + .1, 44, tail=-190, hot=True, cps=40)
    for i in range(36):
        a_ = t - tus - .05
        if a_ > 0: g_ = np.random.default_rng(900 + i); x_ = 960 + g_.uniform(-800, 800); y_ = -60 + g_.uniform(-260, 60) + 520 * a_ + 30 * osc(t, 1, i); c.save(); c.translate(x_, y_); c.rotate(200 * a_ * g_.uniform(-2, 2)); c.drawRect(skia.Rect.MakeLTRB(-11, -6, 11, 6), F([GOLD, IVORY, WINE, G5][i % 4])); c.restore()
    pill(c, "THURSDAY", 300, 230, t, tth, 58, hot=True, rot=-4); burst(c, 960, 700, t, tus, 26, 500, .8, seed=19); ring(c, 960, 700, t, tus, 520, .6, GOLD)
S9 = Scene(e(11) + .4, bg9, dr9, [(e(11) + .35, (1100, 560, 1.1, 2.0)), (w(12, 5), (1040, 540, 1.0, -.6)), (w(12, 7), (960, 520, 1.12, 1.0)), (e(12) + .45, (960, 520, 1.2, -1.4))], into="whip", depth=.5, fg=lambda c, t: near_crowd(c, (2000,), t, 1180))

# ================================================================== 10. an essay makes her grade the night
def bg10(c):
    wall(c, "#151217", BG0, 900); bricks(c, y1=900, a=.45); lamp(c, 1560, 900, 360, .32)
def dr10(c, t):
    t0, tg = S10.t0, w(13, 4)
    rr(c, 300, 760, 1320, 40, 12, F(G2)); rr(c, 300, 760, 1320, 40, 12, S(IVORY, 4)); c.drawRect(skia.Rect.MakeLTRB(340, 800, 380, 1200), F(G2)); c.drawRect(skia.Rect.MakeLTRB(1540, 800, 1580, 1200), F(G2))
    n = int(key(t, [(t0, 8.0), (tg, 26.0)], lambda x: x))
    for i in range(n): rr(c, 560 + 10 * math.sin(i * 2.1), 740 - i * 22, 300, 24, 4, F(IVORY)); rr(c, 560 + 10 * math.sin(i * 2.1), 740 - i * 22, 300, 24, 4, S(G4, 3))
    text(c, "THE ESSAY", 710, 720 - n * 22, 34, G5, track=4)
    def pen(c, q, x, y):
        if q > 0:
            with at(c, x, y, 1, 30 + 8 * osc(t, 3)): rr(c, -9, -80, 18, 100, 6, F(GOLD)); c.drawPath(path([(-8, 20), (8, 20), (0, 40)]), F(IVORY))
    fig(c, "her", 1200, 1000, 1.2, t, arm="phone", legs="sit", eyes="flat", mouth="flat" if t < tg else "frown", brow="flat" if t < tg else "sad", look=(-.5, .7), hold=pen, headrot=-6 + 3 * osc(t, .5))
    with at(c, 1210, 640, 1, -3):
        rr(c, -170, -80, 340, 160, 14, F(IVORY)); text(c, "RATE THE DATE", 0, -36, 30, INK, track=2)
        for k in range(10): c.drawCircle(-135 + k * 30, 20, 11, S(INK, 3));
        text(c, "show your working", 0, 66, 24, G3, "bold")
    cross(c, 710, 520, 220, t, tg + .05, 30); pill(c, "HOMEWORK", 330, 420, t, w(13, 2), 54, hot=True, rot=-5)
S10 = Scene(e(12) + .45, bg10, dr10, [(e(12) + .4, (900, 480, 1.1, -1.6)), (w(13, 4), (960, 500, 1.0, .8)), (e(13) + .35, (940, 480, 1.12, 1.4))], into="zoom")

# ================================================================== 11. one line lets her live it again
def bg11(c):
    c.clear(col("#0A080C")); stars(c, 71, 220, 1500); c.drawCircle(960, 380, 800, radial(960, 380, 800, "#5A2A3A", .26))
def dr11(c, t):
    t0, tl = S11.t0, w(14, 4); o = eo(u(t, t0 + .1, .6)); X, Y, R = 1120, 400, 290 * o + 1
    c.drawPath(path([(640, 640), (600, 660), (X - R * .7, Y + R * .7), (X + R * .1, Y + R * .98)]), F(IVORY, .10 * o, 16))
    c.drawCircle(X, Y, R * 1.6, radial(X, Y, R * 1.6, IVORY, .2 * o))
    c.save(); pc = skia.Path(); pc.addCircle(X, Y, R); c.clipPath(pc, doAntiAlias=True); c.drawCircle(X, Y, R, F("#2C2530"))
    c.translate(X, Y); c.scale(.55, .55); c.translate(-960, -560)
    bg9(c); fig(c, "her", 700, 880, 1.16, t, arm="hips", legs="sit", eyes="happy", mouth="grin", headrot=7 * osc(t, 2.4)); fig(c, "him", 1220, 880, 1.16, t, arm="hips", legs="sit", eyes="happy", mouth="grin", look=(-.6, 0)); table(c, 960, 860, 520); cake(c, 960, 840, .8, t)
    fig(c, "f1", 1500, 1000, 1.18, t, arm="cheer", eyes="closed", mouth="o", seed=5, flip=True, headrot=8 * osc(t, 1.1)); [note(c, 1400 - 60 * i, 380 - 80 * ((t * .7 + i * .3) % 1), 1.1) for i in range(3)]
    c.restore(); c.drawCircle(X, Y, R, S(IVORY, 8)) if o > .02 else None
    lv = t > tl
    fig(c, "her", 540, 1130, 1.25, t, arm=((-14, 20), (60, -60), 1, -1), legs="stand", eyes="happy" if lv else "open", mouth="grin" if lv else "smile", brow="up", look=(.5, -.9), hold=lambda c, q, x, y: (rr(c, x - 20, y - 60, 44, 72, 9, F(IVORY)) if q > 0 else None), headrot=5 * osc(t, 2.2) * lv)
    for i in range(6):
        k_ = u(t, tl + .1 + i * .12, 1.1)
        if 0 < k_ < 1:
            with at(c, 540 + (150 + 30 * (i % 3)) * (1 if i % 2 else -1), 620 - 280 * k_, .55 + .2 * (i % 2), 10 * math.sin(i), 1 - k_): c.drawPath(L.heart(), F(GOLD))
    pill(c, "LIVE IT AGAIN", 1120, 790, t, tl, 50, hot=True, rot=3)
S11 = Scene(e(13) + .35, bg11, dr11, [(e(13) + .3, (900, 600, .92, -2.0)), (w(14, 4), (920, 540, 1.04, 1.2)), (e(14) + .3, (1040, 460, 1.2, -.6))], into="lens", depth=.3)

# ================================================================== 12. the end card (the same in every film)
S12 = follow_scene(e(14) + .4, w(15, 1), w(15, 4), w(15, 8), e(15), DUR)

SC = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12]
# how much she smiles: it falls with every paragraph and climbs with one line
HUD = [(S2.t0 + .25, 64), (w(2, 1), 52), (w(2, 3), 41), (w(2, 5), 30), (w(3, 3), 18), (w(4, 3) + .1, 34), (w(5, 6) + .2, 52), (w(7, 2) + .3, 68), (w(9, 2) + .2, 79), (w(11, 2), 92), (w(12, 7), 100)]
def hud(c, t): meter(c, t, "HER SMILE", HUD, S10.t0 - .1)

MB = [(T_ES, T_ES + .45)]                                              # real motion blur as the essay bursts out

# ================================================================== the cover, drawn upright (1080x1920) under the title
def cover_art(c):
    t = T_ES + .9; c.save(); c.translate(540, 1120); c.scale(1.0, 1.0); c.translate(-760, -500); bg1(c); c.restore()
    with at(c, 300, 1060, 1.2, -8): rr(c, -110, -130, 220, 262, 6, F(IVORY)); [line(c, -80, -100 + k * 26, 80 - (k * 37) % 60, -100 + k * 26, S(G4, 8)) for k in range(9)]
    cross(c, 300, 1060, 150, 9, 0, 26)
    fig(c, "him", 600, 1900, 1.75, t, arm="phone", eyes="smug", mouth="smirk", brow="cocky", look=(.6, -.4), hold=held_phone)
    chat2(c, ["home safe?"], 1020, 1000, 9, 0, "r", True, 50)

MOVIE = Movie(SC, PAGES, DUR, hud, MB); render_frame = MOVIE.frame
def frame(t): return MOVIE.frame(t, ui=SHOW_TEXT)

if __name__ == "__main__": L.stills(MOVIE, sys.argv[1:], HERE)        # python film.py 0.5 2 4 ... -> still.png
