"""Law 35: Plan two stops. LENS standard (founder, 2026-12-30), built from films/TDL-F032.

14 short scenes, first person, 16:9. w(i, k) is the second word k of line i starts, e(i) the second line i ends.
Every camera key and cue comes from those, never from a fixed second.
Study on screen: Aron et al., 2000 (couples in a lab, not first dates), see meta.research.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../engine")]
import numpy as np, cv2, skia
from lens import *
import lens as L

TM = L.timing(HERE); LN = TM["lines"]; w, e = L.clock(TM)
DUR = round(e(15) + 1.5, 2); PAGES = pages_from(TM); SHOW_TEXT = True
L.PUNCH[:] = L.key_times(TM, skip=(15,))
INK = "#2A2430"; PAPER = "#E7DED0"

# ================================================================== props of this film
def table(c, x, y, wd=560, cloth=True):
    """a restaurant table; y = the top"""
    if cloth:
        c.drawPath(path([(x - wd / 2, y), (x + wd / 2, y), (x + wd / 2 + 30, y + 190), (x - wd / 2 - 30, y + 190)]), F(PAPER)); c.drawPath(path([(x - wd / 2, y), (x + wd / 2, y), (x + wd / 2 + 30, y + 190), (x - wd / 2 - 30, y + 190)]), S(G5, 4))
    rr(c, x - wd / 2 - 10, y - 12, wd + 20, 24, 10, F(IVORY)); rr(c, x - wd / 2 - 10, y - 12, wd + 20, 24, 10, S(G5, 4))
def candle(c, x, y, h, t, lit=True):
    rr(c, x - 14, y - h, 28, h, 6, F(IVORY)); rr(c, x - 14, y - h, 28, h, 6, S(G5, 3))
    if lit:
        f = 1 + .12 * osc(t, 7); p = skia.Path(); p.moveTo(x, y - h - 44 * f); p.quadTo(x + 14, y - h - 14, x, y - h - 4); p.quadTo(x - 14, y - h - 14, x, y - h - 44 * f); c.drawPath(p, F(GOLDHI)); c.drawCircle(x, y - h - 20, 120, radial(x, y - h - 20, 120, "#F1C98A", .25))
def plate(c, x, y, k=1.0, food=0):
    with at(c, x, y, k):
        c.drawOval(skia.Rect.MakeLTRB(-70, -18, 70, 18), F(IVORY)); c.drawOval(skia.Rect.MakeLTRB(-70, -18, 70, 18), S(G5, 3))
        if food == 0: c.drawOval(skia.Rect.MakeLTRB(-34, -26, 34, 4), F("#8A5B3A"))
        elif food == 1: [c.drawCircle(-20 + 20 * i, -14, 14, F("#5E8A4A")) for i in range(3)]
        else: c.drawPath(path([(-30, 0), (30, 0), (0, -50)]), F(GOLD)); c.drawCircle(0, -52, 8, F(WINE))
def receipt(c, x, y, ln, t):
    """the bill, unrolling downward from (x, y)"""
    if ln <= 0: return
    p = skia.Path(); p.moveTo(x - 40, y); p.lineTo(x + 40, y); p.lineTo(x + 40, y + ln)
    for i in range(8): p.lineTo(x + 40 - 10 * (i + 1), y + ln + (10 if i % 2 == 0 else 0))
    p.close(); c.drawPath(p, F(IVORY)); c.drawPath(p, S(G5, 3))
    for k in range(int(ln / 26)): line(c, x - 26, y + 20 + k * 26, x + 10 + 14 * ((k * 7) % 3), y + 20 + k * 26, S(G3, 5))
def beard(c, x, y, s, ln, t):
    """grows under my chin; (x, y, s) = my fig's ground point and scale (sitting)"""
    if ln <= 1: return
    hx, hy = x, y - s * 448 + 34 * s; sw = 10 * osc(t, .9)
    p = skia.Path(); p.moveTo(hx - 44 * s, hy - 10 * s); p.cubicTo(hx - 60 * s, hy + ln * .5, hx - 30 * s + sw, hy + ln, hx + sw, hy + ln + 20 * s); p.cubicTo(hx + 30 * s + sw, hy + ln, hx + 60 * s, hy + ln * .5, hx + 44 * s, hy - 10 * s); p.quadTo(hx, hy + 30 * s, hx - 44 * s, hy - 10 * s)
    c.drawPath(p, F("#5E1424")); c.drawPath(p, S(GOLD, 4))
    for k in range(3): q = skia.Path(); q.moveTo(hx - 20 * s + k * 20 * s, hy + 30 * s); q.quadTo(hx - 24 * s + k * 20 * s + sw, hy + ln * .6, hx - 10 * s + k * 10 * s + sw, hy + ln * .9); c.drawPath(q, S("#8A2A3A", 3))
def wallclock(c, x, y, r, t, spin=0.0):
    c.drawCircle(x, y, r, F(IVORY)); c.drawCircle(x, y, r, S(G5, 6))
    for k in range(12): a = k * math.pi / 6; line(c, x + r * .8 * math.cos(a), y + r * .8 * math.sin(a), x + r * .92 * math.cos(a), y + r * .92 * math.sin(a), S(INK, 4))
    a1 = math.radians(-90 + spin * 360); a2 = math.radians(-90 + spin * 30)
    line(c, x, y, x + r * .8 * math.cos(a1), y + r * .8 * math.sin(a1), S(INK, 5)); line(c, x, y, x + r * .5 * math.cos(a2), y + r * .5 * math.sin(a2), S(WINE, 8))
def pin(c, x, y, s, lab, hot=True):
    with at(c, x, y, s):
        p = skia.Path(); p.moveTo(0, 0); p.cubicTo(-30, -50, -56, -70, -56, -104); p.cubicTo(-56, -140, -30, -160, 0, -160); p.cubicTo(30, -160, 56, -140, 56, -104); p.cubicTo(56, -70, 30, -50, 0, 0); p.close()
        c.drawPath(p, F(GOLD if hot else WINE)); c.drawPath(p, S(GOLDHI if hot else IVORY, 4)); text(c, lab, 0, -86, 56, "#15111A" if hot else IVORY)
def putter(c, q, x, y, ang=0.0):
    with at(c, x, y, 1, ang): line(c, 0, 0, 0, 230, S(G5, 9)); rr(c, -10, 222, 60, 22, 6, F(IVORY))
def windmill(c, x, y, t, s=1.0):
    with at(c, x, y, s):
        c.drawPath(path([(-90, 0), (90, 0), (50, -300), (-50, -300)]), F("#3A2A30")); c.drawPath(path([(-90, 0), (90, 0), (50, -300), (-50, -300)]), S(IVORY, 5))
        c.drawPath(path([(-70, -300), (70, -300), (0, -380)]), F(WINE)); c.drawPath(path([(-70, -300), (70, -300), (0, -380)]), S(IVORY, 4)); rr(c, -34, -90, 68, 90, 30, F(BG0))
        with at(c, 0, -290, 1, t * 80):
            for k in range(4):
                with at(c, 0, 0, 1, k * 90): rr(c, -20, -230, 40, 210, 8, F(IVORY)); rr(c, -20, -230, 40, 210, 8, S(G5, 3))
        c.drawCircle(0, -290, 20, F(GOLD))
def green(c, x0, x1, y):
    rr(c, x0, y - 40, x1 - x0, 90, 40, F("#2E4A34")); rr(c, x0, y - 40, x1 - x0, 90, 40, S(IVORY, 4))
def polaroid(c, x, y, s, rot, kind, t):
    with at(c, x, y, s, rot):
        rr(c, -120, -140, 240, 290, 8, F(IVORY)); rr(c, -100, -120, 200, 200, 4, F("#1E1920"))
        if kind == 0: drink_glass(c, 0, 60, .9)
        elif kind == 1: [line(c, -80 + 40 * i, 60, -60 + 40 * i, 60, S(G5, 6)) for i in range(5)]; c.drawCircle(50, -50, 26, F(G5)); pin(c, -30, 40, .5, "", True)
        else: windmill(c, 0, 80, t, .45)
def drink_glass(c, x, y, s=1.0):
    with at(c, x, y, s):
        rr(c, -34, -120, 68, 120, 10, F(GOLD, .75)); rr(c, -34, -120, 68, 120, 10, S(IVORY, 4)); c.drawCircle(18, -128, 14, F(WINE))
def chatrow(c, s, x, y, t, t0, side="l", hot=False, size=42):
    k = pop(t, t0, .28)
    if k <= .01: return
    wd = tw(s, size, "bold") + size * 1.3; h = size * 1.9
    with at(c, x, y, k):
        x0 = 0 if side == "l" else -wd; rr(c, x0, -h / 2, wd, h, size * .5, F(WINE if hot else G2)); rr(c, x0, -h / 2, wd, h, size * .5, S(GOLD if hot else G4, 4))
        text(c, s, x0 + size * .65, size * .36, size, IVORY, "bold", "l")
def lamp(c, x, y, h=320, glow=.3):
    c.drawRect(skia.Rect.MakeLTRB(x - 7, y - h, x + 7, y), F(G3)); c.drawPath(path([(x - 60, y - h), (x + 60, y - h), (x + 40, y - h - 90), (x - 40, y - h - 90)]), F(G5)); c.drawCircle(x, y - h, 300, radial(x, y - h, 300, "#F1C98A", glow))
def restaurant(c, y=900):
    wall(c, "#1E171B", BG0, y)
    for x in (300, 960, 1620): rr(c, x - 150, 150, 300, 380, 150, F("#130F14")); rr(c, x - 150, 150, 300, 380, 150, S(G4, 5))
    for x in (630, 1290): line(c, x, -400, x, 90, S(G3, 4)); c.drawCircle(x, 110, 34, F(GOLDHI)); c.drawCircle(x, 110, 260, radial(x, 110, 260, "#F1C98A", .16))

# ================================================================== 1. I wouldn't book a four-hour dinner
T_4H = w(1, 4)                                                          # "four-hour"
def bg1(c):
    restaurant(c); rr(c, 1340, 380, 320, 520, 10, F("#2A2028")); rr(c, 1340, 380, 320, 520, 10, S(G4, 5))
    text(c, "RESERVATIONS", 1500, 350, 36, G5, track=4)
def dr1(c, t):
    t0 = 0
    # the maitre d', at his stand
    rr(c, 1130, 600, 180, 300, 10, F(G2)); rr(c, 1130, 600, 180, 300, 10, S(G5, 4))
    fig(c, "f3", 1220, 900, 1.05, t, arm=((-60, 60), (60, 60), 1, -1), eyes="open" if t < T_4H else "wide", mouth="smile" if t < T_4H else "o", brow="up", look=(-.8, 0), seed=2, dim=.8, flip=True)
    rr(c, 1120, 590, 200, 26, 8, F(IVORY))
    # the booking card on the board: at "four-hour" it stretches to 11 PM
    a = pop(t, .15, .35); g = back(u(t, T_4H - .05, .35), 2.4) if t > T_4H - .05 else 0
    if a > .01:
        with at(c, 1500, 520, a * (1 + .12 * g), 3):
            h = 170 + 110 * g; rr(c, -150, -85, 300, h, 12, F(IVORY)); rr(c, -150, -85, 300, h, 12, S(GOLD if g > 0 else G5, 5))
            text(c, "TABLE 2", 0, -30, 40, INK); text(c, "7 PM", 0, 26, 48, WINE)
            if g > 0: text(c, "to 11 PM", 0, 26 + 80 * min(1, g), 52, WINE, a=min(1, g))
    burst(c, 1500, 560, t, T_4H + .1, 14, 260, .5, seed=1)
    x = key(t, [(0, 260.0), (w(1, 0) - .2, 700.0)], lambda q: io(q))
    proud = t > T_4H
    fig(c, "him", x, 900, 1.12, t, arm="down" if not proud else "hips", arm2=((-46, 128), (120, -120), 1, 1), k=eo(u(t, T_4H, .3)), legs="walk" if t < w(1, 0) - .2 else "stand", step=t * 6,
        eyes="happy", mouth="grin", brow="up", look=(1, -.1), talk=t > w(1, 0) - .3 and t < e(1) + .2)
    pill(c, "4 HOURS", 1500, 250, t, T_4H + .15, 56, hot=True, rot=-3)
    pill(c, "FIRST DATE", 960, 330, t, .2, 48, rot=3, out=T_4H)
S1 = Scene(0, bg1, dr1, [(0, (820, 540, 1.12, -1.4)), (w(1, 0), (960, 520, 1.04, .6)), (T_4H, (1060, 520, 1.0, 1.4)), (e(1) + .3, (1080, 520, 1.06, -.6))], depth=.45, fg=lambda c, t: near_leaves(c, -40, 1200, 1.0, t))

# ================================================================== 2. three courses, two silences, one bill
def bg2(c): restaurant(c)
def dr2(c, t):
    t0, tc, ts, tb = S2.t0, w(2, 0), w(2, 2), w(2, 4)
    quiet = ts < t < tb + .2
    fig(c, "him", 650, 890, 1.1, t, arm="hips", legs="sit", eyes="open" if not quiet else "closed", mouth="grin" if t < ts else "flat", brow="up" if not quiet else "flat", look=(1, 0), talk=False)
    fig(c, "her", 1270, 890, 1.1, t, arm="hips", legs="sit", eyes="open", mouth="smile" if t < ts else "flat", brow="up", look=(-1, 0) if not quiet else (-.2, -.6))
    table(c, 960, 680, 640); candle(c, 960, 668, 90, t)
    for i in range(3):
        k = pop(t, tc + i * .22, .3)
        if k > .01: plate(c, 780 + 360 * (i % 2) if i < 2 else 960, 670, k, i)
    # the silence: a cricket on the table, and its chirps
    if quiet:
        with at(c, 1110, 650, 1): c.drawOval(skia.Rect.MakeLTRB(-26, -12, 26, 12), F(G4)); line(c, 20, -8, 50, -40, S(G5, 3)); line(c, -10, 8, -30, 20, S(G5, 3))
        for i in range(2):
            q = ((t - ts) * 1.6 + i / 2) % 1; c.drawArc(skia.Rect.MakeLTRB(1110 - 30 - 60 * q, 600 - 60 * q, 1110 + 30 + 60 * q, 660 + 60 * q), -70, 60, False, S(IVORY, 4, 1 - q))
    ln = key(t, [(tb, 0.0), (tb + .9, 360.0)], lambda q: eo(q))
    receipt(c, 1000, 680, ln, t)
    counter(c, "COURSES", str(min(3, 1 + int((t - tc) / .22))) if t > tc else "0", 1700, 300, t, tc - .05, 100, bump=tc + .44 if t > tc + .44 else tc)
    pill(c, "2 SILENCES", 470, 220, t, ts + .05, 48, rot=-3); pill(c, "ONE BILL", 1000, 250, t, tb + .05, 56, hot=True, rot=3)
S2 = Scene(e(1) + .3, bg2, dr2, [(e(1) + .25, (900, 540, 1.1, 1.6)), (w(2, 2), (960, 520, 1.02, -.8)), (w(2, 4), (1000, 540, 1.04, .8)), (e(2) + .3, (1000, 560, 1.1, -1.0))], into="whip", depth=.55)

# ================================================================== 3. by dessert, I had a beard
def bg3(c): restaurant(c)
def dr3(c, t):
    t0, td, tb = S3.t0, w(3, 1), w(3, 5)
    wallclock(c, 960, 300, 90, t, (t - t0) * 2.2)
    fig(c, "f3", 1660, 900, 1.0, t, arm=((-60, 60), (60, 60), 1, -1), eyes="closed", mouth="o", brow="flat", look=(-.6, .3), seed=4, dim=.7, flip=True, rot=-6)
    line(c, 1660, 320, 1820, 200, S(G5, 2, .5)); line(c, 1700, 310, 1820, 240, S(G5, 2, .5))
    fig(c, "him", 650, 890, 1.1, t, arm="hips", arm2=((-46, 128), (40, 20), 1, -1), k=eo(u(t, tb, .3)), legs="sit", eyes="open" if t < tb else "wide", mouth="flat", brow="sad" if t > tb else "flat", look=(.4, .4) if t > tb else (1, 0), talk=False)
    ln = key(t, [(t0, 10.0), (td, 60.0), (tb + .5, 300.0)], lambda q: eo(q))
    beard(c, 650, 890, 1.1, ln, t)
    fig(c, "her", 1270, 890, 1.1, t, arm="hips", legs="sit", eyes="open", mouth="smile", brow="up", look=(-1, 0))
    table(c, 960, 680, 640); candle(c, 960, 668, max(8, 90 - 80 * u(t, t0, e(3) - t0)), t)
    plate(c, 960, 670, pop(t, td - .1, .3), 2)
    pill(c, "DESSERT", 1270, 230, t, td, 48, rot=3); pill(c, "HOUR 4", 300, 200, t, tb + .1, 56, hot=True, rot=-3)
S3 = Scene(e(2) + .3, bg3, dr3, [(e(2) + .25, (900, 560, 1.12, -1.4)), (w(3, 1), (880, 520, 1.02, .8)), (w(3, 5), (760, 540, 1.08, -.6)), (e(3) + .3, (760, 540, 1.14, 1.0))], into="up", depth=.5)

# ================================================================== 4. I'd plan two stops
def bg4(c):
    c.clear(col("#121015")); c.drawRect(skia.Rect.MakeLTRB(760, 160, 1800, 860), F("#1C1920")); c.drawRect(skia.Rect.MakeLTRB(760, 160, 1800, 860), S(IVORY, 6))
    for x in range(760, 1800, 130): line(c, x, 160, x + 60, 860, S(G2, 14))
    for y in range(220, 860, 120): line(c, 760, y, 1800, y - 30, S(G2, 14))
    c.drawPath(path([(1400, 700), (1560, 640), (1700, 760), (1500, 840)]), F("#24382A"))
def dr4(c, t):
    t0, tt = S4.t0, w(4, 2)
    k = eo(u(t, tt, 1.0))
    p1, p2 = (1020, 560), (1560, 380)
    for i in range(14):
        q = i / 13
        if q <= k: c.drawCircle(lerp(p1[0], p2[0], q), lerp(p1[1], p2[1], q) - 90 * math.sin(math.pi * q), 9, F(GOLD))
    a = pop(t, tt - .1, .35); b = pop(t, tt + .35, .35)
    if a > .01: pin(c, p1[0], p1[1], a, "1")
    if b > .01: pin(c, p2[0], p2[1], b, "2")
    fig(c, "him", 470, 1110, 1.2, t, arm="point", arm2=((-84, 158), (200, -60), 1, 1), k=1, eyes="smug", mouth="smirk" if t < tt else "grin", brow="cocky", look=(1, -.4), talk=t0 < t < e(4))
    pill(c, "TWO STOPS", 470, 230, t, tt + .1, 60, hot=True, rot=-3)
S4 = Scene(e(3) + .35, bg4, dr4, [(e(3) + .3, (1020, 540, 1.14, 1.6)), (w(4, 2), (1080, 520, 1.02, -.6)), (e(4) + .3, (1100, 520, 1.08, .8))], into="lens", depth=.3)

# ================================================================== 5. stop one: a drink, forty minutes
def bg5(c):
    wall(c, "#1C161B", BG0, 900)
    for yy in (230, 420):
        rr(c, 150, yy, 1620, 18, 6, F(G2)); g = np.random.default_rng(yy); x = 180
        while x < 1740: h = int(g.integers(70, 130)); ww = int(g.integers(30, 48)); rr(c, x, yy - h, ww, h, 8, F([G2, G3, "#4A1A26"][int(g.integers(0, 3))])); x += ww + int(g.integers(10, 26))
    rr(c, 120, 640, 1680, 36, 12, F(PAPER)); c.drawRect(skia.Rect.MakeLTRB(150, 676, 1770, 1200), F("#1A161C"))
def dr5(c, t):
    t0, td, tf = S5.t0, w(5, 3), w(5, 4)
    laugh = t > td + .2
    def glass(c, q, x, y):
        if q > 0: drink_glass(c, x, y + 30, .7)
    fig(c, "him", 700, 1080, 1.12, t, arm="hips", arm2=((-46, 128), (90, 20), 1, 1), k=1, eyes="happy" if laugh else "open", mouth="grin", brow="up", look=(1, -.1), hold=glass, talk=t0 < t < e(5), headrot=4 * osc(t, 2.4) * laugh)
    fig(c, "her", 1220, 1080, 1.12, t, arm="hips", arm2=((-46, 128), (-90, 20), 1, 1), k=1, eyes="happy" if laugh else "open", mouth="grin" if laugh else "smile", brow="up", look=(-1, -.1), hold=lambda c, q, x, y: drink_glass(c, x, y + 30, .7) if q < 0 else None, headrot=-4 * osc(t, 2.2) * laugh)
    # a forty-minute ring that fills
    k = u(t, tf, e(5) + .3 - tf)
    c.drawCircle(1620, 330, 100, F(BG0)); c.drawCircle(1620, 330, 100, S(G3, 14))
    if k > 0: p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(1520, 230, 1720, 430), -90, 360 * k); c.drawPath(p, S(GOLD, 14))
    text(c, str(int(40 * k)), 1620, 346, 58, GOLD); text(c, "MIN", 1620, 470, 34, G5, track=3)
    pill(c, "STOP 1", 470, 220, t, t0 + .1, 56, hot=True, rot=-3); pill(c, "A DRINK", 960, 300, t, td, 46, rot=2)
S5 = Scene(e(4) + .3, bg5, dr5, [(e(4) + .25, (900, 560, 1.12, -1.6)), (w(5, 3), (960, 520, 1.02, .6)), (e(5) + .3, (1040, 520, 1.08, -1.0))], into="zoom", fg=lambda c, t: near_leaves(c, 1990, 1220, .9, t, 1))

# ================================================================== 6. then: "let's walk. I know a place."
def dr6(c, t):
    t0, tw_ = S6.t0, w(6, 1)
    up = eo(u(t, tw_ - .2, .4))
    fig(c, "him", 900, 900, 1.08, t, arm="hips", arm2=((-46, 128), (140, -20), 1, 1), k=up, eyes="smug", mouth="smirk", brow="cocky", look=(1, -.1), talk=t0 < t < e(6))
    yes = t > w(6, 4)
    fig(c, "her", 1200, 900, 1.08, t, arm="hips", arm2=((-46, 128), (-120, -20), 1, 1), k=eo(u(t, w(6, 4), .4)), eyes="open" if not yes else "happy", mouth="smile" if not yes else "grin", brow="up", look=(-1, -.1), headrot=-3)
    # the street ahead, and an arrow to the place I know
    ap = pop(t, w(6, 4), .3)
    if ap > .01:
        with at(c, 1600, 560, ap, 0): c.drawPath(path([(-120, -40), (60, -40), (60, -80), (140, 0), (60, 80), (60, 40), (-120, 40)]), F(GOLD)); c.drawPath(path([(-120, -40), (60, -40), (60, -80), (140, 0), (60, 80), (60, 40), (-120, 40)]), S(GOLDHI, 4))
    bubble(c, "Let's walk.\nI know a place.", 640, 420, t, tw_ - .1, 48, hot=True, tail=160, cps=24)
    pill(c, "OUTSIDE", 1320, 200, t, t0 + .05, 46, rot=3)
def bg6(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 900), "#1A1420", "#0B090D")); stars(c, 29, 60, 300)
    c.drawRect(skia.Rect.MakeLTRB(-700, 60, 1300, 900), F("#1E1921")); bricks(c, -700, 1300, 60, 900, .5)
    rr(c, 300, 300, 520, 600, 10, F("#E9D9BC")); c.drawCircle(560, 600, 520, radial(560, 600, 520, "#F1C98A", .22)); rr(c, 300, 300, 520, 600, 10, S(IVORY, 6))
    c.drawPath(path([(220, 300), (900, 300), (960, 190), (160, 190)]), F(WINE)); [line(c, 160 + k * 80, 190, 220 + k * 85, 300, S("#5A1424", 10)) for k in range(9)]
    with at(c, 200, 520, 1, -2): rr(c, -130, -50, 260, 100, 20, F("#120E14")); rr(c, -130, -50, 260, 100, 20, S(GOLD, 5)); text(c, "BAR", 0, 20, 60, GOLD, track=6)
    c.drawRect(skia.Rect.MakeLTRB(-700, 900, 2700, 1700), F("#0E0C10")); line(c, -700, 900, 2700, 900, S(G4, 6))
    lamp(c, 1560, 900, 560, .3); skyline(c, 12, 900, 120, 380, "#120F15", x0=1300)
S6 = Scene(e(5) + .3, bg6, dr6, [(e(5) + .25, (1020, 540, 1.1, 1.6)), (w(6, 1), (940, 520, 1.0, -.6)), (e(6) + .3, (980, 520, 1.08, .8))], into="whip", d=-1, depth=.5)

# ================================================================== 7. stop two: mini golf, two streets away
def bg7(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 900), "#1E1624", "#0C0A0E")); stars(c, 17, 80, 400)
    skyline(c, 71, 900, 180, 520, "#120F15"); c.drawRect(skia.Rect.MakeLTRB(-700, 900, 2700, 1700), F("#0E0C10")); line(c, -700, 900, 2700, 900, S(G4, 6))
def dr7(c, t):
    t0, tg, ta = S7.t0, w(7, 2), w(7, 4)
    off = -260 * (t - t0)
    for i in range(6): lamp(c, 200 + i * 420 + off % 420 - 420, 900, 420, .22)
    # the neon sign, coming into view
    sx = 1500 + off * .4
    with at(c, sx, 330, 1, -3):
        on = t > tg - .05; rr(c, -230, -80, 460, 150, 24, F("#120E14")); rr(c, -230, -80, 460, 150, 24, S(GOLD if on else G3, 6)); text(c, "MINI GOLF", 0, 24, 66, GOLD if on else G3)
        line(c, 0, 70, 0, 570, S(G3, 10)); c.drawPath(path([(-160, 100), (120, 100), (170, 150), (120, 200), (-160, 200)]), F(WINE if on else G2)); text(c, "2 STREETS", -20, 168, 38, IVORY)
    if t > tg: c.drawCircle(sx, 330, 380, radial(sx, 330, 380, GOLD, .1))
    fig(c, "him", 760, 900, 1.08, t, arm="down", arm2=((-84, 158), (50, 130), 1, -1), k=1, legs="walk", step=t * 6, eyes="happy", mouth="grin", brow="up", look=(1, -.1), talk=t0 < t < e(7))
    fig(c, "her", 1010, 900, 1.08, t, arm="down", arm2=((-50, 130), (84, 158), 1, -1), k=1, legs="walk", step=t * 6 + 1.3, eyes="happy", mouth="smile", brow="up", look=(-.6, -.1))
    pill(c, "STOP 2", 470, 200, t, t0 + .1, 56, hot=True, rot=-3)
S7 = Scene(e(6) + .3, bg7, dr7, [(e(6) + .25, (860, 540, 1.1, -1.6)), (w(7, 2), (960, 520, 1.0, .6)), (e(7) + .3, (1000, 520, 1.06, -.8))], into="up", depth=.5)

# ================================================================== 8. I lose. badly.
def bg8(c):
    c.clear(col("#0E0B10")); stars(c, 23, 90, 500); c.drawRect(skia.Rect.MakeLTRB(-700, 880, 2700, 1700), F("#14201A")); bulbs(c, -400, 110, 2300, 110, 150, 24)
def dr8(c, t):
    t0, tl, tb = S8.t0, w(8, 1), w(8, 2)
    green(c, 300, 1700, 900); windmill(c, 1300, 880, t, 1.0)
    swing = key(t, [(t0, 0.0), (t0 + .3, -30.0), (t0 + .5, 30.0), (t0 + .7, 0.0)], lambda q: io(q))
    hit = tl - .05
    # the ball: off the windmill and back onto my head
    q = u(t, t0 + .5, hit - t0 - .5)
    if t < hit: bx, by = lerp(760, 1250, q), 880 - 20 * math.sin(math.pi * q)
    else:
        q2 = u(t, hit, .7); bx, by = lerp(690, 900, q2), 380 + 500 * q2 * q2 - 200 * q2
    c.drawCircle(bx, by, 16, F(IVORY)); c.drawCircle(bx, by, 16, S(G5, 3))
    bonk = t > hit
    fig(c, "him", 640, 900, 1.12, t, arm=((-10, 140), (20, 150), 1, -1), arm2="head", k=eo(u(t, hit, .25)), eyes="closed" if bonk else "open", mouth="o" if bonk else "smirk", brow="sad" if bonk else "cocky", look=(1, .3), rot=-6 * bonk,
        hold=(lambda c, q_, x, y: putter(c, q_, x, y, swing) if q_ > 0 and not bonk else None), talk=False)
    if bonk:
        for i in range(5): a = (t - hit) * 3 + i * 2 * math.pi / 5; c.drawCircle(640 + 90 * math.cos(a), 330 + 26 * math.sin(a), 9, F(GOLD))
    fig(c, "her", 1660, 900, 1.08, t, arm="hips", arm2=((-46, 128), (-10, 60), 1, -1), k=1, eyes="happy", mouth="grin" if bonk else "smile", brow="up", look=(-1, 0), headrot=-5 + 6 * osc(t, 2.4) * bonk)
    counter(c, "ME", "9", 180, 260, t, tl, 90, hot=False, out=None); counter(c, "HER", "2", 360, 260, t, tl + .12, 90)
    pill(c, "I LOSE", 960, 240, t, tl + .1, 56, hot=True, rot=-3)
S8 = Scene(e(7) + .3, bg8, dr8, [(e(7) + .25, (960, 560, 1.08, 1.6)), (w(8, 1), (880, 520, 1.02, -.8)), (e(8) + .3, (900, 520, 1.08, .8))], into="whip", depth=.55)

# ================================================================== 9. now we have inside jokes
def dr9(c, t):
    t0, ti = S9.t0, w(9, 3)
    green(c, 300, 1700, 900); windmill(c, 1500, 880, t, .8)
    mimic = t > t0 + .3
    fig(c, "her", 1040, 900, 1.12, t, arm=((-10, 140), (20, 150), 1, -1), arm2="head", k=eo(u(t, t0 + .3, .3)), eyes="closed", mouth="o" if osc(t, 2) > 0 else "grin", brow="sad", look=(-1, .3), rot=6 * mimic,
        hold=lambda c, q, x, y: putter(c, q, x, y, -10) if q < 0 else None)
    fig(c, "him", 600, 900, 1.12, t, arm="hips", arm2="fold", k=.2, eyes="happy", mouth="grin", brow="up", look=(1, -.1), headrot=6 * osc(t, 2.6), talk=t0 < t < e(9))
    bubble(c, "windmill 1,\nyou 0.", 1180, 330, t, t0 + .35, 44, tail=-60, cps=24)
    for i in range(6):
        k_ = u(t, ti + .1 + i * .12, 1.1)
        if 0 < k_ < 1:
            with at(c, 820 + (60 + 30 * (i % 3)) * (1 if i % 2 else -1), 440 - 260 * k_, .55 + .2 * (i % 2), 10 * math.sin(i), 1 - k_): c.drawPath(L.heart(), F(GOLD))
    pill(c, "INSIDE JOKE #1", 470, 210, t, ti, 50, hot=True, rot=-3)
S9 = Scene(e(8) + .3, bg8, dr9, [(e(8) + .25, (900, 560, 1.12, -1.6)), (w(9, 3), (880, 520, 1.02, .6)), (e(9) + .3, (880, 530, 1.08, -1.0))], into="zoom", fg=lambda c, t: near_leaves(c, -40, 1200, .9, t))

# ================================================================== 10. one night feels like three dates
def bg10(c):
    c.clear(col("#0B090D")); c.drawCircle(960, 500, 760, radial(960, 500, 760, "#4A2232", .3)); stars(c, 61, 100, 1100)
def dr10(c, t):
    t0, tt = S10.t0, w(10, 4)
    p = skia.Path(); p.moveTo(300, 250); p.quadTo(960, 380, 1620, 250); c.drawPath(p, S(G5, 4))
    for i, (x, r) in enumerate(((560, -6), (960, 3), (1360, -3))):
        k = pop(t, t0 + .2 + i * (tt - t0 - .2) / 3, .35)
        if k > .01: polaroid(c, x, 470 + 10 * osc(t, .5, i), .95 * k, r + 3 * osc(t, .4, i), i, t); c.drawCircle(x, 300, 12, F(GOLD))
    n = sum(1 for i in range(3) if t > t0 + .2 + i * (tt - t0 - .2) / 3)
    counter(c, "DATES", str(n), 960, 700, t, t0 + .15, 110, bump=t0 + .2 + (n - 1) * (tt - t0 - .2) / 3)
    fig(c, "him", 200, 1180, 1.0, t, arm="cheer", eyes="happy", mouth="grin", brow="up", look=(1, -.4), talk=t0 < t < e(10))
    pill(c, "ONE NIGHT", 470, 160, t, t0 + .1, 46, rot=-3)
    burst(c, 1360, 470, t, tt + .1, 16, 300, .5, seed=10)
S10 = Scene(e(9) + .3, bg10, dr10, [(e(9) + .25, (900, 560, .98, 1.8)), (w(10, 4), (960, 520, 1.02, -.6)), (e(10) + .3, (1000, 520, 1.08, .8))], into="lens", depth=.3)

# ================================================================== 11. next morning, her text: rematch?
def bg11(c):
    wall(c, "#221A1E", BG0, 900)
    rr(c, 80, 140, 480, 420, 14, F("#F2C98A")); c.drawCircle(320, 560, 400, radial(320, 560, 400, "#F2B070", .4)); rr(c, 80, 140, 480, 420, 14, S(G4, 7)); line(c, 320, 140, 320, 560, S(G4, 5)); line(c, 80, 350, 560, 350, S(G4, 5))
def dr11(c, t):
    t0, tr = S11.t0, w(11, 4)
    X = 1180; phone(c, X, 520, 520, 700)
    c.drawCircle(X - 160, 236, 26, F(IVORY)); c.drawCircle(X - 160, 228, 10, F(G2)); text(c, "her", X - 120, 248, 34, align="l"); line(c, X - 230, 280, X + 230, 280, S(G2, 4))
    text(c, "9:14 AM", X, 330, 28, G5, "bold")
    chatrow(c, "rematch?", X - 220, 420, t, tr - .1, "l", False, 46)
    if t > tr + .2: c.drawCircle(X + 40, 420, 18, F(IVORY))
    chatrow(c, "name the day.", X + 220, 560, t, tr + .6, "r", True, 42)
    cheer = t > tr
    fig(c, "him", 470, 1100, 1.12, t, arm="phone", arm2="cheer", k=eo(u(t, tr + .05, .35)), eyes="open" if not cheer else "happy", mouth="smile" if not cheer else "grin", brow="up", look=(.6, .4) if not cheer else (.3, -.4), hold=held_phone, talk=t0 < t < e(11))
    pill(c, "NEXT MORNING", 470, 180, t, t0 + .1, 46, rot=-3)
    burst(c, X, 420, t, tr, 14, 260, .5, seed=12); ring(c, X, 420, t, tr, 280, .5, GOLD)
S11 = Scene(e(10) + .3, bg11, dr11, [(e(10) + .25, (760, 520, 1.12, -1.8)), (w(11, 4), (1000, 500, 1.02, .6)), (e(11) + .3, (1060, 520, 1.08, -1.0))], into="whip", d=-1, depth=.6)

# ================================================================== 12. new things, done together, bond people (the study)
def bg12(c):
    c.clear(col("#121015")); c.drawRect(skia.Rect.MakeLTRB(-700, 880, 2700, 1700), F("#1C1820")); line(c, -700, 880, 2700, 880, S(G4, 5))
    for x in range(-400, 2400, 240): rr(c, x, 880, 220, 40, 10, F("#2A3A4A")); rr(c, x, 880, 220, 40, 10, S(G5, 3))
    rr(c, 1380, 760, 60, 120, 8, F(G3)); rr(c, 1380, 760, 60, 120, 8, S(IVORY, 4))
def dr12(c, t):
    t0, tn, tb = S12.t0, w(12, 0), w(12, 4)
    x = key(t, [(t0, 620.0), (e(12) + .3, 1120.0)], lambda q: q)
    st = t * 5
    for k, (dx, who, sd) in enumerate(((0, "f1", 3), (150, "f6", 6))):
        fig(c, who, x + dx, 880, 1.0, t, arm="up", legs="walk", step=st + k * math.pi, eyes="happy", mouth="grin", brow="up", look=(1, -.2), seed=sd, dim=.85)
    for yy in (880 - 212 + 20, 880 - 60):
        c.drawOval(skia.Rect.MakeLTRB(x + 50, yy - 18, x + 100, yy + 18), S(GOLD, 6))
    with at(c, x + 75, 880 - 1.0 * 500 - 70, 1, 4 * osc(t, 2)): rr(c, -150, -46, 300, 92, 46, F(IVORY)); rr(c, -150, -46, 300, 92, 46, S(G5, 4))
    # the citation card
    a = pop(t, tn - .05, .35)
    if a > .01:
        with at(c, 480, 380, a, -2):
            rr(c, -330, -150, 660, 300, 24, F(BG0)); rr(c, -330, -150, 660, 300, 24, S(IVORY, 5))
            text(c, "ARON ET AL., 2000", 0, -70, 44, GOLD); text(c, "a new task together", 0, -6, 38, IVORY, "bold"); text(c, "= a closer couple", 0, 46, 38, IVORY, "bold")
            text(c, "couples in a lab, not first dates", 0, 116, 34, G5, "bold")
    pill(c, "TIED TOGETHER", 1500, 250, t, tn + .4, 44, rot=3)
    burst(c, x + 75, 340, t, tb + .05, 14, 240, .5, seed=13)
S12 = Scene(e(11) + .3, bg12, dr12, [(e(11) + .25, (900, 540, 1.08, 1.6)), (w(12, 4), (960, 520, 1.0, -.6)), (e(12) + .3, (1000, 520, 1.06, .8))], into="zoom", depth=.5)

# ================================================================== 13. one long sit is an interview; two stops are a story
def bg13(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 960, 1700), F("#0C0A0E")); c.drawRect(skia.Rect.MakeLTRB(960, -500, 2700, 1700), F("#171219"))
    line(c, -700, 900, 2700, 900, S(G3, 5)); stars(c, 83, 80, 600)
def dr13(c, t):
    t0, ti, ts = S13.t0, w(13, 5), w(14, 4)
    # left: the interview table under one hard lamp
    line(c, 480, -400, 480, 160, S(G3, 4)); c.drawPath(path([(420, 220), (540, 220), (510, 160), (450, 160)]), F(G4)); spot(c, 480, 220, 900, 60, 380, .22, IVORY)
    fig(c, "him", 330, 900, .95, t, arm="hips", legs="sit", eyes="open", mouth="flat", brow="flat", look=(1, 0), dim=1, talk=False)
    fig(c, "her", 630, 900, .95, t, arm="fold", legs="sit", eyes="open", mouth="flat", brow="flat", look=(-1, 0))
    table(c, 480, 660, 340)
    pill(c, "INTERVIEW", 480, 180, t, ti, 50, rot=-3)
    cross(c, 480, 560, 220, t, ti + .4, 22)
    # right: the route, pin to pin, the two of us walking it
    k = eo(u(t, w(14, 0), 1.0))
    for i in range(14):
        q = i / 13
        if q <= k: c.drawCircle(lerp(1180, 1720, q), 760 - 240 * math.sin(math.pi * q) * .6, 8, F(GOLD))
    pin(c, 1180, 760, pop(t, w(14, 0), .3), "1"); pin(c, 1720, 760, pop(t, w(14, 1) + .2, .3), "2")
    wx = lerp(1180, 1720, k)
    if k > .02:
        fig(c, "him", wx - 40, 900, .8, t, arm="down", legs="walk", step=t * 6, eyes="happy", mouth="grin", brow="up", look=(1, -.1))
        fig(c, "her", wx + 60, 900, .8, t, arm="down", legs="walk", step=t * 6 + 1.3, eyes="happy", mouth="grin", brow="up", look=(-.4, -.1))
    pill(c, "STORY", 1440, 240, t, ts, 64, hot=True, rot=3)
    line(c, 960, -500, 960, 1700, S(IVORY, 5))
S13 = Scene(e(12) + .35, bg13, dr13, [(e(12) + .3, (700, 540, 1.1, -1.6)), (w(13, 5), (760, 520, 1.04, .6)), (w(14, 0), (1100, 520, 1.04, -.6)), (e(14) + .3, (1160, 520, 1.1, .8))], into="lens", depth=.4)

# ================================================================== 14. the end card (the same in every film)
S14 = follow_scene(e(14) + .4, w(15, 1), w(15, 4), w(15, 8), e(15), DUR)

SC = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14]
# how much of the night she'll remember: it falls with every course and climbs with every stop
HUD = [(w(0, 7), 50), (w(2, 0), 40), (w(2, 2), 30), (w(2, 4), 20), (w(3, 5), 6), (w(4, 2), 20), (w(5, 3), 34), (w(6, 1), 48), (w(7, 2), 60), (w(8, 1), 72), (w(9, 3), 84), (w(10, 4), 94), (w(11, 4), 100)]
def hud(c, t): meter(c, t, "SHE'LL REMEMBER IT", HUD, S14.t0 - .1)

MB = []

# ================================================================== the cover, drawn upright (1080x1920) under the title
def cover_art(c):
    t = 2.0; c.save(); c.translate(540, 1100); c.translate(-1000, -560); bg4(c); c.restore()
    pin(c, 700, 900, 1.4, "1"); pin(c, 900, 700, 1.4, "2")
    fig(c, "him", 400, 1880, 1.75, t, arm="point", arm2=((-84, 158), (200, -60), 1, 1), k=1, eyes="smug", mouth="grin", brow="cocky", look=(1, -.4))

MOVIE = Movie(SC, PAGES, DUR, hud, MB); render_frame = MOVIE.frame
def frame(t): return MOVIE.frame(t, ui=SHOW_TEXT)

if __name__ == "__main__": L.stills(MOVIE, sys.argv[1:], HERE)        # python film.py 0.5 2 4 ... -> still.png
