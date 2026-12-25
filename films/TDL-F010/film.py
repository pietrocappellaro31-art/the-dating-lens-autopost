"""LAW 9: TURN THE CHAT INTO A PLAN — object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on a river at night between a stone pier and a little cafe):
  BEFORE  Days of texting: ivory message bubbles pop up one after another and stack into a tall tower on the pier. It
          never reaches the other side. The tower sways, tips over the water and its bubbles drop into the river.
  AFTER   "Let's continue this over a drink. Thursday?" One gold bubble rises from the pier, then stretches across the
          water (the signature move) and settles on the far bank as a bridge. Lanterns light along it one by one and the
          cafe's window and door glow, their light spilling on the river.
  CLOSE   "Texting is the bridge, not the date."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (14, 21, 44); STONE = (58, 62, 86)
DUR = 14.6
SHOW_TEXT = True

TOP = 1150.0                    # top of the pier, the far bank and the bridge deck
WATER = 1205.0                  # the river's surface
PIER_X1 = 300.0                 # the pier's edge over the water
BANK_X0 = 760.0                 # the far bank's edge
BW, BH = 200.0, 58.0            # one message bubble
NB = 7                          # bubbles in the tower
T_POP = [0.25 + 0.42 * i for i in range(NB)]                  # the bubbles pop up and stack
T_SWAY = 3.25; T_TIP0, T_TIP1 = 3.75, 4.3                     # it sways, tips over the water
T_FALL = T_TIP1                                                # then its bubbles drop into the river
T_G0 = 6.25; T_G1 = 6.9; T_ST0, T_ST1 = 7.0, 7.85             # the gold bubble rises, then stretches across
T_LAMP = [8.05 + 0.22 * i for i in range(4)]; T_CAFE0, T_CAFE1 = 8.5, 9.5


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mixc(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))


def rot(dx, dy, th): return dx * math.cos(th) - dy * math.sin(th), dx * math.sin(th) + dy * math.cos(th)


# ------------------------------------------------------------------ timing
def cafe_k(t): return eio((t - T_CAFE0) / (T_CAFE1 - T_CAFE0))
def lamp_k(t, i): return ss((t - T_LAMP[i]) / 0.3)


def tower_angle(t):
    """the tower's sway, then the tip over the pier's edge (screen-clockwise, radians)."""
    sway = 0.035 * math.sin((t - T_SWAY) * 9.0) * ss((t - T_SWAY) / 0.2) * (1 - ss((t - T_TIP0) / 0.15)) if t > T_SWAY else 0.0
    tip = 0.85 * cl((t - T_TIP0) / (T_TIP1 - T_TIP0)) ** 2
    return sway + tip


def bubble_pose(t, i):
    """(cx, cy, angle, scale, alpha, sunk) of the i-th ivory bubble."""
    k = eo((t - T_POP[i]) / 0.28)
    if k <= 0: return None
    x0 = PIER_X1 - 6 - BW / 2; y0 = TOP - BH / 2 - i * (BH + 4)
    sc = 0.6 + 0.4 * k + 0.06 * math.sin(math.pi * cl((t - T_POP[i]) / 0.28))
    # tower rotation about the pier's edge (the bottom right of the stack)
    px, py = PIER_X1, TOP
    th = tower_angle(t)
    dx, dy = rot(x0 - px, y0 - py, th); cx, cy = px + dx, py + dy
    sunk = 0.0
    if t > T_FALL:                                               # free fall into the river, each bubble its own way
        u = t - T_FALL; rng = np.random.default_rng(40 + i)
        vx = 40 + 70 * rng.random() - 12 * i; g = 1500 + 300 * rng.random()
        cx += vx * u; cy += 0.5 * g * u * u + 220 * u
        th += (rng.random() * 2 - 0.6) * 1.6 * u
        if cy > WATER:                                           # under the surface it slows, drifts and fades
            t_hit = t_water(i); w = t - t_hit; cy = WATER + 50 + 140 * (1 - math.exp(-w * 1.6)); sunk = cl(w / 0.8)
            cx = pose_at_hit(i)[0] + 30 * w
    return cx, cy, th, sc, 1.0 - sunk, sunk


_HIT = {}
def t_water(i):
    if i not in _HIT:
        tt = T_FALL
        while tt < T_FALL + 3:
            p = bubble_pose_nohit(tt, i)
            if p[1] > WATER: break
            tt += 0.005
        _HIT[i] = (tt, p[0])
    return _HIT[i][0]
def pose_at_hit(i): t_water(i); return (_HIT[i][1],)


def bubble_pose_nohit(t, i):
    x0 = PIER_X1 - 6 - BW / 2; y0 = TOP - BH / 2 - i * (BH + 4); th = tower_angle(t)
    dx, dy = rot(x0 - PIER_X1, y0 - TOP, th); cx, cy = PIER_X1 + dx, TOP + dy
    u = t - T_FALL; rng = np.random.default_rng(40 + i); vx = 40 + 70 * rng.random() - 12 * i; g = 1500 + 300 * rng.random()
    cx += vx * u; cy += 0.5 * g * u * u + 220 * u
    return cx, cy


def gold_bridge(t):
    """(x0, x1, cy, h, alpha) of the gold bubble: it rises over the pier, then stretches across the river."""
    if t < T_G0: return None
    k = eo((t - T_G0) / (T_G1 - T_G0)); s = eio((t - T_ST0) / (T_ST1 - T_ST0))
    land = ss((t - T_ST1) / 0.25)
    w0 = BW; x0 = PIER_X1 - 6 - w0 + 40 * s
    over = 22 * math.sin(math.pi * cl((t - T_ST1 + 0.1) / 0.45)) * (t > T_ST1 - 0.1)
    x1 = x0 + w0 + (BANK_X0 + 46 - (x0 + w0)) * s + over * (1 - land * 0.0)
    cy_hover = TOP - BH / 2 - 150 - 10 * math.sin(t * 3.2) * (1 - s)
    cy = lerp(TOP - BH / 2 + 30, cy_hover, k)
    cy = lerp(cy, TOP - BH / 2 + 2, s)
    h = lerp(BH, 50, s)
    return x0, x1, cy, h, k


# ------------------------------------------------------------------ the night
STARS = list(zip(np.random.default_rng(3).uniform(20, 1060, 60), np.random.default_rng(4).uniform(560, 1000, 60),
                 np.random.default_rng(5).uniform(0.8, 2.4, 60), np.random.default_rng(6).uniform(0, 6.3, 60)))


def sky(cv, t):
    ck = cafe_k(t)
    cv.drawPaint(skia.Paint(Shader=A.linear((0, 0), (0, WATER), [(*NAVY_D, 1), (*NAVY, 1), (*shade(NAVY, 1.15), 1)], [0, 0.7, 1])))
    for x, y, r, ph in STARS: A.fill(cv, A.circle(x, y, r), IVORY, 0.25 + 0.2 * math.sin(t * 1.3 + ph))
    # far rooftops, soft
    xs = np.linspace(-20, 1100, 15); rng = np.random.default_rng(9)
    pts = [(-20, WATER)] + [(x, 1060 - 60 * rng.random()) for x in xs] + [(1100, WATER)]
    for i in range(1, len(pts) - 1): pass
    p = skia.Path(); p.moveTo(-20, WATER)
    for i, x in enumerate(xs):
        hh = 1050 - 70 * rng.random(); p.lineTo(x, hh); p.lineTo(x + 75, hh)
    p.lineTo(1100, WATER); p.close()
    A.fill(cv, p, shade(NAVY_D, 1.25), 0.9)
    cv.drawPaint(skia.Paint(Shader=A.radial(880, 980, 620, [(255, 196, 120, 0.04 + 0.16 * ck), (255, 180, 110, 0.0)])))


def water(cv, t, under=None):
    ck = cafe_k(t)
    A.fill(cv, A.rrect(-50, WATER, W + 100, H - WATER + 50, 0), (0, 0, 0), shader=A.linear((0, WATER), (0, H), [(*shade(NAVY, 0.9), 1), (*NAVY_D, 1), (8, 12, 26, 1)], [0, 0.4, 1]))
    if under: under(cv, t)
    A.fill(cv, A.rrect(-50, WATER, W + 100, H - WATER + 50, 0), (0, 0, 0), shader=A.linear((0, WATER), (0, WATER + 260), [(*shade(NAVY, 0.9), 0.55), (*NAVY_D, 0.92)]))
    # the reflections: cafe light, the lanterns
    for j in range(22):
        y = WATER + 14 + j * 16; wob = 18 * math.sin(t * 1.7 + j * 1.3)
        wd = 120 * (1 - j / 26)
        A.fill(cv, A.rrect(868 + wob - wd / 2, y, wd, 5, 2.5), (255, 196, 120), (0.05 + 0.3 * ck) * (1 - j / 22), 2)
        for i in range(4):
            lk = lamp_k(t, i)
            if lk > 0.01:
                lx = lamp_x(i) + 6 * math.sin(t * 2.1 + j + i); A.fill(cv, A.rrect(lx - 14, y, 28, 4, 2), GOLD_L, 0.22 * lk * (1 - j / 22), 1.5)
    # lapping lines
    for j in range(9):
        y = WATER + 30 + j * 70 + 6 * math.sin(t * 0.9 + j)
        x0 = (j * 173 + t * 22) % 1200 - 100
        A.stroke(cv, A.path([(x0, y), (x0 + 140, y)], False, False), (170, 190, 230), 1.5, 0.08)
    A.stroke(cv, A.path([(-20, WATER), (W + 20, WATER)], False, False), (190, 205, 240), 1.2, 0.18)


def ripples(cv, t):
    for i in range(NB):
        th = t_water(i); u = t - th
        if 0 < u < 2.2:
            x = pose_at_hit(i)[0]
            for k in range(2):
                uu = u - 0.25 * k
                if uu > 0: A.stroke(cv, A.ellipse(x, WATER + 4, 30 + 120 * uu, 6 + 16 * uu), (210, 222, 250), 2.0, 0.45 * (1 - uu / 2.2))
            if u < 0.35:                                          # a small splash of droplets
                for d in range(6):
                    a = math.pi * (0.15 + 0.7 * d / 5); r = 160 * u
                    A.fill(cv, A.circle(x + r * math.cos(a) * (1 if d % 2 else -1) * 0.6, WATER - r * math.sin(a) * (1.2 - 2.5 * u), 4), (220, 230, 255), 0.7 * (1 - u / 0.35))


# ------------------------------------------------------------------ banks, cafe, lanterns
def pier(cv, t):
    p = A.rrect(-40, TOP, PIER_X1 + 40, WATER - TOP + 14, 6)
    A.fill(cv, p, (0, 0, 0), shader=A.linear((0, TOP), (0, WATER + 120), [(*shade(STONE, 1.25), 1), (*shade(STONE, 0.8), 1), (*shade(STONE, 0.4), 1)]))
    for k in range(2):                                            # stone courses
        y = TOP + 22 + k * 34; A.stroke(cv, A.path([(-40, y), (PIER_X1, y)], False, False), shade(STONE, 0.55), 1.4, 0.6)
    A.stroke(cv, A.path([(-40, TOP), (PIER_X1, TOP)], False, False), (150, 160, 190), 2, 0.6)


def cafe(cv, t):
    ck = cafe_k(t)
    x0 = BANK_X0; x1 = 1160.0
    A.fill(cv, A.rrect(x0, TOP, x1 - x0, WATER - TOP + 14, 6), (0, 0, 0), shader=A.linear((0, TOP), (0, WATER + 120), [(*shade(STONE, 1.25), 1), (*shade(STONE, 0.8), 1), (*shade(STONE, 0.4), 1)]))
    for k in range(2):
        y = TOP + 22 + k * 34; A.stroke(cv, A.path([(x0, y), (x1, y)], False, False), shade(STONE, 0.55), 1.4, 0.6)
    A.stroke(cv, A.path([(x0, TOP), (x1, TOP)], False, False), (150, 160, 190), 2, 0.6)
    fx0, fx1, fy0 = 790.0, 1000.0, 760.0
    A.fill(cv, A.rrect(fx0 + 14, fy0 + 20, fx1 - fx0, TOP - fy0, 6), (6, 4, 10), 0.4, 20)
    A.fill(cv, A.rrect(fx0, fy0, fx1 - fx0, TOP - fy0, 4), (0, 0, 0), shader=A.linear((fx0, 0), (fx1, 0), [(*shade(BURG, 1.15), 1), (*shade(BURG, 0.75), 1)]))
    A.fill(cv, A.rrect(fx0 - 10, fy0 - 18, fx1 - fx0 + 20, 22, 4), shade(BURG_D, 1.2), 1.0)
    A.stroke(cv, A.path([(fx0 - 10, fy0 - 18), (fx1 + 10, fy0 - 18)], False, False), GOLD, 2, 0.8)
    # awning: ivory and burgundy stripes, gently scalloped
    ay0, ay1 = 822.0, 890.0
    for i in range(6):
        sx = fx0 - 6 + i * 37
        col = IVORY if i % 2 == 0 else shade(BURG, 1.25)
        p = skia.Path(); p.moveTo(sx, ay0); p.lineTo(sx + 37, ay0); p.lineTo(sx + 43, ay1); p.quadTo(sx + 24, ay1 + 18, sx + 6, ay1); p.close()
        A.fill(cv, p, shade(col, 0.8 + 0.25 * ck), 1.0)
    A.fill(cv, A.rrect(fx0 - 6, ay1 + 4, fx1 - fx0 + 12, 30, 10), (0, 0, 0), 0.25, 12)
    # the window (arched) and the door
    def win_path(wx0, wx1, wtop, wbot):
        r = (wx1 - wx0) / 2; p = skia.Path(); p.moveTo(wx0, wbot); p.lineTo(wx0, wtop + r)
        p.arcTo(skia.Rect(wx0, wtop, wx1, wtop + 2 * r), 180, 180, False); p.lineTo(wx1, wbot); p.close(); return p
    for (wx0, wx1, wtop, wbot) in ((812.0, 912.0, 930.0, 1090.0), (930.0, 984.0, 980.0, TOP)):
        wp = win_path(wx0, wx1, wtop, wbot)
        A.fill(cv, wp, (0, 0, 0), shader=A.linear((0, wtop), (0, wbot), [(*mixc(NAVY_D, (255, 206, 140), ck), 1), (*mixc((10, 14, 30), (232, 160, 90), ck), 1)]))
        if ck > 0.01:
            A.fill(cv, wp, (255, 210, 150), 0.25 * ck, 18)
            cv.save(); cv.clipPath(wp, doAntiAlias=True)               # inside: a small round table and two chairs' backs, in silhouette
            A.fill(cv, A.ellipse((wx0 + wx1) / 2, wbot - 46, 34, 7), (120, 60, 34), 0.6 * ck); A.fill(cv, A.rrect((wx0 + wx1) / 2 - 3, wbot - 46, 6, 46, 2), (120, 60, 34), 0.6 * ck)
            cv.restore()
        A.stroke(cv, wp, GOLD, 3.0, 0.9)
    A.stroke(cv, A.path([(862, 930), (862, 1090)], False, False), GOLD, 2.0, 0.8); A.stroke(cv, A.path([(812, 1020), (912, 1020)], False, False), GOLD, 2.0, 0.8)
    A.fill(cv, A.circle(974, 1080, 4), GOLD_L, 1.0)
    # wall lamp by the door, and the light it throws
    A.fill(cv, A.rrect(950, 920, 14, 26, 5), shade(GOLD, 0.8), 1.0); A.fill(cv, A.circle(957, 935, 8), (255, 226, 170), 0.3 + 0.7 * ck)
    A.fill(cv, A.circle(957, 935, 60), (255, 200, 130), 0.3 * ck, 26)
    # light pooling on the quay
    A.fill(cv, A.ellipse(895, TOP + 6, 170, 18), (255, 200, 130), 0.35 * ck, 14)


def lamp_x(i): return lerp(PIER_X1 + 70, BANK_X0 - 40, i / 3)


def lanterns(cv, t):
    for i in range(4):
        lk = lamp_k(t, i)
        if lk <= 0.0: continue
        x = lamp_x(i); y = TOP - 36
        up = 1 - eo(cl((t - T_LAMP[i]) / 0.35))
        y += 18 * up
        A.fill(cv, A.rrect(x - 2.5, y - 4, 5, 34, 2), shade(GOLD, 0.7), lk)
        A.fill(cv, A.rrect(x - 11, y - 30, 22, 28, 6), shade(GOLD, 0.7), lk)
        A.fill(cv, A.rrect(x - 7, y - 26, 14, 20, 4), (255, 230, 180), lk)
        A.fill(cv, A.circle(x, y - 16, 44), (255, 200, 130), 0.28 * lk, 20)


# ------------------------------------------------------------------ bubbles
def bubble_shape(cx, cy, w, h, tail_left=True):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), h * 0.42, h * 0.42))
    q = skia.Path()
    if tail_left:
        q.moveTo(cx - w / 2 + 14, cy + h / 2 - 12); q.quadTo(cx - w / 2 - 4, cy + h / 2 + 8, cx - w / 2 - 10, cy + h / 2 + 6); q.quadTo(cx - w / 2 + 6, cy + h / 2 + 2, cx - w / 2 + 28, cy + h / 2 - 2); q.close()
    return skia.Op(p, q, skia.PathOp.kUnion_PathOp) or p


def ivory_bubble(cv, cx, cy, th, sc, a, i):
    cv.save(); cv.translate(cx, cy); cv.rotate(math.degrees(th)); cv.scale(sc, sc)
    b = bubble_shape(0, 0, BW, BH)
    A.fill(cv, b, (6, 8, 20), 0.35 * a, 8)
    A.fill(cv, b, (0, 0, 0), shader=A.linear((0, -BH / 2), (0, BH / 2), [(*IVORY, a), (*shade(IVORY, 0.86), a)]))
    rng = np.random.default_rng(i)
    for r_ in range(2):
        lw = BW * (0.5 + 0.25 * rng.random()) if r_ == 0 else BW * (0.3 + 0.25 * rng.random())
        A.fill(cv, A.rrect(-BW / 2 + 22, -12 + r_ * 18, lw, 7, 3.5), (150, 140, 136), 0.75 * a)
    cv.restore()


def gold_bubble(cv, t):
    g = gold_bridge(t)
    if g is None: return
    x0, x1, cy, h, a = g; cx = (x0 + x1) / 2; w = x1 - x0
    s = eio((t - T_ST0) / (T_ST1 - T_ST0))
    A.fill(cv, A.rrect(x0 + 10, cy + 8, w, h, h * 0.42), (6, 8, 20), 0.4 * a, 12)
    b = bubble_shape(cx, cy, w, h, tail_left=s < 0.5)
    A.fill(cv, b, (255, 200, 120), 0.35 * a, 22)
    A.fill(cv, b, (0, 0, 0), shader=A.linear((0, cy - h / 2), (0, cy + h / 2), [(*GOLD_L, a), (*GOLD, a), (*shade(GOLD, 0.7), a)], [0, 0.55, 1]))
    A.stroke(cv, A.path([(x0 + h * 0.4, cy - h / 2 + 6), (x1 - h * 0.4, cy - h / 2 + 6)], False, False), (255, 244, 214), 2.0, 0.7 * a)
    # the deck: planks appear in the gold as it settles, and a fine rail
    dk = ss((t - T_ST1) / 0.5)
    if dk > 0:
        n = 18
        for j in range(1, n):
            xx = lerp(x0 + 20, x1 - 20, j / n); A.stroke(cv, A.path([(xx, cy - h / 2 + 12), (xx, cy + h / 2 - 8)], False, False), shade(GOLD, 0.65), 1.4, 0.6 * dk)
        A.stroke(cv, A.path([(x0 + 30, TOP - 62), (x1 - 30, TOP - 62)], False, False), shade(GOLD, 0.8), 3, 0.9 * dk)
    if s < 0.02:                                                  # while it is still a message, two lines of 'writing'
        for r_ in range(2):
            A.fill(cv, A.rrect(x0 + 22, cy - 12 + r_ * 18, (110, 70)[r_], 7, 3.5), shade(GOLD, 0.55), 0.8 * a)


def tower(cv, t):
    for i in range(NB):
        p = bubble_pose(t, i)
        if p is None: continue
        cx, cy, th, sc, a, sunk = p
        if sunk > 0: continue
        ivory_bubble(cv, cx, cy, th, sc, a, i)


def sunk_bubbles(cv, t):
    for i in range(NB):
        p = bubble_pose(t, i)
        if p is None or p[5] <= 0: continue
        cx, cy, th, sc, a, sunk = p
        ivory_bubble(cv, cx, cy, th, sc, 0.9 * (1 - sunk), i)


def reflection(cv, t):
    """the cafe, the bridge and the lanterns mirrored, softly, in the river."""
    cv.save(); cv.clipRect(skia.Rect(0, WATER + 2, W, H))
    cv.saveLayerAlpha(None, 46); cv.translate(0, 2 * WATER); cv.scale(1, -1)
    cafe(cv, t); gold_bubble(cv, t); lanterns(cv, t)
    cv.restore()
    cv.drawRect(skia.Rect(0, WATER, W, H), skia.Paint(Shader=A.linear((0, WATER), (0, WATER + 520), [(*NAVY_D, 0.0), (*NAVY_D, 0.9)])))
    cv.restore()


def scene(cv, t):
    sky(cv, t)
    cafe(cv, t)
    water(cv, t, under=sunk_bubbles)
    reflection(cv, t)
    pier(cv, t)
    ripples(cv, t)
    gold_bubble(cv, t)
    lanterns(cv, t)
    tower(cv, t)


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.1 + 0.03 * ss(t / DUR)
    cv.save(); cv.translate(540, 1010); cv.scale(z, z); cv.translate(-540, -1010)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 600), skia.Paint(Shader=A.linear((0, 160), (0, 600), [(*NAVY_D, 0.0), (*NAVY_D, 0.6), (*NAVY_D, 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 4.4:
            headline(cv, ["You\u2019ve been texting for days."], 0.1, t, 330, (T["lead"],), L, (IVORY,), 0, out=4.1)
            headline(cv, ["Still no date."], 2.0, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=4.1)
        if 4.3 < t < 9.5:
            headline(cv, ["Turn the chat into a plan."], 4.6, t, 330, (T["lead"],), L, (IVORY,), 0, out=9.2)
            headline(cv, ["\u201cLet\u2019s continue this", "over a drink. Thursday?\u201d"], 6.3, t, 430, (T["emphasis"], T["emphasis"]), E * 2, (GOLD_L, GOLD_L), 92, out=9.2, stagger=0.9)
        if 9.4 < t < 12.25:
            headline(cv, ["Texting is the bridge,"], 9.6, t, 330, (T["lead"],), L, (IVORY,), 0, out=11.95)
            headline(cv, ["not the date."], 10.95, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=11.95)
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
