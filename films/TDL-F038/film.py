"""Law 37: Offer your hand. LENS standard (founder, 2026-12-30), built from films/TDL-F032.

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
HIMF, HERF = "#6A1526", SKIN; Y = 900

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

def open_hand(c, x, y, s=1.0, rot=0.0, him=True, glow=0.0, a=1.0):
    """an open hand, palm up, fingers pointing to +x: the offer"""
    fill, ol = (HIMF, GOLD) if him else (HERF, G5)
    with at(c, x, y, s, rot, a):
        if glow > .01: c.drawCircle(24, -4, 120, radial(24, -4, 120, GOLD, .5 * glow))
        for k in range(4):                                              # fingers, the back one first
            ln = (54, 62, 60, 50)[k]; y0 = -10 + 6.5 * k; rr(c, 10, y0, ln, 11, 5.5, S(ol, 8)); rr(c, 10, y0, ln, 11, 5.5, F(fill))
        rr(c, -30, -12, 52, 32, 13, S(ol, 8)); rr(c, -30, -12, 52, 32, 13, F(fill))
        with at(c, 0, -8, 1, -28): rr(c, -8, -30, 17, 34, 8.5, S(ol, 8)); rr(c, -8, -30, 17, 34, 8.5, F(fill))
def clasp(c, x, y, s=1.0):
    """his hand in hers"""
    with at(c, x, y, s):
        c.drawCircle(0, 0, 80, radial(0, 0, 80, GOLD, .35))
        rr(c, -30, -16, 56, 34, 15, S(G5, 9)); rr(c, -30, -16, 56, 34, 15, F(HERF))
        rr(c, -22, -26, 50, 34, 15, S(GOLD, 9)); rr(c, -22, -26, 50, 34, 15, F(HIMF))
def her_hand(c, x, y, s=1.0, rot=0.0):
    """her hand resting flat on the bench"""
    with at(c, x, y, s, rot):
        p = skia.Path(); p.moveTo(-70, 0); p.cubicTo(-60, -34, 20, -40, 60, -18); p.cubicTo(80, -10, 84, 0, 70, 2); p.close(); c.drawPath(p, S(G5, 8)); c.drawPath(p, F(HERF))
        for k in range(3): line(c, 10 + 14 * k, -22 + 3 * k, 52 + 8 * k, -8 + 2 * k, S(G4, 3))
def spy_hand(c, x, y, s, t, step, shades=1.0, hat=1.0, a=1.0, freeze=False):
    """my hand as a spy: walking on two fingers, sunglasses, a tiny fedora. (x, y) = where the fingertips touch"""
    with at(c, x, y, s, 0, a):
        bo = 0 if freeze else 6 * abs(osc(step / (2 * math.pi), 1))
        for q in (-1, 1):
            ph = step + (0 if q < 0 else math.pi); fx = q * 26 + 30 * math.sin(ph); fy = -max(0, math.cos(ph)) * 22 * (0 if freeze else 1)
            kn = (q * 20 + 14 * math.sin(ph), -60 - bo); p = skia.Path(); p.moveTo(q * 22, -100 - bo); p.quadTo(kn[0] + 18, kn[1], fx, fy); c.drawPath(p, S(GOLD, 44)); c.drawPath(p, S(HIMF, 28))
        p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(-78, -200 - bo, 82, -86 - bo), 46, 46); c.drawPath(p, S(GOLD, 9)); c.drawPath(p, F(HIMF))
        for k in range(2): c.drawCircle(86, -120 + 26 * k - bo, 20, S(GOLD, 9)); c.drawCircle(86, -120 + 26 * k - bo, 20, F(HIMF))     # curled fingers
        rr(c, -64, -232 - bo, 26, 56, 12, S(GOLD, 9)); rr(c, -64, -232 - bo, 26, 56, 12, F(HIMF))                                      # the thumb
        if shades > .01:
            with at(c, 6, -150 - bo, back(min(1, shades))):
                for q in (-1, 1): rr(c, q * 34 - 26, -16, 52, 34, 12, F("#070608")); rr(c, q * 34 - 26, -16, 52, 34, 12, S(GOLD, 4))
                line(c, -8, -6, 8, -6, S(GOLD, 4)); line(c, -60, -6, -76, -12, S(GOLD, 4))
        if hat > .01:
            with at(c, 0, -206 - bo - 80 * (1 - min(1, hat)), 1, -8):
                c.drawOval(skia.Rect.MakeLTRB(-92, -14, 92, 14), F(G2)); c.drawOval(skia.Rect.MakeLTRB(-92, -14, 92, 14), S(G5, 4))
                rr(c, -54, -70, 108, 64, 20, F(G2)); rr(c, -54, -70, 108, 64, 20, S(G5, 4)); c.drawRect(skia.Rect.MakeLTRB(-54, -24, 54, -10), F(WINE))
def fedora(c, k=1.0, off=(0, 0), spin=0.0):
    """a spy's hat, in a head's frame"""
    if k <= .01: return
    with at(c, off[0], -50 + off[1], 1, -6 + spin, k):
        c.drawOval(skia.Rect.MakeLTRB(-86, -14, 86, 14), F(G2)); c.drawOval(skia.Rect.MakeLTRB(-86, -14, 86, 14), S(G5, 4))
        rr(c, -50, -72, 100, 66, 22, F(G2)); rr(c, -50, -72, 100, 66, 22, S(G5, 4)); c.drawRect(skia.Rect.MakeLTRB(-50, -26, 50, -12), F(WINE))
def shades(c, k=1.0, off=(0, 0), spin=0.0):
    if k <= .01: return
    with at(c, off[0], -4 + off[1], 1, spin, k):
        for q in (-1, 1): rr(c, q * 21 - 17, -11, 34, 24, 9, F("#070608")); rr(c, q * 21 - 17, -11, 34, 24, 9, S(GOLD, 3.5))
        line(c, -4, -4, 4, -4, S(GOLD, 3.5))
def sweat(c, t):
    for i in range(2):
        q = (t * 1.3 + i * .5) % 1; y = -40 + 60 * q
        p = skia.Path(); x = 58 + 10 * i; p.moveTo(x, y - 14); p.quadTo(x + 9, y, x, y + 6); p.quadTo(x - 9, y, x, y - 14); c.drawPath(p, F("#CFE0E6", 1 - q))
def bench(c, x, y, s=1.0, rot=0.0):
    """a park bench; y = the ground, the seat is 212 * s above it"""
    with at(c, x, y, s, rot):
        for q in (-1, 1): line(c, q * 250, 0, q * 240, -212, S(G4, 12)); line(c, q * 250, -212, q * 262, -420, S(G4, 10))
        rr(c, -330, -232, 660, 30, 8, F(G3)); rr(c, -330, -232, 660, 30, 8, S(G5, 3.5))
        for k in range(2): rr(c, -320, -410 + 56 * k, 640, 30, 8, F(G2)); rr(c, -320, -410 + 56 * k, 640, 30, 8, S(G5, 3))
def seat(c, x, y, s=1.0, rot=0.0):
    """the bench's seat again, drawn over the hips of whoever sits on it"""
    with at(c, x, y, s, rot): rr(c, -330, -222, 660, 16, 6, F(G3)); rr(c, -330, -222, 660, 16, 6, S(G5, 3))
def lamp(c, x, y, h=560, lit=1.0):
    line(c, x, y, x, y - h, S(G3, 12)); c.drawPath(path([(x - 44, y - h), (x + 44, y - h), (x + 26, y - h - 56), (x - 26, y - h - 56)]), F(G5))
    c.drawCircle(x, y - h + 6, 20, F(GOLDHI, lit)); c.drawCircle(x, y - h + 10, 260, radial(x, y - h + 10, 260, "#F1C98A", .2 * lit))
def traffic(c, x, y, walk, n=None):
    """the pedestrian light: a red hand, or the walking man and the seconds left"""
    line(c, x, y, x, y - 540, S(G3, 14)); rr(c, x - 70, y - 700, 140, 170, 18, F("#0B090D")); rr(c, x - 70, y - 700, 140, 170, 18, S(IVORY, 5))
    if walk:
        cx, cy = x, y - 615; c.drawCircle(cx, cy, 80, radial(cx, cy, 80, IVORY, .25)); c.drawCircle(cx, cy - 40, 12, F(IVORY))
        for a0, a1 in ((0, 1), (1, 1.6)): pass
        line(c, cx, cy - 26, cx - 4, cy + 14, S(IVORY, 11)); line(c, cx - 4, cy + 14, cx - 22, cy + 46, S(IVORY, 10)); line(c, cx - 4, cy + 14, cx + 18, cy + 46, S(IVORY, 10))
        line(c, cx, cy - 18, cx - 24, cy + 2, S(IVORY, 9)); line(c, cx, cy - 18, cx + 22, cy - 2, S(IVORY, 9))
        if n is not None: text(c, str(n), x, y - 470, 44, GOLD)
    else:
        cx, cy = x, y - 615; c.drawCircle(cx, cy, 80, radial(cx, cy, 80, WINE, .35)); rr(c, cx - 26, cy - 24, 52, 56, 14, F("#C43A4E"))
        for k in range(4): rr(c, cx - 26 + 14 * k, cy - 52, 11, 34, 5, F("#C43A4E"))
def street(c, curb=None):
    """night street: skyline, a lit window or two, the pavement; a curb and a crossing from x = curb"""
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 900), "#1A1420", "#0B090D")); stars(c, 17, 70, 300)
    skyline(c, 23, 880, 160, 470, "#141118"); c.drawRect(skia.Rect.MakeLTRB(-700, Y, 2700, 1700), F("#100E12")); line(c, -700, Y, curb or 2700, Y, S(G4, 6))
    if curb:
        c.drawRect(skia.Rect.MakeLTRB(curb, Y + 26, 2700, 1700), F("#0B090D")); line(c, curb, Y, curb, Y + 26, S(G4, 6)); line(c, curb, Y + 26, 2700, Y + 26, S(G3, 5))
        for k in range(7): rr(c, curb + 60 + 130 * k, Y + 40, 80, 26, 4, F(IVORY, .22))
def park(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 900), "#19131C", "#0B090D")); stars(c, 61, 110, 520)
    c.drawCircle(1620, 190, 80, F("#E7DED0")); c.drawCircle(1620, 190, 280, radial(1620, 190, 280, "#E7DED0", .14))
    for x, r, h in ((140, 190, 420), (420, 150, 330), (1880, 210, 460), (2240, 170, 360)):
        line(c, x, Y, x, Y - h, S(G1, 30)); c.drawCircle(x, Y - h - r * .6, r, F("#120F15")); c.drawCircle(x, Y - h - r * .6, r, S(G2, 4))
    c.drawRect(skia.Rect.MakeLTRB(-700, Y, 2700, 1700), F("#0E0C10")); line(c, -700, Y, 2700, Y, S(G4, 6))
def walkers(c, t, t0, y=Y, s=.78, n=5, speed=260, a=1.0):
    """grey people walking past"""
    for i in range(n):
        who = ["f1", "f2", "f3", "f5", "f4", "f6"][i % 6]; x = -300 + ((t - t0) * speed + i * 470) % 2500
        fig(c, who, x, y, s, t, legs="walk", step=t * 6 + i, eyes="open", mouth="flat", look=(1, 0), dim=.55, seed=i + 5, a=a)
def hands_meet(X1, X2, px, py, s):
    """arm targets for his right hand and her left hand to meet at (px, py)"""
    a = ((-84, 158), ((px - X1) / s, (py - Y) / s + 372), 1, -1); b = (((px - X2) / s, (py - Y) / s + 372), (84, 158), 1, -1); return a, b
def hearts(c, x, y, t, t0, n=6, spread=60):
    for i in range(n):
        k_ = u(t, t0 + i * .12, 1.1)
        if 0 < k_ < 1:
            with at(c, x + (spread + 30 * (i % 3)) * (1 if i % 2 else -1), y - 260 * k_, .55 + .2 * (i % 2), 10 * math.sin(i), 1 - k_): c.drawPath(L.heart(), F(GOLD))
def qmark(c, x, y, s, t, color=GOLD, a=1.0):
    with at(c, x, y, s * (1 + .05 * osc(t, 1.3)), 6 * osc(t, .7), a): text(c, "?", 0, 60, 170, color)

# ================================================================== 1. how to hold her hand on a first date
def bg1(c): street(c)
def dr1(c, t):
    off = -190 * t
    for i in range(6): lamp(c, (300 + i * 560 + off) % 3360 - 500, Y)
    X1, X2, s = 760, 1090, 1.02
    reach = 150 + 10 * osc(t, 3.3) + 14 * eo(u(t, w(0, 4) - .2, .5))
    lk = dict(look=(.6, .2), seed=0, legs="walk", talk=0 < t < e(0))
    fig(c, "her", X2, Y, s, t, legs="walk", step=t * 6 + math.pi, eyes="open", mouth="smile", brow="up", look=(1, -.1), seed=2)
    fig(c, "him", X1, Y, s, t, arm=((-84, 158), (reach, 150), 1, -1), step=t * 6, eyes="wide", mouth="flat", brow="up", **lk)
    with head(c, X1, Y, s, t, **lk): sweat(c, t)
    hx = X1 + s * (reach + 22); gx = X2 - 84 * s
    if t > w(0, 4) - .1:
        k = eo(u(t, w(0, 4) - .1, .3)); yy = Y - 212 * s
        for i in range(4):
            q = (i + .5) / 4
            if q < k: c.drawCircle(lerp(hx, gx, q), yy, 5, F(GOLD))
        ring(c, (hx + gx) / 2, yy, t, w(0, 4), 120, .5, GOLD)
    pill(c, "HER HAND", 930, 790, t, w(0, 4) - .05, 48, hot=True, rot=-3)
    pill(c, "FIRST DATE", 1530, 230, t, w(0, 7), 50, rot=3)
S1 = Scene(0, bg1, dr1, [(0, (920, 560, 1.16, -1.2)), (w(0, 4), (930, 620, 1.3, .8)), (w(0, 7), (980, 560, 1.1, -.6)), (e(0) + .3, (960, 560, 1.14, .6))], depth=.5)

# ================================================================== 2. if I wanted her hand in mine, I wouldn't sneak it
def bg2(c):
    wall(c, "#1C151A", BG0, Y); bricks(c, y1=Y, a=.55); lamp(c, 1700, Y, 600)
def dr2(c, t):
    t0, tm, ts = S2.t0, w(1, 4), w(1, 7)
    # she on a bench at the right, looking at the moon; me tiptoeing in from the left, dressed as a spy
    bench(c, 1480, Y, .8); fig(c, "her", 1540, Y, .82, t, legs="sit", arm="down", eyes="open", mouth="smile", brow="up", look=(.4, -.5), seed=3)
    x = key(t, [(t0, 380.0), (ts + .4, 820.0)], lambda q: q); caught = t > ts + .1
    lk = dict(look=(1, 0), seed=1, legs="walk", talk=t0 < t < e(1))
    fig(c, "him", x, Y, 1.05, t, arm="hips", arm2=((-46, 128), (150, 70), 1, -1), k=eo(u(t, t0 + .1, .4)), step=(t - t0) * 3, eyes="smug" if not caught else "wide", mouth="smirk" if not caught else "o", brow="cocky" if not caught else "up", **lk)
    with head(c, x, Y, 1.05, t, **lk): fedora(c, 1); shades(c, 1)
    sw = 15 * osc(t, .35); spot(c, 1100 + 300 * osc(t, .4), -200, Y, 30, 160, .12)
    pill(c, "HER HAND", 1400, 330, t, tm - .05, 48, rot=3)
    hearts(c, 1440, 560, t, tm, 4, 40)
    cross(c, x + 20, 560, 170, t, ts + .1, 22); pill(c, "SNEAK IT?", 520, 230, t, ts, 58, hot=True, rot=-3)
S2 = Scene(e(0) + .3, bg2, dr2, [(e(0) + .25, (900, 560, 1.12, 1.4)), (w(1, 4), (1100, 540, 1.04, -.6)), (w(1, 7), (860, 540, 1.1, .8)), (e(1) + .3, (880, 540, 1.14, -.6))], into="whip", depth=.5)

# ================================================================== 3. the slow creep, the fake yawn, the accidental brush
def bg3(c): park(c); bench(c, 960, Y, 1.0); lamp(c, 380, Y, 620)
def dr3(c, t):
    t0, tc, ty, tb = S3.t0, w(2, 2), w(2, 5), w(2, 7)
    X1, X2 = 800, 1100
    n = 1 + (t > w(2, 3)) + (t > w(2, 6))
    # 1: the creep (the hand inches along the seat), 2: the yawn (arms up, then over her shoulders), 3: the brush
    if n == 1: cr = 40 + 80 * u(t, t0 + .2, w(2, 3) - t0 - .2); A = ((-84, 158), (cr + 4 * osc(t, 5), 160 - 4 * abs(osc(t, 5))), 1, -1); eyes, mouth = "smug", "smirk"
    elif n == 2:
        up = eo(u(t, w(2, 3), .35)); dn = eo(u(t, ty + .3, .4))
        A = arms(arms("down", "up", up), ((-84, 158), (260, 10), -1, 1), dn); eyes, mouth = ("closed", "o") if t < ty + .35 else ("smug", "smile")
    else:
        sw = eo(u(t, w(2, 6), .3)); A = ((-84, 158), (lerp(200, 150, sw), lerp(60, 160, sw)), 1, -1); eyes, mouth = "open", "flat"
    lk = dict(look=(.5, 0), seed=1, legs="sit", talk=t0 < t < e(2))
    uneasy = u(t, tc, tb - tc + .3)
    fig(c, "her", X2, Y, 1.0, t, legs="sit", arm=((-96, 160), (84, 158), 1, -1), eyes="open" if uneasy < .5 else "flat", mouth="smile" if uneasy < .3 else "flat", brow="up" if uneasy < .6 else "flat", look=(-.7, .3) if n == 3 else (-.4, 0), rot=4 * uneasy, seed=3)
    fig(c, "him", X1, Y, 1.0, t, arm=A, eyes=eyes, mouth=mouth, brow="cocky", **lk,
        hold=(lambda c, q, x, y: spy_hand(c, x + 10, y + 26, .22, t, t * 9, shades=0, hat=0) if q > 0 else None) if n == 1 else None)
    with head(c, X1, Y, 1.0, t, **lk): sweat(c, t) if n == 3 else None
    seat(c, 960, Y)
    counter(c, "ATTEMPTS", str(n), 330, 170, t, t0 + .1, 100, bump=[t0 + .1, w(2, 3), w(2, 6)][n - 1])
    pill(c, "SLOW CREEP", 560, 380, t, tc, 46, rot=-3, out=w(2, 3)); pill(c, "FAKE YAWN", 1480, 240, t, ty, 50, rot=3, out=w(2, 6) + .2); pill(c, "ACCIDENT?", 1440, 380, t, tb, 52, hot=True, rot=-2)
    if n == 3: burst(c, 990, 690, t, w(2, 6) + .28, 10, 120, .4, seed=3)
S3 = Scene(e(1) + .3, bg3, dr3, [(e(1) + .25, (960, 560, 1.12, -1.4)), (w(2, 2), (940, 600, 1.2, .8)), (w(2, 5), (1000, 500, 1.1, -.6)), (w(2, 7), (1000, 580, 1.2, .6)), (e(2) + .3, (1000, 580, 1.24, -.4))], into="up", depth=.5)

# ================================================================== 4. forty minutes of pinkie espionage
def bg4(c):
    park(c); c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), F("#000000", .35))
    rr(c, -700, 700, 3400, 90, 12, F(G3)); rr(c, -700, 700, 3400, 90, 12, S(G5, 5)); line(c, -700, 745, 2700, 745, S(G2, 3))
def dr4(c, t):
    t0, tf, te_ = S4.t0, w(3, 0), w(3, 4)
    q = u(t, t0, e(3) + .3 - t0); x = lerp(300, 1160, q)
    her_hand(c, 1500, 700, 2.2)
    # the red lasers of a heist, across the bench
    for k in range(3): line(c, 560 + 180 * k, 560, 760 + 180 * k, 700, S("#C43A4E", 3, .55 + .3 * osc(t, 2, k)))
    spy_hand(c, x, 700, 1.3, t, (t - t0) * 7)
    m = int(round(40 * eo(u(t, tf, e(3) - tf))))
    counter(c, "MINUTES", str(m), 320, 180, t, tf - .05, 110, bump=te_)
    pill(c, "ESPIONAGE", 1460, 260, t, te_, 60, hot=True, rot=3)
S4 = Scene(e(2) + .3, bg4, dr4, [(e(2) + .25, (900, 520, 1.1, 1.2)), (w(3, 4), (1060, 520, 1.04, -.8)), (e(3) + .3, (1120, 520, 1.1, .6))], into="zoom", depth=.35)

# ================================================================== 5. she thinks a spider is on the bench
def bg5(c): park(c); lamp(c, 380, Y, 620)
def dr5(c, t):
    t0, tsp, tb = S5.t0, w(4, 4), e(4) - .2
    jump = eo(u(t, t0 + .05, .3)); wob = 4 * osc(t, 3) * (1 - u(t, tb + .3, .6))
    bench(c, 960, Y, 1.0, wob)
    # she's up on the bench; I freeze, my hand still dressed as a spy
    fig(c, "her", 1180, Y - 212 - 30 * math.sin(math.pi * u(t, t0, .4)) * (t < t0 + .4), 1.0, t, arm="down", arm2="up", k=jump, eyes="wide", mouth="o", brow="up", look=(-.8, .5), seed=3)
    lk = dict(look=(.6, .1), seed=1, legs="sit")
    fig(c, "him", 780, Y, 1.0, t, arm=((-84, 158), (150, 160), 1, -1), eyes="wide", mouth="o" if t > tsp else "flat", brow="up", **lk, talk=t0 < t < e(4))
    seat(c, 960, Y, 1.0, wob); spy_hand(c, 930, Y - 212 - 24, .42, t, 0, freeze=True)
    bubble(c, "A spider?!", 1420, 470, t, tsp - .12, 56, hot=True, tail=-150, cps=20)
    burst(c, 1160, 420, t, t0 + .1, 14, 240, .5, seed=5)
    pill(c, "SPIDER", 560, 240, t, tsp + .1, 58, hot=True, rot=-3)
    cross(c, 930, Y - 330, 90, t, tb + .05, 16)
S5 = Scene(e(3) + .3, bg5, dr5, [(e(3) + .25, (1000, 520, 1.1, -1.6)), (w(4, 4), (1020, 500, 1.04, .8)), (e(4), (960, 560, 1.12, -.6)), (e(4) + .3, (960, 560, 1.16, .6))], into="whip", d=-1, depth=.45)

# ================================================================== 6. I'd offer it. out in the open.
def bg6(c):
    c.clear(col("#100D12")); c.drawCircle(960, 480, 760, radial(960, 480, 760, "#4A2232", .3)); stars(c, 83, 80, 900)
    c.drawRect(skia.Rect.MakeLTRB(-700, Y, 2700, 1700), F("#0E0C10")); line(c, -700, Y, 2700, Y, S(G4, 5))
def dr6(c, t):
    t0, to, top = S6.t0, w(5, 1), w(5, 6)
    spot(c, 960, -300, Y + 100, 60, 380, .2, "#E8A060")
    out = eo(u(t, to - .25, .4)); gl = eo(u(t, to, .3)) * (1 + .15 * osc(t, 1.2))
    lk = dict(look=(.5, .1), seed=0, talk=t0 < t < e(5))
    fig(c, "him", 880, Y + 70, 1.22, t, arm=arms("fold", ((-84, 158), (175, 60), 1, -1), out), eyes="happy", mouth="smile", brow="up",
        hold=lambda c, q, x, y: open_hand(c, x + 6, y - 6, 1.35, 0, glow=gl) if q > 0 and out > .5 else None, **lk)
    fly = u(t, w(5, 3), .8)
    with head(c, 880, Y + 70, 1.22, t, **lk):
        fedora(c, 1 - fly, (260 * fly, -300 * fly + 160 * fly * fly), 200 * fly); shades(c, 1 - fly, (-220 * fly, -240 * fly + 150 * fly * fly), -160 * fly)
    if t > to: ring(c, 1150, 580, t, to + .05, 180, .5, GOLD)
    pill(c, "OFFER IT", 1440, 330, t, to + .05, 60, hot=True, rot=3); pill(c, "IN THE OPEN", 1440, 470, t, top, 48, rot=-2)
S6 = Scene(e(4) + .35, bg6, dr6, [(e(4) + .3, (960, 540, 1.14, 1.6)), (w(5, 1), (1060, 540, 1.06, -.6)), (w(5, 6), (1080, 520, 1.02, .6)), (e(5) + .3, (1080, 520, 1.08, -.8))], into="lens", depth=.3)

# ================================================================== 7. step one: pick a moment. a curb. a crowd.
CURB = 1260
def bg7(c): street(c, CURB)
def dr7(c, t):
    t0, tm, tc, tcr = S7.t0, w(6, 4), w(6, 6), w(6, 8)
    if t > tcr - .1: walkers(c, t, tcr - 1.2, Y, .74, 5, 330, eo(u(t, tcr - .1, .3)))
    traffic(c, 1560, Y, False)
    fig(c, "her", 1120, Y, 1.02, t, arm="down", eyes="open", mouth="smile", brow="up", look=(.6, -.1), seed=2)
    fig(c, "him", 860, Y, 1.02, t, arm="hips", eyes="happy", mouth="smile", brow="up", look=(1, -.1), talk=t0 < t < e(6))
    pill(c, "STEP 1", 300, 200, t, t0 + .1, 56, hot=True, rot=-3)
    pill(c, "THE MOMENT", 1500, 200, t, tm, 52, rot=3)
    if t > tc - .05:
        k = eo(u(t, tc - .05, .3)); bx = CURB + 90; by = Y - 60 - 14 * abs(osc(t, 1.4))
        with at(c, bx, by, k): c.drawPath(path([(-30, -70), (30, -70), (30, -20), (56, -20), (0, 24), (-56, -20), (-30, -20)]), F(GOLD))
        pill(c, "CURB", CURB + 110, Y - 200, t, tc, 44, hot=True, rot=-2)
    pill(c, "CROWD", 480, 420, t, tcr + .05, 48, rot=-3)
S7 = Scene(e(5) + .3, bg7, dr7, [(e(5) + .25, (960, 560, 1.12, -1.4)), (w(6, 4), (1000, 520, 1.02, .6)), (w(6, 6), (1140, 580, 1.14, -.6)), (w(6, 8), (900, 540, 1.02, .6)), (e(6) + .3, (920, 540, 1.06, -.6))], into="whip", depth=.5)

# ================================================================== 8. step two: palm up. "come on. this way."
def dr8(c, t):
    t0, tp, tc = S8.t0, w(7, 2), w(7, 4)
    traffic(c, 1560, Y, True, max(1, 9 - int((t - t0) * 2)))
    out = eo(u(t, tp - .2, .35)); gl = eo(u(t, w(7, 3), .3))
    lk = dict(look=(1, -.1), seed=0, talk=t0 < t < e(7))
    fig(c, "him", 860, Y, 1.08, t, arm=arms("hips", ((-46, 128), (150, 70), 1, -1), out), eyes="happy", mouth="smile", brow="up",
        hold=lambda c, q, x, y: open_hand(c, x + 4, y - 6, 1.2, 0, glow=gl) if q > 0 and out > .5 else None, **lk)
    sees = t > w(7, 3)
    fig(c, "her", 1250, Y, 1.05, t, arm="down", eyes="open", mouth="smile" if not sees else "grin" if t > tc + .4 else "o", brow="up", look=(-.6, .5) if sees and t < tc + .3 else (-1, -.1), seed=2)
    bubble(c, "Come on. This way.", 880, 380, t, tc - .08, 50, hot=True, tail=60, cps=20)
    pill(c, "STEP 2", 430, 200, t, t0 + .1, 56, hot=True, rot=-3)
    pill(c, "PALM UP", 1080, 560, t, w(7, 3), 46, rot=3, out=tc)
S8 = Scene(e(6) + .3, bg7, dr8, [(e(6) + .25, (1020, 560, 1.14, 1.2)), (w(7, 3), (1040, 580, 1.18, -.6)), (w(7, 4), (980, 520, 1.08, .6)), (e(7) + .3, (980, 520, 1.12, -.6))], into="up", depth=.5)

# ================================================================== 9. step three: let her choose
def bg9(c):
    c.clear(col("#0E0B10")); c.drawCircle(1300, 460, 700, radial(1300, 460, 700, "#3A1E2A", .35)); stars(c, 29, 60, 900)
    c.drawRect(skia.Rect.MakeLTRB(-700, Y, 2700, 1700), F("#0E0C10")); line(c, -700, Y, 2700, Y, S(G4, 5))
def dr9(c, t):
    t0, tch = S9.t0, w(8, 4)
    # my hand stays where it is: open, still, not chasing
    open_hand(c, 380, 620, 4.2, 0, glow=.6 + .2 * osc(t, 1.1))
    spot(c, 1340, -300, Y + 80, 40, 300, .18)
    fig(c, "her", 1340, Y + 40, 1.12, t, arm="down", arm2="fold", k=eo(u(t, t0 + .3, .4)), eyes="open", mouth="smile", brow="up", look=(-.8, .2), seed=2)
    qmark(c, 1340, 190, .9, t, GOLD, eo(u(t, t0 + .2, .3)))
    pill(c, "STEP 3", 300, 200, t, t0 + .1, 56, hot=True, rot=-3)
    pill(c, "HER CHOICE", 900, 330, t, tch, 58, hot=True, rot=-2)
S9 = Scene(e(7) + .3, bg9, dr9, [(e(7) + .25, (900, 540, 1.1, -1.2)), (w(8, 4), (960, 520, 1.02, .6)), (e(8) + .3, (980, 520, 1.06, -.6))], into="zoom", depth=.35)

# ================================================================== 10. if she takes it, great. if not, I keep walking. no fuss.
def bg10(c):
    street(c); c.drawRect(skia.Rect.MakeLTRB(960, -500, 2700, 1700), F("#000000", .25))
def dr10(c, t):
    t0, tg, tn, tf = S10.t0, w(9, 4), w(9, 5), w(9, 11)
    off = -200 * (t - t0)
    # left: she took it
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-700, -500, 960, 1700))
    for i in range(3): lamp(c, (100 + i * 520 + off) % 1560 - 300, Y, 520)
    A, B = hands_meet(360, 620, 490, Y - 210 * .86, .86)
    fig(c, "him", 360, Y, .86, t, arm=A, legs="walk", step=t * 6, eyes="happy", mouth="grin", brow="up", look=(.6, -.1), talk=t0 < t < tn)
    fig(c, "her", 620, Y, .86, t, arm=B, legs="walk", step=t * 6 + math.pi, eyes="happy", mouth="grin", brow="up", look=(-.5, -.1), seed=2)
    clasp(c, 490, Y - 210 * .86, .9)
    c.restore()
    # right: she didn't; I put my hand away and keep walking, still smiling
    a = eo(u(t, tn - .1, .3))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(960, -500, 2700, 1700))
    if a > .01:
        for i in range(3): lamp(c, 960 + (200 + i * 520 + off) % 1560 - 300, Y, 520)
        pk = eo(u(t, w(9, 8), .4))
        fig(c, "him", 1290, Y, .86, t, arm=arms(((-84, 158), (150, 100), 1, -1), "hips", pk), legs="walk", step=t * 6, eyes="happy", mouth="smile", brow="up", look=(.8, -.1), a=a, talk=tn < t < e(9))
        fig(c, "her", 1560, Y, .86, t, arm=((-40, 60), (40, 60), 1, -1), legs="walk", step=t * 6 + math.pi, eyes="open", mouth="smile", brow="up", look=(.4, -.1), seed=2, a=a,
            hold=lambda c, q, x, y: (rr(c, x - 40, y - 80, 70, 96, 12, F(G4)), rr(c, x - 40, y - 80, 70, 96, 12, S(IVORY, 4))) if q > 0 else None)
    c.restore()
    line(c, 960, 140, 960, 1700, S(IVORY, 5))
    pill(c, "IF YES", 480, 230, t, t0 + .1, 44, rot=-2); pill(c, "GREAT", 480, 360, t, tg, 58, hot=True, rot=3)
    pill(c, "IF NOT", 1440, 230, t, tn, 44, rot=2); pill(c, "NO FUSS", 1440, 360, t, tf, 58, hot=True, rot=-3)
    burst(c, 480, 360, t, tg + .05, 12, 180, .45, seed=10)
S10 = Scene(e(8) + .3, bg10, dr10, [(e(8) + .25, (900, 540, 1.08, 1.0)), (w(9, 4), (920, 530, 1.02, -.5)), (w(9, 5), (1000, 530, 1.02, .5)), (e(9) + .3, (980, 530, 1.06, -.6))], into="whip", d=-1, depth=.5)

# ================================================================== 11. tonight, she takes it
def bg11(c): street(c, -700); traffic(c, 1700, Y, True)
def dr11(c, t):
    t0, tt = S11.t0, w(10, 1)
    took = eo(u(t, tt - .25, .4))
    walkers(c, t, t0, Y, .7, 4, 200, .8)
    X1, X2, s = 800, 1080, 1.04; py = Y - 212 * s
    A, B = hands_meet(X1, X2, 940, py, s)
    fig(c, "her", X2, Y, s, t, arm=arms("down", B, took), legs="walk", step=t * 5 + math.pi, eyes="happy", mouth="grin" if took > .5 else "smile", brow="up", look=(-.6, -.1), seed=2)
    fig(c, "him", X1, Y, s, t, arm=A, legs="walk", step=t * 5, eyes="happy", mouth="grin", brow="up", look=(.6, -.1), talk=t0 < t < e(10),
        hold=lambda c, q, x, y: open_hand(c, x + 4, y - 4, 1.0, 0) if q > 0 and took < .9 else None)
    if took > .9: clasp(c, 940, py, 1.0)
    hearts(c, 940, 470, t, tt + .1, 7, 70)
    pill(c, "SHE TAKES IT", 940, 250, t, tt, 60, hot=True, rot=-3)
    burst(c, 940, py, t, tt + .15, 14, 220, .5, seed=11)
S11 = Scene(e(9) + .35, bg11, dr11, [(e(9) + .3, (960, 560, 1.14, -1.6)), (w(10, 1), (940, 560, 1.18, .6)), (e(10) + .3, (940, 540, 1.1, -.6))], into="lens", depth=.5, fg=lambda c, t: near_crowd(c, [-80, 2000], t))

# ================================================================== 12. an open hand is a question; a sneaky one is a guess
def bg12(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 960, 1700), F("#19131A")); c.drawRect(skia.Rect.MakeLTRB(960, -500, 2700, 1700), F("#0C0A0E")); stars(c, 45, 60, 700)
    line(c, -700, Y, 2700, Y, S(G3, 5))
def dr12(c, t):
    t0, tq, tg = S12.t0, w(11, 5), w(11, 11)
    a1 = pop(t, t0 + .1, .4)
    if a1 > .01: open_hand(c, 380, 560, 3.6 * a1, 0, glow=eo(u(t, tq, .3)))
    qmark(c, 520, 250, .9, t, GOLD, eo(u(t, tq - .05, .3)))
    pill(c, "A QUESTION", 480, 770, t, tq, 52, hot=True, rot=-2)
    a2 = eo(u(t, w(11, 6) - .1, .3))
    if a2 > .01:
        spy_hand(c, 1400 + 30 * osc(t, .6), 860, 1.35, t, t * 7, a=a2)
        qmark(c, 1200, 300, .6, t, G4, a2); qmark(c, 1400, 250, .6, t + .4, G4, a2); qmark(c, 1600, 300, .6, t + .8, G4, a2)
    pill(c, "A GUESS", 1720, 560, t, tg, 52, rot=3)
    line(c, 960, 140, 960, 1700, S(IVORY, 5))
S12 = Scene(e(10) + .3, bg12, dr12, [(e(10) + .25, (880, 540, 1.08, 1.4)), (w(11, 5), (900, 530, 1.02, -.6)), (w(11, 6), (1020, 530, 1.02, .6)), (e(11) + .3, (1000, 530, 1.06, -.8))], into="up", depth=.4)

# ================================================================== 13. don't sneak it. offer it, and let her choose.
def bg13(c):
    c.clear(col("#0B090D")); c.drawCircle(960, 460, 760, radial(960, 460, 760, "#4A2232", .3)); stars(c, 71, 100, 1100)
def dr13(c, t):
    t0, ts, to, tch = S13.t0, w(12, 1), w(12, 3), w(12, 8)
    a = pop(t, t0 + .1, .35)
    if a > .01: spy_hand(c, 440, 700, 1.15 * a, t, t * 7, a=1 - .5 * u(t, to, .4))
    cross(c, 440, 500, 150, t, ts + .05, 20)
    pill(c, "DON'T SNEAK", 460, 200, t, t0 + .15, 46, rot=-3)
    m = pop(t, to - .05, .35)
    if m > .01: open_hand(c, 1400, 520, 3.2 * m, 0, glow=.8)
    pill(c, "OFFER IT", 1460, 200, t, to + .05, 56, hot=True, rot=3)
    pill(c, "LET HER CHOOSE", 960, 330, t, tch, 50, hot=True, rot=-2)
    fig(c, "him", 960, 1200, 1.15, t, arm="hips", arm2="cheer", k=eo(u(t, tch, .3)), eyes="smug" if t < tch else "happy", mouth="smirk" if t < tch else "grin", brow="cocky", look=(0, -.3), talk=t0 < t < e(12))
    burst(c, 1440, 520, t, to + .15, 16, 300, .5, seed=13)
S13 = Scene(e(11) + .35, bg13, dr13, [(e(11) + .3, (960, 560, 1.14, 1.6)), (w(12, 1), (880, 540, 1.04, -.6)), (w(12, 3), (1060, 520, 1.02, .6)), (e(12) + .3, (1000, 530, 1.08, -.8))], into="lens", depth=.3)

# ================================================================== 14. the end card (the same in every film)
S14 = follow_scene(e(12) + .4, w(13, 1), w(13, 4), w(13, 8), e(13), DUR)

SC = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14]
# her comfort: it falls with every sneaky move and climbs with every step of the open offer
HUD = [(w(0, 4), 60), (w(2, 2), 48), (w(2, 5), 36), (w(2, 8), 26), (w(3, 4), 14), (w(4, 4), 4), (w(5, 1), 22), (w(6, 4), 36),
       (w(7, 3), 52), (w(7, 6), 64), (w(8, 4), 74), (w(10, 1), 94), (w(12, 3), 100)]
def hud(c, t): meter(c, t, "HER COMFORT", HUD, S14.t0 - .1)

MB = []

# ================================================================== the cover, drawn upright (1080x1920) under the title
def cover_art(c):
    t = 2.0; c.save(); c.translate(540, 1100); c.translate(-960, -560); bg6(c); c.restore()
    fig(c, "him", 470, 1660, 2.2, t, arm=((-84, 158), (175, 60), 1, -1), eyes="happy", mouth="smile", brow="up", look=(.5, -.1),
        hold=lambda c, q, x, y: open_hand(c, x + 6, y - 6, 1.35, 0, glow=1) if q > 0 else None)

MOVIE = Movie(SC, PAGES, DUR, hud, MB); render_frame = MOVIE.frame
def frame(t): return MOVIE.frame(t, ui=SHOW_TEXT)

if __name__ == "__main__": L.stills(MOVIE, sys.argv[1:], HERE)        # python film.py 0.5 2 4 ... -> still.png
