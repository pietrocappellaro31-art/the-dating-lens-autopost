"""LAW 10: BRING BACK WHAT SHE TOLD YOU — object-led animated film for The Dating Lens. No hands, no people. Original
artwork; practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on a windowsill at night):
  SET UP  Earlier she said: "I kill every plant I own." A small plant droops in an ivory pot beside a brass watering can
          resting on two books.
  BEFORE  "Haha. Anyway..." The plant sags further and one leaf lets go and flutters down to the sill.
  AFTER   "So... is the plant still alive?" The watering can tips, a thin stream of water falls into the pot, the soil
          darkens, and the stems spring upright one by one; a new leaf unfurls and a small bud opens into a flower (the
          signature move) while the window turns from night to a warm dawn.
  CLOSE   "A callback shows you were listening."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (14, 21, 44); LEAF = (150, 146, 84); LEAF_D = (96, 96, 56); SOIL = (70, 44, 34)
DUR = 14.6
SHOW_TEXT = True

SILL = 1180.0
POT_CX, POT_RIM, POT_TW, POT_BW = 470.0, 1070.0, 190.0, 146.0
SOIL_Y = POT_RIM + 6
PIV = (712.0, 1110.0)                                         # the watering can's pivot (front of its base, on the books)
T_DROOP0, T_DROOP1 = 3.85, 4.6; T_LEAF0 = 4.0                  # the weak reply: deeper droop, a leaf falls
T_TILT0, T_TILT1 = 6.55, 6.95; T_POUR0, T_POUR1 = 6.95, 7.85; T_BACK1 = 8.25
T_REV = (7.45, 7.7, 7.95)                                      # each stem springs up
T_NEWLEAF0 = 8.2; T_BUD = 8.6; T_OPEN0, T_OPEN1 = 9.0, 9.9
T_DAWN0, T_DAWN1 = 7.6, 10.2


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mixc(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))
def rotp(x, y, deg):
    a = math.radians(deg); return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


# ------------------------------------------------------------------ timing
def dawn(t): return eio((t - T_DAWN0) / (T_DAWN1 - T_DAWN0))
def wet(t): return ss((t - T_POUR0 - 0.15) / (T_POUR1 - T_POUR0))
def tilt(t):
    """degrees, negative = tipping toward the pot (screen-anticlockwise)."""
    return -24 * eio((t - T_TILT0) / (T_TILT1 - T_TILT0)) * (1 - eio((t - T_POUR1) / (T_BACK1 - T_POUR1)))


def droop(t, i):
    """0 = upright, 1 = hanging. Sags at the generic reply, springs back up after the water."""
    d = 0.5 + 0.45 * eio((t - T_DROOP0 - 0.1 * i) / (T_DROOP1 - T_DROOP0))
    if t > T_REV[i]:
        u = t - T_REV[i]; d = 0.95 * math.exp(-u * 3.2) * math.cos(u * 7.0) * (1 if u < 0.9 else 1) + 0.0
        d = max(-0.12, d)
    return d


STEMS = [(-0.42, 210.0), (0.04, 300.0), (0.5, 230.0)]        # base angle from vertical (rad), length


def stem_pts(t, i, n=26):
    a0, L = STEMS[i]; d = droop(t, i); side = 1 if a0 >= 0 else -1
    if i == 1: side = 1
    x, y = POT_CX + 8 * a0 * 3, SOIL_Y; pts = [(x, y)]; angs = []
    sway = 0.03 * math.sin(t * 1.1 + i)
    for k in range(1, n + 1):
        s = k / n; ang = a0 * (1 - 0.3 * s) + side * d * 2.3 * s ** 1.6 + sway * s
        ds = L / n; x += math.sin(ang) * ds; y -= math.cos(ang) * ds; pts.append((x, y)); angs.append(ang)
    return pts, angs


def at_s(pts, angs, s):
    k = min(len(angs) - 1, max(0, int(s * len(angs)) - 1)); return pts[k + 1], angs[k]


# ------------------------------------------------------------------ the room
STARS = list(zip(np.random.default_rng(3).uniform(230, 850, 40), np.random.default_rng(4).uniform(610, 1170, 40),
                 np.random.default_rng(5).uniform(0.8, 2.2, 40), np.random.default_rng(6).uniform(0, 6.3, 40)))
WX0, WX1, WY0, WY1 = 210.0, 870.0, 590.0, SILL


def room(cv, t):
    dk = dawn(t)
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 900, 1500, [(*shade(BURG, 1.05), 1), (*shade(BURG, 0.75), 1), (*BURG_D, 1)], [0, 0.45, 1])))
    # the window: night sky, then a warm dawn low on the horizon
    sky = A.rrect(WX0, WY0, WX1 - WX0, WY1 - WY0, 0)
    A.fill(cv, sky, (0, 0, 0), shader=A.linear((0, WY0), (0, WY1), [(*mixc(NAVY_D, (64, 60, 104), dk), 1), (*mixc(NAVY, (150, 96, 96), dk), 1), (*mixc(shade(NAVY, 1.2), (246, 190, 130), dk), 1)], [0, 0.6, 1]))
    for x, y, r, ph in STARS: A.fill(cv, A.circle(x, y, r), IVORY, (0.3 + 0.25 * math.sin(t * 1.4 + ph)) * (1 - dk))
    # far roofs in silhouette
    rng = np.random.default_rng(12); p = skia.Path(); p.moveTo(WX0, WY1)
    x = WX0
    while x < WX1:
        hh = 1090 - 70 * rng.random(); p.lineTo(x, hh); x += 60 + 50 * rng.random(); p.lineTo(x, hh)
    p.lineTo(WX1, WY1); p.close(); A.fill(cv, p, mixc(NAVY_D, (90, 50, 60), dk), 0.95)
    A.fill(cv, A.ellipse(540, WY1, 420, 120), (255, 200, 130), 0.28 * dk, 50)
    # frame and glazing bars
    A.stroke(cv, sky, GOLD, 10, 0.9)
    A.stroke(cv, A.path([((WX0 + WX1) / 2, WY0), ((WX0 + WX1) / 2, WY1)], False, False), GOLD, 7, 0.85)
    A.stroke(cv, A.path([(WX0, 880), (WX1, 880)], False, False), GOLD, 7, 0.85)
    A.fill(cv, sky, (255, 255, 255), 0.03)
    # the light falling into the room
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 1150, 900, [(255, 196, 130, 0.04 + 0.2 * dk), (255, 180, 110, 0.0)])))
    # the sill
    A.fill(cv, A.rrect(120, SILL - 8, 840, 52, 6), (0, 0, 0), shader=A.linear((0, SILL - 8), (0, SILL + 44), [(*mixc(shade(IVORY, 0.7), IVORY, 0.3 + 0.4 * dk), 1), (*shade(IVORY, 0.55), 1)]))
    A.stroke(cv, A.path([(120, SILL - 8), (960, SILL - 8)], False, False), (255, 248, 230), 2, 0.6)
    A.fill(cv, A.rrect(140, SILL + 44, 800, 30, 4), (0, 0, 0), 0.35, 14)


def books(cv, t):
    A.fill(cv, A.rrect(636, 1112, 290, 74, 6), (0, 0, 0), 0.35, 12)
    A.fill(cv, A.rrect(640, 1146, 272, 36, 4), (0, 0, 0), shader=A.linear((0, 1146), (0, 1182), [(*shade(NAVY, 1.2), 1), (*NAVY_D, 1)]))
    A.fill(cv, A.rrect(652, 1110, 250, 36, 4), (0, 0, 0), shader=A.linear((0, 1110), (0, 1146), [(*shade(BURG, 1.25), 1), (*shade(BURG, 0.8), 1)]))
    for y0, x0, x1 in ((1146, 640, 912), (1110, 652, 902)):
        A.stroke(cv, A.path([(x0 + 26, y0 + 8), (x0 + 26, y0 + 28)], False, False), GOLD, 2, 0.8)
        A.stroke(cv, A.path([(x1 - 26, y0 + 8), (x1 - 26, y0 + 28)], False, False), GOLD, 2, 0.8)
    A.fill(cv, A.rrect(904, 1148, 6, 32, 2), shade(IVORY, 0.85), 0.9)


def can_tip(t):
    x, y = rotp(-120, -170, tilt(t)); return PIV[0] + x, PIV[1] + y


def watering_can(cv, t):
    cv.save(); cv.translate(*PIV); cv.rotate(tilt(t))
    body = A.rrect(0, -104, 140, 104, 18)
    A.fill(cv, body, (0, 0, 0), shader=A.linear((0, 0), (140, 0), [(*shade(GOLD, 0.75), 1), (*GOLD_L, 1), (*GOLD, 1), (*shade(GOLD, 0.55), 1)], [0, 0.3, 0.6, 1]))
    A.fill(cv, A.rrect(-4, -112, 148, 14, 7), shade(GOLD, 0.7), 1.0)
    # spout: a tapered tube from low on the body up to the rose
    sp = skia.Path(); sp.moveTo(4, -40); sp.lineTo(-114, -160); sp.lineTo(-126, -150); sp.lineTo(4, -12); sp.close()
    A.fill(cv, sp, (0, 0, 0), shader=A.linear((-120, -160), (4, -20), [(*GOLD_L, 1), (*shade(GOLD, 0.7), 1)]))
    A.fill(cv, A.ellipse(-120, -170, 16, 10), shade(GOLD, 0.85), 1.0)
    # handle
    A.stroke(cv, A.path(A.arc(110, -104, 46, math.pi, 2 * math.pi, 30), False), shade(GOLD, 0.8), 10)
    A.stroke(cv, A.path([(40, -72), (110, -72)], False, False), (255, 244, 214), 3, 0.35)
    cv.restore()


def water(cv, t):
    """a thin stream of drops from the rose into the pot, and small splashes on the soil."""
    if not (T_POUR0 - 0.05 < t < T_POUR1 + 0.6): return
    stream = []
    for k in range(90):
        te = T_POUR0 + 0.12 + k * (T_POUR1 - T_POUR0 - 0.24) / 90; u = t - te
        if u < 0 or u > 0.6: continue
        tx, ty = can_tip(te); x = tx - 70 * u; y = ty + 40 * u + 900 * u * u
        if y < SOIL_Y: stream.append((x, y))
    if len(stream) > 2:
        A.stroke(cv, A.path(stream, False), (205, 225, 245), 4.5, 0.45)
        A.stroke(cv, A.path(stream, False), (255, 255, 255), 1.5, 0.45)
    for k in range(70):
        te = T_POUR0 + k * (T_POUR1 - T_POUR0) / 70
        u = t - te
        if u < 0 or te > T_POUR1: continue
        tx, ty = can_tip(te); vx = -90 + 20 * math.sin(k * 1.7); vy = 60
        x = tx + vx * u; y = ty + vy * u + 0.5 * 1800 * u * u
        if y > SOIL_Y - 2:
            if u < 0.5 and y < SOIL_Y + 60:
                for d in range(2):
                    a = (0.25 + 0.5 * d) * math.pi; r = 30 * (u - 0.1)
                    if r > 0: A.fill(cv, A.circle(x + r * math.cos(a) * (1 if k % 2 else -1), SOIL_Y - r * math.sin(a) * 0.8, 2.2), (200, 220, 240), 0.5 * (1 - u / 0.5))
            continue
        A.fill(cv, A.ellipse(x, y, 3.4, 5.5), (205, 225, 245), 0.75)
        A.fill(cv, A.ellipse(x - 1, y - 1.5, 1.2, 2), (255, 255, 255), 0.7)


def pot(cv, t, front=True):
    wk = wet(t)
    if not front:
        A.fill(cv, A.ellipse(POT_CX + 18, SILL + 2, 120, 12), (10, 2, 6), 0.45, 10)
        A.fill(cv, A.ellipse(POT_CX, SOIL_Y, POT_TW / 2 - 8, 15), mixc(SOIL, (36, 20, 16), wk), 1.0)
        for k in range(10):
            rng = np.random.default_rng(k); A.fill(cv, A.circle(POT_CX - 70 + 140 * rng.random(), SOIL_Y - 6 + 12 * rng.random(), 2.5), mixc((110, 76, 58), (60, 36, 28), wk), 0.8)
        if wk > 0: A.fill(cv, A.ellipse(POT_CX - 10, SOIL_Y - 2, 40 * wk, 5 * wk), (255, 240, 220), 0.12 * wk)
        return
    p = skia.Path(); p.moveTo(POT_CX - POT_TW / 2, POT_RIM); p.lineTo(POT_CX + POT_TW / 2, POT_RIM)
    p.lineTo(POT_CX + POT_BW / 2, SILL - 4); p.quadTo(POT_CX, SILL + 6, POT_CX - POT_BW / 2, SILL - 4); p.close()
    A.fill(cv, p, (0, 0, 0), shader=A.linear((POT_CX - POT_TW / 2, 0), (POT_CX + POT_TW / 2, 0), [(*shade(IVORY, 0.7), 1), (*IVORY, 1), (*shade(IVORY, 0.85), 1), (*shade(IVORY, 0.55), 1)], [0, 0.32, 0.65, 1]))
    A.fill(cv, A.rrect(POT_CX - POT_TW / 2 - 6, POT_RIM - 8, POT_TW + 12, 22, 8), (0, 0, 0), shader=A.linear((POT_CX - 100, 0), (POT_CX + 100, 0), [(*shade(IVORY, 0.75), 1), (*IVORY, 1), (*shade(IVORY, 0.6), 1)]))
    A.stroke(cv, A.path([(POT_CX - POT_TW / 2 + 8, POT_RIM + 34), (POT_CX + POT_TW / 2 - 8, POT_RIM + 34)], False, False), GOLD, 4, 0.9)
    A.stroke(cv, A.path([(POT_CX - POT_TW / 2 + 12, POT_RIM + 44), (POT_CX + POT_TW / 2 - 12, POT_RIM + 44)], False, False), GOLD, 1.5, 0.7)


def leaf(cv, x, y, ang, L, wdt, a=1.0, col=LEAF):
    cv.save(); cv.translate(x, y); cv.rotate(math.degrees(ang))
    p = skia.Path(); p.moveTo(0, 0); p.quadTo(wdt, -L * 0.45, 0, -L); p.quadTo(-wdt, -L * 0.45, 0, 0); p.close()
    A.fill(cv, p, (0, 0, 0), a=a, shader=A.linear((-wdt, 0), (wdt, 0), [(*shade(col, 0.75), a), (*shade(col, 1.15), a), (*shade(col, 0.85), a)]))
    A.stroke(cv, A.path([(0, -2), (0, -L * 0.85)], False, False), shade(col, 0.6), 1.4, 0.8 * a)
    cv.restore()


LEAVES = {0: [(0.55, 1), (0.85, -1), (1.0, 1)], 1: [(0.4, -1), (0.62, 1), (0.92, -1)], 2: [(0.5, -1), (0.72, 1), (1.0, -1)]}


def fallen_leaf(t):
    """the leaf that lets go at the generic reply: flutters down to the sill, then rests."""
    pts, angs = stem_pts(min(t, T_LEAF0), 0); (x0, y0), a0 = at_s(pts, angs, 0.85); ang0 = a0 - 0.9
    if t < T_LEAF0: return x0, y0, ang0
    u = t - T_LEAF0; fall = min(1.0, u / 1.05)
    y = lerp(y0, SILL - 10, ss(fall) if fall < 1 else 1.0)
    x = x0 - 40 * fall + 26 * math.sin(u * 6.5) * (1 - fall)
    ang = ang0 + 1.2 * math.sin(u * 5) * (1 - fall) + lerp(0, -1.57 - ang0, ss(fall))
    return x, y, ang


def plant(cv, t):
    for i in range(3):
        pts, angs = stem_pts(t, i)
        A.stroke(cv, A.path(pts, False), shade(LEAF_D, 0.9), 6.5 - i * 0.5)
        A.stroke(cv, A.path(pts, False), shade(LEAF, 1.1), 2.0, 0.5)
        d = droop(t, i)
        for s, side in LEAVES[i]:
            if i == 0 and abs(s - 0.85) < 0.01 and t >= T_LEAF0: continue
            (x, y), a = at_s(pts, angs, s)
            la = a + side * (0.95 + 0.5 * max(0, d)) + 0.2 * d
            leaf(cv, x, y, la, 74 if s < 1 else 58, 24, 1.0, mixc(LEAF, (128, 104, 66), cl(max(0, d) * 0.9 - 0.2)))
    # the new leaf unfurls on the main stem
    pts, angs = stem_pts(t, 1)
    k = eo((t - T_NEWLEAF0) / 0.8)
    if k > 0:
        (x, y), a = at_s(pts, angs, 0.78); leaf(cv, x, y, a + 0.9 * k + 0.2, 70 * k, 26 * k * k, 1.0, shade(LEAF, 1.12))
    # the bud and the flower at the top of the main stem
    (fx, fy), fa = pts[-1], angs[-1]
    bk = eo((t - T_BUD) / 0.4); ok = eio((t - T_OPEN0) / (T_OPEN1 - T_OPEN0))
    if bk > 0:
        if ok > 0:
            A.fill(cv, A.circle(fx, fy, 70 * ok), (255, 220, 160), 0.22 * ok, 30)
            for j in range(5):
                pa = fa + j * 2 * math.pi / 5 + 0.3
                L = 12 + 30 * ok; cx_, cy_ = fx + math.sin(pa) * L * 0.55, fy - math.cos(pa) * L * 0.55
                cv.save(); cv.translate(cx_, cy_); cv.rotate(math.degrees(pa))
                A.fill(cv, A.ellipse(0, 0, 10 + 6 * ok, L * 0.6), (0, 0, 0), shader=A.linear((0, -L * 0.6), (0, L * 0.6), [(*IVORY, 1), (*shade(IVORY, 0.85), 1)]))
                cv.restore()
            A.fill(cv, A.circle(fx, fy, 9 * ok + 3), GOLD, 1.0); A.fill(cv, A.circle(fx - 2, fy - 2, 3.5 * ok + 1), GOLD_L, 1.0)
        else:
            A.fill(cv, A.ellipse(fx, fy - 8 * bk, 8 * bk, 14 * bk), shade(IVORY, 0.85), 1.0)
            A.fill(cv, A.ellipse(fx, fy, 6 * bk, 6 * bk), LEAF_D, 1.0)


def scene(cv, t):
    room(cv, t)
    books(cv, t)
    pot(cv, t, front=False)
    plant(cv, t)
    pot(cv, t, front=True)
    water(cv, t)
    watering_can(cv, t)
    if t >= T_LEAF0:
        x, y, a = fallen_leaf(t); leaf(cv, x, y, a, 74, 24, 1.0, (128, 116, 72))


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.25 + 0.03 * ss(t / DUR)
    cv.save(); cv.translate(540, 1080); cv.scale(z, z); cv.translate(-540, -920)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 600), skia.Paint(Shader=A.linear((0, 160), (0, 600), [(*BURG_D, 0.0), (*shade(BURG, 0.85), 0.7), (*shade(BURG, 0.9), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 2.95:
            headline(cv, ["Earlier, she said:"], 0.1, t, 330, (T["lead"],), L, (IVORY,), 0, out=2.7)
            headline(cv, ["\u201cI kill every plant I own.\u201d"], 1.25, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=2.7)
        if 2.85 < t < 5.3:
            headline(cv, ["Don\u2019t reply:"], 3.0, t, 330, (T["lead"],), L, (IVORY,), 0, out=5.05)
            headline(cv, ["\u201cHaha. Anyway\u2026\u201d"], 3.85, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=5.05)
        if 5.25 < t < 9.7:
            headline(cv, ["Bring it back:"], 5.4, t, 330, (T["lead"],), L, (IVORY,), 0, out=9.45)
            headline(cv, ["\u201cSo\u2026 is the plant", "still alive?\u201d"], 6.3, t, 430, (T["emphasis"], T["emphasis"]), E * 2, (GOLD_L, GOLD_L), 92, out=9.45, stagger=0.7)
        if 9.65 < t < 12.25:
            headline(cv, ["A callback shows"], 9.8, t, 330, (T["lead"],), L, (IVORY,), 0, out=11.95)
            headline(cv, ["you were listening."], 10.75, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=11.95)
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
