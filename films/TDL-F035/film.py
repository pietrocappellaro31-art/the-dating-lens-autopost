"""Law 34: Say it slower. LENS standard (founder, 2026-12-30), built from films/TDL-F032.

12 short scenes, first person, 16:9. w(i, k) is the second word k of line i starts, e(i) the second line i ends.
Every camera key and cue comes from those, never from a fixed second.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../engine")]
import numpy as np, cv2, skia
from lens import *
import lens as L

TM = L.timing(HERE); LN = TM["lines"]; w, e = L.clock(TM)
DUR = round(e(17) + 1.5, 2); PAGES = pages_from(TM); SHOW_TEXT = True
L.PUNCH[:] = L.key_times(TM, skip=(17,))
INK = "#2A2430"
WORDS = ["so", "and", "haha", "anyway", "wait", "ok so", "basically", "like", "right?", "lol", "and then", "um", "literally", "so yeah", "plus", "no but"]

# ================================================================== props of this film
def stool(c, x, seat, floor=900, s=1.0):
    """legs only (drawn behind the sitter); stool_seat() goes on top of the hips"""
    for q in (-1, 1): line(c, x + q * 20 * s, seat + 20, x + q * 86 * s, floor, S(G3, 10 * s))
    line(c, x - 70 * s, seat + (floor - seat) * .7, x + 70 * s, seat + (floor - seat) * .7, S(G3, 8 * s))
def stool_seat(c, x, seat, s=1.0):
    rr(c, x - 90 * s, seat - 6, 180 * s, 32 * s, 14 * s, F(G2)); rr(c, x - 90 * s, seat - 6, 180 * s, 32 * s, 14 * s, S(G5, 4))
SEAT = 900 - 212 * 1.1
def barwall(c, y=900, warm=.2):
    wall(c, "#1C161B", BG0, y)
    for yy in (230, 420):
        rr(c, 150, yy, 1620, 18, 6, F(G2)); g = np.random.default_rng(yy); x = 180
        while x < 1740:
            h = int(g.integers(70, 130)); ww = int(g.integers(30, 48)); col_ = [G2, G3, "#4A1A26", "#2E3A30"][int(g.integers(0, 4))]
            rr(c, x, yy - h, ww, h, 8, F(col_)); rr(c, x + ww * .3, yy - h - 30, ww * .4, 34, 4, F(col_)); x += ww + int(g.integers(10, 26))
    for x in (520, 1400): line(c, x, -400, x, 120, S(G3, 4)); c.drawPath(path([(x - 60, 180), (x + 60, 180), (x + 24, 120), (x - 24, 120)]), F(G4)); spot(c, x, 180, 900, 50, 300, warm, "#F1C98A")
def barcounter(c, x0=120, x1=1800, y=700):
    rr(c, x0, y, x1 - x0, 36, 12, F("#E7DED0")); rr(c, x0, y, x1 - x0, 36, 12, S(G5, 4))
    c.drawRect(skia.Rect.MakeLTRB(x0 + 30, y + 36, x1 - 30, 1200), F("#1A161C")); line(c, x0 + 30, y + 36, x0 + 30, 1200, S(G3, 4)); line(c, x1 - 30, y + 36, x1 - 30, 1200, S(G3, 4))
def drink(c, x, y, s=1.0, tilt=0.0, t=0.0):
    """a cocktail with a paper umbrella; (x, y) = the foot of the glass"""
    with at(c, x, y, s, tilt):
        line(c, 0, 0, 0, -70, S(IVORY, 5)); line(c, -28, 0, 28, 0, S(IVORY, 5))
        c.drawPath(path([(-52, -150), (52, -150), (0, -70)]), F(GOLD, .8)); c.drawPath(path([(-52, -150), (52, -150), (0, -70)]), S(IVORY, 4))
        with at(c, 26, -150, 1, 20 + tilt * 2): line(c, 0, 0, 0, -60, S(G5, 3)); c.drawPath(path([(-40, -50), (0, -78), (40, -50)]), F(WINE)); c.drawPath(path([(-40, -50), (0, -78), (40, -50)]), S(IVORY, 3))
def ffwd(c, x, y, s, k, n=2, label="2x", hot=True):
    """the video player's fast-forward badge (n triangles)"""
    if k <= .01: return
    with at(c, x, y, s * k):
        wd = 120 + 46 * n; rr(c, -wd / 2, -50, wd, 100, 30, F(WINE if hot else BG0)); rr(c, -wd / 2, -50, wd, 100, 30, S(GOLD if hot else IVORY, 5))
        x0 = -wd / 2 + 26
        for i in range(n): c.drawPath(path([(x0 + i * 40, -26), (x0 + i * 40 + 42, 0), (x0 + i * 40, 26)]), F(GOLD if hot else IVORY))
        text(c, label, wd / 2 - 26, 18, 46, IVORY, align="r")
def token(c, s, x, y, size=30, a=1.0, rot=0.0, gold=False):
    wd = tw(s, size, "bold") + size * .9
    with at(c, x, y, 1, rot, a):
        rr(c, -wd / 2, -size * .72, wd, size * 1.44, size * .72, F(GOLD if gold else IVORY)); text(c, s, 0, size * .36, size, "#15111A", "bold")
def dial(c, x, y, r, v, t):
    """SPEED knob: v 0 = 0.5x (left), 1 = 2x (right)"""
    c.drawCircle(x, y, r + 30, F(BG0)); c.drawCircle(x, y, r + 30, S(G4, 5))
    for i, (lab, a) in enumerate((("0.5x", -140), ("1x", -90), ("2x", -40))):
        ra = math.radians(a); text(c, lab, x + (r + 80) * math.cos(ra), y + (r + 80) * math.sin(ra) + 14, 40, GOLD if i == 0 else G5)
    for k in range(11): ra = math.radians(-150 + k * 12); line(c, x + (r + 6) * math.cos(ra), y + (r + 6) * math.sin(ra), x + (r + 22) * math.cos(ra), y + (r + 22) * math.sin(ra), S(G5, 4))
    c.drawCircle(x, y, r, F(G2)); c.drawCircle(x, y, r, S(IVORY, 6))
    ra = math.radians(-140 + 100 * v); line(c, x, y, x + (r - 20) * math.cos(ra), y + (r - 20) * math.sin(ra), S(GOLD, 16))
    c.drawCircle(x, y, 20, F(GOLD))
def stopwatch(c, x, y, r, ang, lit=1.0):
    rr(c, x - 22, y - r - 46, 44, 30, 8, F(G4)); c.drawCircle(x, y, r + 12, F(G3)); c.drawCircle(x, y, r, F(IVORY)); c.drawCircle(x, y, r + 12, S(IVORY, 4))
    for k in range(12): ra = k * math.pi / 6; line(c, x + r * .78 * math.cos(ra), y + r * .78 * math.sin(ra), x + r * .92 * math.cos(ra), y + r * .92 * math.sin(ra), S(INK, 5))
    ra = math.radians(ang - 90); line(c, x, y, x + r * .8 * math.cos(ra), y + r * .8 * math.sin(ra), S(WINE, 8)); c.drawCircle(x, y, 10, F(WINE))
def pausesign(c, x, y, s, a=1.0):
    with at(c, x, y, s, 0, a):
        for q in (-1, 1): rr(c, q * 50 - 30, -110, 60, 220, 18, F(GOLD)); rr(c, q * 50 - 30, -110, 60, 220, 18, S(GOLDHI, 4))
def wordball(c, x, y, r, lab="", gold=False):
    c.drawCircle(x, y, r, F(GOLD if gold else G3)); c.drawCircle(x, y, r, S(GOLDHI if gold else G5, 4))
    if lab: text(c, lab, x, y + r * .22, r * .62, "#15111A" if gold else IVORY, "black")
def metronome(c, x, y, s, ang):
    with at(c, x, y, s):
        p = path([(-120, 0), (120, 0), (50, -460), (-50, -460)]); c.drawPath(p, F("#3A2A30")); c.drawPath(p, S(IVORY, 6))
        rr(c, -70, -200, 140, 120, 10, F(BG0)); [line(c, -50 + k * 20, -190, -50 + k * 20, -170 - (k % 2) * 12, S(G5, 3)) for k in range(6)]
        with at(c, 0, -120, 1, ang): line(c, 0, 0, 0, -380, S(GOLD, 12)); rr(c, -36, -300, 72, 54, 10, F(GOLD)); rr(c, -36, -300, 72, 54, 10, S(GOLDHI, 3))
        c.drawCircle(0, -120, 16, F(IVORY))
def sweat(c, x, y, t, n=3, a=1.0):
    for i in range(n):
        q = (t * 1.8 + i / n) % 1
        with at(c, x + (i - 1) * 46 + 20 * q * (i - 1), y + 80 * q * q, 1, 0, a * (1 - q)): c.drawPath(path([(0, -18), (12, 4), (0, 14), (-12, 4)]), F("#9FC7E8"))
def dots(c, x, y, t, t0, t1):
    if not (t0 < t < t1): return
    k = pop(t, t0, .25); wd = 150
    with at(c, x, y, k):
        rr(c, -wd / 2, -40, wd, 80, 40, F(IVORY)); [c.drawCircle(-40 + i * 40, 0, 12 + 4 * max(0, osc(t, 1.6, -i * 1.2)), F("#15111A")) for i in range(3)]
def split(c, x0, x1, y0, y1, fn):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1)); fn(); c.restore()

def mouth_of(x, y, s, d=1): return x + d * 36 * s, y - s * 430
def storm(c, t, t0, t1, mx, my, tx, ty, rate=18, size=30, seed=0):
    """words flying out of my mouth toward her, fast"""
    if t < t0: return
    g = np.random.default_rng(seed); n = int((min(t, t1 + 1.2) - t0) * rate)
    for i in range(n):
        born = t0 + i / rate
        if born > t1: break
        q = (t - born) / .9
        if not 0 < q < 1: continue
        sy = g.uniform(-160, 160); lab = WORDS[i % len(WORDS)]
        token(c, lab, lerp(mx, tx + g.uniform(-60, 200), q), lerp(my, ty + sy, q) - 90 * math.sin(math.pi * q) * g.uniform(-1, 1), size, 1 - q ** 4, g.uniform(-14, 14))

# ================================================================== 1. at the bar: I talk at double speed
T_DB = w(1, 5)                                                          # "double"
def bg1(c): barwall(c)
def dr1(c, t):
    barcounter(c, 980, 1800, 540)
    drink(c, 1180, 540, .8)
    stool(c, 1400, SEAT, 900, 1.0)
    fast = t > T_DB
    fig(c, "her", 1400, 900, 1.1, t, arm="hips", arm2=((-46, 128), (-70, 40), 1, -1), k=1, legs="sit", eyes="open" if not fast else "wide", mouth="smile" if not fast else "o", brow="up", look=(-1, -.1), headrot=-3)
    stool_seat(c, 1400, SEAT)
    ww = key(t, [(0, 340.0), (w(1, 0) - .1, 820.0)], lambda x: io(x))
    jit = (6 * osc(t, 17) if fast else 0)
    fig(c, "him", ww + jit, 900, 1.12, t, arm="down" if t < w(1, 0) else "shrug", arm2=((-150, 40 + 40 * osc(t, 7)), (150, 40 - 40 * osc(t, 8)), -1, 1) if fast else None, k=1 if fast else 0,
        legs="walk" if t < w(1, 0) - .1 else "stand", step=t * 6, eyes="happy" if not fast else "wide", mouth="grin", brow="up", look=(1, -.1), talk=w(1, 0) < t < e(1) + .4)
    hx, hy = ww + 30, 900 - 1.12 * 520 - 90
    ffwd(c, hx, hy, 1.0, pop(t, T_DB, .3))
    if fast:
        for i in range(3):
            a = ((t - T_DB) * 3 + i / 3) % 1; line(c, ww - 120 - 40 * a, 520 + i * 60, ww - 200 - 80 * a, 520 + i * 60, S(IVORY, 5, 1 - a))
    pill(c, "DOUBLE SPEED", 470, 240, t, T_DB + .1, 48, hot=True, rot=-3)
    pill(c, "HER", 1560, 300, t, w(0, 3), 40, rot=3, out=T_DB)
S1 = Scene(0, bg1, dr1, [(0, (860, 540, 1.12, -1.4)), (w(1, 0), (980, 530, 1.04, .6)), (T_DB, (960, 520, 1.0, 1.4)), (e(1) + .3, (1000, 520, 1.06, -.6))], depth=.45, fg=lambda c, t: near_leaves(c, -40, 1200, 1.0, t))

# ================================================================== 2. nine jokes, two stories, zero breaths
def bg2(c): barwall(c, warm=.14)
def dr2(c, t):
    t0, tj, ts, tz = S2.t0, w(2, 0), w(2, 2), w(2, 4)
    barcounter(c, 1000, 1800, 540)
    blow = u(t, tj, .4)
    drink(c, 1200, 540, .8, -14 * blow + 4 * osc(t, 9) * blow, t)
    stool(c, 1460, SEAT, 900, 1.0)
    fig(c, "her", 1460 + 30 * blow, 900, 1.1, t, arm="hips", arm2=((-120, -60), (-60, -90), -1, 1), k=blow, legs="sit", rot=10 * blow, eyes="wide", mouth="o", brow="up", look=(-1, 0), headrot=8 * blow)
    stool_seat(c, 1460, SEAT)
    # napkins blown away
    for i in range(4):
        q = u(t, tj + .3 + i * .4, 1.2)
        if 0 < q < 1:
            with at(c, 1240 + 700 * q, 530 - 300 * q + 60 * math.sin(8 * q + i), 1, 400 * q, 1 - q): rr(c, -26, -26, 52, 52, 4, F(IVORY))
    gasp = t > tz + .25
    X = 640; jit = 7 * osc(t, 19) if not gasp else 0
    fig(c, "him", X + jit, 900, 1.12, t, arm="shrug", arm2=((-150, 40 + 50 * osc(t, 7)), (150, 40 - 50 * osc(t, 9)), -1, 1), k=1 if not gasp else 0, eyes="wide" if not gasp else "closed", mouth="grin" if not gasp else "o", brow="up", look=(1, -.1), talk=t < e(2), rot=0 if not gasp else 8 * u(t, tz + .25, .3), headrot=0 if not gasp else 12)
    mx, my = mouth_of(X, 900, 1.12)
    storm(c, t, t0 + .05, tz + .3, mx, my, 1400, 470, 20, 34, 7)
    if gasp: sweat(c, X + 40, 330, t)
    n = int(key(t, [(t0 + .05, 0.0), (tz + .3, 347.0)], lambda x: x))
    counter(c, "WORDS", str(n), 1080, 200, t, tj - .1, 100, bump=tj + int((t - tj) * 8) / 8 if tj < t < tz + .3 else None)
    pill(c, "9 JOKES", 330, 190, t, tj, 44, rot=-4); pill(c, "2 STORIES", 560, 160, t, ts, 44, rot=3)
    pill(c, "0 BREATHS", 470, 280, t, tz, 52, hot=True, rot=-2)
S2 = Scene(e(1) + .3, bg2, dr2, [(e(1) + .25, (820, 540, 1.1, 1.6)), (w(2, 2), (960, 520, 1.0, -.8)), (w(2, 4), (900, 530, 1.04, .8)), (e(2) + .3, (880, 540, 1.1, -1.0))], into="whip", depth=.55)

# ================================================================== 3. I said more, she heard less. "sorry, what?"
PILE = [(np.random.default_rng(900 + i).uniform(-330, 330), np.random.default_rng(700 + i).uniform(0, 1), np.random.default_rng(800 + i).uniform(-30, 30), WORDS[i % len(WORDS)]) for i in range(60)]
def bg3(c): barwall(c, warm=.12)
def dr3(c, t):
    t0, tm, tl, ts = S3.t0, w(3, 2), w(3, 5), w(4, 2)
    barcounter(c, 1000, 1800, 540); drink(c, 1180, 540, .8)
    stool(c, 1400, SEAT, 900, 1.0)
    fig(c, "her", 1400, 900, 1.1, t, arm="hips", arm2=((-46, 128), (-40, -60), 1, 1), k=eo(u(t, tl - .2, .3)), legs="sit", eyes="open", mouth="o" if t > ts else "flat", brow="up", look=(-1, -.1), headrot=-8 * u(t, tl - .2, .3))
    stool_seat(c, 1400, SEAT)
    X = 640
    fig(c, "him", X, 900, 1.12, t, arm="hips", arm2=((-84, 158), (120, 60), 1, 1), k=1, eyes="wide" if t < ts else "closed", mouth="o", brow="sad" if t > ts else "up", look=(1, .1), rot=6, headrot=10 * osc(t, .8), talk=False)
    sweat(c, X + 60, 330, t)
    # the pile of words, up to my knees
    hgt = key(t, [(t0, 60.0), (tm, 160.0), (tm + .6, 240.0)], lambda x: eo(x))
    for i, (dx, dy, r, lab) in enumerate(PILE):
        yy = 900 - dy * hgt * (1 - abs(dx) / 420); token(c, lab, X + 60 + dx, yy, 34, 1, r)
    # one word reaches her ear
    q = u(t, tl, .8)
    if 0 < q < 1.0 or t > tl + .8: token(c, "Saturday?", lerp(X + 80, 1330, q), lerp(560, 340, q) - 80 * math.sin(math.pi * q), 36, 1)
    bubble(c, "sorry, what?", 1520, 420, t, ts - .05, 46, tail=-40, cps=26)
    pill(c, "SAID: 347 WORDS", 450, 360, t, tm, 44, rot=-3); pill(c, "HEARD: 1", 450, 450, t, tl, 50, hot=True, rot=2)
S3 = Scene(e(2) + .3, bg3, dr3, [(e(2) + .25, (880, 650, 1.08, -1.4)), (w(3, 5), (960, 640, 1.02, .8)), (w(4, 2), (1060, 630, 1.04, -.6)), (e(4) + .3, (1080, 640, 1.08, 1.0))], into="up", depth=.5, fg=lambda c, t: near_leaves(c, 1990, 1220, .9, t, 1))

# ================================================================== 4. I'd slow down: the speed knob
def bg4(c):
    c.clear(col("#0C0A0E")); c.drawCircle(1120, 540, 760, radial(1120, 540, 760, "#3A1E2A", .5)); stars(c, 44, 60, 1100)
def dr4(c, t):
    t0, td = S4.t0, w(5, 2)
    v = key(t, [(t0, 1.0), (td - .15, 1.0), (td + .35, 0.0)], lambda x: back(x, 1.2))
    dial(c, 1180, 520, 230, v, t)
    fig(c, "him", 620, 1130, 1.24, t, arm="point", arm2=((130, -160), (240, -150), 1, 1), k=1, eyes="smug", mouth="smirk" if t < td else "grin", brow="cocky", look=(1, -.6), talk=t0 < t < e(5), rot=-4 * u(t, td - .15, .4))
    ffwd(c, 1180, 180, .9, 1 - u(t, td, .2), 2, "2x", False)
    ffwd(c, 1180, 180, .9, pop(t, td + .15, .3), 1, "0.5x", True)
    burst(c, 1180, 520, t, td + .3, 16, 340, .5, seed=4)
    pill(c, "SLOW DOWN", 470, 250, t, td, 56, hot=True, rot=-3)
S4 = Scene(e(4) + .35, bg4, dr4, [(e(4) + .3, (980, 560, 1.14, 1.6)), (w(5, 2), (1060, 520, 1.02, -.6)), (e(5) + .3, (1080, 520, 1.08, .8))], into="lens", depth=.3)

# ================================================================== 5. half the speed, one idea
BALLS = [(np.random.default_rng(50 + i).uniform(-250, 250), np.random.default_rng(60 + i).uniform(0, 1), ["JOKE", "STORY", "WORK", "GYM", "CAT", "TRIP", "CAR", "ETC"][i % 8]) for i in range(22)]
def bg5(c):
    wall(c, "#1A161D", BG0, 900); spot(c, 1120, -300, 900, 90, 700, .16, "#F1C98A")
def dr5(c, t):
    t0, th, to = S5.t0, w(6, 0), w(6, 3)
    table_y = 700; rr(c, 820, table_y, 700, 30, 12, F("#E7DED0")); rr(c, 820, table_y, 700, 30, 12, S(G5, 4)); line(c, 900, table_y + 30, 900, 900, S(G3, 10)); line(c, 1440, table_y + 30, 1440, 900, S(G3, 10))
    pick = eo(u(t, to - .2, .5))
    for i, (dx, dy, lab) in enumerate(BALLS):
        k = 1 - .6 * u(t, to, .4)
        x, y = 1170 + dx, table_y - 44 - dy * 140 * (1 - abs(dx) / 300)
        c.save(); wordball(c, x, y, 46, lab); c.restore()
        if t > to + .2 and i % 3 == 0: pass
    # my hand lifts the one gold idea
    gx, gy = lerp(1170, 760, pick), lerp(table_y - 130, 360, pick)
    def hold(c, q, x, y):
        if q > 0 and pick > .05: wordball(c, x + 10, y - 70, 76, "PLAN", True)
    fig(c, "him", 560, 1110, 1.2, t, arm="point", arm2=((-84, 158), (110, -150), 1, 1), k=pick, eyes="happy", mouth="smile" if t < to else "grin", brow="up", look=(1, -.3 - .4 * pick), hold=hold, talk=t0 < t < e(6))
    if pick < .05: wordball(c, 1170, table_y - 140, 76, "PLAN", True)
    ffwd(c, 1170, 250, .8, pop(t, th, .3), 1, "1x", False)
    ring(c, 760, 360, t, to + .35, 140, .4, GOLD)
    pill(c, "HALF THE SPEED", 1170, 360, t, th + .1, 44, rot=2, out=to); pill(c, "ONE IDEA", 470, 200, t, to + .1, 56, hot=True, rot=-3)
S5 = Scene(e(5) + .3, bg5, dr5, [(e(5) + .25, (1080, 560, 1.12, -1.6)), (w(6, 3), (960, 520, 1.02, .6)), (e(6) + .3, (900, 520, 1.08, -1.0))], into="zoom", fg=lambda c, t: near_leaves(c, -40, 1200, .9, t))

# ================================================================== 6. a pause before the point
def bg6(c): barwall(c, warm=.22)
def dr6(c, t):
    t0, tp, tpt = S6.t0, w(7, 1), w(7, 4)
    barcounter(c, 120, 1800, 720)
    dim = u(t, tp, .3) * (1 - u(t, tpt, .3))
    fig(c, "him", 700, 1080, 1.12, t, arm="down", arm2=((-84, 158), (80, -150), 1, 1), k=eo(u(t, tp - .1, .3)), eyes="smug", mouth="smirk", brow="cocky", look=(1, -.1), talk=t0 < t < tp or t > tpt - .1)
    fig(c, "her", 1240, 1080, 1.12, t, arm="hips", arm2=((-46, 128), (-10, 70), 1, -1), k=eo(u(t, tpt, .3)), eyes="open" if t < tpt else "happy", mouth="smile" if t < tp else "o" if t < tpt else "grin", brow="up", look=(-1, -.1), rot=-5 * u(t, tp + .2, .6))
    drink(c, 1060, 720, .8)
    if dim > 0: c.drawRect(skia.Rect.MakeLTRB(-400, -400, 2400, 1500), F("#000000", .35 * dim))
    a = pop(t, tp, .35)
    if a > .01 and t < tpt + .3: pausesign(c, 970, 430, .9 * a, 1 - u(t, tpt, .3))
    ang = 360 * u(t, tp, tpt - tp)
    stopwatch(c, 1560, 330, 90, ang)
    pill(c, "PAUSE", 970, 200, t, tp + .1, 56, hot=True, rot=-3, out=tpt + .3)
    pill(c, "THEN THE POINT", 470, 230, t, tpt, 46, rot=2)
S6 = Scene(e(6) + .3, bg6, dr6, [(e(6) + .25, (900, 540, 1.1, 1.6)), (w(7, 1), (970, 500, 1.0, -.6)), (w(7, 4), (980, 520, 1.06, .8)), (e(7) + .3, (980, 520, 1.1, -.8))], into="whip", d=-1, depth=.5)

# ================================================================== 7. eyes on hers when it lands. then the line, slowly.
def bg7(c):
    c.clear(col("#0D0A0E")); c.drawCircle(960, 480, 820, radial(960, 480, 820, "#4A2030", .35))
def dr7(c, t):
    t0, te_, tl, tsl = S7.t0, w(8, 0), w(8, 5), w(9, 3)
    fig(c, "him", 560, 1520, 2.3, t, arm="down", eyes="open", mouth="smile" if t < tsl else "flat", brow="up", look=(1, 0), talk=t0 < t < e(9), headrot=-2)
    fig(c, "her", 1360, 1520, 2.3, t, arm="down", eyes="open" if t < tl else "happy", mouth="smile", brow="up", look=(-1, 0), headrot=2)
    ey = 1520 - 2.3 * 448 - 8
    k = eo(u(t, te_, .5))
    if k > 0:
        x0, x1 = 560 + 60, 1360 - 60
        for i in range(12):
            xx = lerp(x0, x1, i / 11)
            if i / 11 <= k: c.drawCircle(xx, ey + 6 * osc(t, .5, i * .5), 7, F(GOLD))
    # our lens travels along the eye line
    lx = lerp(560, 1360, eo(u(t, te_ + .2, 1.2))); la = u(t, te_, .3) * (1 - u(t, tl + .2, .3))
    if la > 0: lens(c, lx, ey - 10, 110, 45, .12, la)
    # a slow breath in
    if t > w(9, 0):
        b = u(t, w(9, 0), 1.2)
        for i in range(3): c.drawArc(skia.Rect.MakeLTRB(560 - 120 - 40 * i, 560 - 40 * i, 560 + 120 + 40 * i, 800 + 40 * i), 200, 140, False, S(IVORY, 4, (1 - b) * .6))
    pill(c, "EYES ON HERS", 960, 240, t, te_ + .1, 50, hot=True, rot=-2, out=w(9, 0))
    pill(c, "SLOWLY", 960, 240, t, tsl, 56, hot=True, rot=3)
    ffwd(c, 1640, 820, .8, pop(t, tsl, .3), 1, "0.5x", False)
S7 = Scene(e(7) + .35, bg7, dr7, [(e(7) + .3, (960, 560, 1.14, -1.6)), (w(8, 0), (960, 520, 1.0, .6)), (w(9, 0), (900, 540, 1.04, -.6)), (e(9) + .3, (880, 560, 1.1, 1.0))], into="lens", depth=.3)

# ================================================================== 8. "I've got a plan for Saturday." ... "You're in it."
def bg8(c): barwall(c, warm=.26)
def dr8(c, t):
    t0, tp, tin = S8.t0, w(10, 3), w(11, 1)
    barcounter(c, 120, 1800, 720)
    # the metronome on the bar, slow and steady
    metronome(c, 330, 720, .5, 22 * math.sin(2 * math.pi * .55 * (t - t0)))
    fig(c, "him", 620, 1080, 1.14, t, arm="hips", arm2=((-46, 128), (150, 60), 1, 1), k=eo(u(t, tin - .1, .4)), eyes="smug", mouth="smirk" if t < tin else "grin", brow="cocky", look=(1, -.1), talk=w(10, 0) < t < e(10) or w(11, 0) < t < e(11))
    got = t > tin + .05
    fig(c, "her", 1320, 1080, 1.14, t, arm="hips", arm2=((-46, 128), (-20, 60), 1, -1), k=eo(u(t, tin, .3)), eyes="open" if t < tp else "wide" if not got else "happy", mouth="smile" if t < tp else "o" if not got else "grin", brow="up", look=(-1, -.1), headrot=-4 + 5 * osc(t, 2) * got)
    bubble(c, "I've got a plan\nfor Saturday.", 620, 360, t, w(10, 0) - .05, 44, tail=80, cps=30)
    dots(c, 930, 560, t, e(10) + .05, w(11, 0) - .05)
    bubble(c, "You're in it.", 930, 570, t, w(11, 0) - .05, 52, hot=True, tail=-60, cps=28)
    for i in range(6):
        k_ = u(t, tin + .2 + i * .12, 1.1)
        if 0 < k_ < 1:
            with at(c, 1320 + (150 + 30 * (i % 3)) * (1 if i % 2 else -1), 500 - 260 * k_, .55 + .2 * (i % 2), 10 * math.sin(i), 1 - k_): c.drawPath(L.heart(), F(GOLD))
    pill(c, "THE LINE", 1500, 200, t, w(10, 0), 46, rot=3)
    burst(c, 1320, 520, t, tin + .1, 16, 300, .5, seed=8)
S8 = Scene(e(9) + .35, bg8, dr8, [(e(9) + .3, (860, 540, 1.12, 1.6)), (w(10, 3), (880, 500, 1.02, -.6)), (w(11, 1), (1000, 510, 1.04, .8)), (e(11) + .3, (1040, 520, 1.1, -1.0))], into="zoom", fg=lambda c, t: near_crowd(c, (-80,), t, 1180))

# ================================================================== 9. she leans in: "Saturday? I'm in."
def bg9(c):
    wall(c, "#20181C", BG0, 900); bulbs(c, -400, 110, 2300, 110, 150, 24); spot(c, 960, -300, 960, 90, 600, .2, "#F1C98A")
    for x in range(-600, 2600, 180): rr(c, x + 40, 380, 100, 520, 50, S(G1, 4, .8))
def dr9(c, t):
    t0, tl, tin = S9.t0, w(12, 1), w(13, 2)
    lean = eo(u(t, tl - .1, .5))
    stool(c, 760, SEAT, 900); stool(c, 1240, SEAT, 900)
    fig(c, "him", 760, 900, 1.1, t, arm="hips", legs="sit", eyes="happy", mouth="smile" if t < tin else "grin", brow="up", look=(1, -.1), talk=False)
    stool_seat(c, 760, SEAT)
    fig(c, "her", 1240 - 30 * lean, 900, 1.1, t, arm="hips", arm2=((-46, 128), (-80, 20), 1, -1), k=lean, legs="sit", rot=-7 * lean, eyes="happy", mouth="grin", brow="up", look=(-1, .1), headrot=-10 * lean)
    stool_seat(c, 1240, SEAT)
    bubble(c, "Saturday? I'm in.", 1260, 300, t, w(13, 0) - .1, 50, hot=True, tail=-40, cps=30)
    for i in range(8):
        k_ = u(t, tin + .1 + i * .1, 1.2)
        if 0 < k_ < 1:
            with at(c, 1000 + (120 + 40 * (i % 3)) * (1 if i % 2 else -1), 480 - 300 * k_, .6 + .2 * (i % 2), 10 * math.sin(i), 1 - k_): c.drawPath(L.heart(), F(GOLD))
    pill(c, "SHE LEANS IN", 470, 230, t, tl, 50, hot=True, rot=-3)
    ring(c, 1240, 520, t, tin, 260, .5, GOLD)
S9 = Scene(e(11) + .35, bg9, dr9, [(e(11) + .3, (1000, 560, 1.1, -1.6)), (w(12, 1), (1020, 520, 1.02, .6)), (w(13, 2), (1060, 510, 1.06, -.6)), (e(13) + .3, (1060, 520, 1.12, 1.0))], into="up", depth=.5)

# ================================================================== 10. same plan; this time she heard it (before | now)
def bg10(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 960, 1700), F("#121013")); c.drawRect(skia.Rect.MakeLTRB(960, -500, 2700, 1700), F("#1E171B"))
    spot(c, 1440, -300, 900, 80, 520, .2, "#F1C98A"); line(c, -700, 900, 2700, 900, S(G3, 5))
def dr10(c, t):
    t0, tp, th = S10.t0, w(14, 1), w(14, 5)
    def left():
        fig(c, "him", 240 + 6 * osc(t, 19), 900, .9, t, arm="shrug", arm2=((-150, 40 + 50 * osc(t, 7)), (150, 40 - 50 * osc(t, 9)), -1, 1), k=1, eyes="wide", mouth="grin", brow="up", look=(1, 0), dim=.7, talk=True)
        fig(c, "her", 720, 900, .9, t, arm="hips", arm2=((-46, 128), (-40, -60), 1, 1), k=1, eyes="open", mouth="flat", brow="up", look=(-1, 0), dim=.6)
        storm(c, t, t0, e(14), 240 + 32, 900 - .9 * 430, 700, 520, 12, 34, 3)
        bubble(c, "sorry, what?", 700, 340, t, t0 + .2, 36, tail=-30, cps=40)
    split(c, -700, 958, -500, 1700, left)
    def right():
        fig(c, "him", 1200, 900, .9, t, arm="hips", eyes="smug", mouth="smirk", brow="cocky", look=(1, 0))
        fig(c, "her", 1700, 900, .9, t, arm="hips", arm2=((-46, 128), (-10, 70), 1, -1), k=eo(u(t, th, .3)), eyes="open" if t < th else "happy", mouth="smile" if t < th else "grin", brow="up", look=(-1, 0))
        bubble(c, "Saturday. I'm in.", 1640, 340, t, w(14, 2) - .05, 40, hot=True, tail=-30, cps=30)
    split(c, 962, 2700, -500, 1700, right)
    line(c, 960, -500, 960, 1700, S(IVORY, 6))
    ffwd(c, 300, 150, .7, 1, 2, "2x", False); ffwd(c, 1240, 150, .7, 1, 1, "1x", True)
    pill(c, "SAME PLAN", 960, 470, t, tp, 50, rot=-2)
    cross(c, 480, 560, 200, t, th + .1, 24); ring(c, 1450, 560, t, th + .1, 320, .5, GOLD)
S10 = Scene(e(13) + .35, bg10, dr10, [(e(13) + .3, (960, 560, 1.08, 1.4)), (w(14, 1), (960, 540, 1.0, -.4)), (w(14, 5), (1080, 540, 1.04, .6)), (e(14) + .3, (1100, 540, 1.1, -.8))], into="whip", depth=.6)

# ================================================================== 11. rushed sounds nervous, slow sounds sure
def bg11(c):
    c.clear(col("#0B090D")); stars(c, 91, 160, 1400); c.drawCircle(1060, 500, 760, radial(1060, 500, 760, "#5A2A3A", .26)); line(c, -700, 900, 2700, 900, S(G3, 5))
def dr11(c, t):
    t0, tr, ts = S11.t0, w(15, 0), w(16, 0)
    calm = u(t, ts - .1, .4)
    hz_ = lerp(3.2, .5, calm); ph = 2 * math.pi * ((t - t0) * 3.2 if t < ts else (ts - t0) * 3.2 + (t - ts) * .5)
    metronome(c, 1320, 900, 1.2, 28 * math.sin(ph))
    nerv = t < ts
    fig(c, "him", 620 + (8 * osc(t, 17) if nerv else 0), 900, 1.16, t, arm="shrug" if nerv else "fold", eyes="wide" if nerv else "smug", mouth="grin" if nerv else "smirk", brow="up" if nerv else "cocky", look=(1, -.2), talk=t0 < t < e(16))
    if nerv and t > tr: sweat(c, 660, 320, t)
    pill(c, "NERVOUS", 470, 220, t, tr, 50, rot=-3, out=ts)
    if t < ts: cross(c, 470, 220, 120, t, ts - .3, 18)
    pill(c, "SURE", 470, 220, t, ts + .05, 64, hot=True, rot=3)
    burst(c, 1320, 520, t, ts + .1, 16, 320, .5, seed=11)
S11 = Scene(e(14) + .35, bg11, dr11, [(e(14) + .3, (900, 580, .96, -1.8)), (w(15, 0), (960, 540, 1.02, .8)), (w(16, 0), (1000, 520, 1.06, -.6)), (e(16) + .3, (1040, 520, 1.12, .8))], into="lens", depth=.3)

# ================================================================== 12. the end card (the same in every film)
S12 = follow_scene(e(16) + .4, w(17, 1), w(17, 4), w(17, 8), e(17), DUR)

SC = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12]
# how much of me she actually hears: it falls with every rushed word and climbs with every slow one
HUD = [(w(0, 5), 60), (w(2, 0), 46), (w(2, 2), 32), (w(2, 4), 18), (w(3, 5), 6), (w(6, 3), 22), (w(7, 1), 36), (w(8, 0), 50), (w(10, 3), 64), (w(11, 1), 82), (w(12, 1), 92), (w(13, 2), 100)]
def hud(c, t): meter(c, t, "HER ATTENTION", HUD, S12.t0 - .1)

MB = []

# ================================================================== the cover, drawn upright (1080x1920) under the title
def cover_art(c):
    t = 2.0; c.save(); c.translate(540, 1100); c.translate(-1000, -560); bg8(c); c.restore()
    fig(c, "him", 470, 1880, 1.75, t, arm="hips", eyes="smug", mouth="smirk", brow="cocky", look=(.6, -.3))
    ffwd(c, 760, 760, 1.2, 1, 1, "0.5x", True)

MOVIE = Movie(SC, PAGES, DUR, hud, MB); render_frame = MOVIE.frame
def frame(t): return MOVIE.frame(t, ui=SHOW_TEXT)

if __name__ == "__main__": L.stills(MOVIE, sys.argv[1:], HERE)        # python film.py 0.5 2 4 ... -> still.png
