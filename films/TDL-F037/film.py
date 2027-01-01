"""Law 36: Agree and exaggerate. LENS standard (founder, 2026-12-30), built from films/TDL-F032.

14 short scenes, first person, 16:9. w(i, k) is the second word k of line i starts, e(i) the second line i ends.
Every camera key and cue comes from those, never from a fixed second. No study: none fits closely enough.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../engine")]
import numpy as np, cv2, skia
from lens import *
import lens as L

TM = L.timing(HERE); LN = TM["lines"]; w, e = L.clock(TM)
DUR = round(e(15) + 1.5, 2); PAGES = pages_from(TM); SHOW_TEXT = True
L.PUNCH[:] = L.key_times(TM, skip=(15,))
INK = "#2A2430"; PAPER = "#E7DED0"; BRASS = "#C9923A"

# ================================================================== props of this film
class head:
    """draw in the local frame of a fig's head (radius 50), following the same sway as fig() itself"""
    def __init__(s, c, x, y, sc, t, look=(0, 0), seed=0, rot=0.0, headrot=0.0, legs="stand", talk=False, flip=False, bob=1.0):
        lv = 1 if legs in ("stand", "sit") else .4; br = osc(t, .42, seed * 1.7) * bob
        s.r = rot + lv * (1.5 * osc(t, .31, seed * 2.1) + 1.6 * look[0]); s.sy = -372 + br * 2.5
        s.hr = headrot + 4.5 * look[0] + 2.4 * osc(t, .47, seed * 1.3)
        if talk and L.VOICE is not None: hb = float(L.VOICE[min(len(L.VOICE) - 1, int(t * 100))]); s.hr += 3.5 * hb * osc(t, .9)
        s.c, s.x, s.y, s.sc, s.flip = c, x, y, sc, flip
    def __enter__(s):
        c = s.c; c.save(); c.translate(s.x, s.y); c.rotate(s.r); c.scale(-s.sc if s.flip else s.sc, s.sc); c.translate(0, s.sy - 76); c.rotate(s.hr); return c
    def __exit__(s, *a): s.c.restore()

R_BIG, R_SMALL = 250, 62
def wheel(c, x, y, r, spin):
    c.drawCircle(x, y, r, S(IVORY, 16)); c.drawCircle(x, y, r, S(G2, 8))
    for k in range(12 if r > 100 else 6):
        a = spin + k * math.pi / (6 if r > 100 else 3); line(c, x, y, x + r * .95 * math.cos(a), y + r * .95 * math.sin(a), S(G5, 3))
    c.drawCircle(x, y, r * .12 + 6, F(GOLD)); c.drawCircle(x, y, r * .12 + 6, S(IVORY, 3))
def bike(c, x, y, s, spin, t=0.0, medals=0.0, flag=0.0, rot=0.0, bars=True):
    """a penny-farthing; (x, y) = where the big wheel touches the ground. Returns the hub (where my feet go)."""
    with at(c, x, y, s, rot):
        p = skia.Path(); p.moveTo(-20, -2 * R_BIG - 18); p.cubicTo(-200, -2 * R_BIG + 10, -330, -340, -350, -R_SMALL)
        c.drawPath(p, S(IVORY, 24)); c.drawPath(p, S(G3, 12))
        wheel(c, -350, -R_SMALL, R_SMALL, spin * R_BIG / R_SMALL); wheel(c, 0, -R_BIG, R_BIG, spin)
        line(c, 0, -R_BIG, 0, -2 * R_BIG - 30, S(IVORY, 18)); line(c, 0, -R_BIG, 0, -2 * R_BIG - 30, S(G3, 9))
        rr(c, -70, -2 * R_BIG - 44, 80, 26, 12, F("#3A2420")); rr(c, -70, -2 * R_BIG - 44, 80, 26, 12, S(IVORY, 4))     # saddle
        if bars: line(c, -10, -2 * R_BIG - 30, 70, -2 * R_BIG - 70, S(IVORY, 12)); c.drawCircle(70, -2 * R_BIG - 70, 12, F(G5))
        # the medals of two wars, and a tiny flag
        for i in range(3):
            k = cl(medals * 3 - i)
            if k > .01:
                mx, my = -150 - 70 * i, -2 * R_BIG + 20 + 60 * i * i * .5 + 30 * i
                with at(c, mx, my, 1.7 * back(k), 8 * osc(t, 1.4, i)):
                    c.drawPath(path([(-18, -46), (18, -46), (10, -10), (-10, -10)]), F(WINE)); c.drawCircle(0, 8, 22, F(GOLD)); c.drawCircle(0, 8, 22, S(GOLDHI, 3)); c.drawCircle(0, 8, 8, F(BRASS))
        if flag > .01:
            with at(c, -40, -2 * R_BIG - 44, back(flag), 4 * osc(t, 1.1)):
                line(c, 0, 0, 0, -130, S(G5, 5)); fp = skia.Path(); fp.moveTo(0, -130); fp.quadTo(40, -140 + 8 * osc(t, 3), 80, -120); fp.lineTo(80, -90); fp.quadTo(40, -100 + 8 * osc(t, 3, 1), 0, -90); fp.close(); c.drawPath(fp, F(GOLD))
    return x, y - R_BIG * s
def rider_fig(c, x, y, s, t, **k):
    """me on the bike: hips on the saddle, feet at the hub, hands on the bars"""
    fs = (R_BIG * s + 14) / 212; hx, hy = x - 14 * s, y - R_BIG * s
    k.setdefault("arm", ((30, 150), (74, 150), 1, -1))
    fig(c, "him", hx, hy, fs, t, legs="sit", **k); return hx, hy, fs
def helmet(c, k=1.0):
    """an old leather flying helmet with goggles, in a head's frame"""
    if k <= .01: return
    with at(c, 0, -60 * (1 - min(1, k)), 1):
        p = skia.Path(); p.moveTo(-58, 14); p.cubicTo(-64, -70, 64, -70, 58, 14); p.lineTo(52, 40); p.quadTo(40, 56, 34, 36); p.lineTo(34, 4); p.quadTo(0, -8, -34, 4); p.lineTo(-34, 36); p.quadTo(-40, 56, -52, 40); p.close()
        c.drawPath(p, F("#5A3A2A")); c.drawPath(p, S(IVORY, 4)); line(c, 0, -52, 0, -8, S("#3A2418", 4))
        rr(c, -60, -52, 120, 16, 8, F("#2A1A14"))
        for q in (-1, 1): c.drawCircle(q * 24, -44, 17, F("#CFE0E6", .55)); c.drawCircle(q * 24, -44, 17, S(GOLD, 6))
def monocle(c, k=1.0, look=(0, 0)):
    if k <= .01: return
    x, y = 19 + look[0] * 7, -2 + look[1] * 5
    with at(c, x, y, back(min(1, k))):
        c.drawCircle(0, 0, 19, F("#CFE0E6", .3)); c.drawCircle(0, 0, 19, S(GOLD, 5))
        p = skia.Path(); p.moveTo(14, 14); p.cubicTo(30, 50, 10, 80, 30, 110); c.drawPath(p, S(GOLD, 2.5))
def cafe_table(c, x, y, cup=True, t=0.0):
    """a small round cafe table; y = the top"""
    line(c, x, y, x, y + 210, S(G5, 10)); line(c, x - 70, y + 210, x + 70, y + 210, S(G5, 10))
    c.drawOval(skia.Rect.MakeLTRB(x - 150, y - 26, x + 150, y + 26), F(IVORY)); c.drawOval(skia.Rect.MakeLTRB(x - 150, y - 26, x + 150, y + 26), S(G5, 4))
    if cup:
        rr(c, x + 30, y - 66, 56, 60, 10, F(WINE)); rr(c, x + 30, y - 66, 56, 60, 10, S(IVORY, 3)); c.drawArc(skia.Rect.MakeLTRB(x + 76, y - 56, x + 106, y - 26), -90, 180, False, S(IVORY, 5))
        for q in (0, 1):
            sp = skia.Path(); x0 = x + 48 + 20 * q; sp.moveTo(x0, y - 76); sp.cubicTo(x0 - 14, y - 96, x0 + 14, y - 112, x0 + 4 * osc(t, 1, q), y - 136); c.drawPath(sp, S(IVORY, 3, .5))
def chair(c, x, y, flip=1):
    line(c, x - 60 * flip, y, x - 60 * flip, y - 300, S(G4, 8)); line(c, x - 60, y - 10, x + 60, y - 10, S(G4, 9)); line(c, x - 50, y, x - 60, y + 210, S(G4, 7)); line(c, x + 50, y, x + 60, y + 210, S(G4, 7))
def cafe(c, ground=900):
    """the street cafe: bricks, a big window with a striped awning, a lamp"""
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 900), "#1B1519", "#0C0A0D")); bricks(c, -700, 2700, -300, ground, .45)
    rr(c, 1080, 280, 760, 520, 12, F("#241C20")); c.drawCircle(1460, 560, 520, radial(1460, 560, 520, "#F1C98A", .18)); rr(c, 1080, 280, 760, 520, 12, S(IVORY, 6)); line(c, 1460, 280, 1460, 800, S(G4, 5))
    for k in range(10): c.drawPath(path([(1040 + 84 * k, 190), (1124 + 84 * k, 190), (1124 + 84 * k, 270), (1040 + 84 * k, 270)]), F(IVORY if k % 2 else G3))
    for k in range(10): c.drawArc(skia.Rect.MakeLTRB(1040 + 84 * k, 236, 1124 + 84 * k, 300), 0, 180, True, F(IVORY if k % 2 else G3))
    with at(c, 1460, 140, 1, 0): rr(c, -150, -42, 300, 84, 20, F("#120E14")); rr(c, -150, -42, 300, 84, 20, S(GOLD, 4)); text(c, "CAFE", 0, 18, 52, GOLD, track=8)
    c.drawRect(skia.Rect.MakeLTRB(-700, ground, 2700, 1700), F("#0E0C10")); line(c, -700, ground, 2700, ground, S(G4, 6))
    line(c, 200, ground, 200, 260, S(G3, 12)); c.drawPath(path([(150, 260), (250, 260), (230, 200), (170, 200)]), F(G5)); c.drawCircle(200, 260, 300, radial(200, 260, 300, "#F1C98A", .22))
def flipchart(c, x, y, page, t):
    """an easel with my case, drawn in marker"""
    for q in (-1, 1): line(c, x, y - 520, x + q * 170, y, S(G4, 10))
    line(c, x, y - 520, x, y, S(G4, 8))
    rr(c, x - 220, y - 560, 440, 380, 8, F(PAPER)); rr(c, x - 220, y - 560, 440, 380, 8, S(G5, 4))
    text(c, "WHY THE BIKE", x, y - 500, 38, INK)
    with at(c, x + 60, y - 240, .32): bike(c, 0, 0, 1, t * .5, bars=False)
    for i in range(page): text(c, f"{i + 1}.", x - 180, y - 440 + 58 * i, 36, WINE, align="l"); line(c, x - 140, y - 452 + 58 * i, x - 40 - 20 * (i % 2), y - 452 + 58 * i, S(INK, 6))
def pointer(c, q, x, y, ang=-30):
    if q > 0:
        with at(c, x, y, 1, ang): line(c, 0, 0, 220, 0, S(G5, 7)); c.drawCircle(220, 0, 8, F(GOLD))
def shield(c, x, y, s=1.0, a=1.0):
    with at(c, x, y, s, 0, a):
        p = skia.Path(); p.moveTo(0, -130); p.cubicTo(60, -100, 100, -104, 110, -110); p.cubicTo(110, 20, 70, 100, 0, 140); p.cubicTo(-70, 100, -110, 20, -110, -110); p.cubicTo(-100, -104, -60, -100, 0, -130); p.close()
        c.drawPath(p, F(G2)); c.drawPath(p, S(IVORY, 6)); line(c, 0, -110, 0, 120, S(G4, 8)); line(c, -90, -20, 90, -20, S(G4, 8))
def megaphone(c, x, y, s=1.0, rot=0.0):
    with at(c, x, y, s, rot):
        c.drawPath(path([(-120, -40), (60, -120), (60, 120), (-120, 40)]), F(GOLD)); c.drawPath(path([(-120, -40), (60, -120), (60, 120), (-120, 40)]), S(GOLDHI, 5))
        rr(c, -170, -46, 60, 92, 14, F(WINE)); rr(c, -170, -46, 60, 92, 14, S(IVORY, 4)); rr(c, -150, 30, 36, 90, 10, F(WINE))
        c.drawOval(skia.Rect.MakeLTRB(40, -124, 84, 124), F("#8A5B17"))
def plaster(c):
    with at(c, 18, -30, 1, 30): rr(c, -30, -11, 60, 22, 8, F(PAPER)); rr(c, -30, -11, 60, 22, 8, S(G5, 2))
    with at(c, 18, -30, 1, -60): rr(c, -30, -11, 60, 22, 8, F(PAPER)); rr(c, -30, -11, 60, 22, 8, S(G5, 2))
def sweat(c, t):
    for i in range(2):
        q = (t * 1.2 + i * .5) % 1; y = -40 + 60 * q
        p = skia.Path(); x = -58 - 10 * i; p.moveTo(x, y - 14); p.quadTo(x + 9, y, x, y + 6); p.quadTo(x - 9, y, x, y - 14); c.drawPath(p, F("#CFE0E6", 1 - q))
def ball(c, x, y, r=28, a=1.0):
    c.drawCircle(x, y, r * 2.2, radial(x, y, r * 2.2, GOLD, .35 * a)); c.drawCircle(x, y, r, F(GOLD, a)); c.drawCircle(x, y, r, S(GOLDHI, 4, a)); text(c, "ha", x, y + 10, 28, "#15111A", a=a)
def hearts(c, x, y, t, t0, n=6, spread=60):
    for i in range(n):
        k_ = u(t, t0 + i * .12, 1.1)
        if 0 < k_ < 1:
            with at(c, x + (spread + 30 * (i % 3)) * (1 if i % 2 else -1), y - 260 * k_, .55 + .2 * (i % 2), 10 * math.sin(i), 1 - k_): c.drawPath(L.heart(), F(GOLD))
def zzz(c, x, y, t, t0):
    for i in range(3):
        q = ((t - t0) * .7 + i / 3) % 1
        if t > t0: text(c, "z", x + 40 * q + 20 * i, y - 160 * q, 40 + 30 * q, IVORY, a=min(1, (t - t0) * 3) * (1 - q))

# ================================================================== 1. she says: nice bike, grandpa
T_NB, T_GR = w(0, 2), w(0, 4)                                             # "nice", "grandpa"
def bg1(c): cafe(c)
def dr1(c, t):
    # she, at her table, already grinning at what's coming down the street
    chair(c, 1560, 690, -1); cafe_table(c, 1340, 700, True, t)
    tease = t > w(0, 0) + .1
    fig(c, "her", 1560, 900, 1.05, t, legs="sit", arm="hips", arm2=((-46, 128), (-130, -60), 1, 1), k=eo(u(t, w(0, 0) + .1, .35)), eyes="smug" if tease else "open", mouth="smirk" if tease else "smile", brow="cocky" if tease else "up", look=(-1, -.1), talk=False)
    # me, riding in high on the penny-farthing
    x = key(t, [(0, 430.0), (T_NB - .2, 720.0)], lambda q: eo(q)); wob = 4 * osc(t, 1.6) * (t > T_GR) + 2 * osc(t, .8)
    bike(c, x, 900, .7, x / (R_BIG * .7), t, rot=wob)
    shock = t > T_GR
    with at(c, x, 900, 1, wob): rider_fig(c, 0, 0, .7, t, eyes="wide" if shock else "happy", mouth="o" if shock else "grin", brow="up", look=(1, -.1) if not shock else (1, .2), talk=False)
    bubble(c, "Nice bike,\ngrandpa.", 1520, 420, t, w(0, 0) + .05, 52, tail=-120, cps=16)
    pill(c, "TEASED", 700, 200, t, T_GR + .12, 60, hot=True, rot=-3)
    burst(c, 760, 330, t, T_GR + .05, 14, 220, .5, seed=3)
S1 = Scene(0, bg1, dr1, [(0, (900, 540, 1.1, -1.2)), (T_NB, (1060, 520, 1.02, .6)), (T_GR, (900, 500, 1.08, 1.2)), (e(0) + .3, (900, 520, 1.12, -.6))], depth=.45, fg=lambda c, t: near_leaves(c, -40, 1200, 1.0, t))

# ================================================================== 2. if I wanted her laughing, I wouldn't defend it
def bg2(c): cafe(c)
def dr2(c, t):
    t0, tl, td = S2.t0, w(1, 4), w(1, 7)
    bike(c, 430, 900, .62, 0, t, rot=-3)
    # the briefcase of my defence, out of nowhere
    bc = pop(t, t0 + .2, .35)
    def case(c, q, x, y):
        if q > 0 and bc > .01:
            with at(c, x + 10, y + 10, bc): rr(c, -110, 0, 220, 150, 14, F("#3A2420")); rr(c, -110, 0, 220, 150, 14, S(IVORY, 5)); rr(c, -34, -24, 68, 30, 10, S(IVORY, 6)); text(c, "DEFENCE", 0, 88, 34, GOLD)
    fig(c, "him", 800, 900, 1.08, t, arm="hips", arm2=((-46, 128), (110, 40), 1, 1), k=eo(u(t, t0 + .1, .3)), eyes="smug" if t < td else "open", mouth="smirk" if t < td else "flat", brow="cocky", look=(1, -.1), hold=case, talk=t0 < t < e(1))
    laugh = t > tl - .1
    chair(c, 1560, 690, -1); cafe_table(c, 1340, 700, True, t)
    fig(c, "her", 1560, 900, 1.05, t, legs="sit", arm="hips", eyes="happy" if laugh else "smug", mouth="grin" if laugh else "smirk", brow="up", look=(-1, -.1), headrot=5 * osc(t, 2.4) * laugh)
    pill(c, "HA HA", 1560, 330, t, tl, 46, rot=3, out=td)
    cross(c, 930, 700, 150, t, td + .12, 22)
    pill(c, "DEFEND IT?", 800, 230, t, td, 56, hot=True, rot=-3)
S2 = Scene(e(0) + .3, bg2, dr2, [(e(0) + .25, (1000, 560, 1.1, 1.4)), (w(1, 4), (1100, 520, 1.02, -.6)), (w(1, 7), (900, 540, 1.06, .8)), (e(1) + .3, (900, 540, 1.12, -.8))], into="whip", depth=.5)

# ================================================================== 3. it's vintage. it was a gift. it's good for my knees.
def bg3(c):
    wall(c, "#1E171B", BG0, 900); rr(c, 1200, 300, 560, 400, 10, F("#241C20")); rr(c, 1200, 300, 560, 400, 10, S(G4, 5))
    for x in (500, 1480): line(c, x, -400, x, 90, S(G3, 4)); c.drawCircle(x, 110, 34, F(GOLDHI)); c.drawCircle(x, 110, 260, radial(x, 110, 260, "#F1C98A", .14))
def dr3(c, t):
    t0, tv, tg, tk = S3.t0, w(2, 1), w(2, 5), w(2, 10)
    page = 1 + (t > tg) + (t > tk)
    flipchart(c, 560, 900, page, t)
    pt = key(t, [(t0, -40.0), (tv, -20.0), (tg, -40.0), (tk, -10.0)], lambda q: io(q))
    fig(c, "him", 900, 900, 1.08, t, arm="hips", arm2=((-46, 128), (130, -60), 1, 1), k=1, eyes="happy", mouth="grin", brow="up", look=(-1, -.2), flip=True, hold=lambda c, q, x, y: pointer(c, q, x, y, pt) if q > 0 else None, talk=t0 < t < e(2))
    bored = u(t, tg, 1.2)
    chair(c, 1560, 690, -1); cafe_table(c, 1340, 700, True, t)
    fig(c, "her", 1560, 900, 1.05, t, legs="sit", arm="hips", arm2="fold", k=eo(bored), eyes="open" if bored < .5 else "flat", mouth="smile" if bored < .3 else "flat", brow="up" if bored < .5 else "flat", look=(-1, 0) if bored < .6 else (-.2, -.8))
    pill(c, "VINTAGE", 1460, 200, t, tv, 50, rot=-3); pill(c, "A GIFT", 1520, 320, t, tg, 50, rot=3); pill(c, "MY KNEES", 1400, 440, t, tk, 54, hot=True, rot=-2)
    counter(c, "ARGUMENTS", str(page), 430, 150, t, tv - .05, 100, bump=[tv, tg, tk][page - 1])
S3 = Scene(e(1) + .3, bg3, dr3, [(e(1) + .25, (860, 560, 1.12, -1.4)), (w(2, 1), (900, 520, 1.02, .8)), (w(2, 10), (1040, 520, 1.04, -.6)), (e(2) + .3, (1060, 530, 1.1, 1.0))], into="up", depth=.5)

# ================================================================== 4. by slide four, she's asleep
def bg4(c):
    c.clear(col("#0B090D")); rr(c, 180, 180, 980, 540, 8, F(PAPER)); rr(c, 180, 180, 980, 540, 8, S(G5, 5)); line(c, 670, 120, 670, 180, S(G4, 6))
    c.drawRect(skia.Rect.MakeLTRB(-700, 900, 2700, 1700), F("#121015")); line(c, -700, 900, 2700, 900, S(G3, 5))
def dr4(c, t):
    t0, tf, ta = S4.t0, w(3, 2), w(3, 4)
    n = 1 + min(3, int(3 * u(t, t0, tf - t0)))
    text(c, f"SLIDE {n} / 37", 670, 250, 50, INK)
    text(c, ["HISTORY", "THE GIFT", "THE SALE", "KNEE HEALTH"][n - 1], 670, 312, 40, WINE)
    for i in range(5):
        h = [120, 190, 150, 260, 330][i] * (n / 4); rr(c, 330 + 150 * i, 640 - h, 90, h, 6, F(G3 if i < 4 else WINE))
    line(c, 300, 640, 1040, 640, S(INK, 5))
    # the projector on the table, its beam on the screen
    c.drawPath(path([(1440, 640), (1170, 200), (1170, 700)]), F(IVORY, .06))
    cafe_table(c, 1500, 720, False); rr(c, 1420, 620, 150, 90, 14, F(G3)); rr(c, 1420, 620, 150, 90, 14, S(IVORY, 4)); c.drawCircle(1430, 665, 30, F(GOLDHI))
    fig(c, "him", 470, 900, 1.0, t, arm="hips", arm2=((-46, 128), (120, -90), 1, 1), k=1, eyes="happy", mouth="grin", brow="up", look=(1, -.3), talk=t0 < t < e(3), hold=lambda c, q, x, y: pointer(c, q, x, y, -50) if q > 0 else None)
    # she sleeps on the table; the bike gives up too
    sl = eo(u(t, t0 + .2, .8))
    fig(c, "her", 1700, 900, 1.0, t, legs="sit", arm="fold", eyes="closed", mouth="o", brow="flat", look=(-.6, .4), rot=-24 * sl, bob=.3)
    zzz(c, 1620, 360, t, t0 + .4)
    fall = ei(u(t, ta - .1, .5))
    bike(c, 1120, 900, .62, 0, t, rot=-24 * fall)
    burst(c, 1040, 820, t, ta + .38, 12, 200, .5, seed=4)
    pill(c, "ASLEEP", 1660, 220, t, ta + .05, 58, hot=True, rot=3)
S4 = Scene(e(2) + .3, bg4, dr4, [(e(2) + .25, (760, 520, 1.1, 1.4)), (w(3, 2), (900, 520, 1.0, -.6)), (w(3, 4), (1100, 540, 1.06, .8)), (e(3) + .3, (1120, 540, 1.12, -.8))], into="zoom", depth=.35)

# ================================================================== 5. I'd agree, and make it bigger
def bg5(c):
    c.clear(col("#110E13")); c.drawCircle(1200, 480, 700, radial(1200, 480, 700, "#4A2232", .32)); stars(c, 37, 70, 900)
    c.drawRect(skia.Rect.MakeLTRB(-700, 900, 2700, 1700), F("#0E0C10")); line(c, -700, 900, 2700, 900, S(G3, 5))
def dr5(c, t):
    t0, ta, tb = S5.t0, w(4, 1), w(4, 5)
    fig(c, "him", 430, 1120, 1.22, t, arm="hips", arm2="lens", k=eo(u(t, t0 + .1, .35)), eyes="smug", mouth="smirk" if t < ta else "grin", brow="cocky", look=(1, -.3), talk=t0 < t < e(4),
        hold=lambda c, q, x, y: L.lens(c, x + 40, y - 60, 70, 45, .12) if q > 0 else None)
    # the tease itself, a small bubble that grows
    g = back(u(t, tb - .05, .45), 1.6) if t > tb - .05 else 0
    sz = 46 + 74 * g
    with at(c, 1240, 520, 1, -2 + 2 * osc(t, .7)):
        s = "grandpa."; ww = tw(s, sz, "bold") + sz * 1.3; h = sz * 1.9
        rr(c, -ww / 2, -h / 2, ww, h, h * .4, F(BG0)); rr(c, -ww / 2, -h / 2, ww, h, h * .4, S(GOLD if g > 0 else IVORY, 5)); text(c, s, 0, sz * .36, sz, GOLD if g > 0 else IVORY, "bold")
    if t > ta:
        k = eo(u(t, ta, .3)); c.drawPath(path([(1040, 300), (1080, 340), (1160, 250)], False), S(GOLD, 18 * k))
    burst(c, 1240, 520, t, tb + .05, 18, 420, .6, seed=5)
    pill(c, "AGREE", 1000, 200, t, ta + .05, 56, hot=True, rot=-3); pill(c, "BIGGER", 1500, 200, t, tb + .1, 56, hot=True, rot=3)
S5 = Scene(e(3) + .35, bg5, dr5, [(e(3) + .3, (900, 540, 1.14, 1.6)), (w(4, 1), (960, 520, 1.02, -.6)), (w(4, 5), (1060, 520, 1.0, .6)), (e(4) + .3, (1060, 520, 1.08, -.8))], into="lens", depth=.3)

# ================================================================== 6. step one: you're right
def dr6(c, t):
    t0, tr = S6.t0, w(5, 2)
    bike(c, 380, 900, .62, 0, t, rot=-2)
    nod = 6 * osc(t, 1.6) * (t > tr)
    fig(c, "him", 760, 900, 1.08, t, arm="hips", arm2=((-46, 128), (0, 60), 1, -1), k=eo(u(t, tr - .2, .35)), eyes="happy" if t > tr else "smug", mouth="grin" if t > tr else "smirk", brow="up", look=(1, -.1), headrot=nod, talk=t0 < t < e(5))
    surprised = t > tr + .15
    chair(c, 1560, 690, -1); cafe_table(c, 1340, 700, True, t)
    fig(c, "her", 1560, 900, 1.05, t, legs="sit", arm="hips", eyes="wide" if surprised else "smug", mouth="o" if surprised and t < tr + .7 else "smirk" if not surprised else "grin", brow="up", look=(-1, -.1))
    bubble(c, "You're right.", 760, 330, t, tr - .08, 56, hot=True, tail=60, cps=24)
    pill(c, "STEP 1", 300, 200, t, t0 + .1, 56, hot=True, rot=-3)
    if t > tr + .15: ring(c, 1560, 470, t, tr + .15, 160, .5, GOLD)
S6 = Scene(e(4) + .3, bg1, dr6, [(e(4) + .25, (1020, 540, 1.1, -1.6)), (w(5, 2), (980, 520, 1.02, .6)), (e(5) + .3, (1000, 520, 1.08, -.8))], into="whip", d=-1, depth=.45)

# ================================================================== 7. step two: this bike has seen two wars
def bg7(c):
    cafe(c); c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), F("#000000", .25))
def dr7(c, t):
    t0, tb, tw_ = S7.t0, w(6, 2), w(6, 6)
    md = u(t, tb, .9); fl = u(t, tw_ + .1, .35)
    bike(c, 1060, 900, .85, .15 * osc(t, .5), t, medals=md, flag=fl)
    proud = t > tb
    fig(c, "him", 1340, 900, 1.08, t, arm="hips", arm2=((-46, 128), (150, -60), 1, 1), k=eo(u(t, tb - .2, .3)), flip=True, eyes="smug" if not proud else "happy", mouth="grin", brow="cocky", look=(-1, -.2), headrot=-3, talk=t0 < t < e(6))
    # she, small at the left edge of the frame, starting to crack up
    laugh = t > tw_ + .2
    fig(c, "her", 280, 900, .9, t, arm="hips", arm2=((-46, 128), (40, -60), 1, -1), k=eo(u(t, tw_ + .2, .3)), eyes="happy" if laugh else "open", mouth="grin" if laugh else "smile", brow="up", look=(1, -.1), headrot=6 * osc(t, 2.6) * laugh)
    bubble(c, "This bike has\nseen two wars.", 1380, 370, t, tb - .08, 46, hot=True, tail=-140, cps=24)
    pill(c, "STEP 2", 300, 200, t, t0 + .1, 56, hot=True, rot=-3)
    counter(c, "WARS", "2", 760, 240, t, tw_, 100, bump=tw_ + .05)
S7 = Scene(e(5) + .3, bg7, dr7, [(e(5) + .25, (900, 540, 1.12, 1.4)), (w(6, 2), (1000, 520, 1.02, -.6)), (w(6, 6), (900, 520, 1.04, .8)), (e(6) + .3, (900, 530, 1.1, -.8))], into="up", depth=.5)

# ================================================================== 8. step three: toss it back. be nice, or I bring the matching helmet
def dr8(c, t):
    t0, tb, tn, th = S8.t0, w(7, 4), w(8, 0), w(8, 7)
    chair(c, 1560, 690, -1); cafe_table(c, 1340, 700, True, t)
    caught = t > tb + .55
    fig(c, "her", 1560, 900, 1.05, t, legs="sit", arm="hips", arm2=((-46, 128), (-110, -80), 1, 1), k=eo(u(t, tb + .4, .25)), eyes="happy" if caught else "open", mouth="grin", brow="up", look=(-1, -.2))
    # the joke as a ball: from my hand, across the street, into hers
    q = u(t, tb - .1, .65)
    if 0 < q < 1: ball(c, lerp(880, 1470, q), lerp(430, 470, q) - 260 * math.sin(math.pi * q))
    elif q >= 1: ball(c, 1470 + 4 * osc(t, 2), 470, a=1 - u(t, th, .3))
    toss = eo(u(t, tb - .35, .3)) * (1 - eo(u(t, tb + .2, .4)))
    look = (1, -.1); lk = dict(look=look, seed=0, talk=t0 < t < e(8))
    fig(c, "him", 760, 900, 1.08, t, arm="hips", arm2=((-46, 128), (140, -110), 1, 1), k=toss, eyes="smug", mouth="smirk" if t < tn else "grin", brow="cocky", hold=(lambda c, q_, x, y: ball(c, x + 10, y - 20) if q_ > 0 and t < tb - .1 else None), **lk)
    with head(c, 760, 900, 1.08, t, **lk): helmet(c, back(u(t, th - .05, .4)))
    bubble(c, "Be nice, or I bring\nthe matching helmet.", 800, 370, t, tn - .08, 44, hot=True, tail=170, cps=26)
    pill(c, "STEP 3", 420, 200, t, t0 + .1, 56, hot=True, rot=-3, out=tn - .3)
    pill(c, "TOSS IT BACK", 1500, 220, t, tb, 48, rot=3, out=tn)
    burst(c, 760, 380, t, th + .05, 14, 220, .5, seed=8)
S8 = Scene(e(6) + .3, bg1, dr8, [(e(6) + .25, (1060, 540, 1.1, -1.4)), (w(7, 4), (1100, 520, 1.0, .6)), (e(7) + .3, (1120, 520, 1.04, -.6))], into="whip", depth=.45)
S8b = Scene(e(7) + .25, bg1, dr8, [(e(7) + .2, (900, 500, 1.24, 1.2)), (w(8, 7), (860, 480, 1.3, -.6)), (e(8) + .3, (860, 490, 1.34, .6))], into="up", depth=.45)

# ================================================================== 9. she laughs. then she adds to it: "with a monocle?"
def bg9(c):
    c.clear(col("#120E13")); c.drawCircle(960, 480, 800, radial(960, 480, 800, "#5A2634", .3)); bricks(c, -700, 2700, -300, 900, .3)
    c.drawRect(skia.Rect.MakeLTRB(-700, 900, 2700, 1700), F("#0E0C10")); line(c, -700, 900, 2700, 900, S(G4, 5))
def dr9(c, t):
    t0, tl, ta, tm = S9.t0, w(9, 1), w(9, 4), w(10, 2)
    lk = dict(look=(1, -.1), seed=0, talk=t0 < t < e(9))
    fig(c, "him", 640, 900, 1.15, t, arm="hips", arm2="fold", k=.2, eyes="happy", mouth="grin", brow="up", **lk)
    with head(c, 640, 900, 1.15, t, **lk):
        helmet(c, 1); monocle(c, u(t, tm, .35) * 1.0, (1, -.1))
    fig(c, "her", 1260, 900, 1.15, t, arm="hips", arm2=((-46, 128), (-120, -70), 1, 1), k=eo(u(t, ta, .3)), eyes="happy", mouth="grin", brow="up", look=(-1, -.2), headrot=-6 * osc(t, 2.8) * (t < ta + .3) + 0, rot=-3 * osc(t, 2.8) * (t < ta))
    bubble(c, "With a monocle?", 1240, 335, t, w(10, 0) - .08, 54, tail=-90, cps=22)
    pill(c, "SHE PLAYS", 300, 220, t, ta, 56, hot=True, rot=-3)
    hearts(c, 960, 520, t, tl + .1)
    burst(c, 700, 380, t, tm + .05, 12, 180, .5, seed=9)
S9 = Scene(e(8) + .35, bg9, dr9, [(e(8) + .3, (960, 560, 1.06, 1.6)), (w(9, 1), (1060, 520, 1.02, -.6)), (w(10, 2), (760, 500, 1.08, .8)), (e(10) + .3, (800, 510, 1.14, -.6))], into="lens", depth=.35)

# ================================================================== 10. now it's our joke
def bg10(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 900), "#1A1420", "#0B090D")); stars(c, 53, 90, 380)
    c.drawCircle(1600, 220, 90, F(PAPER)); c.drawCircle(1600, 220, 300, radial(1600, 220, 300, PAPER, .14))
    skyline(c, 44, 900, 140, 420, "#120F15"); c.drawRect(skia.Rect.MakeLTRB(-700, 900, 2700, 1700), F("#0E0C10")); line(c, -700, 900, 2700, 900, S(G4, 6))
def dr10(c, t):
    t0, to = S10.t0, w(11, 2)
    off = -220 * (t - t0)
    for i in range(6): x = 200 + i * 420 + off % 420 - 420; line(c, x, 900, x, 420, S(G3, 10)); c.drawCircle(x, 420, 18, F(GOLDHI)); c.drawCircle(x, 420, 220, radial(x, 420, 220, "#F1C98A", .18))
    # she rides my bike now, in the helmet; I walk beside it, monocle in
    bx = 1080; bike(c, bx, 900, .7, (t - t0) * 1.6, t)
    fs = (R_BIG * .7 + 14) / 212; hx, hy = bx - 10, 900 - R_BIG * .7
    fig(c, "her", hx, hy, fs, t, legs="sit", arm=((30, 150), (74, 150), 1, -1), eyes="happy", mouth="grin", brow="up", look=(-.6, -.1), seed=3)
    with head(c, hx, hy, fs, t, look=(-.6, -.1), seed=3, legs="sit"): helmet(c, 1)
    lk = dict(look=(1, -.2), seed=0, legs="walk", talk=t0 < t < e(11))
    fig(c, "him", 700, 900, 1.05, t, arm="down", arm2="cheer", k=eo(u(t, to, .3)), step=t * 6, eyes="happy", mouth="grin", brow="up", **lk)
    with head(c, 700, 900, 1.05, t, **lk): monocle(c, 1, (1, -.2))
    hearts(c, 900, 420, t, to + .1, 6, 90)
    pill(c, "OUR JOKE", 400, 220, t, to + .05, 60, hot=True, rot=-3)
S10 = Scene(e(10) + .3, bg10, dr10, [(e(10) + .25, (960, 540, 1.1, -1.4)), (w(11, 2), (940, 520, 1.02, .6)), (e(11) + .3, (960, 520, 1.08, -.8))], into="zoom", depth=.5, fg=lambda c, t: near_leaves(c, 1990, 1220, .9, t, 1))

# ================================================================== 11. defending says it hurt; agreeing says I'm fine
def bg11(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 960, 1700), F("#0C0A0E")); c.drawRect(skia.Rect.MakeLTRB(960, -500, 2700, 1700), F("#19131A"))
    line(c, -700, 900, 2700, 900, S(G3, 5)); stars(c, 91, 60, 600)
def dr11(c, t):
    t0, th, tf = S11.t0, w(12, 3), w(13, 3)
    # left: me behind a shield, a plaster on my head, sweating
    shield(c, 720, 600, 1.1)
    lk = dict(look=(1, .2), seed=1)
    fig(c, "him", 460, 900, 1.0, t, arm="hips", arm2=((-46, 128), (150, 20), 1, 1), k=1, eyes="sad", mouth="frown", brow="sad", talk=t0 < t < e(12), **lk)
    with head(c, 460, 900, 1.0, t, talk=t0 < t < e(12), **lk): plaster(c); sweat(c, t)
    pill(c, "IT HURT", 560, 230, t, th, 54, rot=-3)
    cross(c, 720, 600, 150, t, th + .4, 20)
    # right: me, leaning on the bike, at ease
    bike(c, 1620, 900, .62, 0, t)
    fine = t > tf - .3
    fig(c, "him", 1310, 900, 1.0, t, arm="fold", arm2="hips", k=0, eyes="happy" if fine else "open", mouth="grin" if fine else "smile", brow="up", look=(-.3, -.1), rot=-4, talk=e(12) < t < e(13))
    pill(c, "I'M FINE", 1440, 230, t, tf, 58, hot=True, rot=3)
    burst(c, 1310, 400, t, tf + .05, 14, 200, .5, seed=11)
    line(c, 960, 150, 960, 1700, S(IVORY, 5))
S11 = Scene(e(11) + .3, bg11, dr11, [(e(11) + .25, (700, 540, 1.1, 1.6)), (w(12, 3), (760, 520, 1.04, -.6)), (w(13, 0), (1200, 520, 1.04, .6)), (e(13) + .3, (1160, 520, 1.1, -.8))], into="whip", d=-1, depth=.4)

# ================================================================== 12. don't defend the tease. agree, and make it bigger.
def bg12(c):
    c.clear(col("#0B090D")); c.drawCircle(960, 460, 760, radial(960, 460, 760, "#4A2232", .3)); stars(c, 71, 100, 1100)
def dr12(c, t):
    t0, tt, ta, tb = S12.t0, w(14, 3), w(14, 4), w(14, 8)
    # the shield, crossed out
    a = pop(t, t0 + .1, .35)
    if a > .01: shield(c, 480, 480, .9 * a, 1 - .5 * u(t, ta, .4))
    cross(c, 480, 480, 150, t, tt - .1, 20)
    pill(c, "DON'T DEFEND", 480, 200, t, t0 + .15, 46, rot=-3)
    # the megaphone, and the word coming out bigger and bigger
    m = pop(t, ta - .05, .35)
    if m > .01: megaphone(c, 1240, 500, .95 * m, -8)
    g = eo(u(t, tb - .1, .6))
    if m > .01:
        for i in range(3):
            k = ((t - ta) * .9 + i / 3) % 1 if t > ta else 0
            if k > 0: c.drawArc(skia.Rect.MakeLTRB(1300 + 60 * k - 80 * k, 500 - 80 - 160 * k, 1340 + 160 * k, 500 + 80 + 160 * k), -50, 100, False, S(GOLD, 8, (1 - k) * m))
    if g > 0: text(c, "BIGGER", 1540 + 40 * g, 540, 40 + 70 * g, GOLD, a=min(1, g * 2))
    pill(c, "AGREE", 1240, 200, t, ta + .05, 56, hot=True, rot=3)
    fig(c, "him", 960, 1200, 1.15, t, arm="hips", arm2="cheer", k=eo(u(t, tb, .3)), eyes="smug" if t < tb else "happy", mouth="smirk" if t < tb else "grin", brow="cocky", look=(0, -.3), talk=t0 < t < e(14))
    burst(c, 1620, 520, t, tb + .2, 16, 300, .5, seed=12)
S12 = Scene(e(13) + .35, bg12, dr12, [(e(13) + .3, (960, 560, 1.14, 1.6)), (w(14, 3), (880, 520, 1.02, -.6)), (w(14, 4), (1060, 520, 1.02, .6)), (e(14) + .3, (1080, 520, 1.08, -.8))], into="lens", depth=.3)

# ================================================================== 13. the end card (the same in every film)
S13 = follow_scene(e(14) + .4, w(15, 1), w(15, 4), w(15, 8), e(15), DUR)

SC = [S1, S2, S3, S4, S5, S6, S7, S8, S8b, S9, S10, S11, S12, S13]
# her smile: it falls with every argument for the bike and climbs with every step of playing along
HUD = [(w(0, 2), 80), (w(1, 7), 64), (w(2, 1), 48), (w(2, 5), 32), (w(2, 10), 18), (w(3, 4), 4), (w(4, 1), 18), (w(5, 2), 38), (w(6, 7), 58),
       (w(7, 4), 70), (w(8, 7), 84), (w(9, 1), 92), (w(10, 2), 98), (w(11, 2), 100)]
def hud(c, t): meter(c, t, "HER SMILE", HUD, S13.t0 - .1)

MB = []

# ================================================================== the cover, drawn upright (1080x1920) under the title
def cover_art(c):
    t = 2.0; c.save(); c.translate(540, 1100); c.translate(-1000, -560); bg5(c); c.restore()
    bike(c, 700, 1700, 1.3, .3, t, medals=1, flag=1)
    with at(c, 700, 1700, 1): rider_fig(c, 0, 0, 1.3, t, eyes="happy", mouth="grin", brow="cocky", look=(1, -.2))

MOVIE = Movie(SC, PAGES, DUR, hud, MB); render_frame = MOVIE.frame
def frame(t): return MOVIE.frame(t, ui=SHOW_TEXT)

if __name__ == "__main__": L.stills(MOVIE, sys.argv[1:], HERE)        # python film.py 0.5 2 4 ... -> still.png
