"""Sample in the LENS format: "I wouldn't chase her." 13 short scenes, first person, 16:9, every beat on the narrator's words."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../engine"))
import numpy as np, cv2, skia
from lens import *
import lens as L

TM = json.load(open(os.path.join(HERE, "timing.json"))); LN = TM["lines"]
def w(i, k=0): return LN[i]["words"][k]["start"]
def e(i): return LN[i]["end"]
L.load_voice(os.path.join(HERE, "voice.wav")); L.PUNCH[:] = [x["start"] for l in LN for x in l["words"] if x["key"] and l is not LN[16]]
DUR = round(e(16) + 1.5, 2); PAGES = pages_from(TM); HANDLE = "@thedatinglens_"

# ================================================================== 1. the tower of messages
MSG = ["hey", "hey :)", "you up?", "how was your day?", "hello??", "?", "did you see my text?", "hey again", "just checking in", "??", "good morning!", "hey stranger", "hi", "you there?", "hellooo"]
TOP = [(960 + 42 * math.sin(i * 2.1), 1130 - i * 88) for i in range(len(MSG))]
T_CH = w(1, 2)                                              # "chase"
def bg1(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -400), (0, 1100), "#17131A", "#0C090D")); stars(c, 3, 130)
    c.drawCircle(1370, 250, 330, F(G1, .9)); c.drawCircle(1370, 250, 330, S(G2, 4)); c.drawCircle(1370, 250, 480, radial(1370, 250, 480, G5, .22))
    for x, y, r in ((1270, 170, 46), (1460, 330, 70), (1330, 400, 30), (1500, 150, 26)): c.drawCircle(x, y, r, F(G2, .6))
    skyline(c, 5, 960, 90, 420, "#110E13"); skyline(c, 6, 1110, 60, 260, "#0B090C", wa=.8)
def dr1(c, t):
    f = max(0, t - T_CH); spot(c, 960, -300, 1200, 60, 560, .10)
    # her balcony, high up on the right
    c.drawRect(skia.Rect.MakeLTRB(1190, 20, 1760, 60), F(G2)); c.drawRect(skia.Rect.MakeLTRB(1190, 20, 1760, 60), S(IVORY, 4))
    rr(c, 1440, -430, 230, 452, 110, F("#4A4252")); rr(c, 1440, -430, 230, 452, 110, S(G5, 4)); c.drawCircle(1495, -170, 260, radial(1495, -170, 260, IVORY, .14))
    fig(c, "her", 1330, 22, .95, t, arm="phone", eyes="flat" if t < T_CH + .25 else "wide", mouth="flat" if t < T_CH + .25 else "o", brow="flat" if t < T_CH + .25 else "up", look=(.2, .7) if t < T_CH + .25 else (-1, .9), hold=held_phone)
    for x in range(1200, 1761, 40): line(c, x, -70, x, 20, S(G5, 5))
    line(c, 1190, -72, 1760, -72, S(IVORY, 7))
    n = len(MSG); shown = key(t, [(0, 7.0), (T_CH - .15, 15.0)], lambda x: x)
    wob = (.6 + 5 * u(t, w(1, 0), T_CH - w(1, 0))) * osc(t, 1.1)
    for i, m in enumerate(MSG):
        if i > shown: continue
        x, y = TOP[i]; h = i / n; x += wob * h * h * 26; k = pop(shown - i, 0, .5) if i > 6 else 1; r = 3 * math.sin(i * 1.7) + wob * h
        if f:
            vx = (260 + 90 * (i % 4)) * (1 if i % 2 else -1) * (.35 + h); x += vx * f; y += -(180 + 260 * h) * f + 1500 * f * f * (.75 + .5 * h); r += (1 if i % 2 else -1) * f * (90 + 40 * (i % 3))
        bw = max(210, tw(m, 40, "bold") + 90)
        with at(c, x, y, k, r):
            rr(c, -bw / 2, -40, bw, 80, 30, F(WINE if i % 3 != 1 else "#6E1629")); rr(c, -bw / 2, -40, bw, 80, 30, S(GOLD, 4)); text(c, m, 0, 14, 40, kind="bold")
    # him, climbing it
    top = min(shown, n - 1); i0 = int(top); fx = TOP[i0][0] + wob * 22; fy = lerp(TOP[i0][1], TOP[min(n - 1, i0 + 1)][1], top - i0) - 38
    if f <= 0.02:
        s = t * 15; fig(c, "him", fx, fy + 78, .95, t, arm=((-96, -85 + 50 * math.sin(s)), (96, -85 - 50 * math.sin(s)), -1, 1), legs="climb", step=s, eyes="open", mouth="grin" if t < w(1, 0) else "o", brow="up", look=(.6, -1))
    else: fig(c, "him", fx - 60 * f, fy + 78 - 330 * f + 1500 * f * f, .95, t, arm=((-120, -60 + 40 * osc(t, 5)), (120, -60 - 40 * osc(t, 5)), -1, 1), legs="kick", step=t * 16, eyes="wide", mouth="o", brow="up", rot=-60 * f, look=(1, -.6))
    ring(c, fx, fy + 60, t, T_CH, 420); burst(c, fx, fy + 60, t, T_CH, 20, 420, .7, seed=3)
    counter(c, "MESSAGES SENT", str(int(shown) + 27), 500, -130, t, .25, 130, bump=.1 + int(t * 4) / 4)
    pill(c, "SEEN", 1600, -300, t, w(0, 5), 46); pill(c, "NOPE.", 640, 210, t, T_CH + .16, 62, hot=True, rot=-7)
S1 = Scene(0, bg1, dr1, [(0, (1010, 170, .84, -2.4)), (1.0, (1060, 60, .92, .4)), (T_CH - .1, (1110, -100, 1.0, 1.8)), (T_CH + .75, (1000, 190, .90, -3))], depth=.35, fg=lambda c, t: near_leaves(c, 80, 1150, 1.0, t))

# ================================================================== 2. her inbox
NOT = [("Marco", "hey"), ("Dan", "hey beautiful"), ("Unknown", "wyd"), ("Luca", "hi :)"), ("Tom", "you up?"), ("Alex", "hey"), ("Ben", "why no reply?"), ("Sam", "heyyy"), ("Unknown", "hey"), ("Max", "good morning!!")]
def bg2(c):
    wall(c, "#1B171D", BG0, 900)
    for x in range(-600, 2600, 120): line(c, x, -400, x, 900, S(G1, 2, .5))
    rr(c, 120, 90, 440, 520, 14, F("#0E0B10")); rr(c, 120, 90, 440, 520, 14, S(G3, 5)); line(c, 340, 90, 340, 610, S(G3, 4)); line(c, 120, 350, 560, 350, S(G3, 4)); c.drawCircle(450, 200, 46, F(G4, .7))
    rr(c, 1450, 140, 330, 24, 6, F(G2)); [rr(c, 1470 + i * 44, 140 - 70 - (i * 37) % 40, 32, 70 + (i * 37) % 40, 4, F([G2, G1, G3][i % 3])) for i in range(6)]; plant(c, 1720, 730, 1.0)
    spot(c, 560, -100, 950, 60, 420, .16)
FALL = [(np.random.default_rng(900 + i).uniform(150, 1010), i) for i in range(34)]
def spill(c, t, front):
    for x, i in FALL:
        if (i % 2 == 0) != front: continue
        a = t - S2.t0 - .12 - i * .062
        if a < 0: continue
        rest = 1075 - (i // 6) * 66 - (i % 3) * 14; y = min(rest, -260 + 420 * a + 2300 * a * a); land = y >= rest; m = MSG[i % len(MSG)] if i % 4 else "wyd"; bw = tw(m, 34, "bold") + 64
        with at(c, x, y, 1, 14 * math.sin(i * 2.4) + (0 if land else 40 * math.sin(a * 6 + i))): rr(c, -bw / 2, -34, bw, 68, 26, F(G2 if i % 3 else G3)); rr(c, -bw / 2, -34, bw, 68, 26, S(G5 if i % 3 else IVORY, 4)); text(c, m, 0, 12, 34, kind="bold")
def dr2(c, t):
    t0 = S2.t0; rr(c, 210, 800, 760, 190, 60, F(G1)); rr(c, 210, 800, 760, 190, 60, S(G4, 5)); rr(c, 180, 700, 120, 290, 50, F(G1)); rr(c, 180, 700, 120, 290, 50, S(G4, 5))
    spill(c, t, False); hp = t > w(2, 3); fig(c, "her", 560, 1105, 1.3, t, arm="phone", arm2="shrug", k=u(t, w(2, 3), .25), legs="sit", eyes="flat" if not hp else "wide", mouth="flat" if not hp else "frown", brow="flat", look=(.1, .8) if not hp else (.7, 0), hold=held_phone, headrot=-4 + 2 * osc(t, .3))
    spill(c, t, True); phone(c, 1290, 720, 560, 1120); n = (t - t0) * 9; c.save(); c.clipRect(skia.Rect.MakeLTRB(1016, 212, 1564, 1240)); scr = max(0, n - 5) * 118
    for i in range(int(n) + 1):
        a, m = NOT[i % len(NOT)]; y = 250 + i * 118 - scr; k = back(cl((n - i) * 1.0)); 
        if y < 0: continue
        with at(c, 1290, y + 48, k):
            rr(c, -246, -48, 492, 100, 26, F(G1 if i % 4 else "#3A3340")); c.drawCircle(-196, 2, 32, F(G3)); c.drawCircle(-196, -6, 11, F(G5)); c.drawArc(skia.Rect.MakeLTRB(-216, 6, -176, 40), 180, 180, True, F(G5))
            text(c, a, -146, -6, 27, G5, "bold", "l"); text(c, m, -146, 32, 34, IVORY, "bold", "l")
    c.restore(); counter(c, "UNREAD", str(int(key(t, [(t0, 61), (e(2) + .3, 99)], lambda x: x))) + ("+" if t > e(2) + .25 else ""), 1715, 330, t, t0 + .3, 100, bump=t0 + int((t - t0) * 6) / 6)
    bubble(c, "...", 640, 470, t, w(2, 2), 44)
S2 = Scene(e(1) + .33, bg2, dr2, [(3.6, (900, 560, 1.0, 1.2)), (6.3, (1015, 580, 1.10, -1.2))], into="whip", fg=lambda c, t: near_leaves(c, 1960, 1200, .9, t, 1))

# ================================================================== 3. a week worth joining
DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
def icon(c, i, p):
    if i == 0: rr(c, -34, -6, 68, 40, 10, p); line(c, -44, -8, 44, -8, p); line(c, 0, -20, 0, -10, p)                       # pot
    elif i == 1: c.drawPath(path([(0, -20), (-42, -30), (-42, 24), (0, 34), (42, 24), (42, -30)]), p); line(c, 0, -20, 0, 34, p)      # book
    elif i == 2: c.drawPath(path([(-46, 32), (-12, -30), (8, 4), (20, -14), (46, 32)]), p)                                     # climb
    elif i == 3: c.drawCircle(-20, 24, 11, p); c.drawCircle(26, 14, 11, p); c.drawPath(path([(-9, 24), (-9, -28), (37, -36), (37, 14)], False), p)   # music
    elif i == 4: c.drawPath(path([(-30, -30), (30, -30), (0, 6)]), p); line(c, 0, 6, 0, 32, p); line(c, -18, 32, 18, 32, p)       # a glass
    elif i == 5: c.drawPath(L.heart(.9), p)
    else: c.drawCircle(0, 0, 17, p); [line(c, 26 * math.cos(a), 26 * math.sin(a), 38 * math.cos(a), 38 * math.sin(a), p) for a in np.arange(8) * math.pi / 4]
def bg3(c):
    wall(c, "#1A161C", BG0, 930); bricks(c, y1=930, a=.7); spot(c, 960, -350, 1000, 120, 900, .16)
    rr(c, -330, 420, 330, 400, 10, S(G2, 5)); plant(c, 1830, 780, 1.25); plant(c, 60, 800, 1.1)
def dr3(c, t):
    ts = [w(3, 0), w(3, 1), w(3, 3), w(3, 3) + .22, w(3, 4), w(3, 7), w(3, 7) + .2]
    rr(c, 170, 110, 1580, 400, 26, F(BG0, .8)); rr(c, 170, 110, 1580, 400, 26, S(IVORY, 5)); text(c, "THIS WEEK", 960, 180, 40, G5, track=8)
    for i, d in enumerate(DAYS):
        x = 312 + i * 216; hot = i == 5; k = pop(t, S3.t0 + .02 + i * .04); f = u(t, ts[i], .3); 
        with at(c, x, 350, k, 1.6 * math.sin(i * 2)):
            on = f > .5; wd = abs(1 - 2 * f) if 0 < f < 1 else 1
            with at(c, 0, 0, 1, 0, 1, sx=max(.04, wd)):
                rr(c, -94, -110, 188, 220, 24, F(WINE if hot and on else BG1)); rr(c, -94, -110, 188, 220, 24, S(GOLD if on and hot else IVORY if on else G3, 5)); text(c, d, 0, -52, 42, IVORY if on else G4)
                if on:
                    with at(c, 0, 36, 1.12): icon(c, i, S(GOLD, 6))
                else: line(c, -26, 36, 26, 36, S(G3, 6))
    for i, tt in enumerate(ts): burst(c, 312 + i * 216, 350, t, tt + .12, 12, 190, .45, seed=i)
    j = w(3, 7); fig(c, "him", 960, 1190, 1.32, t, arm="point", arm2="wave", k=u(t, ts[1], .3) - u(t, ts[3], .3) + u(t, ts[5] - .1, .3), eyes="smug" if t < j else "happy", mouth="smirk" if t < j else "grin", brow="cocky", look=(.6 * osc(t, .5), -.9), talk=t < e(3) and t > w(3, 0))
S3 = Scene(e(2) + .28, bg3, dr3, [(6.1, (700, 480, 1.34, -2.4)), (w(3, 4), (960, 500, 1.18, 1.0)), (8.5, (1130, 520, 1.12, 2.0))], into="lens", fg=lambda c, t: near_leaves(c, 40, 1180, .9, t))

# ================================================================== 4. Monday: dinner
def bg4(c):
    wall(c, "#1C181E", BG0, 900)
    for y in range(120, 640, 64):
        for x in range(-600, 2600, 128): rr(c, x + (y // 64 % 2) * 64, y, 122, 58, 4, S(G1, 2.5, .8))
    for x0 in (120, 1330):
        for y in (200, 370): rr(c, x0, y, 470, 16, 6, F(G3)); [rr(c, x0 + 20 + k * 74, y - 62 - (k * 31) % 34, 48, 62 + (k * 31) % 34, 9, F([G2, G3, G1][k % 3])) for k in range(6)]
    for x in (420, 960, 1500): line(c, x, -400, x, 20, S(G3, 4)); c.drawPath(path([(x - 70, 80), (x + 70, 80), (x + 24, 14), (x - 24, 14)]), F(G4)); spot(c, x, 80, 900, 60, 280, .26)
def dr4(c, t):
    b = w(4, 1); P = [("f4", 330, "cheer", "grin"), ("f1", 575, "up", "smile"), ("f3", 1350, "cheer", "grin"), ("f2", 1590, "up", "smile")]
    for i, (who, x, arm, m) in enumerate(P): fig(c, who, x, 1130 + 10 * abs(osc(t, 1.1, i)), 1.16, t, arm="hips", arm2=arm, k=u(t, w(4, 4) - .1 + i * .06, .3), eyes="happy", mouth=m, look=(1 if x < 900 else -1, -.2), seed=i + 1, dim=.8, flip=x > 900,
        hold=lambda c, q, x, y: (rr(c, x - 15, y - 48, 30, 42, 6, F(IVORY)) if q > 0 else None))
    ph = (t - b) * 1.35; up = max(0, math.sin(math.pi * (ph % 1))) if t > b - .1 else 0; pan = 26 * math.sin(2 * math.pi * ph) if t > b else 0
    def hold(c, q, x, y):
        if q > 0:
            with at(c, x, y, 1, -8 + pan * .4): line(c, 0, 0, 66, 0, S(IVORY, 13)); c.drawPath(path([(60, -12), (206, -12), (186, 24), (80, 24)]), F(G2)); c.drawPath(path([(60, -12), (206, -12), (186, 24), (80, 24)]), S(IVORY, 5))
    fig(c, "him", 930, 1130, 1.24, t, arm=((-46, 128), (92, 74 - 14 * up), 1, -1), eyes="happy" if t > w(4, 4) else "smug", mouth="grin", brow="up", look=(.8, -.6 * up), hold=hold, talk=S4.t0 + .2 < t < b)
    for k in range(5): a = t * 5 + k * 1.3; c.drawCircle(1192 + 34 * math.cos(a) * (.4 + up), 655 - 190 * up - 20 * math.sin(a * 1.3) - k * 6 * up, 15 - k, F(GOLD if k % 2 else IVORY))
    fk = math.sin(math.pi * u(t, b + .02, .75))
    for k in range(9):
        if fk > .02: h_ = fk * (170 + 70 * osc(t, 3.1, k * 1.9)) * (1 - abs(k - 4) / 6); x = 1118 + k * 17; p = skia.Path(); p.moveTo(x - 24, 706); p.quadTo(x - 18 + 14 * osc(t, 4, k), 706 - h_ * .6, x + 10 * osc(t, 5, k), 706 - h_); p.quadTo(x + 24, 706 - h_ * .5, x + 24, 706); p.close(); c.drawPath(p, F([GOLD, "#E8743A", GOLDHI][k % 3], .85))
    for k in range(3): p = skia.Path(); x = 1160 + 40 * k; y = 640 - (t * 90 + k * 60) % 220; p.moveTo(x, y); p.cubicTo(x + 24, y - 30, x - 24, y - 60, x + 8, y - 92); c.drawPath(p, S(IVORY, 7, .16, 4))
    rr(c, 130, 905, 1660, 300, 14, F("#1F1B22")); rr(c, 110, 880, 1700, 40, 14, F(G2)); rr(c, 110, 880, 1700, 40, 14, S(IVORY, 5))
    for x in (300, 520, 1330, 1580): c.drawOval(skia.Rect.MakeLTRB(x - 74, 862, x + 74, 886), F(IVORY)); c.drawOval(skia.Rect.MakeLTRB(x - 44, 852, x + 44, 876), F(G3))
    pill(c, "MONDAY", 960, 336, t, w(4, 0), 52, hot=True); bubble(c, "again!!", 420, 480, t, w(4, 4) + .1, 40)
S4 = Scene(e(3) + .25, bg4, dr4, [(8.4, (1080, 640, 1.42, 2.2)), (9.45, (1040, 610, 1.26, -.6)), (10.6, (950, 560, 1.0, -1.8))], into="whip", d=-1, fg=lambda c, t: near_crowd(c, (150, 1800), t, 1130))

# ================================================================== 5 and 10. the climbing wall
HOLDS = [(np.random.default_rng(100 + i).uniform(-400, 2300), np.random.default_rng(200 + i).uniform(-820, 960), 14 + (i * 7) % 20, i) for i in range(120)]
def holds(c):
    for x, y, r, i in HOLDS:
        p = skia.Path(); n = 7
        for k in range(n): a = 2 * math.pi * k / n; rr_ = r * (.75 + .35 * math.sin(i + k * 2.3)); (p.moveTo if k == 0 else p.lineTo)(x + rr_ * 1.2 * math.cos(a), y + rr_ * math.sin(a))
        p.close(); q = F([G2, G3, G4, G2][i % 4]); q.setPathEffect(skia.CornerPathEffect.Make(r * .8)); c.drawPath(p, q)
def bg5(c):
    c.clear(col("#121015"))
    for k, pts in enumerate([[(-600, -450), (420, -450), (640, 420), (240, 1100), (-600, 1100)], [(420, -450), (1320, -450), (1180, 300), (640, 420)], [(1320, -450), (2600, -450), (2600, 700), (1180, 300)], [(640, 420), (1180, 300), (2600, 700), (2600, 1500), (240, 1100)]]):
        c.drawPath(path(pts), grad((0, -300), (400, 1100), ["#26212A", "#1D1921", "#29242E", "#1A161D"][k], "#100D12")); c.drawPath(path(pts), S(G3, 4, .7))
    holds(c)
    for x in (500, 1450): spot(c, x, -450, 1000, 90, 560, .2)
def rope(c, x0, y0, x1, y1, sag=0): p = skia.Path(); p.moveTo(x0, y0); p.quadTo((x0 + x1) / 2 + sag, (y0 + y1) / 2, x1, y1); c.drawPath(p, S(IVORY, 5, .85))
def dr5(c, t):
    tb = w(6, 0); f = max(0, t - tb); X = 980
    fall = 105 * back(cl(f / .42), 2.6) if f else 0; sw = (26 * osc(f, .75) * math.exp(-f * .5)) if f else 3 * osc(t, 1.2); y = 640 + fall
    rope(c, 1440, 330, 1450, -900); fig(c, "kid", 1440, 640 - 26 * max(0, t - S5.t0), .74, t, arm="up", legs="climb", step=t * 3.5, eyes="happy", mouth="grin", look=(-1, .5), seed=4)
    wy = y + 160 - 330 * (1 if f else 0) * 0; hx = X + 6 * sw * (1 if f else .3); rope(c, X, -900, hx, wy - 260)
    with at(c, hx, wy - 260, 1, (158 * eo(f / .4) if f else 0) - sw * .8):
        if not f: fig(c, "him", 0, 260, 1.12, t, arm=((-95, -118), (95, -135 + 16 * osc(t, 2.4)), -1, 1), legs="kick", step=t * 7, eyes="open", mouth="flat" if t < w(5, 2) else "grin", brow="up", look=(.4, -.8), headrot=3 * osc(t, 1.4))
        else: fig(c, "him", 0, 260, 1.12, t, arm=((-125, 10 + 50 * osc(t, 2.1)), (125, 10 - 50 * osc(t, 2.1)), -1, 1), legs="kick", step=t * 11, eyes="wide" if f < .45 else "happy", mouth="o" if f < .45 else "grin", brow="up", look=(0, .5))
    fig(c, "f1", 420, 1230, 1.05, t, arm="hips", arm2="cheer", k=u(t, tb + .3, .25), eyes="happy" if f else "wide", mouth="grin" if f else "o", brow="up", look=(.8, -.9), seed=2); 
    ring(c, X, wy - 260, t, tb + .3, 260); burst(c, hx, wy - 255, t, tb + .28, 16, 300, .6, IVORY, 5)
    pill(c, "WEDNESDAY", 450, 300, t, w(5, 0), 56, hot=True); pill(c, "BEGINNERS' WALL", 450, 420, t, S5.t0 + .25, 34)
    counter(c, "TIMES HE FELL", "7" if f > .2 else "6", 1590, 640, t, w(5, 2), 150, bump=tb + .2)
S5 = Scene(e(4) + .22, bg5, dr5, [(10.5, (960, 560, 1.0, 1.5)), (w(6, 0), (980, 520, 1.16, -2.2)), (w(6, 0) + .35, (980, 660, 1.0, 3.6)), (13.6, (980, 600, 1.12, -.8))], into="up", depth=.85, blur=.8, fg=lambda c, t: near_crowd(c, (1840,), t, 1160))

# ================================================================== 6. not "what are you doing"
def bg6(c):
    wall(c, "#16121A", BG0, 940)
    for i in range(16): x = -400 + (i * 613) % 2700; y = 60 + (i * 271) % 760; rr(c, x, y, 230 + i % 3 * 70, 84, 26, F(G1, .45)); rr(c, x, y, 230 + i % 3 * 70, 84, 26, S(G2, 3, .7)); rr(c, x + 34, y + 36, 120 + i % 3 * 50, 12, 6, F(G2))
    spot(c, 1560, -300, 1050, 60, 380, .16, "#E0A060"); spot(c, 360, -300, 1050, 60, 380, .14)
def head6(c, top): c.drawCircle(790, top + 92, 34, F(IVORY)); c.drawCircle(790, top + 84, 13, F(G2)); c.drawArc(skia.Rect.MakeLTRB(768, top + 96, 812, top + 134), 180, 180, True, F(G2)); text(c, "her", 842, top + 88, 40, align="l"); text(c, "online", 842, top + 122, 24, G4, "bold", "l"); line(c, 712, top + 152, 1208, top + 152, S(G2, 4))
def dr6(c, t):
    td = w(7, 10); y = 690 + (1 - eo(u(t, S6.t0, .4))) * 700
    fig(c, "her", 380, 1150, 1.18, t, arm="phone", eyes="flat" if t > w(7, 6) else "open", mouth="flat", brow="flat", look=(.4, .6), hold=held_phone, dim=.85)
    phone(c, 960, y, 520, 1000); head6(c, y - 500); a = "hey what are you doing"; n = int(cl((t - w(7, 5)) / (td - w(7, 5) - .05)) * len(a))
    rr(c, 730, y - 250, 460, 150, 30, F(G1)); rr(c, 730, y - 250, 460, 150, 30, S(G4, 4)); s = a[:n]; text(c, s[:12], 760, y - 186, 42, kind="bold", align="l"); text(c, s[12:].strip(), 760, y - 134, 42, kind="bold", align="l")
    if t < td: cx = 768 + (tw(s[:12], 42, "bold") if n <= 12 else tw(s[12:].strip(), 42, "bold")); (int(t * 4) % 2 == 0 or n) and line(c, cx, y - (218 if n <= 12 else 166), cx, y - (182 if n <= 12 else 130), S(GOLD, 5))
    for i in range(9):
        k0 = w(7, 3) + i * .13; q = u(t, k0, 1.5); sx = (90, 1840, 250, 1700, 60, 1880, 300, 1610, 160)[i]; yy = 380 + (i * 197) % 560 - 90 * q
        if 0 < q < 1: bubble(c, ("wyd", "hey, wyd?", "wyd rn")[i % 3], sx, yy, t, k0, 32, typed=False, out=k0 + 1.25)
    burst(c, 960, y - 172, t, td + .1, 18, 420, .5, seed=9); cross(c, 960, y - 172, 210, t, td, 30); pill(c, "EVERY GUY'S FIRST TEXT", 960, y + 60, t, td + .22, 40, hot=True)
    fig(c, "him", 1530, 1150, 1.22, t, arm="phone", arm2="shrug", k=u(t, td, .25), eyes="smug", mouth="smirk", brow="cocky", look=(-.9, -.1), talk=w(7, 0) < t < td, hold=held_phone if t < td else None)
S6 = Scene(e(6) + .36, bg6, dr6, [(13.4, (1330, 660, 1.42, -2.2)), (w(7, 5), (1180, 630, 1.26, -.6)), (w(7, 8), (960, 560, 1.10, 1.0)), (17.0, (960, 540, 1.24, 2.0))], into="whip", fg=lambda c, t: near_crowd(c, (-60, 1990), t, 1180))

# ================================================================== 7. one photo, one line
def dr7(c, t):
    tp, tl = w(8, 3), w(9, 0); y = 730; fly = eo(u(t, tp - .1, .5))
    fig(c, "her", 380, 1150, 1.18, t, arm="phone", eyes="open" if t < tl + .7 else "happy", mouth="flat" if t < tp else "o" if t < tl + .4 else "grin", brow="up", look=(.5, .5), hold=held_phone)
    phone(c, 960, y, 560, 1080)
    if t < tp: head6(c, 190)
    if t > tp - .1:
        x = lerp(1520, 960, fly); yy = lerp(700, 436, fly); 
        with at(c, x, yy, lerp(.12, .92, fly), lerp(35, -4, fly)):
            c.drawRect(skia.Rect.MakeLTRB(-226, -210, 226, 236), F(IVORY)); c.save(); c.clipRect(skia.Rect.MakeLTRB(-204, -190, 204, 170)); c.drawRect(skia.Rect.MakeLTRB(-204, -190, 204, 170), F("#1C1820")); c.scale(.42, .42); c.translate(-960, -560); holds(c)
            rope(c, 960, -300, 980, 500); fig(c, "him", 980, 260, 1.45, 11.3, arm=((-120, 40), (120, -20), 1, -1), legs="kick", step=2.2, eyes="wide", mouth="o", brow="up", rot=160, bob=0); fig(c, "kid", 1290, 640, .9, 1, arm="up", eyes="happy", mouth="grin", legs="climb"); c.restore()
            text(c, "sent", 0, 216, 30, "#6E6671", "bold")
        fl = 1 - u(t, tp + .02, .28)
        if fl < 1 and fl > 0: c.drawRect(skia.Rect.MakeLTRB(-800, -800, 3000, 2200), F(IVORY, .5 * fl))
    chat(c, "the wall won.", 1200, 712, t, w(9, 0), "r", True, 44); chat(c, "rematch saturday.", 1200, 800, t, w(9, 3), "r", True, 44)
    chat(c, "hahaha NO", 720, 888, t, w(9, 4) + .42, "l", False, 44) if t > w(9, 4) + .42 else None
    burst(c, 960, 470, t, tp + .3, 20, 460, .5, IVORY, 11)
    for i in range(6):
        k = u(t, w(9, 4) + .15 + i * .09, 1.0)
        if 0 < k < 1:
            with at(c, 640 - 190 * k + 22 * math.sin(i * 2 + 5 * k), 700 - 330 * k - i * 14, .55 + .2 * (i % 2), 15 * math.sin(i), 1 - k): c.drawPath(L.heart(), F(GOLD))
    fig(c, "him", 1530, 1150, 1.22, t, arm="phone", eyes="smug" if t < tl else "happy", mouth="smirk" if t < tl else "grin", brow="cocky", look=(-.8, .4), talk=w(8, 0) < t < e(8) or w(9, 0) < t < e(9), hold=held_phone)
S7 = Scene(e(7) + .24, bg6, dr7, [(16.8, (1260, 620, 1.22, 2.0)), (w(8, 3) + .3, (980, 540, 1.12, -1.6)), (w(9, 0), (1040, 590, 1.22, -.4)), (w(9, 3) + .2, (985, 640, 1.16, .8)), (22.2, (800, 660, 1.22, 2.0))], into="zoom", fg=lambda c, t: near_leaves(c, 1990, 1250, .8, t))

# ================================================================== 8. curious
def bg8(c):
    wall(c, "#1A161D", BG0, 900); rr(c, 620, 40, 700, 600, 18, F("#0D0B10")); c.save(); c.clipRect(skia.Rect.MakeLTRB(620, 40, 1320, 640)); stars(c, 9, 200); skyline(c, 11, 600, 80, 330, "#1A161D", wa=.9); c.restore(); rr(c, 620, 40, 700, 600, 18, S(G4, 7)); line(c, 970, 40, 970, 640, S(G4, 5))
    c.drawPath(path([(560, -20), (690, -20), (640, 760), (540, 780)]), F(G1)); c.drawPath(path([(1380, -20), (1250, -20), (1300, 760), (1400, 780)]), F(G1))
    for i in range(6): x = 80 + i * 78; rr(c, x, 170 + (i % 2) * 130, 66, 84, 4, F(G3, .8)); rr(c, x + 7, 178 + (i % 2) * 130, 52, 54, 2, F(BG1))
    c.drawRect(skia.Rect.MakeLTRB(1610, 610, 1626, 880), F(G3)); c.drawPath(path([(1540, 610), (1700, 610), (1664, 490), (1576, 490)]), F(G5)); c.drawCircle(1620, 600, 320, radial(1620, 600, 320, IVORY, .3))
def dr8(c, t):
    tc = w(10, 2); rr(c, 330, 850, 1260, 130, 50, F(G2)); rr(c, 330, 850, 1260, 130, 50, S(G5, 5)); rr(c, 250, 700, 70, 420, 26, F(G1)); rr(c, 250, 700, 70, 420, 26, S(G5, 5)); rr(c, 370, 780, 250, 96, 44, F(G4)); rr(c, 370, 780, 250, 96, 44, S(IVORY, 4)); rr(c, 330, 940, 1260, 260, 20, F(G1))
    k = u(t, S8.t0, .25); fig(c, "her", 960, 1130, 1.34, t, arm="phone", legs="sit", eyes="happy" if t < tc else "open", mouth="grin" if t < tc else "smile", brow="up", look=(.2, .4), hold=held_phone, headrot=5 * osc(t, 1.6) * (t < tc) + 6 * u(t, tc, .3))
    c.drawCircle(960, 720, 330, radial(960, 720, 330, IVORY, .12))
    for i in range(7): k_ = (t * .8 + i / 7) % 1; c.save(); c.translate(960 + (300 + 40 * (i % 3)) * (1 if i % 2 else -1) + 20 * osc(t, .6, i), 860 - 420 * k_); c.scale(.6, .6); c.drawPath(L.heart(), F(GOLD, .8 * math.sin(math.pi * k_))); c.restore()
    bubble(c, "wait... can I come?", 1010, 455, t, tc - .1, 58, cps=30); 
S8 = Scene(e(9) + .26, bg8, dr8, [(22.0, (900, 660, 1.0, -2.4)), (24.2, (990, 560, 1.46, 2.0))], into="lens", fg=lambda c, t: near_leaves(c, 0, 1200, 1.0, t))

# ================================================================== 9. busy? no pressure
def bg9(c):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -300), (0, 1000), "#151118", "#0C0A0E")); stars(c, 21, 60, 300); skyline(c, 23, 760, 200, 620, "#141117"); 
def shop(c, x, name):
    c.drawRect(skia.Rect.MakeXYWH(x, 260, 640, 720), F("#1D1921")); c.drawRect(skia.Rect.MakeXYWH(x, 260, 640, 720), S(G2, 4)); rr(c, x + 40, 480, 380, 400, 10, F("#4A434F")); rr(c, x + 40, 480, 380, 400, 10, S(G5, 5)); c.drawPath(path([(x + 40, 880), (x + 160, 480), (x + 230, 480), (x + 110, 880)]), F(IVORY, .06))
    rr(c, x + 460, 510, 140, 470, 8, F("#131015")); rr(c, x + 460, 510, 140, 470, 8, S(G3, 5)); c.drawCircle(x + 580, 750, 8, F(G4))
    for k in range(8): c.drawPath(path([(x + 10 + k * 78, 390), (x + 88 + k * 78, 390), (x + 88 + k * 78, 470), (x + 10 + k * 78, 470)]), F([IVORY, G2][k % 2], .55 if k % 2 == 0 else 1)); c.drawArc(skia.Rect.MakeXYWH(x + 10 + k * 78, 440, 78, 58), 0, 180, True, F([IVORY, G2][k % 2], .55 if k % 2 == 0 else 1))
    text(c, name, x + 320, 350, 48, G4, track=6)
def dr9(c, t):
    tn, tg = w(12, 0), w(12, 2); v = key(t, [(tg - .2, 0.0), (tg + .5, 1.0)]); D = 330 * max(0, t - tg - .1) * v
    for i, n in enumerate(["CORNER CAFE", "BOOKS", "RECORDS", "BAKERY"]): shop(c, -260 + i * 690 - D, n)
    for i in range(5): x = 40 + i * 690 - D; line(c, x, 300, x, 1000, S(G4, 10)); c.drawCircle(x, 290, 30, F(IVORY)); c.drawCircle(x, 290, 240, radial(x, 290, 240, IVORY, .28))
    c.drawRect(skia.Rect.MakeLTRB(-800, 985, 3000, 1800), F("#0E0C10")); line(c, -800, 985, 3000, 985, S(G4, 5))
    st = max(0, t - tg - .05) * 9.5
    for i, (who, dx) in enumerate((("f5", 330), ("f1", 560))):
        x = 960 + dx + (1 - eo(u(t, tg - .15, .6))) * 700; fig(c, who, x, 1080, 1.1, t, arm=((-76 + 46 * math.sin(st + i), 146), (76 + 46 * math.sin(st + i), 146), 1, -1), arm2="wave", k=u(t, tg, .2) - u(t, tg + .7, .2), legs="walk", step=st + i, eyes="happy", mouth="grin", look=(-.6, 0), seed=i + 3, dim=.85)
    def hold(c, q, x, y):
        if t < tg - .1: held_phone(c, q, x, y)
        elif q < 0: rr(c, x - 62, y + 26, 130, 76, 24, F(G2)); rr(c, x - 62, y + 26, 130, 76, 24, S(GOLD, 5)); c.drawArc(skia.Rect.MakeLTRB(x - 32, y - 10, x + 38, y + 60), 180, 180, False, S(GOLD, 6))
    a = "phone" if t < tg - .1 else ((-78 + 40 * math.sin(st), 150), (78 + 46 * math.sin(st), 146), 1, -1)
    fig(c, "him", 960, 1080, 1.2, t, arm=a, legs="walk" if t > tg else "stand", step=st, eyes="open" if t < tn else "happy", mouth="flat" if t < tn else "grin", brow="up", look=(-.3, .5) if t < tn else (.8, -.1), hold=hold, bob=1)
    bubble(c, "ugh, busy this week :(", 1130, 700, t, w(11, 0) - .05, 46, out=tn - .05, tail=290); bubble(c, "no worries!", 1010, 470, t, tn, 56, hot=True, out=w(12, 4) - .2)
    counter(c, "PRESSURE", "0%", 560, 560, t, tn + .25, 130, hot=True, out=tg + .1); pill(c, "GOING ANYWAY", 960, 300, t, w(12, 4), 56, hot=True)
def fg9(c, t):
    D = 1100 * max(0, t - w(12, 2) - .1)
    for i in range(6): x = 260 + i * 1500 - D; p = skia.Path(); p.addRect(skia.Rect.MakeLTRB(x - 34, -300, x + 34, 1500)); near(c, shape=p, blur=14)
S9 = Scene(e(10) + .34, bg9, dr9, [(24.0, (1060, 650, 1.34, 2.0)), (w(12, 0), (1000, 600, 1.2, -1.2)), (w(12, 2), (1040, 600, 1.04, .2)), (28.2, (1180, 620, 1.08, 1.8))], into="whip", d=1, depth=.4, fg=fg9)

# ================================================================== 10. Saturday
def dr10(c, t):
    tw_, ts = w(13, 7), w(13, 1); X = 700; HX = 1180; q = key(t, [(ts, 0.0), (tw_ - .05, 1.0)], lambda x: x); hy = lerp(1500, 330, q)
    c.drawCircle(960, -330, 60, F(GOLD)); c.drawCircle(960, -330, 60, S(GOLDHI, 5)); rope(c, HX, hy - 250, HX, -900); rope(c, X, 560, X, -900)
    s = t * 7; arrived = t > tw_ - .05
    fig(c, "him", X, 860 - 22 * osc(t, .3), 1.12, t, arm=((-95, -118), (95, -128), -1, 1), legs="kick", step=t * 4, eyes="open" if q < .35 else "wide", mouth="flat" if q < .35 else "o" if t < tw_ + .55 else "grin", brow="up", look=(-.6, -.6) if q < .25 else (1, lerp(.9, -.9, q)))
    aa = ((-96, -100 + 50 * math.sin(s)), (96, -100 - 50 * math.sin(s)), -1, 1) if not arrived else ((-95, -128), (46, 128), -1, -1)
    fig(c, "her", HX, hy + 60, 1.12, t, arm=aa, legs="climb", step=s if not arrived else 1, eyes="happy" if arrived else "open", mouth="grin", brow="up", look=(-1, .7) if arrived else (0, -1), outfit="tee")
    fig(c, "kid", 1660, 640, .74, t, arm="up", legs="climb", step=t * 2, eyes="wide" if arrived else "happy", mouth="o" if arrived else "smile", look=(-1, -.5), seed=4)
    burst(c, HX, 60, t, tw_ + .02, 30, 520, .9, seed=21); ring(c, HX, 60, t, tw_, 520, .6, GOLD)
    for i in range(40):
        a_ = t - tw_ - .05
        if a_ > 0: g_ = np.random.default_rng(700 + i); x_ = HX + g_.uniform(-760, 760); y_ = -420 + g_.uniform(-260, 60) + 520 * a_ + 30 * osc(t, 1, i); c.save(); c.translate(x_, y_); c.rotate(200 * a_ * g_.uniform(-2, 2)); c.drawRect(skia.Rect.MakeLTRB(-11, -6, 11, 6), F([GOLD, IVORY, WINE, G5][i % 4])); c.restore()
    pill(c, "SATURDAY", 300, 470, t, ts, 60, hot=True, out=w(13, 3)); bubble(c, "keep up!", HX + 96, -60, t, tw_ + .05, 60, tail=210)
    counter(c, "HER FIRST TIME", "TOP", 385, 330, t, tw_ + .35, 110)
S10 = Scene(e(12) + .26, bg5, dr10, [(28.0, (760, 640, 1.12, -2.4)), (w(13, 3), (960, 620, 1.02, .4)), (w(13, 7), (980, 270, 1.0, 2.6)), (31.4, (1000, 240, 1.10, -1.2))], into="up", depth=.85, blur=.8)

# ================================================================== 11. your whole world
def bg11(c):
    c.clear(col("#0A080C")); stars(c, 31, 260, 1500); c.drawCircle(500, 300, 700, radial(500, 300, 700, "#5A2A3A", .28)); c.drawCircle(1700, 900, 600, radial(1700, 900, 600, G3, .25))
def dr11(c, t):
    X, Y, R = 960, 520, 300; g = 1 + .16 * eo(u(t, w(14, 6), .4)); a = -2.4 + (t - S11.t0) * 2.3; px, py = X + 590 * math.cos(a), Y + 215 * math.sin(a); front = math.sin(a) > 0
    c.save(); c.translate(X, Y); c.scale(1, .365); c.drawCircle(0, 0, 590, S(G4, 5, .9, dash=(26, 22))); c.restore()
    def him():
        c.save(); c.translate(px, py); k = .5 + .16 * math.sin(a); c.scale(k, k); c.rotate(22 * osc(t, .5)); fig(c, "him", 0, 240, 1, t, arm=((-120, 10 + 30 * osc(t, 1.3)), (120, 10 - 30 * osc(t, 1.3)), -1, 1), legs="kick", step=t * 5, eyes="wide", mouth="o", brow="sad", look=(cl((X - px) / 200, -1, 1), cl((Y - py) / 200, -1, 1))); c.drawCircle(0, -208, 86, F(IVORY, .10)); c.drawCircle(0, -208, 86, S(IVORY, 6)); c.restore()
    if not front: him()
    c.drawCircle(X, Y, R * 1.7 * g, radial(X, Y, R * 1.7 * g, IVORY, .22)); c.save(); c.translate(X, Y); c.scale(g, g); pc = skia.Path(); pc.addCircle(0, 0, R); c.drawCircle(0, 0, R, F("#3B343F")); c.save(); c.clipPath(pc, doAntiAlias=True)
    for i in range(9): x = ((i * 173 + t * 60) % 900) - 450; rr(c, x, -250 + (i * 131) % 500, 150 + i % 3 * 60, 46, 23, F(G3, .55))
    c.translate(0, 330); fig(c, "her", 0, 330, 1.75, t, eyes="open", mouth="smile", brow="up", look=(cl((px - X) / 400, -1, 1), cl((py - Y) / 300, -1, 1)), arm="down"); c.restore(); c.drawCircle(0, 0, R, S(IVORY, 9)); c.restore()
    if front: him()
    burst(c, X, Y, t, w(14, 6) + .38, 26, 620, .7, seed=31); cross(c, X, Y, 330, t, w(14, 6) + .28, 44); pill(c, "YOUR WHOLE WORLD", X, 120, t, w(14, 5), 52, rot=-2)
S11 = Scene(e(13) + .62, bg11, dr11, [(31.2, (960, 540, .82, -5)), (33.6, (960, 520, 1.12, 4))], into="lens", depth=.3)

# ================================================================== 12. a life she walks into
def bg12(c):
    wall(c, "#120F15", BG0, 930); 
    for x in range(-600, 2600, 210): rr(c, x, -300, 180, 1200, 8, S(G1, 3, .6))
def dr12(c, t):
    o = eo(u(t, w(15, 0) - .1, .7)); X0, X1, Y0, Y1 = 600, 1180, 130, 990; tw_ = w(15, 5)
    lit = "#F1C98A"; c.drawPath(path([(X0, Y1), (X1, Y1), (X1 + 420 * o, 1500), (X0 - 420 * o, 1500)]), F(lit, .20 * o, 14)); c.drawCircle(890, 560, 900, radial(890, 560, 900, lit, .22 * o))
    for k in range(7):
        a_ = math.radians(200 + k * 22 + 5 * osc(t, .2, k)); q_ = skia.Path(); q_.moveTo(890, 600); q_.lineTo(890 + 1500 * math.cos(a_ - .05), 600 + 1500 * math.sin(a_ - .05)); q_.lineTo(890 + 1500 * math.cos(a_ + .05), 600 + 1500 * math.sin(a_ + .05)); q_.close(); c.drawPath(q_, F(lit, .085 * o, 20))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(X0, Y0, X0 + (X1 - X0) * o, Y1)); c.drawRect(skia.Rect.MakeLTRB(X0, Y0, X1, Y1), grad((0, Y0), (0, Y1), "#6B4A2E", "#A87842")); bulbs(c, X0, 210, X1, 200, 50, 9, t); 
    c.drawPath(path([(1010, 990), (1180, 990), (1180, 300), (1090, 400)]), F("#7D5836")); [c.drawCircle(1070 + (i * 47) % 100, 480 + i * 62, 13, F(IVORY, .7)) for i in range(8)]
    for i, (who, x) in enumerate((("f4", 690), ("f1", 800), ("f3", 1040))): fig(c, who, x, 960 + 8 * abs(osc(t, 1.2, i)), .78, t, arm="cheer", eyes="happy", mouth="grin", seed=i, look=(.2, .1))
    c.drawRect(skia.Rect.MakeLTRB(X0, 880, X1, 910), F(IVORY)); c.drawRect(skia.Rect.MakeLTRB(X0, 910, X1, 990), F("#4C331F")); [rr(c, X0 + 70 + i * 120, 836, 26, 44, 5, F(IVORY)) for i in range(5)]
    c.restore(); c.drawRect(skia.Rect.MakeLTRB(X0, Y0, X1, Y1), S(IVORY, 11))
    if o > .02: d = 190 * o; q = [(X1, Y0), (X1 + d, Y0 - 34 * o), (X1 + d, Y1 + 60 * o), (X1, Y1)]; c.drawPath(path(q), F("#241F28")); c.drawPath(path(q), S(IVORY, 8)); c.drawCircle(X1 + d * .84, 600, 14, F(GOLD))
    else: c.drawRect(skia.Rect.MakeLTRB(X0, Y0, X1, Y1), F("#241F28")); c.drawCircle(X0 + 60, 600, 14, F(GOLD))
    text(c, "YOUR LIFE", 890, 372, 50, IVORY, track=6, a=eo(u(t, w(15, 0) + .25, .3)))
    fig(c, "him", 1540, 1130, 1.2, t, arm="hips", arm2=((-150, 34), (46, 128), -1, -1), k=u(t, w(15, 2) - .1, .35), eyes="happy" if t > w(15, 2) else "smug", mouth="grin", brow="up", look=(-.9, 0), talk=w(15, 0) < t < w(15, 2))
    p = key(t, [(w(15, 2) - .3, 0.0), (tw_ + .35, 1.0)], lambda x: x); st = (t - S12.t0) * 9; mv = 0 < p < 1
    fig(c, "her", lerp(120, 880, p), lerp(1130, 1040, p), lerp(1.18, 1.0, p), t, arm=((-72 + 46 * math.sin(st), 146), (72 + 46 * math.sin(st), 146), 1, -1) if mv else "down", arm2="wave", k=u(t, tw_ + .4, .25), legs="walk" if mv else "stand", step=st, eyes="open" if p < .9 else "happy", mouth="smile" if p < .9 else "grin", brow="up", look=(.9, -.1))
S12 = Scene(e(14) + .22, bg12, dr12, [(33.4, (1120, 620, 1.16, 2.4)), (w(15, 2), (800, 590, 1.04, .6)), (w(15, 5), (880, 580, 1.16, -1.2)), (e(15) + .05, (890, 560, 1.3, -.8)), (e(15) + .5, (890, 560, 3.0, 0))], into="whip", d=-1, fg=lambda c, t: near_leaves(c, 1990, 1220, .9, t))

# ================================================================== 13. the studio of the lens: follow
CARD = [(300, 470, "chat"), (300, 700, "heart"), (1620, 470, "cal"), (1620, 700, "lens")]
def bg13(c):
    wall(c, "#1B1319", BG0, 960); bricks(c, y1=960, a=.6); c.drawCircle(960, 330, 640, radial(960, 330, 640, "#8A3040", .30))
    for x0 in (-160, 1600):
        rr(c, x0, 60, 480, 900, 10, F("#110E13")); rr(c, x0, 60, 480, 900, 10, S(G2, 5))
        for r in range(5):
            y = 220 + r * 165; line(c, x0, y, x0 + 480, y, S(G3, 6)); x = x0 + 18; g = np.random.default_rng(r + x0 + 500)
            while x < x0 + 440: ww = int(g.integers(18, 38)); hh = int(g.integers(76, 126)); rr(c, x, y - hh, ww, hh, 3, F([G1, G2, G3, "#4A1A26"][int(g.integers(0, 4))])); x += ww + 5
def dr13(c, t):
    t0 = S13.t0; tl, tn, te = w(16, 1), w(16, 4), w(16, 8); X, Y = 960, 300
    # the round window is the lens of the profile picture
    k = pop(t, t0 + .02, .5); 
    with at(c, X, Y, max(.01, k)):
        c.drawCircle(0, 0, 232, F("#D9CFBD")); c.drawCircle(0, 0, 232, radial(-60, -80, 330, "#FFFFFF", .3, 0)); lens(c, 0, 0, 232, 45, 0)
        pass
    a = eo(u(t, tl, .4)); text(c, "the", X - 268 - 20 * (1 - a), 332, 84, "#F1DCC8", "it", "r", a); text(c, "lens", X + 268 + 20 * (1 - a), 332, 84, "#F1DCC8", "it", "l", a)
    spot(c, 960, 400, 1150, 200, 380, .22, "#E8A060")
    kk = eo(u(t, tl - .2, .35)); fig(c, "him", 960, 1405, 1.3, t, arm="hips", arm2=((-150, -40), (150, -40), -1, 1), k=kk, eyes="smug" if t < te else "happy", mouth="smirk" if t < te else "grin", brow="cocky", look=(0, -.1), talk=w(16, 0) < t < e(16))
    p = pop(t, tl + .12, .4); burst(c, 960, 612, t, tl + .2, 30, 700, .7, seed=41)
    if p > .01:
        with at(c, 960, 612, p * (1 + .02 * osc(t, 1.2)), -1): s = "FOLLOW  @THEDATINGLENS_"; ww = tw(s, 56) + 110; rr(c, -ww / 2, -56, ww, 112, 56, F(WINE, .8, 26)); rr(c, -ww / 2, -56, ww, 112, 56, F(WINE)); rr(c, -ww / 2, -56, ww, 112, 56, S(GOLD, 5)); text(c, s, 0, 20, 56)
    for i, (x, y, n) in enumerate(CARD):
        z = pop(t, tn + i * .16)
        if z <= .01: continue
        with at(c, x, y + 8 * osc(t, .4, i), z, 3 * math.sin(i * 2 + 1)):
            rr(c, -78, -88, 156, 176, 24, F(BG0)); rr(c, -78, -88, 156, 176, 24, S(IVORY, 6)); g = S(GOLD, 8)
            if n == "chat": rr(c, -46, -40, 92, 62, 18, g); c.drawPath(path([(-18, 22), (-24, 46), (8, 22)], False), g)
            elif n == "heart": c.drawPath(L.heart(1.1), g)
            elif n == "cal": rr(c, -44, -36, 88, 78, 12, g); line(c, -44, -12, 44, -12, g); line(c, -20, -48, -20, -30, g); line(c, 20, -48, 20, -30, g)
            else: c.drawCircle(-8, -8, 34, g); line(c, 18, 18, 46, 46, S(GOLD, 13))
def over13(c, t):
    k = pop(t, S13.t0 + .02, .5)
    if k > .01:
        with at(c, 960, 300, k): text(c, "dating", 0, 44, 176, "#6A1526", "it")
S13 = Scene(e(15) + .42, bg13, dr13, [(36.1, (960, 380, 1.5, 3.0)), (w(16, 1) + .3, (960, 540, 1.02, -1.0)), (DUR, (960, 530, 1.10, 1.0))], into="flash", over=over13)

SC = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13]
# how curious she is: a meter that only moves when he lives his life
HUD = [(S2.t0 + .3, 3), (w(2, 2), 2), (w(3, 7), 9), (w(4, 4), 18), (w(6, 0) + .3, 27), (w(7, 10) + .1, 21), (w(8, 3) + .3, 48), (w(9, 4), 72), (w(10, 2), 88), (w(12, 0) + .2, 91), (w(13, 7), 100)]
def hud(c, t):
    a = u(t, HUD[0][0], .3) * (1 - u(t, S11.t0 - .1, .2))
    if a <= 0: return
    v = HUD[0][1]; j = -9
    for (ta, va), (tb, vb) in zip(HUD, HUD[1:]):
        if t >= tb: v = vb; j = tb
        if tb <= t < tb + .4: v = lerp(va, vb, eo((t - tb) / .4))
    x, y, ww = 660, 62, 600; hot = 1 - u(t, j, .5); c.saveLayerAlpha(None, int(255 * a)); rr(c, x - 30, y - 50, ww + 60, 92, 30, F("#000000", .5, 20))
    text(c, "HER CURIOSITY", x, y - 12, 25, align="l"); text(c, f"{int(round(v))}%", x + ww, y - 12, 27, GOLD, align="r"); rr(c, x, y, ww, 22, 11, F(BG0)); rr(c, x + 3, y + 3, max(16, (ww - 6) * v / 100), 16, 8, F(mix(GOLD, "#FFFFFF", hot * .7))); rr(c, x, y, ww, 22, 11, S(IVORY, 3.5)); c.restore()

TR = dict(whip=.17, up=.17, lens=.42, zoom=.20, flash=.30)
def surf(): return skia.Surface(W, H)
def shot(sc, t, **k):
    s = surf(); c = s.getCanvas(); c.clear(col(BG0)); draw_scene(c, sc, t, **k); return s
def rgb(s): return np.ascontiguousarray(s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3])
MB = [(T_CH, T_CH + .75), (w(6, 0), w(6, 0) + .4)]                      # real motion blur (averaged sub-frames) on the falls

def render_frame(t, i=None):
    i = int(round(t * FPS)) if i is None else i; n = max(k for k, s in enumerate(SC) if t >= s.t0 or k == 0); sc = SC[n]; nx = SC[n + 1] if n + 1 < len(SC) else None; img = None
    if nx and nx.into in ("whip", "up", "zoom") and t > nx.t0 - TR[nx.into]:         # leaving
        k = ei((t - nx.t0 + TR[nx.into]) / TR[nx.into])
        if nx.into == "zoom": img = rgb(shot(sc, t, zoom=1 + 1.0 * k))
        else: img = rgb(shot(sc, t, **({"ox": 1500 * k * nx.d} if nx.into == "whip" else {"oy": -900 * k})))
        b = int(1 + 210 * k)
        img = cv2.GaussianBlur(img, (0, 0), 1 + 7 * k) if nx.into == "zoom" else cv2.blur(img, (b, 1) if nx.into == "whip" else (1, b))
    elif n and sc.into in ("whip", "up", "zoom") and t < sc.t0 + .26:                  # arriving
        k = 1 - eo((t - sc.t0) / .26); b = int(1 + 210 * k * k)
        if sc.into == "zoom": img = cv2.GaussianBlur(rgb(shot(sc, t, zoom=1 - .28 * k)), (0, 0), .01 + 6 * k)
        else: img = cv2.blur(rgb(shot(sc, t, **({"ox": -1100 * k * sc.d} if sc.into == "whip" else {"oy": 700 * k}))), (b, 1) if sc.into == "whip" else (1, b))
    elif any(a <= t < b for a, b in MB): img = np.mean([rgb(shot(sc, t + j / FPS / 10 * .6)).astype(np.float32) for j in range(10)], 0).astype(np.uint8)
    else: s = shot(sc, t); img = None
    if img is not None: s = surf(); s.getCanvas().drawImage(skia.Image.fromarray(np.ascontiguousarray(np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])), colorType=skia.kRGBA_8888_ColorType), 0, 0)
    c = s.getCanvas()
    if n and sc.into == "lens" and t < sc.t0 + TR["lens"]:                           # our own cut: the magnifying glass opens the next scene
        k = (t - sc.t0) / TR["lens"]; r = 60 + 1300 * k ** 2.2; old = shot(SC[n - 1], sc.t0 + (t - sc.t0) * .5, zoom=1 + .1 * k); new = s; s = old; c = s.getCanvas(); c.save(); p = skia.Path(); x, y = W / 2, H / 2; p.addCircle(x, y, r); c.clipPath(p, doAntiAlias=True)
        c.translate(x, y); m = 1.5 - .5 * eo(k); c.scale(m, m); c.translate(-x, -y); c.drawImage(new.makeImageSnapshot(), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore(); lens(c, x, y, r, 45, 0)
    if sc.into == "flash" and t < sc.t0 + .35: c.drawRect(skia.Rect.MakeWH(W, H), F("#FFF1D6", 1 - eo((t - sc.t0) / .35)))
    if nx and nx.into == "flash" and t > nx.t0 - .16: c.drawRect(skia.Rect.MakeWH(W, H), F("#FFF1D6", ei((t - nx.t0 + .16) / .16)))
    dust(c, t); x = finish(rgb(s), i)
    # the interface stays sharp and out of the vignette, as in the examples
    o = skia.Surface(W, H); c = o.getCanvas(); c.clear(0)
    if sc.over and t > sc.t0 + .02: draw_scene(c, sc, t, over=True)
    hud(c, t); caption(c, t, PAGES); text(c, HANDLE, W - 48, 58, 24, G5, "bold", "r", .8)
    z = o.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32); al = z[..., 3:] / 255; x = x * (1 - al) + z[..., :3] * al
    end = 1 - eo(u(t, DUR - .4, .36)); return np.clip(x * end, 0, 255).astype(np.uint8)
