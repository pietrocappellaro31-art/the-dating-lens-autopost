"""Law 38: Cut the haha. LENS standard (founder, 2026-12-30), built from films/TDL-F032.

14 short scenes, first person, 16:9. w(i, k) is the second word k of line i starts, e(i) the second line i ends.
Every camera key and cue comes from those, never from a fixed second. No study: none fits closely enough.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../engine")]
import numpy as np, cv2, skia
from lens import *
import lens as L

TM = L.timing(HERE); LN = TM["lines"]; w, e = L.clock(TM)
DUR = round(e(13) + 1.5, 2); PAGES = pages_from(TM); SHOW_TEXT = True
L.PUNCH[:] = L.key_times(TM, skip=(13,))
Y = 900; INK = "#2A2430"; PAPER = "#E7DED0"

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

def bigphone(c, x, y, pw=520, ph=740, name="HER"):
    """the phone, big: a chat with her; y = centre"""
    phone(c, x, y, pw, ph); rr(c, x - pw / 2 + 14, y - ph / 2 + 56, pw - 28, 64, 12, F(G1))
    c.drawCircle(x - pw / 2 + 60, y - ph / 2 + 88, 20, F(G3)); text(c, name, x - pw / 2 + 96, y - ph / 2 + 100, 34, IVORY, "black", "l")
def sofa(c, x, y, s=1.0):
    """y = ground; the seat is 212 * s above it"""
    with at(c, x, y, s):
        rr(c, -380, -470, 760, 290, 60, F(G2)); rr(c, -380, -470, 760, 290, 60, S(G4, 4))
        rr(c, -420, -250, 840, 110, 40, F(G3)); rr(c, -420, -250, 840, 110, 40, S(G5, 4))
        for q in (-1, 1): rr(c, q * 420 - 60, -340, 120, 220, 50, F(G3)); rr(c, q * 420 - 60, -340, 120, 220, 50, S(G5, 4)); line(c, q * 360, -140, q * 370, 0, S(G4, 10))
def cushion(c, x, y, s=1.0):
    """the sofa's seat again, over the hips of whoever sits on it"""
    with at(c, x, y, s): rr(c, -420, -226, 840, 36, 16, F(G3)); rr(c, -420, -226, 840, 36, 16, S(G5, 4))
def room(c):
    wall(c, "#1C1519", BG0, Y)
    rr(c, 160, 140, 520, 420, 10, F("#120F16")); c.save(); c.clipRect(skia.Rect.MakeXYWH(160, 140, 520, 420)); skyline(c, 5, 560, 90, 330, "#1B1720", G4, .7); c.restore(); rr(c, 160, 140, 520, 420, 10, S(G4, 6)); line(c, 420, 140, 420, 560, S(G4, 5))
    line(c, 1700, Y, 1700, 380, S(G3, 8)); c.drawPath(path([(1620, 380), (1780, 380), (1740, 280), (1660, 280)]), F(G4)); c.drawCircle(1700, 360, 320, radial(1700, 360, 320, "#F1C98A", .2))
def hedge(c, x, y, wd=760, h=420, t=0.0):
    """a garden hedge; y = ground"""
    g = np.random.default_rng(3)
    for k in range(34):
        bx = x - wd / 2 + g.random() * wd; by = y - 60 - g.random() * (h - 80); r = 60 + 40 * g.random()
        c.drawCircle(bx, by + 3 * osc(t, .5, k), r, F(G2)); c.drawCircle(bx, by + 3 * osc(t, .5, k), r, S(G4, 3, .8))
    rr(c, x - wd / 2, y - 120, wd, 120, 20, F(G2))
def wrap_suit(c, x, y, s=1.0, k=1.0, shake=0.0, t=0.0):
    """bubble wrap from head to feet; y = ground"""
    if k <= .01: return
    with at(c, x + shake, y, s, 2 * shake, k):
        p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(-150, -580, 150, 10), 110, 110)
        c.drawPath(p, F(IVORY, .16)); c.drawPath(p, S(IVORY, 6, .8)); c.save(); c.clipPath(p, doAntiAlias=True)
        for j in range(15):
            for i in range(7): c.drawCircle(-140 + i * 46 + (j % 2) * 23, -560 + j * 40, 15, S(IVORY, 3, .55))
        c.restore()
def crash_helmet(c, k=1.0):
    if k <= .01: return
    with at(c, 0, -70 * (1 - min(1, k)), 1):
        p = skia.Path(); p.moveTo(-64, 10); p.cubicTo(-70, -84, 70, -84, 64, 10); p.close(); c.drawPath(p, F(G3)); c.drawPath(p, S(IVORY, 5))
        line(c, -64, 10, 64, 10, S(IVORY, 6)); line(c, 0, -60, 0, 0, S(GOLD, 8))
def ramen(c, x, y, s=1.0, t=0.0):
    """a bowl of ramen; y = the rim"""
    with at(c, x, y, s):
        for q in (0, 1, 2):
            sp = skia.Path(); x0 = -60 + 60 * q; sp.moveTo(x0, -20); sp.cubicTo(x0 - 24, -60, x0 + 24, -100, x0 + 6 * osc(t, 1, q), -150); c.drawPath(sp, S(IVORY, 5, .5))
        line(c, 40, -40, 170, -170, S(G5, 8)); line(c, 70, -30, 190, -150, S(G5, 8))
        p = skia.Path(); p.moveTo(-170, 0); p.lineTo(170, 0); p.cubicTo(160, 120, -160, 120, -170, 0); p.close(); c.drawPath(p, F(WINE)); c.drawPath(p, S(IVORY, 5))
        c.drawOval(skia.Rect.MakeLTRB(-170, -24, 170, 24), F(GOLD)); c.drawOval(skia.Rect.MakeLTRB(-170, -24, 170, 24), S(IVORY, 4))
        for k in range(5): c.drawArc(skia.Rect.MakeLTRB(-130 + 45 * k, -16, -80 + 45 * k, 14), 180, 180, False, S("#8A5B17", 4))
        c.drawCircle(-60, -6, 22, F(IVORY)); c.drawCircle(-60, -6, 10, F(GOLDHI))
def calendar(c, x, y, s=1.0, day="THU"):
    with at(c, x, y, s):
        rr(c, -140, -160, 280, 320, 20, F(PAPER)); rr(c, -140, -160, 280, 320, 20, S(G5, 5)); rr(c, -140, -160, 280, 80, 20, F(WINE)); c.drawRect(skia.Rect.MakeLTRB(-140, -110, 140, -80), F(WINE))
        for q in (-1, 1): rr(c, q * 70 - 10, -190, 20, 60, 10, F(G5))
        text(c, day, 0, 80, 110, INK)
def clock(c, x, y, r, t, h, m):
    c.drawCircle(x, y, r, F(PAPER)); c.drawCircle(x, y, r, S(G5, 8))
    for k in range(12): a = k * math.pi / 6; line(c, x + .82 * r * math.cos(a), y + .82 * r * math.sin(a), x + .92 * r * math.cos(a), y + .92 * r * math.sin(a), S(INK, 5))
    ah = (h + m / 60) * math.pi / 6 - math.pi / 2; am = m * math.pi / 30 - math.pi / 2
    line(c, x, y, x + .5 * r * math.cos(ah), y + .5 * r * math.sin(ah), S(INK, 12)); line(c, x, y, x + .78 * r * math.cos(am), y + .78 * r * math.sin(am), S(WINE, 8)); c.drawCircle(x, y, 12, F(GOLD))
def scissors(c, x, y, s=1.0, open_=0.5, rot=0.0):
    with at(c, x, y, s, rot):
        for q in (-1, 1):
            with at(c, 0, 0, 1, q * 14 * open_):
                c.drawPath(path([(0, -8 * q), (230, -4 * q), (230, 4 * q), (0, 16 * q)]), F(G5)); c.drawPath(path([(0, -8 * q), (230, -4 * q), (230, 4 * q), (0, 16 * q)]), S(IVORY, 3))
                c.drawOval(skia.Rect.MakeLTRB(-140, -30 + q * 44, -50, 30 + q * 44), S(GOLD, 16))
        c.drawCircle(0, 0, 10, F(GOLD))
def key_btn(c, x, y, s, label, press=0.0):
    with at(c, x, y + 12 * press, s):
        rr(c, -170, -60, 340, 130, 22, F(G1)); rr(c, -170, -70 + 12 * press, 340, 120, 22, F(G3)); rr(c, -170, -70 + 12 * press, 340, 120, 22, S(IVORY, 5))
        text(c, label, 0, 8 + 12 * press, 50, IVORY)
def hearts(c, x, y, t, t0, n=6, spread=60):
    for i in range(n):
        k_ = u(t, t0 + i * .12, 1.1)
        if 0 < k_ < 1:
            with at(c, x + (spread + 30 * (i % 3)) * (1 if i % 2 else -1), y - 260 * k_, .55 + .2 * (i % 2), 10 * math.sin(i), 1 - k_): c.drawPath(L.heart(), F(GOLD))
def haha(c, x, y, s, rot, a=1.0):
    with at(c, x, y, s, rot, a): ww = tw("haha", 36, "bold") + 46; rr(c, -ww / 2, -33, ww, 66, 22, F(IVORY)); text(c, "haha", 0, 12, 36, "#15111A", "bold")

# ================================================================== 1. what to text when you ask her out
def bg1(c): room(c); sofa(c, 700, Y)
def dr1(c, t):
    lk = dict(look=(.8, .3), seed=0, legs="sit", talk=0 < t < e(0))
    fig(c, "him", 700, Y, 1.0, t, arm="phone", eyes="open" if t < w(0, 5) else "smug", mouth="flat" if t < w(0, 5) else "smirk", brow="up" if t < w(0, 5) else "cocky", hold=held_phone, **lk)
    cushion(c, 700, Y)
    bigphone(c, 1400, 520, 500, 680)
    chat(c, "That was fun today", 1170, 350, t, .15, "l", size=34)
    if t > w(0, 2): rr(c, 1170, 760, 460, 70, 30, F(G1)); rr(c, 1190 + 8 * ((t * 2) % 1 > .5), 776, 4, 38, 2, F(GOLD))
    pill(c, "ASK HER OUT", 700, 300, t, w(0, 5), 56, hot=True, rot=-3)
S1 = Scene(0, bg1, dr1, [(0, (1100, 500, 1.14, -1.2)), (w(0, 2), (1200, 480, 1.04, .6)), (w(0, 5), (980, 520, 1.02, -.6)), (e(0) + .3, (980, 520, 1.08, .6))], depth=.5)

# ================================================================== 2. if I wanted a yes, I wouldn't hedge it
def bg2(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 900), "#19131C", "#0B090D")); stars(c, 19, 100, 520)
    c.drawCircle(1620, 190, 80, F(PAPER)); c.drawCircle(1620, 190, 280, radial(1620, 190, 280, PAPER, .14))
    c.drawRect(skia.Rect.MakeLTRB(-700, Y, 2700, 1700), F("#0E0C10")); line(c, -700, Y, 2700, Y, S(G4, 6))
def dr2(c, t):
    t0, ty, th = S2.t0, w(1, 4), w(1, 7)
    peek = eo(u(t, t0 + .1, .4)) * (1 - .6 * eo(u(t, th, .3)))
    lk = dict(look=(.6, -.2), seed=0, talk=t0 < t < e(1))
    fig(c, "him", 900, Y + 330 - 460 * peek, 1.05, t, arm="hips", arm2=((-46, 128), (110, -160), 1, 1), k=1, eyes="smug" if t < th else "wide", mouth="smirk" if t < th else "o", brow="cocky" if t < th else "up", hold=lambda c, q, x, y: held_phone(c, q, x + 20, y) if q > 0 else None, **lk)
    hedge(c, 960, Y, 900, 470, t)
    pill(c, "A YES", 1460, 300, t, ty, 56, hot=True, rot=3)
    if t > ty: k = eo(u(t, ty, .3)); c.drawPath(path([(1380, 430), (1430, 480), (1540, 370)], False), S(GOLD, 20 * k))
    cross(c, 960, 620, 200, t, th + .1, 22); pill(c, "HEDGE IT?", 520, 250, t, th, 58, hot=True, rot=-3)
S2 = Scene(e(0) + .3, bg2, dr2, [(e(0) + .25, (960, 560, 1.12, 1.4)), (w(1, 4), (1060, 520, 1.04, -.6)), (w(1, 7), (900, 540, 1.1, .8)), (e(1) + .3, (920, 540, 1.14, -.6))], into="whip", depth=.5)

# ================================================================== 3. drinks sometime? haha no pressure lol.
def bg3(c): room(c); c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), F("#000000", .3))
def dr3(c, t):
    t0, tdr, th, tp, tl = S3.t0, w(2, 0), w(2, 2), w(2, 3), w(2, 5)
    n = (t > th) + (t > tp) + (t > tl)
    lk = dict(look=(.8, .2), seed=0, talk=t0 < t < e(2))
    fig(c, "him", 470, Y, 1.08, t, arm="phone", eyes="wide" if n < 3 else "closed", mouth="grin", brow="up", hold=held_phone, **lk)
    with head(c, 470, Y, 1.08, t, **lk): pass
    bigphone(c, 1240, 520, 560, 680)
    chat(c, "That was fun today", 990, 350, t, -1, "l", size=34)
    X = 1495
    chat(c, "Drinks sometime?", X, 450, t, tdr - .05, "r", size=36, typed=True)
    chat(c, "haha", X, 540, t, th - .05, "r", size=36)
    chat(c, "no pressure", X, 630, t, tp - .05, "r", size=36, typed=True)
    chat(c, "lol.", X, 720, t, tl - .05, "r", size=36)
    counter(c, "HEDGES", str(n), 240, 170, t, th - .05, 100, bump=[th, th, tp, tl][n])
S3 = Scene(e(1) + .3, bg3, dr3, [(e(1) + .25, (1060, 520, 1.12, -1.4)), (w(2, 2), (1100, 500, 1.04, .8)), (w(2, 5), (1000, 520, 1.02, -.6)), (e(2) + .3, (1000, 520, 1.06, .6))], into="up", depth=.4)

# ================================================================== 4. then three more hahas, to be safe
def dr4(c, t):
    t0, t3, ts = S4.t0, w(3, 1), w(3, 6)
    lk = dict(look=(.8, .2), seed=0, talk=t0 < t < e(3))
    fig(c, "him", 470, Y, 1.08, t, arm="phone", arm2="head", k=eo(u(t, ts - .2, .3)), eyes="closed" if t > ts else "wide", mouth="grin", brow="sad" if t > ts else "up", hold=held_phone, **lk)
    bigphone(c, 1240, 520, 560, 680)
    X = 1495; sc = 90 * eo(cl((t - t3) / .75, 0, 1)) * 3
    c.save(); c.clipRect(skia.Rect.MakeLTRB(960, 300, 1520, 850))
    for i, s_ in enumerate(["That was fun today", "Drinks sometime?", "haha", "no pressure", "lol."]): chat(c, s_, X if i else 990, 350 + 90 * i + (10 if i else 0) - sc, t, -1, "r" if i else "l", size=34 if not i else 36)
    for i in range(3): chat(c, "haha", X, 810 + 90 * i - sc, t, t3 + .25 * i, "r", hot=True, size=36)
    c.restore()
    # and then they spill out of the phone
    if t > ts - .1:
        g = np.random.default_rng(4)
        for i in range(14):
            q = u(t, ts - .1 + i * .06, 1.2)
            if q > 0: haha(c, 1240 + g.uniform(-260, 260) + 200 * q * g.uniform(-1, 1), 260 + 620 * q * q + 60 * i % 90, .8 + .3 * g.random(), g.uniform(-30, 30) + 90 * q, 1 - .4 * q)
    hn = 1 + sum(t > t3 + .25 * i for i in range(3)); counter(c, "HAHAS", str(hn), 240, 170, t, t0 + .05, 100, bump=t3 + .25 * (hn - 2) if hn > 1 else None)
    pill(c, "TO BE SAFE", 780, 250, t, ts, 52, hot=True, rot=-3)
S4 = Scene(e(2) + .3, bg3, dr4, [(e(2) + .25, (1000, 520, 1.06, 1.0)), (w(3, 1), (1120, 500, 1.04, -.6)), (w(3, 6), (960, 540, 1.02, .6)), (e(3) + .3, (960, 540, 1.08, -.6))], into="zoom", depth=.4)

# ================================================================== 5. I'm asking her out in bubble wrap
def bg5(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 960, 1700), F("#1A1418")); c.drawRect(skia.Rect.MakeLTRB(960, -500, 2700, 1700), F("#100D12"))
    c.drawRect(skia.Rect.MakeLTRB(-700, Y, 2700, 1700), F("#0E0C10")); line(c, -700, Y, 2700, Y, S(G4, 5)); stars(c, 7, 50, 600)
def dr5(c, t):
    t0, tb = S5.t0, w(4, 5)
    sh = 6 * osc(t, 7) * (t > t0 + .3)
    lk = dict(look=(.8, 0), seed=0, talk=t0 < t < e(4))
    fig(c, "him", 560 + sh, Y, 1.05, t, arm=((-84, 158), (175, -20), 1, -1), eyes="closed", mouth="grin", brow="sad", hold=lambda c, q, x, y: held_phone(c, q, x + 18, y + 20) if q > 0 else None, **lk)
    with head(c, 560 + sh, Y, 1.05, t, **lk): crash_helmet(c, eo(u(t, t0 + .1, .35)))
    wrap_suit(c, 560, Y, 1.05, eo(u(t, tb - .3, .35)), sh, t)
    if t > tb: [burst(c, 560 + 90 * math.cos(i * 2.1), 500 + 80 * math.sin(i * 1.7), t, tb + .1 + i * .2, 6, 60, .3, IVORY, seed=i) for i in range(4)]
    # she reads it, on her side of the city
    fig(c, "her", 1440, Y, 1.0, t, arm="phone", eyes="flat", mouth="flat", brow="up", look=(-.2, .4), hold=held_phone, seed=2)
    c.save(); c.translate(1560, 360); text(c, "?", 0, 0, 120, G5); c.restore()
    pill(c, "BUBBLE WRAP", 560, 200, t, tb, 56, hot=True, rot=-3)
    line(c, 960, 140, 960, 1700, S(IVORY, 5))
S5 = Scene(e(3) + .3, bg5, dr5, [(e(3) + .25, (960, 540, 1.1, -1.6)), (w(4, 5), (900, 520, 1.04, .8)), (e(4) + .3, (940, 530, 1.1, -.6))], into="whip", d=-1, depth=.45)

# ================================================================== 6. I'd mean it, and say it plainly
def bg6(c):
    c.clear(col("#100D12")); c.drawCircle(960, 480, 760, radial(960, 480, 760, "#4A2232", .3)); stars(c, 83, 80, 900)
    c.drawRect(skia.Rect.MakeLTRB(-700, Y, 2700, 1700), F("#0E0C10")); line(c, -700, Y, 2700, Y, S(G4, 5))
def dr6(c, t):
    t0, tm, tp = S6.t0, w(5, 1), w(5, 6)
    spot(c, 960, -300, Y + 100, 60, 380, .2, "#E8A060")
    off = eo(u(t, tp - .1, .5))
    lk = dict(look=(0, -.1), seed=0, talk=t0 < t < e(5))
    fig(c, "him", 960, Y + 60, 1.2, t, arm="hips", arm2="cheer", k=eo(u(t, tp, .3)), eyes="open" if t < tm else "smug", mouth="smile" if t < tm else "smirk", brow="cocky", **lk)
    with head(c, 960, Y + 60, 1.2, t, **lk): crash_helmet(c, 1 - off) if off < .99 else None
    if 0 < off < 1:
        for i in range(6):
            a = -math.pi / 2 + (i - 2.5) * .5; d = 700 * off
            with at(c, 960 + d * math.cos(a), 560 + d * math.sin(a) + 900 * off * off, 1, 90 * off * (1 if i % 2 else -1), 1 - off):
                rr(c, -80, -90, 160, 180, 30, F(IVORY, .16)); rr(c, -80, -90, 160, 180, 30, S(IVORY, 5, .8))
                for j in range(3): c.drawCircle(-40 + 40 * j, 0, 15, S(IVORY, 3, .6))
    if off < .05: wrap_suit(c, 960, Y + 60, 1.2, 1, 0, t)
    burst(c, 960, 520, t, tp + .05, 20, 420, .6, seed=6)
    pill(c, "MEAN IT", 560, 300, t, tm + .05, 58, hot=True, rot=-3); pill(c, "PLAINLY", 1380, 300, t, tp, 56, hot=True, rot=3)
S6 = Scene(e(4) + .35, bg6, dr6, [(e(4) + .3, (960, 540, 1.14, 1.6)), (w(5, 1), (960, 540, 1.06, -.6)), (w(5, 6), (960, 520, 1.02, .6)), (e(5) + .3, (960, 520, 1.08, -.8))], into="lens", depth=.3)

# ================================================================== 7. step one: one plan. ramen on fifth.
def bg7(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 900), "#1A1420", "#0B090D")); bricks(c, y1=Y, a=.4)
    rr(c, 1040, 300, 760, 500, 12, F("#241C20")); c.drawCircle(1420, 560, 520, radial(1420, 560, 520, "#F1C98A", .16)); rr(c, 1040, 300, 760, 500, 12, S(IVORY, 6))
    for k in range(6): line(c, 1100 + 120 * k, 300, 1100 + 120 * k, 380, S(G4, 5)); rr(c, 1080 + 120 * k, 380, 40, 80, 10, F(WINE, .8))
    with at(c, 1420, 200): rr(c, -180, -50, 360, 100, 20, F("#120E14")); rr(c, -180, -50, 360, 100, 20, S(GOLD, 4)); text(c, "RAMEN", 0, 20, 60, GOLD, track=10)
    line(c, 380, Y, 380, 300, S(G4, 10)); rr(c, 250, 260, 260, 70, 10, F(G2)); rr(c, 250, 260, 260, 70, 10, S(IVORY, 4)); text(c, "FIFTH ST", 380, 308, 40, IVORY)
    c.drawRect(skia.Rect.MakeLTRB(-700, Y, 2700, 1700), F("#0E0C10")); line(c, -700, Y, 2700, Y, S(G4, 6))
def dr7(c, t):
    t0, to, tr = S7.t0, w(6, 2), w(6, 4)
    lk = dict(look=(1, -.1), seed=0, talk=t0 < t < e(6))
    fig(c, "him", 760, Y, 1.08, t, arm="hips", arm2="point", k=eo(u(t, tr - .2, .3)), eyes="happy", mouth="grin", brow="up", **lk)
    b = pop(t, tr - .05, .4)
    if b > .01:
        with at(c, 1420, 680, b): ramen(c, 0, 0, 1.0, t)
    pill(c, "STEP 1", 300, 200, t, t0 + .1, 56, hot=True, rot=-3)
    pill(c, "ONE PLAN", 760, 300, t, to, 54, hot=True, rot=3)
S7 = Scene(e(5) + .3, bg7, dr7, [(e(5) + .25, (960, 560, 1.12, -1.4)), (w(6, 2), (900, 520, 1.02, .6)), (w(6, 4), (1100, 540, 1.04, -.6)), (e(6) + .3, (1080, 540, 1.08, .6))], into="whip", depth=.5)

# ================================================================== 8. step two: one time. thursday, eight.
def bg8(c):
    c.clear(col("#0F0C11")); c.drawCircle(1200, 460, 700, radial(1200, 460, 700, "#3A1E2A", .3)); stars(c, 39, 60, 900)
    c.drawRect(skia.Rect.MakeLTRB(-700, Y, 2700, 1700), F("#0E0C10")); line(c, -700, Y, 2700, Y, S(G4, 5))
def dr8(c, t):
    t0, to, tth, te_ = S8.t0, w(7, 2), w(7, 4), w(7, 5)
    lk = dict(look=(.8, -.2), seed=0, talk=t0 < t < e(7))
    fig(c, "him", 480, Y, 1.08, t, arm="hips", arm2="point", k=eo(u(t, to, .3)), eyes="happy", mouth="smile", brow="up", **lk)
    k1 = pop(t, tth - .05, .4)
    if k1 > .01:
        with at(c, 1040, 520, k1, -4): calendar(c, 0, 0, 1.0)
    k2 = pop(t, tth + .2, .4)
    if k2 > .01:
        sp = 1 - eo(u(t, tth + .2, te_ - tth))
        with at(c, 1520, 520, k2, 3): clock(c, 0, 0, 180, t, 8 - 11 * sp, 0 - 60 * 11 * sp % 60)
    ring(c, 1520, 520, t, te_ + .05, 240, .5, GOLD)
    pill(c, "STEP 2", 300, 200, t, t0 + .1, 56, hot=True, rot=-3)
    pill(c, "ONE TIME", 1280, 200, t, to, 54, hot=True, rot=3)
S8 = Scene(e(6) + .3, bg8, dr8, [(e(6) + .25, (960, 560, 1.12, 1.2)), (w(7, 4), (1020, 520, 1.02, -.6)), (w(7, 5), (1060, 520, 1.04, .6)), (e(7) + .3, (1060, 520, 1.08, -.6))], into="up", depth=.4)

# ================================================================== 9. step three: no haha. a full stop.
def dr9(c, t):
    t0, tn, tf = S9.t0, w(8, 2), w(8, 5)
    bigphone(c, 1240, 520, 560, 680)
    X = 1495; msg = "Thursday at eight? haha"; n = len(msg) - int(cl((t - tn) / .6) * 5)
    rr(c, 990, 720, 500, 80, 36, F(G1)); text(c, msg[:n], 1010, 774, 36, IVORY, "bold", "l")
    if t > tf - .05:
        q = u(t, tf - .05, .3); x = 1010 + tw(msg[:n], 36, "bold") + 14
        c.drawCircle(x, lerp(200, 766, eo(q)), 13 + 40 * (1 - q), F(GOLD))
    burst(c, 1300, 770, t, tf + .25, 12, 160, .45, seed=9)
    lk = dict(look=(.8, .3), seed=0, talk=t0 < t < e(8))
    pr = max(0, osc(t, 3)) * (tn < t < tn + .6)
    fig(c, "him", 360, Y, 1.08, t, arm="hips", arm2=((-46, 128), (170, 230), 1, -1), k=eo(u(t, tn - .3, .3)), eyes="smug", mouth="smirk", brow="cocky", **lk)
    key_btn(c, 620, 820, 1.05, "DELETE", pr)
    pill(c, "STEP 3", 380, 200, t, t0 + .1, 56, hot=True, rot=-3)
    pill(c, "NO HAHA", 700, 360, t, tn, 50, rot=3); pill(c, "FULL STOP", 700, 500, t, tf + .1, 56, hot=True, rot=-2)
S9 = Scene(e(7) + .3, bg8, dr9, [(e(7) + .25, (960, 560, 1.1, -1.2)), (w(8, 2), (1000, 540, 1.04, .6)), (w(8, 5), (1040, 560, 1.06, -.6)), (e(8) + .3, (1020, 540, 1.08, .6))], into="zoom", depth=.4)

# ================================================================== 10. ramen on fifth, thursday at eight? I'd love to see you.
def dr10(c, t):
    t0, tr, tt, tl = S10.t0, w(9, 0), w(9, 3), w(9, 6)
    bigphone(c, 700, 520, 580, 680)
    X = 965
    chat(c, "Ramen on Fifth,", X, 480, t, tr - .05, "r", hot=True, size=36, typed=True)
    chat(c, "Thursday at eight?", X, 570, t, tt - .05, "r", hot=True, size=36, typed=True)
    chat(c, "I'd love to see you.", X, 660, t, tl - .05, "r", hot=True, size=36, typed=True)
    sent = t > e(9) - .1
    if sent: text(c, "Sent", X - 10, 740, 28, G5, "bold", "r")
    lk = dict(look=(-.8, .1), seed=0, talk=t0 < t < e(9))
    fig(c, "him", 1450, Y, 1.08, t, arm="phone", arm2="cheer", k=eo(u(t, e(9) - .2, .3)), eyes="happy", mouth="smile" if not sent else "grin", brow="up", hold=held_phone, **lk)
    pill(c, "PLAIN", 1450, 260, t, tt, 54, hot=True, rot=3)
    if sent:
        q = u(t, e(9) - .1, .6)
        if q < 1:
            with at(c, lerp(980, 1700, eo(q)), lerp(700, 180, eo(q)), 1, -30, 1 - q): c.drawPath(path([(-40, -20), (50, 0), (-40, 20), (-20, 0)]), F(GOLD))
S10 = Scene(e(8) + .3, bg2, dr10, [(e(8) + .25, (820, 520, 1.1, 1.4)), (w(9, 3), (800, 500, 1.02, -.6)), (w(9, 6), (900, 520, 1.02, .6)), (e(9) + .3, (980, 520, 1.06, -.6))], into="up", depth=.4)

# ================================================================== 11. she answers in a minute. yes! I'm starving.
def bg11(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 900), "#1D161B", "#0C0A0D")); bricks(c, y1=Y, a=.35)
    line(c, 240, Y, 240, 300, S(G3, 10)); c.drawPath(path([(180, 300), (300, 300), (270, 230), (210, 230)]), F(G5)); c.drawCircle(240, 300, 300, radial(240, 300, 300, "#F1C98A", .2))
    c.drawRect(skia.Rect.MakeLTRB(-700, Y, 2700, 1700), F("#0E0C10")); line(c, -700, Y, 2700, Y, S(G4, 6))
def dr11(c, t):
    t0, tm, ty, ts = S11.t0, w(10, 4), w(10, 5), w(10, 7)
    m = int(cl((t - t0 - .2) / (tm - t0), 0, 1) * 60)
    counter(c, "SECONDS", str(m), 300, 170, t, t0 + .1, 100, bump=tm)
    fig(c, "her", 560, Y, 1.08, t, arm="phone", eyes="happy" if t > ty - .3 else "open", mouth="grin" if t > ty - .3 else "smile", brow="up", look=(.2, .4), hold=held_phone, seed=2)
    bigphone(c, 1300, 520, 580, 680, "ME")
    chat(c, "I'd love to see you.", 1565, 400, t, -1, "r", hot=True, size=34)
    if t > ty - .25: chat(c, "Yes! I'm starving.", 1035, 500, t, ty - .25, "l", size=38, typed=True)
    hearts(c, 1300, 800, t, ts + .1, 6, 110)
    pill(c, "A MINUTE", 760, 240, t, tm, 52, rot=-3)
S11 = Scene(e(9) + .35, bg11, dr11, [(e(9) + .3, (960, 540, 1.12, -1.6)), (w(10, 4), (900, 520, 1.04, .6)), (w(10, 5), (1100, 520, 1.04, -.6)), (e(10) + .3, (1080, 520, 1.1, .6))], into="lens", depth=.45)

# ================================================================== 12. a plain ask sounds sure; a haha sounds scared
def bg12(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 960, 1700), F("#19131A")); c.drawRect(skia.Rect.MakeLTRB(960, -500, 2700, 1700), F("#0C0A0E")); stars(c, 45, 60, 700)
    line(c, -700, Y, 2700, Y, S(G3, 5))
def dr12(c, t):
    t0, ts, th, tsc = S12.t0, w(11, 4), w(11, 5), w(11, 8)
    fig(c, "him", 470, Y, 1.06, t, arm="hips", eyes="smug", mouth="smirk", brow="cocky", look=(.3, -.2), talk=t0 < t < th)
    bubble(c, "Thursday at eight?", 520, 380, t, t0 + .15, 44, hot=True, tail=-60, cps=30)
    pill(c, "SURE", 480, 800, t, ts, 56, hot=True, rot=-2)
    a = eo(u(t, th - .15, .3)); sh = 5 * osc(t, 8)
    if a > .01:
        fig(c, "him", 1440 + sh, Y, 1.0, t, arm="phone", eyes="wide", mouth="grin", brow="sad", hold=held_phone, a=a, talk=th < t < e(11))
        with head(c, 1440 + sh, Y, 1.0, t): crash_helmet(c, a)
        wrap_suit(c, 1440, Y, 1.0, a, sh, t)
        bubble(c, "haha no pressure lol", 1450, 300, t, th, 40, tail=0, cps=30)
    pill(c, "SCARED", 1440, 800, t, tsc, 56, rot=3)
    line(c, 960, 140, 960, 1700, S(IVORY, 5))
S12 = Scene(e(10) + .3, bg12, dr12, [(e(10) + .25, (880, 540, 1.08, 1.4)), (w(11, 4), (900, 530, 1.02, -.6)), (w(11, 5), (1020, 530, 1.02, .6)), (e(11) + .3, (1000, 530, 1.06, -.8))], into="whip", d=-1, depth=.4)

# ================================================================== 13. cut the haha. ask like you mean it.
def bg13(c):
    c.clear(col("#0B090D")); c.drawCircle(960, 460, 760, radial(960, 460, 760, "#4A2232", .3)); stars(c, 71, 100, 1100)
def dr13(c, t):
    t0, tc, tm = S13.t0, w(12, 0), w(12, 6)
    cut = eo(u(t, tc + .1, .35))
    # the haha, cut in two
    with at(c, 600 - 60 * cut, 420 + 100 * cut * cut, 1.6, -20 * cut, 1 - .6 * cut):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-300, -300, 0, 300)); haha(c, 0, 0, 1.6, 0); c.restore()
    with at(c, 600 + 60 * cut, 420 + 120 * cut * cut, 1.6, 25 * cut, 1 - .6 * cut):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, -300, 300, 300)); haha(c, 0, 0, 1.6, 0); c.restore()
    sx = key(t, [(t0, 160.0), (tc + .1, 420.0)], lambda q: eo(q)); scissors(c, sx, 420, 1.4, .8 * abs(osc(t, 2.2)) if t < tc + .2 else 0)
    pill(c, "CUT THE HAHA", 560, 210, t, tc, 52, rot=-3)
    m = pop(t, tm - .05, .35)
    if m > .01:
        with at(c, 1420, 440, m): chat(c, "Thursday at eight?", 220, 0, t, -1, "r", hot=True, size=44)
    pill(c, "MEAN IT", 1420, 240, t, tm + .05, 58, hot=True, rot=3)
    fig(c, "him", 960, 1200, 1.15, t, arm="hips", arm2="cheer", k=eo(u(t, tm, .3)), eyes="smug" if t < tm else "happy", mouth="smirk" if t < tm else "grin", brow="cocky", look=(0, -.3), talk=t0 < t < e(12))
    burst(c, 1420, 440, t, tm + .15, 16, 300, .5, seed=13)
S13 = Scene(e(11) + .35, bg13, dr13, [(e(11) + .3, (960, 560, 1.14, 1.6)), (w(12, 0), (800, 520, 1.04, -.6)), (w(12, 6), (1060, 520, 1.02, .6)), (e(12) + .3, (1000, 530, 1.08, -.8))], into="lens", depth=.3)

# ================================================================== 14. the end card (the same in every film)
S14 = follow_scene(e(12) + .4, w(13, 1), w(13, 4), w(13, 8), e(13), DUR)

SC = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14]
# her interest: it falls with every hedge and climbs with every plain step
HUD = [(w(0, 5), 70), (w(2, 2), 60), (w(2, 4), 50), (w(2, 5), 42), (w(3, 1), 30), (w(4, 5), 16), (w(5, 1), 30), (w(6, 4), 44),
       (w(7, 5), 56), (w(8, 5), 68), (w(9, 9), 84), (w(10, 5), 100)]
def hud(c, t): meter(c, t, "HER INTEREST", HUD, S14.t0 - .1)

MB = []

# ================================================================== the cover, drawn upright (1080x1920) under the title
def cover_art(c):
    t = 2.0; c.save(); c.translate(540, 1100); c.translate(-960, -560); bg6(c); c.restore()
    fig(c, "him", 540, 1660, 2.2, t, arm="hips", arm2="cheer", k=1, eyes="happy", mouth="grin", brow="cocky", look=(0, -.2))
    scissors(c, 540, 520, 1.3, .5, -20)

MOVIE = Movie(SC, PAGES, DUR, hud, MB); render_frame = MOVIE.frame
def frame(t): return MOVIE.frame(t, ui=SHOW_TEXT)

if __name__ == "__main__": L.stills(MOVIE, sys.argv[1:], HERE)        # python film.py 0.5 2 4 ... -> still.png
