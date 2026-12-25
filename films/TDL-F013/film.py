"""LAW 12: MATCH HER ENERGY. An object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on a antique brass letter scale on a table at night):
  BEFORE  She sends one line: a single message card drops onto the left platform. You send a paragraph: ten heavily lined
          cards drop onto the right platform one after another, and the scale crashes down on your side. "Now she owes you
          an essay."
  AFTER   "Match her energy." The paragraph lifts off the platform card by card and flutters away like paper in a draught;
          one short card ("Tell me he had boots too.") lands, and the beam swings, overshoots and settles dead level
          (the signature move). The needle finds the centre mark and a gold glint runs along the beam.
  CLOSE   "Equal effort feels light. Balance is attractive."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (14, 21, 44); INK = (40, 46, 76)
DUR = 14.6
SHOW_TEXT = True

PX = 540.0                       # the scale's centre line
D = 160.0                        # lever: platform travel = D * sin(theta)
PLAT_Y = 975.0                   # platform top at rest
PLX = (330.0, 750.0)             # the two platforms
BASE_TOP, BASE_BOT, BX0, BX1 = 1090.0, 1262.0, 150.0, 930.0
TABLE_Y = 1262.0
CW, CH, CT = 200.0, 62.0, 7.0    # message card: width, face depth, thickness
T_HER = 0.0                      # her card drops (lands at +FALL)
N_HIS = 10
T_HIS = [3.15 + 0.12 * k for k in range(N_HIS)]          # his paragraph, card by card
T_FLY = [6.15 + 0.085 * j for j in range(N_HIS)]         # flies away, top card first
T_MATCH = 7.25                                           # the matched reply drops
FALL = 0.42
T_LEVEL = 8.7                                            # the glint, once level

_r = np.random.default_rng(13)
JIT = [(_r.uniform(-7, 7), _r.uniform(-0.03, 0.03)) for _ in range(N_HIS)]
FLY = [(_r.uniform(0.85, 1.15), _r.uniform(0, 6.3), _r.uniform(-1, 1)) for _ in range(N_HIS)]


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mixc(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))


# ------------------------------------------------------------------ the balance: masses and a damped spring, precomputed
def landed(t0, t): return t >= t0 + FALL
def masses(t):
    mL = 1.0 if landed(T_HER, t) else 0.0
    mR = 0.0
    for k in range(N_HIS):
        if landed(T_HIS[k], t) and t < T_FLY[N_HIS - 1 - k] + 0.12: mR += 1.0
    if landed(T_MATCH, t): mR += 1.0
    return mL, mR


def _sim():
    dt = 1 / 1200; n = int((DUR + 0.5) / dt); th = np.zeros(n); om = np.zeros(n); a, w = 0.0, 0.0
    lands = [T_HER + FALL] + [x + FALL for x in T_HIS] + [T_MATCH + FALL]
    kicks = {int(round(x / dt)): (-0.5 if i == 0 else (0.35 if i < N_HIS + 1 else 0.9)) for i, x in enumerate(lands)}
    for i in range(n):
        t = i * dt; mL, mR = masses(t)
        tgt = 0.255 * math.tanh((mR - mL) / 3.2) if (mL + mR) else 0.0
        if i in kicks: w += kicks[i]
        acc = -42.0 * (a - tgt) - 6.6 * w
        w += acc * dt; a += w * dt; th[i] = a; om[i] = w
    return th, om


TH, OM = _sim()
def theta(t): return float(TH[min(len(TH) - 1, max(0, int(t * 1200)))])
def omega(t): return float(OM[min(len(OM) - 1, max(0, int(t * 1200)))])
def level_k(t): return ss((t - T_LEVEL + 0.3) / 0.7)


def plat_y(t, side): return PLAT_Y + side * D * math.sin(theta(t))


# ------------------------------------------------------------------ room
def room(cv, t):
    lk = level_k(t)
    cv.drawPaint(skia.Paint(Shader=A.radial(520, 860, 1350, [(*shade(BURG, 1.08), 1), (*shade(BURG, 0.74), 1), (*BURG_D, 1)], [0, 0.5, 1])))
    for x in (95, 985):                                           # quiet wall panels at the edges
        A.stroke(cv, A.rrect(x - 70, 600, 140, 560, 10), shade(BURG_D, 0.9), 2.0, 0.45)
        A.stroke(cv, A.rrect(x - 66, 604, 132, 552, 8), shade(BURG, 1.25), 1.0, 0.25)
    ar = skia.Path(); ar.moveTo(200, TABLE_Y); ar.lineTo(200, 900); ar.arcTo(skia.Rect(200, 560, 880, 1240), 180, 180, False); ar.lineTo(880, TABLE_Y)
    A.stroke(cv, ar, GOLD, 1.6, 0.2 + 0.16 * lk)
    cv.drawPaint(skia.Paint(Shader=A.radial(PX, 960, 620, [(255, 206, 140, 0.10 + 0.13 * lk), (255, 190, 120, 0.0)])))


def table(cv, t):
    A.fill(cv, A.rrect(-60, TABLE_Y, W + 120, H - TABLE_Y + 60, 0), (0, 0, 0), shader=A.linear((0, TABLE_Y), (0, H), [(*shade(NAVY, 1.0), 1), (*NAVY_D, 1), (6, 8, 18, 1)], [0, 0.4, 1]))
    A.stroke(cv, A.path([(-60, TABLE_Y + 1), (W + 60, TABLE_Y + 1)], False, False), GOLD, 2.0, 0.5)


def gold_h(x0, x1, k=1.0):
    return A.linear((x0, 0), (x1, 0), [(*shade(GOLD, 0.5 * k), 1), (*shade(GOLD_L, k), 1), (*shade(GOLD, k), 1), (*shade(GOLD, 0.42 * k), 1)], [0, 0.3, 0.62, 1])


# ------------------------------------------------------------------ the letter scale
def base(cv, t):
    lk = level_k(t)
    A.fill(cv, A.rrect(BX0 + 24, BASE_BOT - 18, BX1 - BX0, 34, 12), (4, 4, 10), 0.6, 18)
    # lid: a shallow bevel catching the light
    lid = skia.Path(); lid.moveTo(BX0 + 26, BASE_TOP - 16); lid.lineTo(BX1 - 26, BASE_TOP - 16); lid.lineTo(BX1, BASE_TOP + 6); lid.lineTo(BX0, BASE_TOP + 6); lid.close()
    A.fill(cv, lid, (0, 0, 0), shader=gold_h(BX0, BX1))
    # the body: midnight lacquer with gold trim
    A.fill(cv, A.rrect(BX0, BASE_TOP + 4, BX1 - BX0, BASE_BOT - BASE_TOP - 4, 8), (0, 0, 0), shader=A.linear((BX0, 0), (BX1, 0), [(*shade(NAVY, 0.7), 1), (*shade(NAVY, 1.2), 1), (*shade(NAVY, 0.95), 1), (*shade(NAVY, 0.6), 1)], [0, 0.35, 0.7, 1]))
    A.stroke(cv, A.rrect(BX0 + 16, BASE_TOP + 22, BX1 - BX0 - 32, BASE_BOT - BASE_TOP - 44, 6), GOLD, 1.6, 0.7)
    A.fill(cv, A.rrect(BX0 - 8, BASE_BOT - 16, BX1 - BX0 + 16, 18, 6), (0, 0, 0), shader=gold_h(BX0 - 8, BX1 + 8, 0.85))
    for x in PLX:                                                 # slots the platform posts slide into
        A.fill(cv, A.ellipse(x, BASE_TOP - 5, 30, 7), (20, 12, 10), 0.9)
    # the dial: an ivory face behind glass, marks, and a needle that follows the lever
    dx, dy, R = PX, BASE_BOT - 34, 92
    face = skia.Path(); face.addArc(skia.Rect(dx - R, dy - R, dx + R, dy + R), 180, 180); face.close()
    A.fill(cv, face, (0, 0, 0), shader=A.radial(dx, dy - 30, R * 1.2, [(*IVORY, 1), (*shade(IVORY, 0.82), 1)]))
    A.stroke(cv, face, shade(GOLD, 0.9), 4.0, 1.0)
    for i in range(-6, 7):
        an = -math.pi / 2 + i * 0.22; r0, r1 = R - 12, R - (30 if i % 3 == 0 else 22)
        A.stroke(cv, A.path([(dx + r0 * math.cos(an), dy + r0 * math.sin(an)), (dx + r1 * math.cos(an), dy + r1 * math.sin(an))], False, False), BURG if i == 0 else INK, 3.0 if i == 0 else 1.6, 0.85)
    A.fill(cv, A.circle(dx, dy - R + 8, 5), (255, 214, 140), 0.15 + 0.8 * lk, 2 + 5 * lk)
    an = -math.pi / 2 + 2.6 * theta(t)
    A.stroke(cv, A.path([(dx, dy), (dx + (R - 16) * math.cos(an), dy + (R - 16) * math.sin(an))], False, False), BURG_D, 3.2, 1.0)
    A.fill(cv, A.circle(dx, dy, 9), shade(GOLD, 0.9), 1.0)
    A.fill(cv, A.path(A.arc(dx, dy, R - 6, math.pi + 0.3, math.pi + 1.2, 16).tolist() + A.arc(dx, dy, R - 30, math.pi + 1.2, math.pi + 0.3, 16).tolist()), (255, 255, 255), 0.18, 3)


def platform(cv, t, side):
    x = PLX[0 if side < 0 else 1]; y = plat_y(t, side); lk = level_k(t)
    A.fill(cv, A.rrect(x - 9, y + 20, 18, BASE_TOP - y - 20, 4), (0, 0, 0), shader=gold_h(x - 9, x + 9, 0.85))          # the post
    for dx_ in (-1, 1):                                                                                                # its little spider
        A.stroke(cv, A.path([(x, y + 46), (x + dx_ * 100, y + 18)], False, False), shade(GOLD, 0.75), 5, 1.0)
    A.fill(cv, A.ellipse(x, y + 40, 18, 7), shade(GOLD, 0.7), 1.0)
    A.fill(cv, A.ellipse(x, y + 14, 158, 30), (0, 0, 0), shader=gold_h(x - 158, x + 158, 0.8))                          # rim
    A.fill(cv, A.ellipse(x, y, 158, 30), (0, 0, 0), shader=A.radial(x - 50, y - 14, 220, [(*shade(GOLD_L, 1.0), 1), (*GOLD, 1), (*shade(GOLD, 0.62), 1)], [0, 0.45, 1]))
    A.stroke(cv, A.ellipse(x, y, 140, 24), shade(GOLD, 0.6), 1.4, 0.7)
    A.stroke(cv, A.path(A.arc(x, y, 158, math.pi + 0.35, math.pi + 1.6, 30, ry=30), False), (255, 248, 222), 2.0, 0.55 + 0.3 * lk)
    if t > T_LEVEL - 0.1:                                                                                              # the glint, once level
        u = (t - T_LEVEL - (0 if side < 0 else 0.12)) / 0.8
        if 0 < u < 1.0:
            an = math.pi + 0.2 + 2.7 * u
            A.fill(cv, A.ellipse(x + 156 * math.cos(an), y + 30 * math.sin(an) + 7, 30, 5), (255, 250, 228), 0.9 * math.sin(math.pi * u), 5)


# ------------------------------------------------------------------ message cards
def card(cv, x, y, lines, rot=0.0, flip=1.0, a=1.0, warm=0.0):
    """a small ivory message card lying flat, seen from slightly above. (x, y): centre of its top face."""
    if a <= 0.01: return
    h = max(6.0, CH * flip)
    cv.save(); cv.translate(x, y); cv.rotate(math.degrees(rot))
    A.fill(cv, A.rrect(-CW / 2 + 2, -h / 2 + 4, CW, h + CT, 8), (10, 6, 8), 0.3 * a, 6)
    A.fill(cv, A.rrect(-CW / 2, -h / 2 + CT, CW, h, 8), shade(IVORY, 0.62), a)                  # edge (thickness)
    A.fill(cv, A.rrect(-CW / 2, -h / 2, CW, h, 8), (0, 0, 0), a, shader=A.linear((0, -h / 2), (0, h / 2), [(*IVORY, a), (*shade(IVORY, 0.9), a)]))
    if warm > 0: A.fill(cv, A.rrect(-CW / 2, -h / 2, CW, h, 8), (255, 220, 160), 0.25 * warm * a)
    if flip > 0.45:
        rows = lines if lines <= 1 else 4
        for r in range(rows):
            yy = -h / 2 + h * (0.5 if rows == 1 else (0.22 + 0.19 * r)); ww = (CW - 44) * (0.62 if rows == 1 else (0.92 if r < rows - 1 else 0.55))
            A.stroke(cv, A.path([(-CW / 2 + 22, yy), (-CW / 2 + 22 + ww, yy)], False, False), INK, 3.2 if rows == 1 else 2.2, 0.75 * a * cl((flip - 0.45) / 0.3))
    A.stroke(cv, A.path([(-CW / 2 + 6, -h / 2 + 1), (CW / 2 - 6, -h / 2 + 1)], False, False), (255, 252, 240), 1.2, 0.5 * a)
    cv.restore()


def rest_on(t, side, k): return PLX[0 if side < 0 else 1], plat_y(t, side) - CH / 2 + 6 - k * (CT + 1.5)


def drop(cv, t, t0, side, k, lines, ph):
    """paper dropping onto a pan: a short fall that slows, sways and flips flat as it lands."""
    u = (t - t0) / FALL
    if u < 0: return
    tx, ty = rest_on(t, side, k)
    if u >= 1:
        jx, jr = JIT[k] if lines > 1 else (0, 0)
        bounce = 3 * math.exp(-(t - t0 - FALL) * 18) * math.sin((t - t0 - FALL) * 40)
        card(cv, tx + jx, ty - bounce, lines, jr); return
    e = 1 - (1 - u) ** 1.7
    y = lerp(ty - 360, ty, e); x = tx + 46 * (1 - u) * math.sin(u * 7 + ph)
    card(cv, x, y, lines, 0.22 * (1 - u) * math.sin(u * 6 + ph), 0.5 + 0.5 * abs(math.cos(u * 3.2 + ph)) if u < 0.85 else 1.0, cl(u * 6))


def fly(cv, t, t0, k):
    """a card lifting off the stack and fluttering away to the right in a draught."""
    sp, ph, dv = FLY[k]; u = (t - t0) * sp
    x0, y0 = rest_on(t0, 1, k); x0 += JIT[k][0]
    x = x0 + 120 * u + 900 * u * u; y = y0 - 420 * u + 120 * u * u + 30 * math.sin(u * 8 + ph) + 60 * dv * u
    card(cv, x, y, 4, JIT[k][1] + 1.6 * u * (0.6 + 0.4 * dv) + 0.25 * math.sin(u * 9 + ph), abs(math.cos(u * 5.5 + ph)), 1.0)


def cards(cv, t):
    drop(cv, t, T_HER, -1, 0, 1, 0.6)
    for k in range(N_HIS):
        tf = T_FLY[N_HIS - 1 - k]
        if t < tf: drop(cv, t, T_HIS[k], 1, k, 4, 1.3 * k)
    drop(cv, t, T_MATCH, 1, 0, 1, 2.2) if t >= T_MATCH else None


def flyers(cv, t):
    for k in range(N_HIS):
        tf = T_FLY[N_HIS - 1 - k]
        if tf <= t < tf + 1.4: fly(cv, t, tf, k)


def objects(cv, t):
    base(cv, t)
    platform(cv, t, -1); platform(cv, t, 1)
    cards(cv, t)


def scene(cv, t):
    room(cv, t); table(cv, t)
    # the polished table: a soft, dim reflection of the scale
    cv.saveLayerAlpha(skia.Rect(-100, TABLE_Y, W + 100, H + 100), 34)
    cv.save(); cv.clipRect(skia.Rect(-100, TABLE_Y + 2, W + 100, H + 100)); cv.translate(0, 2 * TABLE_Y + 4); cv.scale(1, -1)
    objects(cv, t)
    cv.restore(); cv.restore()
    cv.drawRect(skia.Rect(-100, TABLE_Y, W + 100, H + 100), skia.Paint(Shader=A.linear((0, TABLE_Y), (0, TABLE_Y + 300), [(*NAVY_D, 0.1), (*NAVY_D, 0.9)])))
    lk = level_k(t)
    A.fill(cv, A.ellipse(PX, TABLE_Y + 40, 420, 34), (255, 205, 140), 0.05 + 0.08 * lk, 28)
    objects(cv, t)
    flyers(cv, t)


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.2 + 0.04 * ss(t / DUR)
    cv.save(); cv.translate(540, 1000); cv.scale(z, z); cv.translate(-540, -1080)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 620), skia.Paint(Shader=A.linear((0, 160), (0, 620), [(*BURG_D, 0.0), (*shade(BURG, 0.8), 0.6), (*shade(BURG, 0.9), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L_, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 3.05:
            headline(cv, ["She sends one line:"], 0.1, t, 330, (T["lead"],), L_, (IVORY,), 0, out=2.8)
            headline(cv, ["\u201cSaw a dog in a tiny raincoat.\u201d"], 1.3, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=2.8)
        if 2.95 < t < 6.05:
            headline(cv, ["You send a paragraph."], 3.1, t, 330, (T["lead"],), L_, (IVORY,), 0, out=5.8)
            headline(cv, ["Now she owes you an essay."], 4.5, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=5.8)
        if 5.95 < t < 9.05:
            headline(cv, ["Match her energy:"], 6.1, t, 330, (T["lead"],), L_, (IVORY,), 0, out=8.8)
            headline(cv, ["\u201cTell me he had boots too.\u201d"], 7.2, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=8.8)
        if 9.0 < t < 12.25:
            headline(cv, ["Equal effort feels light."], 9.2, t, 330, (T["lead"],), L_, (IVORY,), 0, out=11.95)
            headline(cv, ["Balance is attractive."], 10.6, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=11.95)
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
