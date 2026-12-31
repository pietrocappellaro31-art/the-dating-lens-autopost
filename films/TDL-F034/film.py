"""Law 33: Small things, often. LENS standard (founder, 2026-12-30), built from films/TDL-F032.

11 short scenes, first person, 16:9. w(i, k) is the second word k of line i starts, e(i) the second line i ends.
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
def giftbox(c, x, y, s=1.0, lid=0.0, squash=0.0):
    """the grand gesture: a gift bigger than me. (x, y) is the middle of its floor"""
    with at(c, x, y, s):
        c.scale(1 + .12 * squash, 1 - .12 * squash)
        rr(c, -220, -320, 440, 320, 18, F("#7E1730")); rr(c, -220, -320, 440, 320, 18, S(IVORY, 5))
        c.drawRect(skia.Rect.MakeLTRB(-34, -320, 34, 0), F(GOLD)); line(c, -34, -320, -34, 0, S(GOLDHI, 3));
        for q in (-1, 1): c.drawCircle(q * 150, -14, 22, F(G1)); c.drawCircle(q * 150, -14, 22, S(G4, 4))
        with at(c, 0, -320 - 150 * lid, 1, -18 * lid):
            rr(c, -240, -70, 480, 76, 14, F("#93203D")); rr(c, -240, -70, 480, 76, 14, S(IVORY, 5)); c.drawRect(skia.Rect.MakeLTRB(-38, -70, 38, 6), F(GOLD))
            for q in (-1, 1): p = skia.Path(); p.moveTo(0, -70); p.cubicTo(q * 60, -190, q * 170, -150, q * 120, -90); p.cubicTo(q * 90, -60, q * 30, -66, 0, -70); c.drawPath(p, F(GOLD)); c.drawPath(p, S(GOLDHI, 4))
            c.drawCircle(0, -74, 24, F(GOLDHI))
def tiny_gift(c, x, y, s=1.0):
    with at(c, x, y, s): rr(c, -22, -20, 44, 36, 5, F("#7E1730")); rr(c, -22, -20, 44, 36, 5, S(IVORY, 3)); c.drawRect(skia.Rect.MakeLTRB(-5, -20, 5, 16), F(GOLD)); c.drawCircle(-8, -24, 8, S(GOLD, 4)); c.drawCircle(8, -24, 8, S(GOLD, 4))
def rose(c, x, y, s=1.0, rot=0.0):
    with at(c, x, y, s, rot):
        for q in (-1, 1): c.drawPath(path([(0, 10), (q * 34, 20), (q * 18, 34)]), F(G3))
        c.drawCircle(0, 0, 24, F(WINE)); c.drawCircle(0, 0, 24, S("#C2405A", 3)); p = skia.Path(); p.moveTo(-12, 2); p.cubicTo(-12, -14, 12, -14, 10, 2); p.cubicTo(8, 12, -6, 10, -4, 0); c.drawPath(p, S("#E4788A", 3))
def cup(c, x, y, s=1.0, steam=0.0, t=0.0):
    """her coffee: a paper cup, sleeve, lid; steam rises in curls"""
    with at(c, x, y, s):
        c.drawPath(path([(-44, -110), (44, -110), (34, 0), (-34, 0)]), F(IVORY)); c.drawPath(path([(-44, -110), (44, -110), (34, 0), (-34, 0)]), S(G4, 4))
        c.drawPath(path([(-41, -78), (41, -78), (37, -34), (-37, -34)]), F(GOLD)); rr(c, -52, -132, 104, 26, 10, F(G5)); rr(c, -52, -132, 104, 26, 10, S(IVORY, 3))
        for k in range(3):
            if steam <= 0: break
            a = (t * .8 + k / 3) % 1; p = skia.Path(); x0 = -22 + k * 22; p.moveTo(x0, -140); p.cubicTo(x0 - 18, -170 - 40 * a, x0 + 18, -190 - 40 * a, x0, -220 - 50 * a); c.drawPath(p, S(IVORY, 5, steam * (1 - a)))
def plane(c, x, y, t):
    with at(c, x, y, 1, 3 * osc(t, .8)):
        c.drawPath(path([(-90, 0), (60, -16), (100, 0), (60, 16)]), F(G4)); c.drawPath(path([(-90, 0), (60, -16), (100, 0), (60, 16)]), S(IVORY, 3))
        c.drawPath(path([(-10, -6), (30, -6), (0, -60), (-24, -60)]), F(G3)); c.drawPath(path([(-80, -2), (-60, -2), (-84, -40), (-96, -40)]), F(G3))
        line(c, 104, -26 + 52 * abs(osc(t, 14)), 104, 26 - 52 * abs(osc(t, 14)), S(G5, 4))
def banner_cloth(c, x, y, wd, ht, t, rot=0.0, drape=0.0):
    with at(c, x, y, 1, rot):
        sag = 26 * drape; p = skia.Path(); p.moveTo(-wd / 2, -ht / 2); p.quadTo(0, -ht / 2 + 8 * osc(t, 3), wd / 2, -ht / 2)
        p.lineTo(wd / 2 - 40 * drape, ht / 2 + 30 * drape); p.quadTo(0, ht / 2 + sag + 6 * osc(t, 2.6), -wd / 2 + 40 * drape, ht / 2 + 30 * drape); p.close()
        c.drawPath(p, F(IVORY)); c.drawPath(p, S(G4, 4)); text(c, "BE MINE FOREVER", -28, 15, 42, WINE, track=2)
        c.save(); c.translate(wd / 2 - 36, -2); c.scale(.7, .7); c.drawPath(L.heart(), F(WINE)); c.restore()
def instrument(kind):
    def hold(c, q, x, y):
        if q < 0: return
        if kind == "tuba":
            with at(c, x - 30, y - 40, 1): rr(c, -24, -40, 48, 150, 20, F(GOLD)); c.drawCircle(40, -96, 62, F(GOLD)); c.drawCircle(40, -96, 40, F("#8A5B17")); c.drawCircle(40, -96, 62, S(GOLDHI, 4))
        elif kind == "drum":
            with at(c, x - 70, y + 30, 1): c.drawOval(skia.Rect.MakeLTRB(-80, -30, 80, 10), F(IVORY)); rr(c, -80, -12, 160, 100, 10, F(WINE)); rr(c, -80, -12, 160, 100, 10, S(GOLD, 4)); [line(c, -80 + k * 40, -10, -60 + k * 40, 86, S(GOLD, 3)) for k in range(4)]
        else:
            with at(c, x, y, 1, -20): rr(c, -10, -10, 130, 20, 8, F(GOLD)); c.drawPath(path([(110, -26), (150, -46), (150, 46), (110, 26)]), F(GOLDHI))
    return hold
def note(c, x, y, s=1.0, a=1.0):
    p = F(GOLD, a)
    with at(c, x, y, s): c.drawOval(skia.Rect.MakeLTRB(-16, -8, 10, 12), p); c.drawRect(skia.Rect.MakeLTRB(5, -58, 11, 4), p); c.drawPath(path([(5, -58), (34, -44), (34, -30), (11, -40)]), p)
def chat2(c, rows, x, y, t, t0, side="r", hot=False, size=40, typed=False):
    """a message of several rows; x is the edge it hangs from"""
    k = pop(t, t0, .28)
    if k <= .01: return
    wd = max(tw(r, size, "bold") for r in rows) + size * 1.3; h = size * 1.3 * len(rows) + size * .6; n = int((t - t0) * 34) if typed else 999
    with at(c, x, y, k):
        x0 = 0 if side == "l" else -wd
        rr(c, x0, -h / 2, wd, h, size * .5, F(WINE if hot else IVORY if side == "r" else G2))
        if hot: rr(c, x0, -h / 2, wd, h, size * .5, S(GOLD, 4))
        for i, r in enumerate(rows): text(c, r[:max(0, n)], x0 + size * .65, -h / 2 + size * (1.18 + 1.3 * i), size, "#15111A" if side == "r" and not hot else IVORY, "bold", "l"); n -= len(r)
def sofa(c, x, y, wd=760):
    rr(c, x - wd / 2, y - 230, wd, 200, 60, F(G2)); rr(c, x - wd / 2, y - 230, wd, 200, 60, S(G5, 5))
    rr(c, x - wd / 2 - 20, y - 60, wd + 40, 150, 40, F(G1)); rr(c, x - wd / 2 - 20, y - 60, wd + 40, 150, 40, S(G5, 5))
    for q in (-1, 1): rr(c, x + q * (wd / 2 + 10) - 55, y - 140, 110, 230, 46, F(G2)); rr(c, x + q * (wd / 2 + 10) - 55, y - 140, 110, 230, 46, S(G5, 5))
def table(c, x, y, wd=420):
    c.drawPath(path([(x - wd / 2, y), (x + wd / 2, y), (x + wd / 2 + 26, y + 150), (x - wd / 2 - 26, y + 150)]), F("#E7DED0")); c.drawPath(path([(x - wd / 2, y), (x + wd / 2, y), (x + wd / 2 + 26, y + 150), (x - wd / 2 - 26, y + 150)]), S(G5, 4))
    rr(c, x - wd / 2 - 10, y - 12, wd + 20, 24, 10, F(IVORY)); rr(c, x - wd / 2 - 10, y - 12, wd + 20, 24, 10, S(G5, 4))
def calpage(c, x, y, s, day, ring_k=0.0):
    with at(c, x, y, s):
        rr(c, -110, -120, 220, 240, 18, F(IVORY)); rr(c, -110, -120, 220, 70, 18, F(WINE)); c.drawRect(skia.Rect.MakeLTRB(-110, -70, 110, -50), F(WINE)); rr(c, -110, -120, 220, 240, 18, S(G5, 4))
        text(c, day, 0, 66, 92, INK)
        if ring_k > 0: p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(-96, -30, 96, 110), -100, 350 * ring_k); c.drawPath(p, S(GOLD, 12))
def thought(c, x, y, a, wd=300, ht=240):
    with at(c, x, y, a):
        p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(-wd / 2, -ht / 2, wd / 2, ht / 2), ht / 2.2, ht / 2.2); c.drawPath(p, F(BG0)); c.drawPath(p, S(IVORY, 5))
        c.drawCircle(-wd * .3, ht / 2 + 34, 20, S(IVORY, 5)); c.drawCircle(-wd * .4, ht / 2 + 78, 11, S(IVORY, 4))
def clap(c, x, y, s, t, t0):
    k = pop(t, t0, .3)
    if k <= .01: return
    sh = 10 * osc(t, 7)
    with at(c, x, y, s * k, -10):
        for q in (-1, 1):
            with at(c, q * (30 + abs(sh)), 0, 1, -q * 16):
                rr(c, -26, -50, 52, 92, 24, F(GOLD)); [rr(c, -24 + k * 13, -92 + abs(k - 1.5) * 8, 11, 52, 6, F(GOLD)) for k in range(4)]
                c.drawPath(path([(q * 22, 0), (q * 50, -30), (q * 40, 20)]), F(GOLD))
        for q in (-1, 1):
            for i in range(3): a = math.radians(-90 + q * (35 + 22 * i)); line(c, 110 * math.cos(a), -40 + 110 * math.sin(a), 150 * math.cos(a), -40 + 150 * math.sin(a), S(IVORY, 6))
def lamp(c, x, y, h=320, glow=.3):
    c.drawRect(skia.Rect.MakeLTRB(x - 7, y - h, x + 7, y), F(G3)); c.drawPath(path([(x - 80, y - h), (x + 80, y - h), (x + 52, y - h - 120), (x - 52, y - h - 120)]), F(G5)); c.drawCircle(x, y - h, 360, radial(x, y - h, 360, IVORY, glow))

# ================================================================== 1. the giant gesture won't fit through her door
T_GI = w(1, 4)                                                         # "giant"
def bg1(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 1000), "#17131A", "#0B090C")); stars(c, 33, 110, 360)
    skyline(c, 34, 880, 120, 420, "#110E13"); c.drawRect(skia.Rect.MakeLTRB(-700, 880, 2700, 1700), F("#0E0C10")); line(c, -700, 880, 2700, 880, S(G4, 6))
    c.drawRect(skia.Rect.MakeLTRB(1180, -100, 2700, 880), F("#1E1921")); c.drawRect(skia.Rect.MakeLTRB(1180, -100, 2700, 880), S(G3, 4)); bricks(c, 1180, 2700, -100, 880, .5)
    rr(c, 1250, 860, 400, 30, 6, F(G3)); text(c, "No. 7", 1450, 372, 36, G5)
    rr(c, 1346, 116, 208, 208, 8, F("#6B4A2E")); rr(c, 1346, 116, 208, 208, 8, S(G5, 5)); c.drawCircle(1450, 220, 260, radial(1450, 220, 260, "#F1C98A", .22))
def box_x(t): return key(t, [(0, 520.0), (w(1, 2), 860.0), (T_GI - .05, 1010.0), (T_GI + .25, 990.0)], lambda x: io(x))
def dr1(c, t):
    spot(c, 900, -300, 1000, 80, 460, .12)
    # her, at the upstairs window, looking down at the noise
    c.save(); c.clipRect(skia.Rect.MakeLTRB(1350, 120, 1550, 320)); c.drawRect(skia.Rect.MakeLTRB(1346, 116, 1554, 324), F("#8A6A44"))
    hit = t > T_GI + .05
    fig(c, "her", 1450, 560, .66, t, arm="down", eyes="wide" if hit else "open", mouth="o" if hit else "smile", brow="up", look=(-1, .8) if hit else (-.4, .2)); c.restore()
    line(c, 1346, 222, 1554, 222, S(G5, 4, .5))
    sh = 10 * math.exp(-5 * max(0, t - T_GI)) * math.sin(40 * max(0, t - T_GI)) if t > T_GI else 0      # the door frame takes the hit
    with at(c, sh, 0): rr(c, 1300, 400, 300, 480, 8, F("#E9D9BC")); c.drawCircle(1450, 640, 380, radial(1450, 640, 380, "#F1C98A", .18)); rr(c, 1300, 400, 300, 480, 8, S(IVORY, 6)); c.drawCircle(1560, 650, 12, F(G4))
    bx = box_x(t); grow = back(u(t, T_GI - .1, .4)) if t > T_GI - .1 else 0
    sq = math.exp(-6 * max(0, t - T_GI)) * math.sin(22 * max(0, t - T_GI)) if t > T_GI else 0
    giftbox(c, bx, 880, .95 + .35 * grow, 0, sq)
    pushing = t < T_GI
    fx = bx - 230 * (.95 + .35 * grow) - 70 - (60 * eo(u(t, T_GI, .3)) if not pushing else 0)
    fig(c, "him", fx, 880, 1.12, t, arm=((60, 0), (100, -20), 1, 1) if pushing else "shrug", legs="walk" if pushing else "stand", step=t * 7, rot=14 if pushing else -6, eyes="closed" if pushing else "wide", mouth="grin" if pushing else "o", brow="flat" if pushing else "up", look=(1, 0), headrot=-6)
    if pushing:
        for i in range(3):
            a = (t * 2.2 + i / 3) % 1; c.drawCircle(fx - 40 - 30 * i, 880 - 520 - 60 * a + 200 * a * a, 9 * (1 - a), F(IVORY, .8 * (1 - a)))
    # hearts as he thinks of her
    for i in range(5):
        q = u(t, w(0, 5) + i * .14, 1.3)
        if 0 < q < 1:
            with at(c, fx + 40 + 60 * math.sin(i * 2 + 4 * q), 880 - 560 - 260 * q, .6 + .15 * (i % 2), 0, 1 - q * q): c.drawPath(L.heart(), F(GOLD))
    ring(c, 1300, 600, t, T_GI + .02, 300); burst(c, 1300, 560, t, T_GI + .02, 20, 420, .6, seed=3)
    pill(c, "GIANT GESTURE", 640, 250, t, T_GI + .05, 50, hot=True, rot=-4)
    pill(c, "DOESN'T FIT", 1450, 560, t, T_GI + .35, 42, rot=3)
S1 = Scene(0, bg1, dr1, [(0, (760, 560, 1.12, -1.6)), (w(1, 2), (900, 540, 1.04, .6)), (T_GI, (1040, 520, .96, 1.8)), (e(1) + .3, (1080, 520, 1.0, -.6))], depth=.45, fg=lambda c, t: near_leaves(c, -40, 1200, 1.0, t))

# ================================================================== 2. a band, a banner, ninety-nine roses. on date two.
T_TWO = w(3, 2)
ROSES = [(1360 + np.random.default_rng(200 + i).uniform(-260, 260), 880 - np.random.default_rng(300 + i).uniform(0, 1) ** 1.6 * 300, np.random.default_rng(400 + i).uniform(-40, 40)) for i in range(46)]
ROSES.sort(key=lambda r: -r[1])
def bg2(c):
    wall(c, "#1A161C", BG0, 880); bricks(c, y1=880, a=.5)
    rr(c, 1260, 260, 300, 620, 8, F("#E9D9BC")); c.drawCircle(1410, 560, 520, radial(1410, 560, 520, "#F1C98A", .22)); rr(c, 1260, 260, 300, 620, 8, S(IVORY, 6))
    c.drawPath(path([(1560, 260), (1680, 300), (1680, 860), (1560, 880)]), F("#3A2A30")); c.drawPath(path([(1560, 260), (1680, 300), (1680, 860), (1560, 880)]), S(G5, 5))
    text(c, "No. 7", 1410, 230, 40, G5); rr(c, 1210, 860, 400, 30, 6, F(G3))
def plane_x(t): return -200 + 1280 * eo(u(t, w(2, 3) - .35, 1.3)) + 160 * u(t, w(2, 3) + .95, 2.5)
def dr2(c, t):
    t0 = S2.t0; tb, tn, tr = w(2, 1), w(2, 3), w(2, 4)
    two = t > T_TWO
    # her, in the doorway, polite and a little trapped
    fig(c, "her", 1410, 880, 1.08, t, arm="down" if t < tb else ((-30, 70), (30, 70), 1, -1), eyes="open" if t < tb else "wide" if not two else "open", mouth="smile" if t < tb else "o" if not two else "flat", brow="up", look=(-1, -.1), headrot=-4)
    # the roses pile up at her feet
    n = int(key(t, [(tr - .1, 0.0), (e(2), 46.0)], lambda x: x))
    for i, (x, y, r) in enumerate(ROSES[:n]): rose(c, x, y, 1.1, r)
    # the band
    for k, (x, kind, sd) in enumerate(((150, "tuba", 1), (360, "drum", 2), (560, "trumpet", 4))):
        q = pop(t, tb + k * .08)
        if q > .01:
            with at(c, x, 880, 1, 0, min(1, q)):
                fig(c, ["f1", "f3", "f5"][k], 0, 0, 1.02 * q, t, arm=((40, 60), (70, 0), 1, 1), eyes="closed" if not two else "wide", mouth="o" if not two else "flat", brow="up", look=(1, -.2), seed=sd, dim=.85, hold=instrument(kind), headrot=8 * osc(t, 2.2, k) * (not two))
        if q > .5 and not two:
            for i in range(3):
                a = ((t - tb) * 1.1 + i / 3 + k * .2) % 1; note(c, x + 80 + 50 * math.sin(i * 3 + 6 * a), 880 - 520 - 260 * a, .9, 1 - a * a)
    # me, on one knee in the middle of it all
    cov = eo(u(t, T_TWO + .02, .35))
    fig(c, "him", 930, 880, 1.1, t, arm="up", arm2=((-90, 158), (90, 158), 1, -1), k=cov, legs="sit", eyes="happy", mouth="grin", brow="up", look=(.8, -.4), talk=False, headrot=4 * osc(t, 2))
    # the plane and its banner: at "two" the rope gives and it lands on me
    px = plane_x(t)
    if t > tn - .3:
        plane(c, px, 230 + 14 * osc(t, .7), t)
        bx0, by0 = px - 400, 270 + 10 * osc(t, 1.1)
        if cov <= 0: line(c, px - 90, 230, bx0 + 230, by0, S(G5, 3)); banner_cloth(c, bx0, by0, 540, 110, t)
        else:
            fx, fy = lerp(bx0, 930, cov), lerp(by0, 880 - 390, cov); banner_cloth(c, fx, fy, 540, 110 + 210 * cov, t, -6 * cov, cov)
            if t > T_TWO + .7: wv = pop(t, T_TWO + .7); c.drawCircle(1150, 700 - 24 * abs(osc(t, 2.5)) * wv, 24 * wv, F(WINED)); c.drawCircle(1150, 700 - 24 * abs(osc(t, 2.5)) * wv, 24 * wv, S(GOLD, 4))
    counter(c, "ROSES", str(int(key(t, [(tr - .1, 0.0), (e(2), 99.0)], lambda x: x))), 1750, 470, t, tr - .05, 110, bump=tr + int((t - tr) * 6) / 6 if t > tr else None)
    pill(c, "A BAND", 360, 210, t, tb, 46, rot=-3, out=w(3, 0)); pill(c, "DATE 2", 560, 210, t, w(3, 1), 60, hot=True, rot=4)
    bubble(c, "we've met twice.", 1440, 300, t, T_TWO + .15, 42, tail=60, cps=30)
    burst(c, 930, 560, t, T_TWO + .3, 16, 320, .5, IVORY, 9)
S2 = Scene(e(1) + .3, bg2, dr2, [(e(1) + .25, (760, 540, 1.08, 1.6)), (w(2, 3), (900, 500, 1.0, -.8)), (w(2, 5), (1080, 540, 1.02, .8)), (T_TWO, (1000, 560, 1.04, -1.4)), (e(3) + .3, (1000, 570, 1.08, 1.0))], into="whip", depth=.55)

# ================================================================== 3. small things. often.
DAY = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
TX = [700 + i * 170 for i in range(7)]
def bg3(c):
    wall(c, "#18141B", BG0, 900); spot(c, 1180, -300, 900, 120, 900, .14)
    line(c, 610, 380, 1810, 380, S(G3, 4))
def icon(c, k, x, y, s, t):
    with at(c, x, y, s):
        g = S(GOLD, 9)
        if k == 0: cup(c, 0, 50, .7)
        elif k == 1: rr(c, -46, -36, 92, 62, 18, g); c.drawPath(path([(-18, 26), (-24, 50), (8, 26)], False), g)
        elif k == 2: c.drawPath(L.heart(1.2), F(GOLD))
        elif k == 3: note(c, 0, 20, 1.3)
        elif k == 4: c.drawArc(skia.Rect.MakeLTRB(-56, -50, 56, 50), 180, 180, True, F(GOLD)); line(c, 0, 0, 0, 52, S(GOLD, 8)); c.drawArc(skia.Rect.MakeLTRB(-16, 36, 0, 64), 0, 180, False, S(GOLD, 8))
        elif k == 5: tiny_gift(c, 0, 10, 1.6)
        else: c.drawCircle(0, 0, 30, F(GOLD)); [line(c, 44 * math.cos(i * math.pi / 4), 44 * math.sin(i * math.pi / 4), 60 * math.cos(i * math.pi / 4), 60 * math.sin(i * math.pi / 4), S(GOLD, 8)) for i in range(8)]
def dr3(c, t):
    t0, ts, to = S3.t0, w(4, 2), w(4, 4)
    for i, x in enumerate(TX):
        text(c, DAY[i], x, 360, 34, G5, track=3)
        rr(c, x - 70, 430, 140, 180, 22, F(BG0)); rr(c, x - 70, 430, 140, 180, 22, S(G3 if t < ts + (0 if i == 0 else to - ts + i * .12) else GOLD, 5))
        tk = ts if i == 0 else to + i * .12
        q = pop(t, tk, .3)
        if q > .01: icon(c, i, x, 520 + 4 * osc(t, .7, i), .9 * q, t); burst(c, x, 520, t, tk, 10, 130, .4, seed=50 + i)
    def hold(c, q, x, y):
        if q > 0: tiny_gift(c, x + 10, y - 26, 1.1)
    up_ = eo(u(t, ts - .3, .35))
    fig(c, "him", 330, 1120, 1.18, t, arm="hips", arm2=((-46, 128), (110, -150), 1, 1), k=up_, eyes="smug" if t < to else "happy", mouth="smirk" if t < to else "grin", brow="cocky", look=(.6, -.7), hold=hold, talk=t0 < t < e(4))
    hx, hy = 330 + 1.18 * 120, 1120 - 1.18 * (372 + 150) - 30
    if up_ > .5: lens(c, hx + 6, hy, 64, 45 + 6 * osc(t, .8), .12, eo(u(t, ts, .3)))
    pill(c, "TINY. ON PURPOSE.", 470, 230, t, ts + .15, 40, rot=-3)
    n = 0 if t < ts else 1 + sum(1 for i in range(1, 7) if t > to + i * .12)
    counter(c, "SMALL THINGS", str(n), 1210, 690, t, ts + .1, 110, bump=to + (n - 1) * .12 if n > 1 else ts)
S3 = Scene(e(3) + .35, bg3, dr3, [(e(3) + .3, (760, 520, 1.14, 1.8)), (w(4, 2), (860, 520, 1.04, -.6)), (w(4, 4), (1100, 500, .98, .8)), (e(4) + .3, (1180, 500, 1.06, -1.2))], into="lens", fg=lambda c, t: near_leaves(c, 1990, 1220, .9, t, 1))

# ================================================================== 4. her coffee: oat flat white, extra hot. right?
def bg4(c):
    wall(c, "#1E181C", BG0, 1000)
    rr(c, 240, 110, 640, 300, 16, F("#121013")); rr(c, 240, 110, 640, 300, 16, S(G4, 5)); text(c, "COFFEE", 560, 180, 46, G5, track=8)
    for k in range(4): line(c, 300, 240 + k * 44, 640 - (k * 53) % 140, 240 + k * 44, S(G3, 8)); line(c, 740, 240 + k * 44, 820, 240 + k * 44, S(G3, 8))
    for x in (1200, 1560): line(c, x, -400, x, 120, S(G3, 4)); c.drawPath(path([(x - 70, 190), (x + 70, 190), (x + 26, 120), (x - 26, 120)]), F(G4)); spot(c, x, 190, 900, 60, 280, .2, "#F1C98A")
    # the espresso machine on the back counter
    rr(c, 1460, 430, 300, 230, 20, F(G3)); rr(c, 1460, 430, 300, 230, 20, S(IVORY, 4)); c.drawCircle(1530, 500, 26, F(G5)); c.drawCircle(1610, 500, 26, F(G5)); rr(c, 1500, 600, 70, 26, 6, F(G1)); rr(c, 1640, 600, 70, 26, 6, F(G1))
def dr4(c, t):
    t0, tc, tr = S4.t0, w(5, 3), w(6, 5)
    # the barista, behind the counter
    fig(c, "f3", 1200, 900, 1.0, t, arm=((-60, 60), (60, 60), 1, -1), eyes="open" if t < tr else "happy", mouth="smile", brow="up", look=(-.8, .1), seed=2, dim=.8, flip=True)
    rr(c, 160, 660, 1600, 70, 14, F("#E7DED0")); rr(c, 160, 660, 1600, 70, 14, S(G5, 4)); c.drawRect(skia.Rect.MakeLTRB(190, 730, 1730, 1200), F("#1A161C")); line(c, 190, 730, 190, 1200, S(G3, 4)); line(c, 1730, 730, 1730, 1200, S(G3, 4))
    for k in range(9): rr(c, 220 + k * 170, 780, 130, 70, 10, S(G2, 4))
    # her, next to me, surprised that I knew
    got = t > tr - .05
    fig(c, "her", 1020, 1060, 1.12, t, arm="down" if not got else ((-46, 100), (-10, 70), 1, -1), eyes="happy" if got else "open", mouth="grin" if got else "smile", brow="up", look=(-1, -.2), headrot=-5 + 5 * osc(t, 2.2) * got)
    hand = eo(u(t, w(6, 0) - .2, .4))
    def hold(c, q, x, y):
        if q > 0: cup(c, x + 6, y + 20, .55, 1.0, t)
    hp = pop(t, tc - .1)
    fig(c, "him", 560, 1060, 1.12, t, arm="hips", arm2=((-46, 128), (150 + 40 * hand, 0), 1, 1), k=min(1, hp) if t > tc - .1 else 0, eyes="smug" if t < tr else "happy", mouth="smirk" if t < tr else "grin", brow="cocky", look=(.9, -.2), hold=hold if t > tc - .1 else None, talk=w(5, 0) < t < e(5) or w(6, 0) < t < e(6))
    # remembering: a tap on the temple and a little gold spark
    if w(5, 1) - .1 < t < tc: burst(c, 560, 600, t, w(5, 1), 12, 160, .5, seed=21)
    bubble(c, "Oat flat white,\nextra hot. Right?", 560, 470, t, w(6, 0), 42, hot=True, tail=120, cps=24)
    for i in range(6):
        k_ = u(t, tr + .1 + i * .12, 1.1)
        if 0 < k_ < 1:
            with at(c, 1030 + (160 + 30 * (i % 3)) * (1 if i % 2 else -1), 480 - 260 * k_, .55 + .2 * (i % 2), 10 * math.sin(i), 1 - k_): c.drawPath(L.heart(), F(GOLD))
    pill(c, "SHE SAID IT ONCE", 1440, 230, t, w(5, 3), 44, hot=True, rot=-3)
S4 = Scene(e(4) + .3, bg4, dr4, [(e(4) + .25, (720, 560, 1.12, -1.6)), (w(5, 3), (800, 540, 1.04, .6)), (w(6, 0), (880, 520, 1.0, -.6)), (w(6, 5), (960, 520, 1.06, 1.2)), (e(6) + .3, (980, 540, 1.12, -.8))], into="zoom", fg=lambda c, t: near_leaves(c, -40, 1200, .9, t))

# ================================================================== 5. she mentions a big meeting on Friday
def bg5(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 900), "#2A1A24", "#0E0B10")); c.drawCircle(1500, 760, 600, radial(1500, 760, 600, "#B0603A", .22))
    for x, h in ((140, 520), (1760, 600), (360, 380)): c.drawRect(skia.Rect.MakeLTRB(x - 14, 900 - h, x + 14, 900), F("#0B090C")); c.drawCircle(x, 900 - h, 190, F("#0B090C")); c.drawCircle(x + 120, 900 - h + 70, 140, F("#0B090C"))
    c.drawRect(skia.Rect.MakeLTRB(-700, 900, 2700, 1700), F("#0C0A0D")); line(c, -700, 900, 2700, 900, S(G3, 5)); lamp(c, 1560, 900, 520, .3)
def bench(c, x, y, wd=640, floor=900):
    """y = top of the seat"""
    for q in (-1, 1): line(c, x + q * (wd / 2 - 40), y - 230, x + q * (wd / 2 - 40), floor, S(G2, 14))
    rr(c, x - wd / 2, y - 230, wd, 28, 8, F("#5A4636")); rr(c, x - wd / 2, y - 230, wd, 28, 8, S(G5, 3)); rr(c, x - wd / 2, y - 170, wd, 28, 8, F("#5A4636")); rr(c, x - wd / 2, y - 170, wd, 28, 8, S(G5, 3))
def bench_seat(c, x, y, wd=640): rr(c, x - wd / 2 - 10, y - 4, wd + 20, 34, 8, F("#6A5442")); rr(c, x - wd / 2 - 10, y - 4, wd + 20, 34, 8, S(G5, 4))
def dr5(c, t):
    t0, tm, tf = S5.t0, w(7, 4), w(7, 6)
    bench(c, 930, 900 - 212 * 1.12, 720)
    tk = t0 < t < e(7) + .1
    fig(c, "her", 760, 900, 1.12, t, arm="hips", arm2=((-46, 128), (120, -40 + 30 * osc(t, 1.6)), 1, 1), k=eo(u(t, t0 + .1, .3)), legs="sit", eyes="open" if t < tm else "happy", mouth=("o" if osc(t, 4.2) > 0 else "grin") if tk else "smile", brow="up", look=(1, -.2), headrot=5 * osc(t, 1.4))
    fig(c, "him", 1100, 900, 1.12, t, arm="hips", legs="sit", eyes="open" if t < tm else "happy", mouth="smile", brow="up", look=(-1, -.1), headrot=-4 + 5 * osc(t, 1.1), talk=False)
    bench_seat(c, 930, 900 - 212 * 1.12 + 10, 720)
    bubble(c, "friday's my big pitch.", 700, 280, t, w(7, 1), 42, tail=-30, cps=28)
    a = pop(t, tm - .1, .35)
    if a > .01:
        thought(c, 1280, 230, a, 300, 250); calpage(c, 1280, 230, .9 * a, "FRI", eo(u(t, tf, .45)))
    pill(c, "NOTED", 1560, 420, t, tf + .3, 44, hot=True, rot=4)
S5 = Scene(e(6) + .3, bg5, dr5, [(e(6) + .25, (860, 520, 1.1, 1.8)), (w(7, 4), (980, 480, 1.02, -.6)), (e(7) + .3, (1060, 470, 1.1, 1.2))], into="whip", d=-1, depth=.5)

# ================================================================== 6. Friday morning, one text: go get them. tell me how it goes.
def bg6(c):
    wall(c, "#1B1720", BG0, 900)
    rr(c, 1430, 140, 400, 760, 10, F("#2D2630")); rr(c, 1430, 140, 400, 760, 10, S(G4, 5)); rr(c, 1470, 190, 320, 120, 8, F("#0E0C10")); text(c, "PITCH", 1630, 250, 40, G5, track=5); text(c, "9:00", 1630, 296, 34, GOLD)
    c.drawCircle(1780, 560, 14, F(G5))
    rr(c, 80, 140, 420, 360, 14, F("#3A2A2A")); c.drawCircle(290, 500, 260, radial(290, 500, 260, "#F2B070", .55)); c.drawCircle(290, 470, 70, F("#F2B070")); rr(c, 80, 140, 420, 360, 14, S(G4, 7)); line(c, 290, 140, 290, 500, S(G4, 5))
def dr6(c, t):
    t0, tt, tg, tgo = S6.t0, w(8, 3), w(9, 0), w(9, 7)
    # me, in the kitchen, mug in one hand, phone in the other
    def mug(c, q, x, y):
        if q < 0: rr(c, x - 24, y - 30, 48, 56, 8, F(IVORY)); c.drawArc(skia.Rect.MakeLTRB(x - 44, y - 18, x - 16, y + 14), 90, 180, False, S(IVORY, 6))
        else: held_phone(c, q, x, y)
    fig(c, "him", 330, 1100, 1.12, t, arm="phone", eyes="happy" if t > tg else "smug", mouth="grin" if t > tg else "smirk", brow="cocky", look=(.6, .4), hold=mug, talk=w(8, 0) < t < e(8) or w(9, 0) < t < e(9))
    # the message, big
    X = 960; phone(c, X, 560, 500, 620)
    c.drawCircle(X - 150, 316, 26, F(IVORY)); c.drawCircle(X - 150, 308, 10, F(G2)); text(c, "her", X - 110, 328, 34, align="l"); line(c, X - 220, 360, X + 220, 360, S(G2, 4))
    chat2(c, ["go get them."], X + 220, 450, t, tg, "r", True, 42, typed=True)
    chat2(c, ["tell me how", "it goes."], X + 220, 600, t, w(9, 3), "r", True, 42, typed=True)
    a = u(t, tgo + .25, .3)
    if a > 0: text(c, "read 7:31", X + 216, 708, 26, G4, "bold", "r", a)
    # her at the meeting-room door, reading it, standing taller
    read = t > tgo - .1
    fig(c, "her", 1560, 1060, 1.12, t, arm="phone" if not read else "phone", arm2="cheer", k=eo(u(t, tgo + .1, .35)), eyes="open" if not read else "happy", mouth="flat" if t < tg else "smile" if not read else "grin", brow="flat" if t < tg else "up", look=(-.4, .7) if not read else (-.2, -.3), hold=held_phone, headrot=-4, rot=-3 * eo(u(t, tgo, .4)))
    if t > tg:
        hx, hy = 1560 + 20, 1060 - 1.12 * 420
        for k in range(2):
            q = ((t - tg) * 2.5 + k / 2) % 1
            if t < tg + 1.2: c.drawArc(skia.Rect.MakeLTRB(hx - 40 - 70 * q, hy - 40 - 70 * q, hx + 40 + 70 * q, hy + 40 + 70 * q), -60, 120, False, S(GOLD, 6, 1 - q))
    pill(c, "7:30 AM", 300, 130, t, w(8, 0), 44, rot=-3, out=w(9, 3)); pill(c, "ONE TEXT", X, 210, t, tt, 50, hot=True, rot=2)
    burst(c, 1560, 520, t, tgo + .1, 16, 300, .5, seed=31)
S6 = Scene(e(7) + .3, bg6, dr6, [(e(7) + .25, (700, 520, 1.12, -1.8)), (w(9, 0), (960, 520, 1.04, .6)), (w(9, 7), (1180, 520, 1.04, -.4)), (e(9) + .35, (1220, 530, 1.1, 1.2))], into="up", depth=.6, fg=lambda c, t: near_leaves(c, 1990, 1220, .9, t, 1))

# ================================================================== 7. that night, I ask: so? did they clap?
def bg7(c):
    wall(c, "#16121A", BG0, 920); rr(c, 1350, 110, 460, 440, 14, F("#0D0B10")); c.save(); c.clipRect(skia.Rect.MakeLTRB(1350, 110, 1810, 550)); stars(c, 71, 70, 550); c.drawCircle(1700, 230, 54, F(G5)); c.drawCircle(1680, 220, 54, F("#0D0B10")); c.restore()
    rr(c, 1350, 110, 460, 440, 14, S(G4, 7)); line(c, 1580, 110, 1580, 550, S(G4, 5)); lamp(c, 160, 920, 400, .26)
def dr7(c, t):
    t0, tq, tc = S7.t0, w(11, 0), w(11, 3)
    rep = tc + .35
    sofa(c, 540, 1010 - 212 * 1.18 + 60, 640)
    jit = 6 * osc(t, 25) if rep < t < rep + .6 else 0
    def ph(c, q, x, y):
        if q > 0: rr(c, x - 34 + jit, y - 48, 40, 66, 8, F(IVORY)); rr(c, x - 34 + jit, y - 48, 40, 66, 8, S("#15111A", 4))
    fig(c, "him", 540, 1010, 1.18, t, arm="phone", arm2="cheer", k=eo(u(t, rep + .5, .35)), legs="sit", eyes="open" if t < rep else "happy", mouth="smile" if t < rep else "grin", brow="up", look=(.6, .5) if t < rep else (.3, -.4), hold=ph, talk=w(10, 0) < t < e(10) or w(11, 0) < t < e(11))
    rr(c, 540 - 330, 1010 - 250 - 8, 660, 120, 44, F(G1)); rr(c, 540 - 330, 1010 - 250 - 8, 660, 120, 44, S(G5, 5))      # the seat cushion, over my lap
    X = 1230; phone(c, X, 520, 520, 720)
    c.drawCircle(X - 160, 226, 26, F(IVORY)); c.drawCircle(X - 160, 218, 10, F(G2)); text(c, "her", X - 120, 238, 34, align="l"); line(c, X - 230, 270, X + 230, 270, S(G2, 4))
    chat2(c, ["so? did they clap?"], X + 230, 360, t, tq, "r", True, 40, typed=True)
    chat2(c, ["THEY CLAPPED."], X - 230, 480, t, rep, "l", False, 46)
    chat2(c, ["call you in 5?"], X - 230, 600, t, rep + .5, "l", False, 42)
    clap(c, 1640, 640, 1.0, t, rep + .05); clap(c, 820, 330, .8, t, rep + .25)
    ring(c, X, 480, t, rep, 330, .5, GOLD)
    pill(c, "THAT NIGHT", 430, 170, t, w(10, 1), 48, hot=True, rot=-3)
S7 = Scene(e(9) + .35, bg7, dr7, [(e(9) + .3, (760, 520, 1.12, 1.8)), (w(11, 0), (1080, 500, 1.04, -.6)), (w(11, 3) + .3, (1160, 520, 1.0, .8)), (e(11) + .4, (1160, 520, 1.08, -1.2))], into="whip")

# ================================================================== 8. she tells her friend: he remembers everything
def bg8(c):
    wall(c, "#20181C", BG0, 900)
    for x in range(-600, 2600, 180): rr(c, x + 40, 380, 100, 520, 50, S(G1, 4, .8))
    bulbs(c, -400, 110, 2300, 110, 150, 24); spot(c, 960, -300, 960, 90, 600, .2, "#F1C98A"); plant(c, 1820, 900, 1.2)
def dr8(c, t):
    t0, th, tr = S8.t0, w(12, 4), w(12, 5)
    hit = t > tr + .1
    fig(c, "her", 700, 1070, 1.16, t, arm="hips", arm2=((-46, 128), (110, -60 + 20 * osc(t, 2)), 1, 1), k=eo(u(t, w(12, 3), .3)), legs="sit", eyes="happy", mouth="grin" if t > th else "smile", brow="up", look=(.9, -.3), headrot=6 * osc(t, 1.8))
    def croissant(c, q, x, y):
        if q > 0 and not hit:
            with at(c, x, y - 10, 1, 20): c.drawPath(path([(-40, 10), (-20, -18), (20, -18), (40, 10), (0, 0)]), F("#D9A35A")); c.drawPath(path([(-40, 10), (-20, -18), (20, -18), (40, 10), (0, 0)]), S(IVORY, 3))
    fig(c, "f4", 1220, 1070, 1.16, t, arm=((-46, 100), (-30, 40), 1, -1) if not hit else "head", legs="sit", eyes="open" if not hit else "wide", mouth="smile" if not hit else "o", brow="up", look=(-.9, -.3), seed=3, dim=.85, flip=True, hold=croissant, headrot=-4)
    if hit:                                                             # the croissant falls
        q = u(t, tr + .1, .5);
        with at(c, 1150 - 40 * q, 790 + 70 * q * q, 1, 200 * q): c.drawPath(path([(-40, 10), (-20, -18), (20, -18), (40, 10), (0, 0)]), F("#D9A35A"))
    table(c, 960, 860, 520); cup(c, 860, 848, .55, 1.0, t); cup(c, 1070, 848, .55, 1.0, t)
    bubble(c, "he remembers\nEVERYTHING.", 760, 440, t, th - .1, 46, tail=70, cps=30)
    for i in range(6):
        k_ = u(t, tr + .2 + i * .12, 1.1)
        if 0 < k_ < 1:
            with at(c, 700 + (160 + 30 * (i % 3)) * (1 if i % 2 else -1), 560 - 260 * k_, .55 + .2 * (i % 2), 10 * math.sin(i), 1 - k_): c.drawPath(L.heart(), F(GOLD))
    pill(c, "HER FRIEND", 1400, 300, t, w(12, 3), 46, rot=3); ring(c, 1220, 560, t, tr + .1, 240, .5, GOLD)
S8 = Scene(e(11) + .4, bg8, dr8, [(e(11) + .35, (1100, 560, 1.1, 2.0)), (w(12, 4), (960, 520, 1.0, -.6)), (w(12, 5), (900, 520, 1.06, .8)), (e(12) + .4, (940, 520, 1.14, -1.2))], into="zoom", fg=lambda c, t: near_crowd(c, (2010,), t, 1180))

# ================================================================== 9. a big gesture says: look at me
def bg9(c):
    c.clear(col("#0B090D")); c.drawRect(skia.Rect.MakeLTRB(-700, 880, 2700, 1700), F("#1A1418")); line(c, -700, 880, 2700, 880, S(G4, 6))
    for q in (-1, 1):
        x0 = 960 + q * 960; p = path([(x0, -400), (x0 - q * 380, -400), (x0 - q * 300, 300), (x0 - q * 360, 880), (x0, 880)]); c.drawPath(p, F("#5A1424")); c.drawPath(p, S(G4, 4))
        for k in range(4): line(c, x0 - q * (80 + 70 * k), -400, x0 - q * (70 + 66 * k), 880, S("#3A0C18", 8))
    rr(c, 400, -60, 1120, 70, 10, F("#5A1424"))
def dr9(c, t):
    t0, tl, tm = S9.t0, w(13, 4), w(13, 6)
    spot(c, 860, -300, 880, 90, 380, .2 + .1 * u(t, tl, .2), "#F1C98A")
    giftbox(c, 820, 880, .72)
    fig(c, "him", 820, 880 - 250, .92, t, arm="up", arm2=((-150, -40), (150, -40), -1, 1), k=.5 + .5 * osc(t, 1.4), eyes="smug", mouth="grin", brow="cocky", look=(.2, -.2), headrot=6 * osc(t, 1.1), talk=False)
    # the neon sign, pointing at me
    on = t > tl - .05; fl = 1 if not (tm + .1 < t < tm + .5) else (.3 if osc(t, 18) > 0 else 1)
    with at(c, 1420, 330, 1, -4):
        rr(c, -220, -80, 440, 140, 20, F("#120E14")); rr(c, -220, -80, 440, 140, 20, S(GOLD if on else G3, 6, fl))
        text(c, "LOOK AT ME", 0, 18, 64, GOLD if on else G3, a=fl)
        line(c, -230, 40, -400, 170, S(GOLD if on else G3, 12, fl)); c.drawPath(path([(-430, 196), (-372, 118), (-352, 186)]), F(GOLD if on else G3, fl))
        for k in range(10): c.drawCircle(-200 + k * 44, -100, 9, F(IVORY if on and (k + int(t * 8)) % 2 else G3, fl))
    if on: c.drawCircle(1420, 330, 420, radial(1420, 330, 420, GOLD, .12 * fl))
    # an empty theatre: one man in the audience, asleep
    fig(c, "f2", 1600, 1180, 1.0, t, arm="fold", legs="sit", eyes="closed", mouth="o", brow="flat", look=(-.4, 0), seed=7, dim=.7)
    if t > tm:
        for i in range(3): a = ((t - tm) * .9 + i / 3) % 1; text(c, "z", 1650 + 30 * i + 20 * a, 640 - 120 * a, 40 + 10 * i, G5, a=1 - a)
    cross(c, 1420, 330, 200, t, e(13) - .15, 26)
S9 = Scene(e(12) + .4, bg9, dr9, [(e(12) + .35, (900, 560, 1.08, -1.8)), (w(13, 4), (1080, 540, 1.0, .8)), (e(13) + .3, (1120, 540, 1.06, -1.0))], into="whip", d=-1, depth=.5)

# ================================================================== 10. small things say: I see you
def bg10(c):
    c.clear(col("#0A080C")); stars(c, 81, 200, 1500); c.drawCircle(1120, 460, 760, radial(1120, 460, 760, "#5A2A3A", .28))
def dr10(c, t):
    t0, ts = S10.t0, w(14, 4)
    X, Y = 1150, 470
    # everything small I did, orbiting her
    for i in range(4):
        q = pop(t, t0 + .15 + i * .18)
        if q <= .01: continue
        a = math.radians(-150 + i * 100 + 18 * (t - t0)); x, y = X + 400 * math.cos(a), Y + 300 * math.sin(a)
        with at(c, x, y, q):
            rr(c, -78, -78, 156, 156, 30, F(BG0)); rr(c, -78, -78, 156, 156, 30, S(GOLD if t > ts else IVORY, 5))
            if i == 0: cup(c, 0, 56, .75, 1.0, t)
            elif i == 1: calpage(c, 0, 0, .52, "FRI", 1)
            elif i == 2: g = S(GOLD, 8); rr(c, -46, -36, 92, 62, 18, g); c.drawPath(path([(-18, 26), (-24, 50), (8, 26)], False), g)
            else: clap(c, 0, 30, .6, t, -1)
    see = t > ts
    fig(c, "her", X, 1060, 1.25, t, arm="hips", arm2=((-46, 128), (-6, 70), 1, -1), k=eo(u(t, ts, .4)), eyes="happy" if see else "open", mouth="grin" if see else "smile", brow="up", look=(-.7, -.4), headrot=5 * osc(t, 2.2) * see)
    def hold(c, q, x, y):
        if q > 0: lens(c, x + 64, y - 64, 80, 45 + 4 * osc(t, .9), .14)
    fig(c, "him", 400, 1120, 1.18, t, arm="lens", eyes="happy", mouth="smile" if not see else "grin", brow="up", look=(1, -.6), hold=hold, talk=t0 < t < e(14))
    ring(c, X, 560, t, ts, 520, .6, GOLD); burst(c, X, 520, t, ts + .05, 22, 460, .7, seed=61)
    pill(c, "I SEE YOU", 470, 260, t, ts, 56, hot=True, rot=-3)
S10 = Scene(e(13) + .3, bg10, dr10, [(e(13) + .25, (900, 600, .94, -2.0)), (w(14, 4), (960, 540, 1.02, 1.2)), (e(14) + .3, (1040, 500, 1.14, -.6))], into="lens", depth=.3)

# ================================================================== 11. the end card (the same in every film)
S11 = follow_scene(e(14) + .4, w(15, 1), w(15, 4), w(15, 8), e(15), DUR)

SC = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11]
# how warm she feels: it falls with the roses and climbs with every small thing
HUD = [(w(0, 5), 50), (w(2, 1), 41), (w(2, 3), 32), (w(2, 5), 24), (T_TWO, 12), (w(6, 5), 38), (w(9, 7), 57), (w(11, 3) + .35, 74), (w(12, 5), 90), (w(14, 4), 100)]
def hud(c, t): meter(c, t, "HER WARMTH", HUD, S11.t0 - .1)

MB = [(T_GI, T_GI + .3)]                                               # real motion blur as the box slams the door

# ================================================================== the cover, drawn upright (1080x1920) under the title
def cover_art(c):
    t = 2.0; c.save(); c.translate(540, 1100); c.translate(-1000, -560); bg4(c); c.restore()
    fig(c, "him", 470, 1880, 1.75, t, arm="hips", arm2=((-46, 128), (190, 0), 1, 1), k=1, eyes="happy", mouth="grin", brow="cocky", look=(.6, -.3), hold=lambda c, q, x, y: cup(c, x + 6, y + 20, .55, 1.0, t) if q > 0 else None)
    giftbox(c, 860, 1500, .5); cross(c, 860, 1400, 150, 9, 0, 24)

MOVIE = Movie(SC, PAGES, DUR, hud, MB); render_frame = MOVIE.frame
def frame(t): return MOVIE.frame(t, ui=SHOW_TEXT)

if __name__ == "__main__": L.stills(MOVIE, sys.argv[1:], HERE)        # python film.py 0.5 2 4 ... -> still.png
