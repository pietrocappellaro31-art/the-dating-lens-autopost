"""THE USUAL V4 — object-led animated film. No hands, no people. Original artwork and story; no research claim.
One continuous mechanism: her steam folds into an umbrella -> the umbrella becomes the awning of the café where she said it ->
we push through the café window (the same arch that frames the cups now) -> the words are written in the fog on the glass ->
the fog clears on the same two cups, the same cube left on her saucer -> the window becomes the present.
At the end the two steams write one calligraphic figure together."""
import math, sys, numpy as np, skia, cv2
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp, win
BURG = (104, 26, 38); BURG_L = (138, 40, 54); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NIGHT = (14, 20, 40); NIGHT2 = (30, 44, 78); MID = (28, 40, 74)
DUR = 10.8
GROUND = 1440.0; SC = 1.06
HIS0, HER0 = np.array([346.0, GROUND]), np.array([734.0, GROUND])
ARCH = dict(x0=90.0, x1=990.0, top=GROUND + 34 - 280.0 * 900.0 / 270.0, bot=GROUND + 34)   # the window's lower edge sits below the saucers: nothing is cut at either match           # the present-day arch == the café window, zoomed
def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mix(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))
def arch_path(x0, x1, top, bot, inset=0.0):
    x0 += inset; x1 -= inset; top += inset; r = (x1 - x0) / 2; cx = x0 + r
    p = skia.Path(); p.moveTo(x0, bot); p.lineTo(x0, top + r); p.arcTo(skia.Rect(x0, top, x1, top + 2 * r), 180, 180, False); p.lineTo(x1, bot); p.close(); return p
def P(): return skia.Path()

# =============================================================== the two cups (persistent identities)
RS = np.random.default_rng(11); SPECK = RS.uniform([-140, -250], [140, -24], (160, 2)); SPECK_A = RS.uniform(0.3, 1, 160)
STARS = np.array([(-96, -150), (-62, -176), (-30, -128), (8, -160), (44, -110), (80, -150), (106, -92), (-70, -84), (-20, -70), (30, -60)])
def cup_body():
    p = P(); p.moveTo(-50, -20); p.cubicTo(-118, -34, -146, -112, -142, -196); p.cubicTo(-141, -226, -146, -242, -152, -252)
    p.lineTo(152, -252); p.cubicTo(146, -242, 141, -226, 142, -196); p.cubicTo(146, -112, 118, -34, 50, -20); p.close(); return p
BODY = cup_body()
def band(y0, y1, sag=7):
    xs = np.linspace(-160, 160, 40); top = np.c_[xs, y0 + sag * (1 - (xs / 150) ** 2)]; bot = np.c_[xs[::-1], y1 + sag * (1 - (xs[::-1] / 150) ** 2)]
    return A.path(np.vstack([top, bot]), True, False)
def curve_line(y, sag=7, x0=-160, x1=160):
    xs = np.linspace(x0, x1, 40); return A.path(np.c_[xs, y + sag * (1 - (xs / 150) ** 2)], False, False)
def saucer(cv, glaze, rim):
    cv.save(); cv.scale(0.855, 1.0)                                                # a slightly smaller saucer: the two now sit side by side without overlapping
    under = P(); under.moveTo(-205, -4); under.cubicTo(-190, 14, -150, 20, 0, 21); under.cubicTo(150, 20, 190, 14, 205, -4); under.close()
    A.fill(cv, under, shade(glaze, 0.62))
    A.fill(cv, A.ellipse(0, -4, 205, 34), glaze, shader=A.linear((-205, -30), (205, 20), [(*shade(glaze, 1.06), 1), (*glaze, 1), (*shade(glaze, 0.78), 1)], [0, 0.45, 1]))
    A.stroke(cv, A.ellipse(0, -4, 205, 34), rim, 2.6, 0.95)
    A.stroke(cv, A.ellipse(0, -5, 186, 29), rim, 1.0, 0.6)
    A.fill(cv, A.ellipse(0, -8, 112, 17), shade(glaze, 0.86))
    A.fill(cv, A.ellipse(30, -8, 92, 13), (0, 0, 0), 0.22, 3)                                  # the cup's own cast shadow (light from upper left)
    cv.restore()
_T = [0.0]
def cup(cv, base, kind, s=SC, tilt=0.0, squash=0.0, ripple=0.0, alpha=1.0, glint=0.0, t=0.0):
    her = kind == "her"
    glaze = IVORY if her else MID; dark = shade(glaze, 0.70 if her else 0.55); rim = GOLD
    cv.save(); cv.translate(*base); cv.rotate(tilt); cv.scale(s * (1 + 0.04 * squash), s * (1 - 0.05 * squash))
    if alpha < 1: cv.saveLayerAlpha(None, int(255 * alpha))
    saucer(cv, glaze if her else shade(MID, 1.05), rim)
    for a_ in np.linspace(math.radians(200), math.radians(340), 15):                                    # saucer decoration, each cup its own
        x_, y_ = 144 * math.cos(a_), -4 + 26 * math.sin(a_) * -1
        if her: A.fill(cv, A.circle(x_, -y_ - 8 + 0, 2.2), rim, 0.8)
        else: A.fill(cv, A.circle(x_, -y_ - 8, 1.6), GOLD_L, 0.85)
    # handle, on the outside of each cup (they face each other with open sides)
    sx = 1 if her else -1
    cv.save(); cv.scale(sx, 1)
    hp = P(); hp.moveTo(132, -212); hp.cubicTo(204, -222, 222, -150, 190, -118); hp.cubicTo(172, -98, 146, -92, 124, -84)
    A.stroke(cv, hp, shade(glaze, 0.5), 25); A.stroke(cv, hp, glaze, 17); A.stroke(cv, hp, shade(glaze, 1.12), 4, 0.6)
    cv.save(); cv.translate(3, -3); A.stroke(cv, hp, rim, 1.6, 0.9); cv.restore()
    A.fill(cv, A.circle(201, -206, 6), GOLD_L); A.fill(cv, A.circle(199, -208, 2.4), (255, 248, 230))
    cv.restore()
    # foot
    A.fill(cv, A.path([(-52, -24), (52, -24), (66, -2), (-66, -2)], True, False), dark)
    A.fill(cv, A.path([(-52, -24), (52, -24), (58, -14), (-58, -14)], True, False), glaze)
    A.stroke(cv, A.path([(-66, -3), (66, -3)], False, False), rim, 2.2, 0.9)
    # body
    A.fill(cv, BODY, dark)
    cv.save(); cv.clipPath(BODY, doAntiAlias=True)
    cv.save(); cv.translate(-30, -4); A.fill(cv, BODY, glaze); cv.restore()                     # crisp illustrated core shadow on the right
    A.fill(cv, A.rrect(-160, -110, 320, 100, 0), (0, 0, 0), shader=A.linear((0, -110), (0, -18), [(0, 0, 0, 0), (0, 0, 0, 0.30)]))
    for (x, y), a in zip(SPECK, SPECK_A):
        cv.drawCircle(x, y, 1.1, skia.Paint(AntiAlias=True, Color=C((0, 0, 0) if her else (180, 200, 255), 0.07 * a)))
    if her:
        A.fill(cv, band(-240, -206), (72, 14, 26))
        for x in np.arange(-150, 160, 20):                                                         # fine ivory lattice painted in the band
            y = -223 + 7 * (1 - (x / 150) ** 2); A.fill(cv, A.path([(x, y - 6), (x + 5, y), (x, y + 6), (x - 5, y)], True, False), (236, 222, 200), 0.85)
        A.stroke(cv, curve_line(-240), rim, 2.2); A.stroke(cv, curve_line(-206), rim, 2.2)
        A.stroke(cv, curve_line(-232, 7, -160, 160), GOLD_L, 0.8, 0.5)
        for k, x in enumerate(np.arange(-140, 150, 28)):                                         # scallop garland
            y = -196 + 7 * (1 - (x / 150) ** 2)
            A.stroke(cv, A.path(A.arc(x + 14, y, 14, 0, math.pi, 14), False), rim, 1.6, 0.9)
            A.fill(cv, A.circle(x + 14, y + 19, 2.2), rim, 0.9)
        A.stroke(cv, curve_line(-46, 4), rim, 1.6, 0.8)
    else:
        A.fill(cv, band(-250, -240, 7), rim); A.stroke(cv, curve_line(-226), rim, 1.4, 0.9)
        for i, j in ((0, 1), (1, 3), (3, 5), (2, 4), (5, 6), (7, 8), (8, 9)):                    # his constellation: the night he belongs to
            A.stroke(cv, A.path([STARS[i], STARS[j]], False, False), GOLD, 0.9, 0.45)
        for k, (x, y) in enumerate(STARS):
            A.fill(cv, A.circle(x, y, 3.0 if k % 3 == 0 else 2.0), GOLD_L, 0.95)
        A.stroke(cv, curve_line(-46, 4), rim, 1.6, 0.8)
    A.stroke(cv, BODY, shade(glaze, 1.15), 7, 0.22)                                              # reflected rim light
    if not her:
        cv.save(); cv.clipRect(skia.Rect(40, -260, 200, 0)); cv.translate(14, 0); A.stroke(cv, BODY, (255, 214, 170), 16, 0.30, 9); cv.restore()
        cv.save(); cv.clipRect(skia.Rect(-200, -260, -60, 0)); cv.translate(-6, 0); A.stroke(cv, BODY, (150, 176, 230), 6, 0.30, 4); cv.restore()
    hl = A.path([(-122, -228), (-104, -226), (-98, -160), (-104, -92), (-114, -100), (-122, -164)])
    A.fill(cv, hl, (255, 252, 244), 0.55 if her else 0.30, 1.5); A.fill(cv, hl, (255, 252, 244), 0.14, 14)
    cv.restore()
    # rim + coffee
    A.fill(cv, A.ellipse(0, -252, 152, 22), shade(glaze, 0.82))
    cof = (52, 30, 20)
    A.fill(cv, A.ellipse(0, -248, 136, 15), cof, shader=A.radial(-30, -252, 150, [(96, 58, 36, 1), (*cof, 1)]))
    sh_ = 10 * math.sin(_T[0] * 1.3 + (0 if her else 2.0))                                             # the coffee surface breathes: a slow moving reflection
    A.stroke(cv, A.path(A.arc(-26 + sh_, -248, 86, math.radians(200), math.radians(250), 12, ry=9), False), GOLD_L, 2.2, 0.45)
    A.stroke(cv, A.ellipse(0, -248, 120, 12), (120, 76, 48), 1.2, 0.35)
    if ripple > 0:
        for k in range(3):
            u = (ripple + k * 0.22) % 1.0
            A.stroke(cv, A.ellipse(0, -248, 18 + 110 * u, 3 + 11 * u), IVORY, 2.0, 0.55 * (1 - u) * min(1, ripple * 3))
    A.stroke(cv, A.ellipse(0, -252, 152, 22), rim, 3.0)
    A.stroke(cv, A.path(A.arc(0, -252, 152, math.radians(110), math.radians(165), 14, ry=22), False), GOLD_L, 3.2, 0.9)
    if glint > 0:
        cv.drawCircle(-118, -246, 26, skia.Paint(AntiAlias=True, Color=C(GOLD_L, 0.5 * glint), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
    if alpha < 1: cv.restore()
    cv.restore()
def cup_top_y(base, s=SC): return base[1] - 250 * s
CUBE_S = 1.75
def sugar(cv, c, rot=0.0, s=1.0, a=1.0, glow=0.0):
    cv.save(); cv.translate(*c); cv.rotate(rot); cv.scale(s, s)
    if glow > 0: cv.drawCircle(0, -4, 80, skia.Paint(AntiAlias=True, Color=C(GOLD_L, 0.40 * glow), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))
    front = A.path([(-26, -10), (18, -10), (18, 30), (-26, 30)], True, False)
    top = A.path([(-26, -10), (-12, -26), (32, -26), (18, -10)], True, False)
    side = A.path([(18, -10), (32, -26), (32, 14), (18, 30)], True, False)
    A.fill(cv, A.ellipse(8, 31, 36, 6), (30, 10, 8), 0.55 * a, 2.5)
    A.fill(cv, front, (244, 238, 226), a); A.fill(cv, top, (255, 254, 250), a); A.fill(cv, side, (158, 144, 126), a)
    for pth in (front, top, side): A.stroke(cv, pth, (96, 78, 64), 1.4, 0.85 * a)
    rng = np.random.default_rng(3)
    for k in range(14):
        x, y = rng.uniform(-22, 14), rng.uniform(-6, 26); cv.drawCircle(x, y, 1.2, skia.Paint(AntiAlias=True, Color=C((210, 200, 184), 0.9 * a)))
    cv.drawCircle(-4, -18, 2.0, skia.Paint(AntiAlias=True, Color=C((255, 255, 255), a)))
    cv.restore()

# =============================================================== steam
def steam_paths(origin, t, n=3, height=380, lean=0.0, seed=0, spread=30):
    out = []
    for k in range(n):
        u = np.linspace(0, 1, 40); ph = seed * 1.7 + k * 2.1
        x = origin[0] + (k - (n - 1) / 2) * spread + 26 * np.sin(u * 5.2 + t * 1.7 + ph) * u + lean * u ** 1.6
        out.append(np.c_[x, origin[1] - u * height])
    return out
def draw_steam(cv, paths, a=1.0, col=IVORY, w=14):
    for Pp in paths:
        for i in range(len(Pp) - 1):
            u = i / (len(Pp) - 1); al = a * 0.30 * math.sin(math.pi * u) ** 1.1
            if al > 0.004: A.stroke(cv, A.path([Pp[i], Pp[i + 1]], False, False), col, w * (1 - 0.5 * u), al, 6)
def ribbon(cv, Pp, wmax, col, a=1.0, nib=0.55, glow=0.35, wmin=1.4):
    """calligraphic ribbon: width follows the stroke direction like a broad nib; tapers at both ends."""
    if len(Pp) < 3 or a <= 0: return
    d = np.gradient(Pp, axis=0); th = np.arctan2(d[:, 1], d[:, 0]); n = np.c_[-np.sin(th), np.cos(th)]
    u = np.linspace(0, 1, len(Pp)); taper = np.minimum(1, np.minimum(u / 0.08, (1 - u) / 0.12 + 0.15))
    w = (wmin + (wmax - wmin) * np.abs(np.sin(th - nib))) * np.clip(taper, 0.1, 1)
    poly = np.vstack([Pp + n * w[:, None] / 2, (Pp - n * w[:, None] / 2)[::-1]]); pth = A.path(poly, True, False)
    if glow > 0: A.fill(cv, pth, col, glow * a, 9)
    A.fill(cv, pth, col, a)

# =============================================================== present stage
def present_bg(cv, a=1.0, inner=1.0, warm=0.0, light=1.0):
    if a <= 0: return
    cv.saveLayerAlpha(None, int(255 * a)) if a < 1 else cv.save()
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 1000, 1500, [(*shade(BURG, 1.22), 1), (*BURG, 1), (*BURG_D, 1)], [0, 0.45, 1])))
    ap = arch_path(**ARCH)
    if inner > 0:
        A.fill(cv, ap, (0, 0, 0), inner, shader=A.radial(540, 1050, 760, [(*shade(BURG, 1.45), 1), (*shade(BURG, 1.12), 1), (*shade(BURG, 0.92), 1)], [0, 0.6, 1]))
        for r, al in ((520, 0.10), (640, 0.07), (760, 0.05)):
            A.stroke(cv, A.path(A.arc(540, GROUND, r, math.pi, 2 * math.pi, 90), False), GOLD, 1.4, al * inner)
        if warm > 0: A.fill(cv, ap, (0, 0, 0), shader=A.radial(540, 1150, 700, [(255, 200, 140, 0.30 * warm), (255, 190, 130, 0.0)]))
        if light < 1: A.fill(cv, A.rrect(0, 0, W, H, 0), (20, 4, 8), 0.35 * (1 - light))
    A.stroke(cv, ap, GOLD, 2.6, 0.75); A.stroke(cv, arch_path(**ARCH, inset=-16), GOLD, 1.0, 0.35)
    # polished floor
    A.fill(cv, A.rrect(-700, GROUND, W + 1400, 3000, 0), (0, 0, 0), shader=A.linear((0, GROUND), (0, H), [(*shade(BURG, 0.78), 1), (*BURG_D, 1)]))
    A.stroke(cv, A.path([(40, GROUND + 2), (1040, GROUND + 2)], False, False), GOLD, 1.6, 0.55)
    cv.restore()
def reflections(cv, hp, rp, a=1.0, cube=None):
    if a <= 0: return
    cv.save(); cv.clipRect(skia.Rect(-700, GROUND + 4, W + 700, H))
    cv.saveLayerAlpha(None, int(255 * 0.16 * a))
    for base, kind in ((hp, "his"), (rp, "her")):
        cv.save(); cv.translate(base[0], GROUND + 8); cv.scale(1, -0.9); cup(cv, (0, 0), kind); cv.restore()
    cv.restore()
    A.fill(cv, A.rrect(-700, GROUND, W + 1400, 3000, 0), (0, 0, 0), shader=A.linear((0, GROUND), (0, GROUND + 360), [(*BURG_D, 0.0), (*BURG_D, 0.95)]))
    cv.restore()

# =============================================================== the umbrella <-> awning (one shape family, matched points)
NR = 8
def umb_geom(c, R):
    cx, cy = c; apex = np.array([cx, cy - 0.62 * R]); ribs = []; scal = []
    angs = np.linspace(math.pi, 0, NR)
    edges = [np.array([cx + R * math.cos(a), cy + 0.20 * R * math.sin(a)]) for a in angs]
    for a, e in zip(angs, edges):
        ctrl = np.array([cx + 1.02 * R * math.cos(a), cy - 0.50 * R + 0.06 * R * math.sin(a)]); u = np.linspace(0, 1, 24)[:, None]
        ribs.append((1 - u) ** 2 * e + 2 * u * (1 - u) * ctrl + u ** 2 * apex)                     # edge -> apex
    for k in range(NR - 1):
        v = np.linspace(0, 1, 12)[:, None]; q = edges[k] * (1 - v) + edges[k + 1] * v; q[:, 1] += 0.10 * R * np.sin(math.pi * v[:, 0]); scal.append(q)
    return ribs, scal
def awn_geom(c, wt, wb, h):
    cx, ty = c; ribs = []; scal = []
    for k in range(NR):
        f = k / (NR - 1) - 0.5; e = np.array([cx + f * wb, ty + h]); tp = np.array([cx + f * wt, ty]); u = np.linspace(0, 1, 24)[:, None]
        ribs.append(e * (1 - u) + tp * u)
    for k in range(NR - 1):
        v = np.linspace(0, 1, 12)[:, None]; q = ribs[k][0] * (1 - v) + ribs[k + 1][0] * v; q[:, 1] += 0.26 * h * np.sin(math.pi * v[:, 0]); scal.append(q)
    return ribs, scal
def canopy(cv, ribs, scal, fill_a=1.0, line_a=1.0, wline=2.2, panel_a=None):
    for k in range(NR - 1):
        poly = np.vstack([ribs[k], scal[k], ribs[k + 1][::-1]][::-1]) if False else np.vstack([ribs[k][::-1], scal[k], ribs[k + 1]])
        pa_ = fill_a if panel_a is None else fill_a * panel_a[k]
        if pa_ > 0:
            col = BURG if k % 2 == 0 else (228, 214, 194)
            A.fill(cv, A.path(poly, True, False), col, pa_)
            A.fill(cv, A.path(poly, True, False), (0, 0, 0), 0.0)
    if fill_a > 0:                                                                                # soft illustrated shading: darker underside edge
        allp = np.vstack([ribs[0][::-1]] + [s for s in scal] + [ribs[-1]])
        cv.save(); cv.clipPath(A.path(allp, True, False), doAntiAlias=True)
        y0 = allp[:, 1].min(); y1 = allp[:, 1].max()
        A.fill(cv, A.rrect(allp[:, 0].min() - 10, y0, np.ptp(allp[:, 0]) + 20, y1 - y0 + 10, 0), (0, 0, 0), fill_a,
               shader=A.linear((0, y0), (0, y1), [(255, 220, 170, 0.10), (0, 0, 0, 0.0), (0, 0, 0, 0.30)], [0, 0.5, 1]))
        cv.restore()
    for r in ribs: A.stroke(cv, A.path(r, False, False), GOLD_L, wline, line_a)
    for s_ in scal: A.stroke(cv, A.path(s_, False, False), GOLD_L, wline * 1.2, line_a)

# =============================================================== the night street (original illustration, street coordinates)
SR = np.random.default_rng(21)
WIN = dict(x0=405.0, x1=675.0, top=1070.0, bot=1350.0)                                             # café window, same proportions as ARCH
ZEND = (ARCH["x1"] - ARCH["x0"]) / (WIN["x1"] - WIN["x0"])
def arch_window(cv, x, y, w, h, lit, seed=0, t=0.0, curtain=True):
    p = arch_path(x, x + w, y, y + h)
    A.fill(cv, arch_path(x - 7, x + w + 7, y - 7, y + h + 4), (58, 74, 112), 0.9)                  # stone surround
    if lit > 0:
        A.fill(cv, p, (0, 0, 0), shader=A.radial(x + w / 2, y + h * 0.65, h, [(255, 222, 160, 1), (232, 158, 92, 1), (150, 74, 50, 1)], [0, 0.55, 1]))
        if curtain:
            cv.save(); cv.clipPath(p, doAntiAlias=True)
            for sx in (0, 1):
                xx = x if sx == 0 else x + w; d = 1 if sx == 0 else -1
                cp = A.path([(xx, y), (xx + d * w * 0.34, y), (xx + d * w * 0.18, y + h * 0.55), (xx + d * w * 0.26, y + h), (xx, y + h)], True, True)
                A.fill(cv, cp, (110, 34, 40), 0.85)
            cv.restore()
        cv.drawCircle(x + w / 2, y + h / 2, h * 0.9, skia.Paint(AntiAlias=True, Color=C((255, 200, 130), 0.10 * lit), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))
    else:
        A.fill(cv, p, (0, 0, 0), shader=A.linear((x, y), (x + w, y + h), [(40, 56, 96, 1), (16, 22, 44, 1)]))
        A.stroke(cv, A.path([(x + w * 0.2, y + h * 0.9), (x + w * 0.75, y + h * 0.25)], False, False), (120, 140, 190), 3, 0.18)
    A.stroke(cv, A.path([(x + w / 2, y + w / 2), (x + w / 2, y + h)], False, False), (20, 26, 46), 3)
    A.stroke(cv, A.path([(x, y + h * 0.62), (x + w, y + h * 0.62)], False, False), (20, 26, 46), 3)
def balcony(cv, x0, x1, y, h=34, a=1.0):
    A.fill(cv, A.rrect(x0 - 8, y + h, x1 - x0 + 16, 9, 2), (52, 66, 102), a)
    A.stroke(cv, A.path([(x0, y), (x1, y)], False, False), (12, 16, 30), 3.5, a)
    for x in np.arange(x0 + 9, x1 - 4, 18):
        A.stroke(cv, A.path([(x, y), (x, y + h)], False, False), (12, 16, 30), 2.0, a)
        A.stroke(cv, A.ellipse(x + 9, y + h * 0.5, 7, h * 0.3), (12, 16, 30), 1.6, a)
    A.stroke(cv, A.path([(x0, y), (x1, y)], False, False), GOLD, 1.0, 0.35 * a)
LIGHTS = [((255, 222, 160), (232, 158, 92), (150, 74, 50)), ((255, 236, 190), (240, 190, 120), (160, 96, 60)), ((255, 214, 170), (226, 138, 112), (128, 58, 60))]
def glass(cv, p, x, y, w, h, lit, tint=0):
    if lit > 0 and _T[0] < 3.2:
        lit = lit * ss((_T[0] - (2.05 + 0.0005 * max(0, 1100 - y) + 0.06 * ((x * 7 + y * 3) % 5))) / 0.2)
        if lit <= 0.02: lit = 0
    if lit > 0:
        a, b, c = LIGHTS[tint % 3]
        A.fill(cv, p, (0, 0, 0), shader=A.radial(x + w / 2, y + h * 0.7, h * 1.05, [(*a, 1), (*b, 1), (*c, 1)], [0, 0.55, 1]))
        if lit < 1: A.fill(cv, p, (16, 22, 44), 1 - lit)
    else:
        A.fill(cv, p, (0, 0, 0), shader=A.linear((x, y), (x + w, y + h), [(44, 60, 102, 1), (14, 20, 40, 1)]))
        A.stroke(cv, A.path([(x + w * 0.15, y + h * 0.85), (x + w * 0.8, y + h * 0.2)], False, False), (130, 150, 200), 2.5, 0.16)
def window(cv, kind, x, y, w, h, lit, t, seed=0, tint=0, curtain=0, sway=0.0, plant=False, stone=(58, 74, 112)):
    """individually designed windows: arched, shuttered, French doors, oculus."""
    bar = (16, 22, 42)
    if kind == "oculus":
        r = w / 2; A.fill(cv, A.circle(x + r, y + r, r + 7), stone); p = A.circle(x + r, y + r, r); glass(cv, p, x, y, w, w, lit, tint)
        A.stroke(cv, A.path([(x, y + r), (x + w, y + r)], False, False), bar, 2.5); A.stroke(cv, A.path([(x + r, y), (x + r, y + w)], False, False), bar, 2.5); return
    p = arch_path(x, x + w, y, y + h) if kind in ("arch", "french") else A.rrect(x, y, w, h, 2)
    if kind == "arch" or kind == "french": A.fill(cv, arch_path(x - 7, x + w + 7, y - 7, y + h + 3), stone)
    else:
        A.fill(cv, A.rrect(x - 6, y - 6, w + 12, h + 10, 2), stone); A.fill(cv, A.path([(x - 14, y - 6), (x + w + 14, y - 6), (x + w + 6, y - 20), (x - 6, y - 20)], True, False), shade(stone, 1.15))
    glass(cv, p, x, y, w, h, lit, tint)
    if lit > 0 and curtain:
        cv.save(); cv.clipPath(p, doAntiAlias=True)
        for sx in (0, 1):
            xx = x if sx == 0 else x + w; d = 1 if sx == 0 else -1; sw = sway * math.sin(t * 2.2 + sx)
            cp = A.path([(xx, y), (xx + d * w * (0.30 + 0.06 * sw), y), (xx + d * w * (0.14 + 0.08 * sw), y + h * 0.55), (xx + d * w * 0.24, y + h), (xx, y + h)], True, True)
            A.fill(cv, cp, (112, 34, 42) if curtain == 1 else (226, 206, 178), 0.85)
        cv.restore()
    # glazing bars
    if kind == "french":
        A.stroke(cv, A.path([(x + w / 2, y + w / 2), (x + w / 2, y + h)], False, False), bar, 3)
        for f in (0.45, 0.72): A.stroke(cv, A.path([(x, y + h * f), (x + w, y + h * f)], False, False), bar, 2)
    else:
        A.stroke(cv, A.path([(x + w / 2, y + (w / 2 if kind == "arch" else 0)), (x + w / 2, y + h)], False, False), bar, 2.5)
        A.stroke(cv, A.path([(x, y + h * 0.6), (x + w, y + h * 0.6)], False, False), bar, 2.5)
    if kind == "shutter":                                                                    # open louvred shutters
        for sx in (-1, 1):
            x0 = x - w * 0.46 - 6 if sx < 0 else x + w + 6; sh = A.rrect(x0, y - 2, w * 0.46, h + 4, 2)
            A.fill(cv, sh, (34, 58, 64)); A.stroke(cv, sh, (14, 22, 28), 1.5)
            for yy in np.arange(y + 8, y + h - 4, 9): A.stroke(cv, A.path([(x0 + 4, yy), (x0 + w * 0.46 - 4, yy)], False, False), (20, 34, 40), 1.4)
    if plant:
        A.fill(cv, A.rrect(x - 4, y + h - 12, w + 8, 14, 2), (40, 30, 34))
        rp_ = np.random.default_rng(seed)
        for k in range(9): A.fill(cv, A.circle(x + rp_.uniform(0, w), y + h - 14 - rp_.uniform(0, 14), rp_.uniform(5, 9)), (26, 46, 40))
        for k in range(4): A.fill(cv, A.circle(x + rp_.uniform(0, w), y + h - 18 - rp_.uniform(0, 10), 3), (200, 70, 80))
    if lit > 0: cv.drawCircle(x + w / 2, y + h / 2, h * 0.8, skia.Paint(AntiAlias=True, Color=C((255, 200, 130), 0.09 * lit), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)))
def balcony(cv, x0, x1, y, h=34, a=1.0, style=0):
    A.fill(cv, A.rrect(x0 - 8, y + h, x1 - x0 + 16, 9, 2), (60, 76, 112), a)
    A.stroke(cv, A.path([(x0, y), (x1, y)], False, False), (10, 14, 26), 3.5, a)
    for x in np.arange(x0 + 9, x1 - 4, 18):
        A.stroke(cv, A.path([(x, y), (x, y + h)], False, False), (10, 14, 26), 1.8, a)
        if style == 0: A.stroke(cv, A.ellipse(x + 9, y + h * 0.5, 7, h * 0.3), (10, 14, 26), 1.5, a)
        else: A.stroke(cv, A.path(A.arc(x + 9, y + 6, 9, 0, math.pi, 10), False), (10, 14, 26), 1.5, a)
    A.stroke(cv, A.path([(x0, y), (x1, y)], False, False), GOLD, 1.0, 0.30 * a)
def facade(cv, x0, w, top, col, seed):
    A.fill(cv, A.rrect(x0, top, w, 1440 - top, 0), (0, 0, 0), shader=A.linear((x0, 0), (x0 + w, 0), [(*shade(col, 1.10), 1), (*col, 1), (*shade(col, 0.78), 1)]))
    rr = np.random.default_rng(seed)
    for yy in np.arange(top + 30, 1040, 34): A.stroke(cv, A.path([(x0, yy), (x0 + w, yy)], False, False), (0, 0, 0), 1.0, 0.09)
    for k in range(60):                                                                       # weathering: soft stains and stone texture
        A.fill(cv, A.ellipse(x0 + rr.uniform(0, w), rr.uniform(top, 1040), rr.uniform(6, 30), rr.uniform(2, 8)), shade(col, rr.choice([0.85, 1.15])), 0.25, 3)
def building_left(cv, t):
    """corner building with a round turret and a slate cone."""
    col = (40, 54, 92); x0, w = -70, 400; facade(cv, x0, w, 330, col, 1)
    A.fill(cv, A.path([(x0, 330), (x0 + w - 10, 330), (x0 + w - 40, 230), (x0 + 30, 230)], True, False), (22, 30, 56))         # mansard
    for dx in (60, 190): A.fill(cv, A.path([(dx, 330), (dx, 270), (dx + 30, 246), (dx + 60, 270), (dx + 60, 330)], True, False), (44, 56, 92)); window(cv, "arch", dx + 12, 272, 36, 46, dx == 190, t, tint=1)
    tx, tw = 230, 110; A.fill(cv, A.rrect(tx, 200, tw, 840, 0), (0, 0, 0), shader=A.linear((tx, 0), (tx + tw, 0), [(*shade(col, 1.25), 1), (*shade(col, 0.8), 1)]))   # turret
    A.fill(cv, A.path([(tx - 8, 204), (tx + tw / 2, 40), (tx + tw + 8, 204)], True, False), (20, 28, 52)); A.stroke(cv, A.path([(tx + tw / 2, 40), (tx + tw / 2, 10)], False, False), GOLD, 2, 0.7)
    for k, y in enumerate((250, 430, 610, 790)): window(cv, "arch", tx + 30, y, 50, 110, 1 if k in (1, 3) else 0, t, tint=k, curtain=2 if k == 1 else 0)
    A.fill(cv, A.rrect(x0 - 10, 322, w + 20, 14, 3), (70, 86, 126))
    spec = [("arch", 0, 1, 0), ("shutter", 1, 0, 1), ("shutter", 0, 0, 0)]
    for f, y in enumerate((400, 600, 800)):
        for c_, x in enumerate((-20, 100)):
            kind = ("french", "shutter", "arch")[f]; lit = (f + c_ + 1) % 3 != 0
            window(cv, kind, x, y, 62, 140 if kind == "french" else 118, lit, t, seed=f * 7 + c_, tint=f + c_, curtain=1 if lit and c_ == 0 else 0, plant=(f == 1 and c_ == 1))
        if f == 0: balcony(cv, -40, 210, y + 100, style=1)
def building_mid(cv, t):
    """the café's building: tall, symmetrical piano nobile with one long balcony, a mansard with oculus dormers."""
    col = (50, 64, 104); x0, w = 330, 420; facade(cv, x0, w, 380, col, 2)
    A.fill(cv, A.path([(x0 + 10, 380), (x0 + w - 10, 380), (x0 + w - 44, 260), (x0 + 44, 260)], True, False), (24, 32, 58))
    for k, dx in enumerate((395, 520, 645)):
        A.fill(cv, A.path([(dx - 6, 380), (dx - 6, 312), (dx + 26, 290), (dx + 58, 312), (dx + 58, 380)], True, False), (44, 56, 92))
        window(cv, "oculus", dx + 6, 316, 40, 40, 1 if k == 1 else 0, t, tint=2)
    for cx_ in (420, 660): A.fill(cv, A.rrect(cx_, 200, 30, 70, 2), (22, 30, 54)); A.fill(cv, A.rrect(cx_ - 4, 194, 38, 9, 2), (40, 52, 86))
    A.fill(cv, A.rrect(x0 - 12, 372, w + 24, 16, 3), (74, 90, 132)); A.stroke(cv, A.path([(x0 - 12, 372), (x0 + w + 12, 372)], False, False), GOLD, 1.0, 0.35)
    xs = (372, 509, 646)
    for f, y in enumerate((440, 640)):
        for c_, x in enumerate(xs):
            if f == 0: lit = 1.0 if c_ != 1 else ss((t - 4.6) / 0.25)                         # a light comes on in the room above the café
            else: lit = 1.0 if c_ == 1 else (1 - ss((t - 5.7) / 0.4) if c_ == 2 else 0)        # and another is switched off
            window(cv, "french" if f == 1 else "arch", x, y, 62, 150 if f == 1 else 128, lit, t, seed=20 + f * 3 + c_, tint=c_ + f, curtain=1 if (f + c_) % 2 == 0 else 2, sway=1.0 if (f, c_) == (0, 2) else 0.0)
        if f == 1: balcony(cv, x0 + 20, x0 + w - 20, y + 108)
        else:
            for x in xs: balcony(cv, x - 6, x + 68, y + 92, 30, style=1)
    for x in (338, 736): A.fill(cv, A.rrect(x, 388, 10, 490, 0), shade(col, 1.2), 0.8)
def building_right(cv, t):
    """narrower plum-blue house with a stepped gable and shutters."""
    col = (44, 44, 84); x0, w = 750, 400; facade(cv, x0, w, 300, col, 3)
    gp = A.path([(x0, 300), (x0, 240), (x0 + 60, 240), (x0 + 60, 180), (x0 + 120, 180), (x0 + 120, 120), (x0 + 200, 120), (x0 + 200, 60), (x0 + 280, 60), (x0 + 280, 120),
                 (x0 + 360, 120), (x0 + 360, 180), (x0 + 400, 180), (x0 + 400, 300)], True, False)
    A.fill(cv, gp, shade(col, 0.95)); A.stroke(cv, gp, (70, 74, 120), 3, 0.8)
    window(cv, "oculus", x0 + 205, 140, 70, 70, 1, t, tint=1)
    for f, y in enumerate((330, 520, 720)):
        for c_, x in enumerate((x0 + 50, x0 + 175, x0 + 300)):
            if x > 1120: continue
            lit = [(1, 0, 1), (0, 1, 1), (1, 1, 0)][f][c_]
            window(cv, "shutter" if f != 1 else "arch", x, y, 56, 112, lit, t, seed=40 + f * 3 + c_, tint=f * 2 + c_, curtain=2 if lit and c_ == 1 else (1 if lit else 0), plant=(f == 0 and c_ == 0))
        if f == 1: balcony(cv, x0 + 30, x0 + 380, y + 84, style=0)
    A.fill(cv, A.rrect(x0 - 6, 1040, w + 12, 14, 2), (70, 86, 126))
def lamp_post(cv, x, top, t, a=1.0, s=1.0):
    fl = 1 + 0.03 * math.sin(t * 13 + x) + 0.02 * math.sin(t * 7.3)
    cv.drawCircle(x, top + 40 * s, 230 * s, skia.Paint(AntiAlias=True, Color=C(GOLD_L, 0.16 * fl * a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 80 * s)))
    cone = A.path([(x - 22 * s, top + 60 * s), (x + 22 * s, top + 60 * s), (x + 260 * s, 1460), (x - 260 * s, 1460)], True, False)
    A.fill(cv, cone, (0, 0, 0), a, shader=A.linear((0, top), (0, 1460), [(255, 214, 150, 0.09 * fl), (255, 214, 150, 0.01)]))
    A.stroke(cv, A.path([(x, 1470), (x, top + 80 * s)], False, False), (10, 12, 22), 10 * s, a)
    A.fill(cv, A.rrect(x - 16 * s, 1400, 32 * s, 70, 6), (10, 12, 22), a)
    lan = A.path([(x - 26 * s, top), (x + 26 * s, top), (x + 16 * s, top + 66 * s), (x - 16 * s, top + 66 * s)], True, False)
    A.fill(cv, lan, (255, 226, 160), a * fl); A.stroke(cv, lan, (10, 12, 22), 3 * s, a)
    A.fill(cv, A.path([(x - 34 * s, top), (x, top - 30 * s), (x + 34 * s, top)], True, False), (10, 12, 22), a)
    A.fill(cv, A.circle(x, top - 36 * s, 6 * s), (10, 12, 22), a)
def cafe_front(cv, t, glow=1.0):
    x0, x1 = WIN["x0"] - 150, WIN["x1"] + 150
    A.fill(cv, A.rrect(x0, 880, x1 - x0, 1440 - 880, 0), (0, 0, 0), shader=A.linear((x0, 0), (x1, 0), [(*shade(BURG, 1.12), 1), (*BURG, 1), (*shade(BURG, 0.82), 1)]))
    # cornice with gold dentils
    A.fill(cv, A.rrect(x0 - 16, 862, x1 - x0 + 32, 20, 3), shade(BURG, 0.62)); A.stroke(cv, A.path([(x0 - 16, 882), (x1 + 16, 882)], False, False), GOLD, 1.4, 0.9)
    for x in np.arange(x0 - 8, x1 + 10, 16): A.fill(cv, A.rrect(x, 884, 8, 8, 1), GOLD, 0.55)
    # pilasters with gilded capitals
    for px in (x0, x1 - 26):
        A.fill(cv, A.rrect(px, 892, 26, 548, 0), shade(BURG, 0.72)); A.stroke(cv, A.rrect(px + 6, 920, 14, 500, 2), GOLD, 1.0, 0.5)
        A.fill(cv, A.rrect(px - 4, 892, 34, 14, 2), GOLD, 0.85)
    # fascia: the name in gold leaf
    A.fill(cv, A.rrect(x0 + 36, 900, x1 - x0 - 72, 64, 6), shade(BURG, 0.66)); A.stroke(cv, A.rrect(x0 + 36, 900, x1 - x0 - 72, 64, 6), GOLD, 1.8, 0.9)
    A.stroke(cv, A.rrect(x0 + 44, 907, x1 - x0 - 88, 50, 4), GOLD, 0.8, 0.5)
    A.text_line(cv, "Café", 540, 949, 50, GOLD_L, 1.0, face="SemiBoldItalic")
    for sx in (-1, 1):
        A.stroke(cv, A.path([(540 + sx * 62, 932), (540 + sx * 150, 932)], False, False), GOLD, 1.2, 0.8); A.fill(cv, A.circle(540 + sx * 160, 932, 3), GOLD_L)
    for x in (x0 + 52, x1 - 52):                                                                   # two brass wall lamps
        A.stroke(cv, A.path([(x, 1000), (x, 1024)], False, False), GOLD, 2)
        A.fill(cv, A.path([(x - 10, 1024), (x + 10, 1024), (x + 7, 1052), (x - 7, 1052)], True, False), (255, 226, 160))
        cv.drawCircle(x, 1036, 80, skia.Paint(AntiAlias=True, Color=C(GOLD_L, 0.26), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))
    # left panel, right: a glazed door with warm light behind
    A.stroke(cv, A.rrect(x0 + 40, 1080, 96, 250, 4), GOLD, 1.4, 0.55); A.stroke(cv, A.rrect(x0 + 52, 1092, 72, 226, 3), GOLD, 0.8, 0.35)
    dx = x1 - 140; A.fill(cv, A.rrect(dx, 1072, 104, 368, 4), shade(BURG, 0.66))
    dp = arch_path(dx + 12, dx + 92, 1084, 1300); glass(cv, dp, dx + 12, 1084, 80, 216, 1.0, 1)
    A.stroke(cv, dp, GOLD, 1.4, 0.8); A.stroke(cv, A.path([(dx + 52, 1124), (dx + 52, 1300)], False, False), shade(BURG, 0.5), 3)
    A.fill(cv, A.circle(dx + 20, 1350, 5), GOLD_L); A.stroke(cv, A.rrect(dx + 12, 1320, 80, 100, 3), GOLD, 1.0, 0.5)
    # sill and panelled base
    A.fill(cv, A.rrect(WIN["x0"] - 36, 1350, WIN["x1"] - WIN["x0"] + 72, 14, 2), shade(BURG, 0.62)); A.stroke(cv, A.path([(WIN["x0"] - 36, 1350), (WIN["x1"] + 36, 1350)], False, False), GOLD, 1.2, 0.9)
    pw = (WIN["x1"] - WIN["x0"] + 40 - 20) / 3
    for k in range(3): A.stroke(cv, A.rrect(WIN["x0"] - 20 + k * (pw + 10), 1374, pw, 52, 3), GOLD, 1.0, 0.45)
    ap = arch_path(**WIN)
    A.fill(cv, arch_path(WIN["x0"] - 16, WIN["x1"] + 16, WIN["top"] - 16, WIN["bot"] + 4), shade(BURG, 0.58))
    A.stroke(cv, arch_path(WIN["x0"] - 16, WIN["x1"] + 16, WIN["top"] - 16, WIN["bot"] + 4), GOLD, 1.8, 0.9)
    A.stroke(cv, arch_path(WIN["x0"] - 7, WIN["x1"] + 7, WIN["top"] - 7, WIN["bot"] + 4), GOLD, 0.8, 0.5)
    return ap
def cafe_spill(cv, t):
    """warm light from the café window falling across the wet pavement."""
    A.fill(cv, A.path([(WIN["x0"] - 20, 1446), (WIN["x1"] + 20, 1446), (WIN["x1"] + 260, 1920), (WIN["x0"] - 260, 1920)], True, False), (0, 0, 0),
           shader=A.linear((0, 1446), (0, 1920), [(255, 200, 130, 0.22), (255, 200, 130, 0.0)]))
def a_board(cv, x, t):
    A.fill(cv, A.path([(x - 40, 1460), (x - 26, 1340), (x + 26, 1340), (x + 40, 1460)], True, False), (60, 36, 30))
    A.fill(cv, A.path([(x - 30, 1446), (x - 20, 1352), (x + 20, 1352), (x + 30, 1446)], True, False), (24, 28, 30))
    for k, w_ in enumerate((26, 18, 22, 14)): A.stroke(cv, A.path([(x - w_ / 2, 1372 + k * 18), (x + w_ / 2, 1372 + k * 18)], False, False), (220, 214, 200), 2, 0.6)
FOG_RAW = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 6)
FOG_RAW = (FOG_RAW - FOG_RAW.min()) / (np.ptp(FOG_RAW) + 1e-9)
def fog_image():
    a = (0.72 + 0.28 * FOG_RAW); rgba = np.zeros((H // 4, W // 4, 4), np.uint8)
    rgba[..., 0] = 150; rgba[..., 1] = 132; rgba[..., 2] = 136; rgba[..., 3] = (a * 225).astype(np.uint8)
    rgba[..., :3] = (rgba[..., :3].astype(np.float32) * rgba[..., 3:4] / 255).astype(np.uint8)   # premultiplied
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
FOG = fog_image()
GD = np.random.default_rng(8); GLASS_DROPS = np.c_[GD.uniform(200, 880, 70), GD.uniform(560, 1440, 70), GD.uniform(3, 9, 70), GD.uniform(0, 1, 70)]
def pendant(cv, y, a=1.0, glow=1.0):
    """the café's brass pendant lamp - in the memory, and at the end, in the present."""
    if a <= 0: return
    A.stroke(cv, A.path([(540, ARCH['top'] + 2), (540, y)], False, False), GOLD, 2.0, 0.8 * a)
    shd = P(); shd.moveTo(492, y + 48); shd.cubicTo(496, y + 10, 520, y, 540, y); shd.cubicTo(560, y, 584, y + 10, 588, y + 48); shd.close()
    A.fill(cv, shd, GOLD, a, shader=A.linear((492, 0), (588, 0), [(*GOLD_L, a), (*GOLD, a), (150, 110, 60, a)]))
    A.fill(cv, A.ellipse(540, y + 48, 48, 7), (255, 236, 190), a)
    cv.drawCircle(540, y + 70, 160, skia.Paint(AntiAlias=True, Color=C((255, 214, 150), 0.35 * a * glow), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 60)))
def interior_morph(cv, t, k):
    """the café's warm interior, its colours moving toward the burgundy of the present; its lamp drawn up and away."""
    c0 = [mix((46, 20, 20), shade(BURG, 0.92), k), mix((92, 40, 32), shade(BURG, 1.12), k), mix((176, 98, 60), shade(BURG, 1.45), k)]
    A.fill(cv, A.rrect(0, 0, W, H, 0), (0, 0, 0), shader=A.linear((0, ARCH["top"]), (0, GROUND), [(*c0[0], 1), (*c0[1], 1), (*c0[2], 1)], [0, 0.45, 1]))
    for x in (300, 540, 780): A.stroke(cv, A.path([(x, 960 + 400 * k), (x, GROUND)], False, False), GOLD, 1.0, 0.18 * (1 - k))
    pendant(cv, 600 - 420 * eio(k), 1 - ss((k - 0.5) / 0.5))
    cv.drawCircle(540, 800, 460, skia.Paint(AntiAlias=True, Color=C((255, 214, 150), 0.30 * (1 - 0.6 * k)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 120)))
    fo = win(t, T_FOG0 + 0.3, T_RET + 0.2, 0.7, 0.4)
    if fo > 0: cv.drawCircle(cube_rest(t)[0] - 70, GROUND - 60, 230, skia.Paint(AntiAlias=True, Color=C((255, 222, 170), 0.32 * fo), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 70)))
    A.fill(cv, A.rrect(ARCH["x0"] - 40, GROUND - 6, ARCH["x1"] - ARCH["x0"] + 80, 40, 4), (0, 0, 0), shader=A.linear((0, GROUND - 6), (0, GROUND + 34), [(*mix((236, 226, 214), shade(BURG, 0.78), k), 1), (*mix((180, 166, 150), BURG_D, k), 1)]))
def interior(cv, t, hp, rp, glow=1.0):
    """the café, seen through the window: in present-screen coordinates (inside the arch)."""
    A.fill(cv, A.rrect(0, 0, W, H, 0), (0, 0, 0), shader=A.linear((0, ARCH["top"]), (0, GROUND), [(46, 20, 20, 1), (92, 40, 32, 1), (176, 98, 60, 1)], [0, 0.45, 1]))
    for x in (300, 540, 780): A.stroke(cv, A.path([(x, 960), (x, GROUND)], False, False), GOLD, 1.0, 0.18)      # wainscot panels
    A.stroke(cv, A.path([(ARCH["x0"], 960), (ARCH["x1"], 960)], False, False), GOLD, 1.4, 0.3)
    # pendant lamp
    pendant(cv, 600)
    cv.drawCircle(540, 800, 460, skia.Paint(AntiAlias=True, Color=C((255, 214, 150), 0.30 * glow), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 120)))
    A.fill(cv, A.path([(500, 762), (580, 762), (900, GROUND), (180, GROUND)], True, False), (0, 0, 0), shader=A.linear((0, 760), (0, GROUND), [(255, 224, 170, 0.20 * glow), (255, 224, 170, 0.04)]))
    # marble table edge
    A.fill(cv, A.rrect(ARCH["x0"] - 40, GROUND - 6, ARCH["x1"] - ARCH["x0"] + 80, 40, 4), (0, 0, 0), shader=A.linear((0, GROUND - 6), (0, GROUND + 34), [(236, 226, 214, 1), (180, 166, 150, 1)]))
    A.stroke(cv, A.path([(ARCH["x0"] - 40, GROUND - 5), (ARCH["x1"] + 40, GROUND - 5)], False, False), GOLD, 1.6, 0.8)

# =============================================================== motion
def his_pos(t): return HIS0 + np.array([9.0, 0]) * ss((t - 5.5) / 1.7)
def her_pos(t): return HER0 - np.array([9.0, 0]) * ss((t - 5.5) / 1.7)
def cube_rest(t): rp = her_pos(t); return np.array([rp[0] + 92.0, GROUND - 28])
def his_cube(t): hp = his_pos(t); return np.array([hp[0] - 112.0, GROUND - 28])
CUBE1_LAND = 0.42
CUBE2_T0, CUBE2_STOP, CUBE2_GO, CUBE2_SET = 0.40, 0.95, 1.35, 1.75
def cube1(t):
    if t >= CUBE1_LAND: return None
    hp = his_pos(t); y0 = 340.0; y1 = cup_top_y(hp) + 6; k = t / CUBE1_LAND
    return np.array([hp[0], lerp(y0, y1, k ** 1.6)]), 30 * k
def cube2(t):
    """the second cube falls in the gap BETWEEN the cups (never over her coffee), checks itself level with her rim, and is set down on her saucer."""
    if t < CUBE2_T0: return None
    rest = cube_rest(t); gx = rest[0] + 2; top = np.array([gx, 120.0]); hover = np.array([gx, cup_top_y(her_pos(t)) - 10])
    if t < CUBE2_STOP: k = (t - CUBE2_T0) / (CUBE2_STOP - CUBE2_T0); return lerp(top, hover, 1 - (1 - k) ** 2.2), 18 * k
    if t < CUBE2_GO: return hover + np.array([0, -10 * math.sin(cl((t - CUBE2_STOP) / 0.28) * math.pi)]), 18.0 * (1 - ss((t - CUBE2_STOP) / 0.35))
    k = eio((t - CUBE2_GO) / (CUBE2_SET - CUBE2_GO)); return lerp(hover, rest, k), 0.0
ZA = 600.0 / 340.0; CA = np.array([540.0, 1003.0 + 200.0 / ZA]); CO = np.array([540.0, 960.0])
def cam_zc(t):
    cE = np.array([540.0, WIN["bot"] - (ARCH["bot"] - 960.0) / ZEND])
    if t < T_PB0: return ZA, CA
    if t < T_PB1: k = eio((t - T_PB0) / (T_PB1 - T_PB0)); return math.exp(lerp(math.log(ZA), 0, k)), lerp(CA, CO, k)
    if t < T_PU0: return 1.0, CO
    if t < T_PU1: k = eio((t - T_PU0) / (T_PU1 - T_PU0)); return math.exp(lerp(0, math.log(ZEND), k)), lerp(CO, cE, k)
    return ZEND, cE
def tilt_off(t):
    """how far the camera has risen, following her steam into the night above the table."""
    tip = lerp(1000.0, -1460.0, eio((t - T_RISE0) / (T_RISE1 - T_RISE0)))
    return cl((700.0 - tip) / 2100.0) * 2100.0
CMID = np.array([540.0, 1090.0]); ZMID = 1.5
T_CUT = 1.95
T_CUT, T_RET = 1.85, 5.15
S_CUT = 0.97; CP_CUT = np.array([540.0, 975.0]); Z_OPEN = 1.06; C_OPEN = np.array([548.0, 1000.0])
Z_IN = ZEND * S_CUT; C_IN = np.array([540.0, WIN["bot"]]) + (CP_CUT - np.array([540.0, ARCH["bot"]])) / ZEND
def street_cam(t):
    """the cut lands on the café exactly where the present composition was - the window where the arch was, the same two cups;
    from there one slow movement in, toward the window, ending at the glass as the arch."""
    cE = np.array([540.0, WIN["bot"] - (ARCH["bot"] - 960.0) / ZEND]); S = np.array([540.0, 960.0])
    k = eio((t - T_CUT) / 1.25); z = math.exp(lerp(math.log(Z_IN), math.log(ZEND), k)); c = lerp(C_IN, cE, k)
    lean = win(t, T_FOG0 + 0.25, T_RET - 0.95, 0.6, 0.6); c = c + np.array([16.0, 12.0]) * lean; z = z * (1 + 0.035 * lean)
    return z, c, S
def present_after(cv, t):
    """the present returns at exactly the scale and place the window held them; then only a slow, slight approach."""
    k = eio((t - 7.9) / (DUR - 7.9)); s_ = 1 + 0.10 * k                       # at the end we lean in, toward the two of them and the cube that stayed on her saucer
    a = lerp(np.array([540.0, ARCH["bot"]]), np.array([560.0, ARCH["bot"]]), k)
    cv.translate(*a); cv.scale(s_, s_); cv.translate(-a[0], -ARCH["bot"])
def to_street(cv, cam):
    z, F, S = cam; cv.translate(*S); cv.scale(z, z); cv.translate(*(-F))
def present_to_street(cv):
    """draw something given in present-screen coordinates inside the café window (inverse of the final zoom)."""
    cv.translate(540, WIN["bot"]); cv.scale(1 / ZEND, 1 / ZEND); cv.translate(-540, -ARCH["bot"])
def umbrella_state(t):
    """the shape family: steam strands (t<2.3) -> umbrella (2.95) -> awning over the café (4.9)"""
    return None
T_EXP0, T_PEAK, T_REC1 = 3.0, 3.42, 3.95   # the open umbrella sweeps over us; when it lifts again, it is raining, at night
def umb_k(t):
    if t < T_EXP0 or t > T_REC1: return 0.0
    if t < T_PEAK: return eio((t - T_EXP0) / (T_PEAK - T_EXP0))
    return 1 - eio((t - T_PEAK) / (T_REC1 - T_PEAK))
def umb_xform(cv, t):
    """the open umbrella swings over the viewer: it grows from its crown, which rises to the top of the frame, so its stripes fan down over everything."""
    k = umb_k(t); sc = math.exp(math.log(8.0) * k); ay = lerp(574.0, -60.0, k)
    tw = 0.0 if t < T_EXP0 else (34.0 * eio((t - T_EXP0) / (T_REC1 - T_EXP0)) if t < T_REC1 else 34.0)   # the umbrella turns once in the hand of the wind
    tw = tw * (1 - ss((t - T_PEAK - 0.15) / 0.38)) if t > T_PEAK else tw
    cv.translate(540, ay); cv.rotate(tw * k ** 0.5); cv.scale(sc, sc); cv.translate(-540, -574)
def her_steam_strands(t, rp):
    """her steam multiplies into nine soft strands that rise and lean outward, as if already finding a shape."""
    o = np.array([rp[0], cup_top_y(rp) + 4]); out = []; g = ss((t - (T_UMB0 - 0.3)) / 0.5)
    for k in range(NR + 1):
        u = np.linspace(0, 1, 24); f = (k - NR / 2) / (NR / 2)
        x = o[0] + f * (40 + 120 * g) * u ** 1.4 + 30 * np.sin(u * 6 + t * 2.0 + k * 0.8) * u * (1 - 0.5 * g); y = o[1] - u * (300 + 160 * g) * (1 - 0.18 * abs(f))
        out.append(np.c_[x, y])
    return out
def splashes(cv, ribs, t, a=1.0):
    """rain landing on the fabric: tiny bright crowns along the canopy."""
    rd = np.random.default_rng(31)
    for j in range(22):
        k = rd.integers(0, NR - 1); v = rd.uniform(0.15, 0.85); per = rd.uniform(0.35, 0.6); ph = ((t + rd.uniform(0, 1)) / per) % 1
        if ph > 0.35: continue
        q = ribs[k][int(v * 23)] * 0.5 + ribs[k + 1][int(v * 23)] * 0.5; u = ph / 0.35
        for d in (-1, 0, 1): cv.drawCircle(q[0] + d * 9 * u, q[1] - 10 * math.sin(math.pi * u) * (1.2 - abs(d) * 0.5), 1.8, skia.Paint(AntiAlias=True, Color=C((230, 236, 250), 0.8 * a * (1 - u))))
def umbrella_from_steam(cv, t, rp):
    """one continuous transformation: each steam strand, centre first, bends over at its tip and becomes a rib; the knot where they meet
    becomes the apex; the fabric is painted in, panel by panel, from the centre outward; the strands turn from vapour into gold line."""
    strands = her_steam_strands(t, rp)
    gk = eio((t - T_UMB0) / 0.95); cpos = lerp(np.array([rp[0], cup_top_y(rp) - 330]), np.array([540.0, 760.0]), gk)
    R = lerp(180, 300, eo((t - T_UMB0) / 0.95)); ribs_u, scal_u = umb_geom(cpos, R)
    ms = [eio((t - T_UMB0 - 0.08 * abs(k - (NR - 1) / 2)) / 0.7) for k in range(NR)]
    ribs = []
    for k in range(NR):
        m = ms[k]; st = strands[k if k < NR / 2 else k + 1]
        # the tip leads: points near the top of the strand reach the rib first (a bending, not a blend)
        uu = np.linspace(0, 1, 24)[:, None]; mk = np.clip(m * 1.6 - (1 - uu) * 0.6, 0, 1); mk = mk * mk * (3 - 2 * mk)
        ribs.append(st * (1 - mk) + ribs_u[k] * mk)
    for k, r_ in enumerate(ribs):
        m = ms[k]; col = mix(IVORY, GOLD_L, ss(m * 1.5))
        if m < 0.999: A.stroke(cv, A.path(r_, False), col, lerp(16, 3, m), lerp(0.26, 0.0, ss((m - 0.55) / 0.45)), lerp(8, 1, m))
        ribbon(cv, r_[::-1].copy(), lerp(7, 3.2, m), col, lerp(0.2, 1, ss(m * 1.4)), nib=0.3, glow=0.0, wmin=lerp(3, 1.4, m))
    mc = ms[NR // 2]; ctr = strands[NR // 2]
    shaft = np.c_[np.full(24, cpos[0]), np.linspace(cpos[1] + 0.95 * R, cpos[1] - 0.62 * R - 30, 24)]
    uu = np.linspace(0, 1, 24)[:, None]; mk = np.clip(mc * 1.4 - (1 - uu) * 0.4, 0, 1)
    sh = ctr * (1 - mk) + shaft * mk
    A.stroke(cv, A.path(sh, False), mix(IVORY, GOLD_L, ss(mc * 1.5)), lerp(6, 4, mc), lerp(0.3, 1, ss(mc * 1.3)))
    if mc > 0.85: A.stroke(cv, A.path(A.arc(cpos[0] - 26, cpos[1] + 0.95 * R, 26, 0, math.pi, 14), False), GOLD_L, 4, ss((mc - 0.85) / 0.15))
    apex = ribs_u[0][-1]; kn = win(t, T_UMB0 + 0.2, T_UMB0 + 0.9, 0.2, 0.4)
    if kn > 0: cv.drawCircle(*apex, 40, skia.Paint(AntiAlias=True, Color=C(GOLD_L, 0.55 * kn), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)))
    # vapour condensing between the strands: the fabric emerges as a soft membrane that gains density, colour and a crisp edge
    for k in range(NR - 1):
        mm = min(ms[k], ms[k + 1])
        if 0.12 < mm and t < T_UMB0 + 1.2:
            poly = np.vstack([ribs[k][::-1], ribs[k + 1]]); va = ss((mm - 0.12) / 0.5) * (1 - ss((t - T_UMB0 - 0.75) / 0.35))
            A.fill(cv, A.path(poly, True, True), mix(IVORY, (BURG if k % 2 == 0 else (228, 214, 194)), ss(mm)), 0.30 * va, lerp(16, 3, mm))
    if min(ms) > 0.3:
        sc = [lerp(np.c_[np.linspace(ribs[k][0][0], ribs[k + 1][0][0], 12), np.linspace(ribs[k][0][1], ribs[k + 1][0][1], 12)], scal_u[k], ss((min(ms[k], ms[k + 1]) - 0.3) / 0.7)) for k in range(NR - 1)]
        pa = [ss((t - T_UMB0 - 0.5 - 0.07 * abs(k - (NR - 2) / 2)) / 0.4) for k in range(NR - 1)]
        canopy(cv, ribs, sc, fill_a=1.0, line_a=1.0, panel_a=pa)
        return ribs, sc
def shaft_geom(c, R):
    cx, cy = c; return np.array([[cx, cy - 0.62 * R - 30], [cx, cy + 0.95 * R]])

# =============================================================== the ending choreography
def crom(pts, n=200):
    """centripetal-ish Catmull-Rom through control points, resampled evenly by arc length."""
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for u in np.linspace(0, 1, 24, endpoint=False):
            out.append(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    out.append(p[-2]); q = np.array(out); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    s_ = np.linspace(0, L[-1], n); return np.c_[np.interp(s_, L, q[:, 0]), np.interp(s_, L, q[:, 1])]
def sway(pts, t, amp=7.0, seed=0):
    p = np.asarray(pts, float).copy(); n = len(p)
    for k in range(n):
        h = k / max(1, n - 1); p[k, 0] += amp * h * math.sin(t * 1.1 + k * 0.9 + seed); p[k, 1] += 0.5 * amp * h * math.cos(t * 0.8 + k * 1.3 + seed)
    return p
def soft_stream(cv, base, t, height, seed=0.0, col=IVORY, lean=0.0, a=1.0, width=1.0, top_fade=0.45):
    """steam as steam: a translucent body that widens as it diffuses, carried upward by slow travelling curls, dissolving at the top.
    no outline, no end point."""
    n = 64 if height < 800 else 110; u = np.linspace(0, 1, n); y = base[1] - u * height; sd = u * height
    ph1 = 2 * np.pi * (sd / 380.0) ** 0.8; ph2 = 2 * np.pi * (sd / 210.0) ** 0.85; amp = (22 + 0.035 * sd) * width
    x = (base[0] + (amp * np.sin(ph1 - 2.1 * t + seed) + 0.4 * amp * np.sin(ph2 - 3.3 * t + 1.7 * seed)) * np.minimum(1, sd / 240.0) ** 0.9
         + lean * u ** 1.6)
    P = np.c_[x, y]; d = np.gradient(P, axis=0); th = np.arctan2(d[:, 1], d[:, 0]); nm = np.c_[-np.sin(th), np.cos(th)]
    w = (10 + 64 * u ** 1.25) * width * (0.85 + 0.15 * np.sin(2 * np.pi * u * 2 - 1.3 * t + seed))
    al = a * np.minimum(1, u / 0.08) * (1 - ss((u - top_fade) / (1 - top_fade)) if False else 1) * (1 - np.clip((u - top_fade) / (1 - top_fade), 0, 1) ** 1.2)
    for wf, bl, af in ((1.25, 22, 0.15), (0.6, 9, 0.17), (0.22, 3.5, 0.10)):
        L_ = P + nm * (w * wf)[:, None] / 2; R_ = P - nm * (w * wf)[:, None] / 2; skew = 0.0
        for a0 in range(0, n - 1, 6):
            a1 = min(n, a0 + 7); poly = np.vstack([L_[a0:a1], R_[a0:a1][::-1]]); m_ = float(al[a0:a1].mean())
            if m_ * af > 0.004: A.fill(cv, A.path(poly, True, True), col, m_ * af, bl)
    return P
def stream_ribbon(cv, Pp, wmax, col, alpha_fn, nib, vapor=0.14):
    """a steam line: soft vapour body + a calligraphic core whose weight follows its direction, dissolving as it rises."""
    n = len(Pp)
    if n < 4: return
    A.stroke(cv, A.path(Pp, False), col, wmax * 2.6, vapor * alpha_fn(0.5), 12)
    d = np.gradient(Pp, axis=0); th = np.arctan2(d[:, 1], d[:, 0]); nm = np.c_[-np.sin(th), np.cos(th)]
    u = np.linspace(0, 1, n); w = (1.2 + (wmax - 1.2) * np.abs(np.sin(th - nib))) * np.clip(np.minimum(u / 0.06, 1) * (1 - u) ** 0.7, 0.05, 1)
    L_ = Pp + nm * w[:, None] / 2; R_ = Pp - nm * w[:, None] / 2
    seg = 10
    for a0 in range(0, n - 1, seg):
        a1 = min(n, a0 + seg + 1); poly = np.vstack([L_[a0:a1], R_[a0:a1][::-1]])
        A.fill(cv, A.path(poly, True, False), col, alpha_fn((a0 + a1) / 2 / n))
def ending(cv, t):
    """two streams of steam. his leans toward her first; a moment later hers answers. where they reach each other they do not
    form anything - their soft bodies overlap and diffuse into one warm haze above the cups."""
    hp, rp = his_pos(t), her_pos(t); y0 = cup_top_y(hp) + 6; cx = (hp[0] + rp[0]) / 2
    hh = 380 + 220 * ss((t - 5.5) / 1.8)
    lh = (cx - hp[0]) * 0.62 * ss((t - 5.7) / 1.3); lr = (cx - rp[0]) * 0.62 * ss((t - 6.25) / 1.3)
    soft_stream(cv, (hp[0], y0), t, hh, 1.0, IVORY, lean=lh, a=0.95, width=1.3, top_fade=0.42)
    soft_stream(cv, (rp[0], y0), t, hh * 0.97, 2.0, (252, 236, 206), lean=lr, a=0.95, width=1.3, top_fade=0.42)
    m = ss((t - 6.8) / 1.3)                                                                          # the shared warmth where they meet
    if m > 0:
        for j in range(5):
            x = cx + 40 * math.sin(t * 0.7 + j * 1.3); y = y0 - hh * (0.55 + 0.08 * j) + 10 * math.sin(t * 0.9 + j)
            A.fill(cv, A.ellipse(x, y, 150 + 40 * j, 70 + 14 * j), (255, 226, 180), 0.075 * m, 34)
# =============================================================== typography
def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.26, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), sizes[i], cols[i], a, face=faces[i], shadow=0.75)

# =============================================================== the film
T_UMB0, T_UMB1 = 1.55, 2.6            # steam folds into the umbrella
T_WIPE0, T_WIPE1 = 2.85, 3.85          # the night opens from under the umbrella
T_FOG0, T_CLEAR0, T_CLEAR1 = 2.35, 99.0, 99.5   # the words arrive as soon as the window is recognisable
T_BACK0, T_BACK1 = 6.3, 7.75
T_RISE0, T_RISE1, T_SWAP, T_DESC1, T_PUSH0, T_PUSHE = 1.5, 3.5, 3.6, 4.85, 4.75, 5.9
T_M0, T_M1, T_P0, T_P1 = 1.55, 2.85, 2.95, 5.3
T_ENV0, T_ENV1, T_PAN0, T_PAN1, T_PUSH1 = 2.9, 3.6, 3.7, 4.6, 5.8
T_PL0, T_PL1 = 1.55, 2.0             # her steam rises as one plume, then opens into a canopy
T_AW0, T_AW1 = 3.05, 3.7             # the umbrella settles into the café's awning
T_SH0, T_SH1 = 2.85, 3.55            # the present scene recedes into the café window
T_PB0, T_PB1, T_PU0, T_PU1 = 3.7, 4.4, 4.45, 5.5           # the window becomes the present
def street_world(cv, t, hp, rp):
    """the rainy night street with the café, window interior, fog and words, rain. returns z."""
    cam = street_cam(t); z = cam[0]; ty = 0.0
    cv.drawPaint(skia.Paint(Shader=A.linear((0, 0), (0, H), [(*NIGHT, 1), (*NIGHT2, 1)])))
    cv.save(); to_street(cv, cam)
    cv.save(); cv.translate(0, -0.35 * ty)                                                         # parallax: the sky and far roofs move less
    cv.drawCircle(820, -100, 90, skia.Paint(AntiAlias=True, Color=C((250, 236, 206), 0.9)))
    cv.drawCircle(820, -100, 320, skia.Paint(AntiAlias=True, Color=C((250, 236, 206), 0.16), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 90)))
    for k in range(3):
        x = (t * 22 + k * 420) % 1600 - 300; A.fill(cv, A.ellipse(x, -200 + k * 120, 340, 34), (60, 76, 120), 0.35, 24)
    far = A.path([(-100, 430), (-100, 120), (60, 120), (90, 60), (240, 60), (260, 150), (380, 150), (380, 40), (420, 40), (440, -20), (470, 40), (520, 40),
                  (540, 110), (700, 110), (720, 30), (900, 30), (920, 130), (1180, 130), (1180, 430)], True, False)
    cv.translate(0, 120); A.fill(cv, far, (30, 42, 74)); A.fill(cv, A.ellipse(980, 40, 90, 90), (30, 42, 74)); A.fill(cv, A.rrect(974, -80, 12, 40, 2), (30, 42, 74))
    for (x, y) in ((70, 90), (300, 110), (610, 80), (760, 60), (1100, 150)): A.fill(cv, A.rrect(x, y, 10, 14, 2), (255, 214, 160), 0.5)
    cv.restore()
    A.fill(cv, A.rrect(-300, -900, 1700, 2400, 0), (0, 0, 0), shader=A.linear((0, -100), (0, 600), [(60, 78, 122, 0.0), (60, 78, 122, 0.45)]))
    building_left(cv, t); building_right(cv, t); building_mid(cv, t)
    A.fill(cv, A.rrect(-70, 1054, 255, 386, 0), (30, 52, 52)); A.stroke(cv, A.rrect(-40, 1090, 200, 26, 2), GOLD, 1.2, 0.5)
    window(cv, "arch", -10, 1140, 140, 220, 0.35, t, tint=1)
    for k in range(5): A.fill(cv, A.rrect(0 + k * 24, 1300 - k * 8, 16, 60 + k * 8, 2), [(120, 40, 46), (40, 70, 60), (200, 170, 120)][k % 3], 0.5)
    A.fill(cv, A.rrect(895, 1054, 255, 386, 0), (24, 30, 56)); window(cv, "shutter", 965, 1150, 80, 200, 0, t)
    ap = cafe_front(cv, t)
    cv.save(); cv.clipPath(ap, doAntiAlias=True); cv.save(); present_to_street(cv)
    interior_morph(cv, t, (1 - ss((t - T_CUT) / 1.0)) if t < 3.2 else 0.0)
    clear = ss((t - T_CLEAR0) / (T_CLEAR1 - T_CLEAR0))
    cup(cv, hp, "his"); cup(cv, rp, "her"); sugar(cv, his_cube(t), 0, CUBE_S); sugar(cv, cube_rest(t), 0, CUBE_S, glow=win(t, T_FOG0 + 0.6, T_RET + 0.3, 0.4, 0.4))
    soft_stream(cv, (hp[0], cup_top_y(hp) + 6), t, 380, 1.0, IVORY, a=0.9); soft_stream(cv, (rp[0], cup_top_y(rp) + 6), t, 380, 2.0, (252, 238, 214), a=1.0)
    fog_a = 0.85 * ss((t - 1.95) / 1.1) * (1 - clear)
    if fog_a > 0.01:
        cv.saveLayer(None, None)
        cv.drawImageRect(FOG, skia.Rect(0, 0, W, H), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alpha=int(255 * fog_a)))
        cv.drawRect(skia.Rect(0, 0, W, H), skia.Paint(BlendMode=skia.BlendMode.kDstIn, Shader=A.linear((0, 980), (0, 1200), [(0, 0, 0, 1.0), (0, 0, 0, 0.28)])))
        patch = ss((t - T_FOG0 - 0.3) / 0.5)                                                       # the glass clears first over the cube beside her cup
        if patch > 0:
            cr_ = cube_rest(t); cv.drawCircle(cr_[0] - 40, cr_[1] - 60, 200, skia.Paint(AntiAlias=True, Color=C((0, 0, 0), patch), BlendMode=skia.BlendMode.kDstOut, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40)))
        cv.restore()
    # the words appear whole: wiped clear in the fog at once, sharpening out of the haze
    wk = eo((t - T_FOG0) / 0.35); wa = wk if SHOW_TEXT else 0.0
    if wa > 0:
        cv.drawCircle(540, 850, 360, skia.Paint(AntiAlias=True, Color=C((30, 8, 12), 0.50 * wa), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 100)))
        f = skia.Font(A.TF["SemiBoldItalic"], A.TYPE["hero"] * 1.12)   # drawn inside the window; on screen ~ hero size
        for txt, y in (("No sugar,", 812), ("please.", 948)):
            w = f.measureText(txt); bl = lerp(18, 0.01, wk)
            cv.drawString(txt, 540 - w / 2, y + 7, f, skia.Paint(AntiAlias=True, Color=C((24, 6, 8), 0.6 * wa), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
            cv.drawString(txt, 540 - w / 2, y, f, skia.Paint(AntiAlias=True, Color=C(GOLD_L, 0.5 * wa), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)))
            pt = skia.Paint(AntiAlias=True, Color=C(mix((255, 246, 228), GOLD_L, clear), wa))
            if bl > 0.5: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, bl))
            cv.drawString(txt, 540 - w / 2, y, f, pt)
        if wk >= 1 and fog_a > 0.05:                                                               # condensation running from the letters
            rngd = np.random.default_rng(5)
            for j in range(8):
                dx = 330 + rngd.uniform(0, 420); y = 800 if j < 4 else 945; ln = 80 * ss((t - T_FOG0 - 0.3 - rngd.uniform(0, 0.5)) / 1.0)
                if ln > 1: A.stroke(cv, A.path([(dx, y), (dx + 1, y + ln)], False, False), (255, 236, 210), 3, 0.35 * fog_a)
    if z > 1.5:
        for (x, y, r_, ph) in GLASS_DROPS:
            yy = y + (0 if ph < 0.7 else ((t * 160 * ph) % 300)) + 0.0; al = 0.7 * ss((z - 1.5) / 1.0) * (1 - clear * 0.4)
            A.fill(cv, A.ellipse(x, yy, r_ * 0.8, r_), (255, 236, 210), 0.20 * al); A.fill(cv, A.circle(x - r_ * 0.3, yy - r_ * 0.3, r_ * 0.3), (255, 250, 240), 0.6 * al)
    cv.restore(); cv.restore()
    A.stroke(cv, ap, GOLD, 3.0, 0.9)
    # wet street
    A.fill(cv, A.rrect(-300, 1440, 1700, 900, 0), (0, 0, 0), shader=A.linear((0, 1440), (0, 2100), [(24, 32, 58, 1), (10, 14, 28, 1)]))
    A.fill(cv, A.rrect(-300, 1442, 1700, 26, 0), (44, 56, 90)); A.stroke(cv, A.path([(-300, 1442), (1400, 1442)], False, False), (90, 106, 150), 3, 0.6)
    for r in range(9):
        y = 1490 + 30 * r ** 1.25; hgt = 8 + 2.4 * r; wd = 40 + 9 * r
        for kx in range(-4, int(1700 / wd) + 4):
            x = -300 + kx * wd + (wd / 2 if r % 2 else 0)
            A.stroke(cv, A.path(A.arc(x, y, wd * 0.44, math.pi * 1.05, math.pi * 1.95, 8, ry=hgt), False), (90, 110, 160), 1.6, 0.14)
    grow = ss((t - 3.6) / 2.0)                                                                       # reflections spread as the street gets wetter
    for x, wdt, col, al in ((540, 200, (255, 206, 140), 0.32), (100, 30, GOLD_L, 0.35), (980, 30, GOLD_L, 0.35), (395, 14, GOLD_L, 0.3), (685, 14, GOLD_L, 0.3)):
        for k in range(6):
            xx = x + (k - 2.5) * wdt / 5 + 5 * math.sin(t * 3 + k)
            A.stroke(cv, A.path([(xx, 1460), (xx + 3, 1460 + (120 + 220 * grow) + 40 * math.sin(k * 2.1))], False, False), col, max(4, wdt / 7), al * (0.5 + 0.3 * math.sin(t * 4 + k)), 6)
    for k in range(14):
        sd = np.random.default_rng(k * 7 + 1); x = sd.uniform(-100, 1200); y = sd.uniform(1480, 1880); per = sd.uniform(0.6, 1.2); u = ((t + sd.uniform(0, 1)) / per) % 1
        A.stroke(cv, A.ellipse(x, y, 10 + 60 * u, 3 + 12 * u), (170, 190, 230), 1.6, 0.5 * (1 - u))
    cafe_spill(cv, t); a_board(cv, 230, t)
    lamp_post(cv, 100, 760, t); lamp_post(cv, 980, 780, t)
    for k in range(3):
        x = (t * 40 + k * 500) % 1700 - 300; A.fill(cv, A.ellipse(x, 1400 + k * 30, 420, 50), (140, 160, 210), 0.10, 30)
    awning_from_umbrella(cv, t)
    cv.restore()
    rng = np.random.default_rng(4); gold = 0.0; ra = (1 - 0.4 * ss((z - 2.2) / 1.0)) * ss((t - T_CUT + 0.05) / 0.35)
    for k in range(150):
        x = rng.uniform(-60, 1140); sp = rng.uniform(1300, 1900); L = rng.uniform(34, 80); y = (rng.uniform(0, 2200) + t * sp) % 2200 - 140
        if ra > 0.01: A.stroke(cv, A.path([(x, y), (x - 0.16 * L, y + L)], False, False), mix((190, 208, 236), GOLD_L, gold), 2.0, 0.42 * ra)
    return z
def awning_from_umbrella(cv, t, fold=0.0):
    """the café awning: fabric that lifts a little in the wind, rain landing on it, water running off its scallops."""
    ribs, scal = awn_geom((540.0, 966.0), 280, 340, 74)
    for q in scal: q[:, 1] += 3.5 * math.sin(t * 5.0 + q[0, 0] * 0.03) * np.sin(np.linspace(0, math.pi, len(q)))
    canopy(cv, ribs, scal, 1.0, 1.0, 1.6); splashes(cv, ribs, t, 0.6)
    for j, s_ in enumerate(scal):
        ph = (t * 1.3 + j * 0.37) % 1; q = s_[6]
        cv.drawCircle(q[0], q[1] + 8 + 120 * ph ** 2, 3.2, skia.Paint(AntiAlias=True, Color=C((210, 224, 250), 0.8 * (1 - ph))))
def skyline_outlines():
    """the gold lines that run out from the umbrella's edge and draw the city (street coordinates)."""
    L1 = [(250, 180), (300, 230), (300, 330), (230, 330), (230, 204), (285, 40), (340, 204), (340, 260), (374, 260), (416, 380), (330, 380)]  # turret + mansard (left)
    L2 = [(250, 180), (120, 230), (-40, 230), (-70, 330), (-70, 1440)]
    M1 = [(540, 180), (540, 230), (374, 260), (706, 260), (750, 380)]
    R1 = [(830, 180), (870, 120), (950, 120), (950, 60), (1030, 60), (1030, 120), (1110, 120), (1110, 180), (1150, 180), (1150, 1440)]
    R2 = [(830, 180), (820, 240), (750, 240), (750, 300), (750, 1440)]
    return [np.array(p, float) for p in (L1, L2, M1, R1, R2)]
def partial(Pp, k):
    if k <= 0: return None
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))]; L = d[-1] * k
    i = np.searchsorted(d, L); out = list(Pp[:i])
    if i < len(Pp) and i > 0: f = (L - d[i - 1]) / max(1e-6, d[i] - d[i - 1]); out.append(Pp[i - 1] + (Pp[i] - Pp[i - 1]) * f)
    return np.array(out) if len(out) > 1 else None
def open_cam(t):
    """we open close on her cup and the cube beside it, then draw back as his cup comes to rest beside hers."""
    k = eio(cl(t / 1.6))                                 # her cup whole from the first frame; one restrained widening reveals his, ending exactly at the cut's framing
    z = math.exp(lerp(math.log(Z_OPEN) , math.log(S_CUT), k)); c = lerp(C_OPEN, CP_CUT, k); return z, c
def present(cv, t, hp, rp, warm=0.0, end=0.0, under=None, cam=True, floor_tint=0.0):
    cv.save()
    if cam and t < T_CUT:
        z, c = open_cam(t); cv.translate(540, 960); cv.scale(z, z); cv.translate(-c[0], -c[1])
    present_bg(cv, warm=warm, light=1.0)
    if t < 1.2:                                                                                   # a slow band of warm light passes over the cube
        x = lerp(560, 1180, eio(t / 1.2)); A.fill(cv, A.path([(x - 90, 900), (x + 10, 900), (x + 110, 1700), (x + 10, 1700)], True, False), (255, 220, 170), 0.10 * math.sin(math.pi * cl(t / 1.2)), 30)
    if under is not None: under(cv)
    if cam and t < T_CUT:                                                                         # a warm pool of light on her cup first
        cv.drawCircle(rp[0], rp[1] - 170, 330, skia.Paint(AntiAlias=True, Color=C((255, 206, 150), 0.20 * (1 - 0.5 * ss((t - 0.6) / 0.8))), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 120)))
    if end > 0:                                                                                   # the end: one shared pool of warm light, one shared shadow
        cv.drawCircle(540, 1260, 520, skia.Paint(AntiAlias=True, Color=C((255, 196, 136), 0.22 * end), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 140)))
        A.fill(cv, A.ellipse(560, GROUND + 26, 470, 34), (20, 4, 8), 0.35 * end, 10)
    if floor_tint > 0: A.fill(cv, A.rrect(-10, GROUND + 4, W + 20, H, 0), (0, 0, 0), shader=A.linear((0, GROUND), (0, H), [(24, 32, 58, floor_tint), (10, 14, 28, floor_tint)]))
    reflections(cv, hp, rp, 1.0 - 0.8 * floor_tint)
    settle = math.exp(-max(0, t - 1.4) * 6) * math.sin(max(0, t - 1.4) * 22) if t > 1.4 else 0.0
    mv = 1.0
    lean = 2.2 * ss((t - 5.7) / 1.3)
    st = 1.0 if t < 5.4 else 1 - ss((t - 5.4) / 0.5)
    lh = -40 * math.sin(math.pi * mv); lr = -30 * ss((t - 1.0) / 0.4)
    if st > 0: soft_stream(cv, (hp[0], cup_top_y(hp) + 6), t, 380, 1.0, IVORY, lean=lh, a=0.9 * st)
    if (t < T_RISE0 or t >= T_RET) and st > 0: soft_stream(cv, (rp[0], cup_top_y(rp) + 6), t, 380, 2.0, (252, 238, 214), lean=lr, a=st)
    rip = cl((t - 1.4) / 1.3) if 1.4 < t < 2.7 else 0.0
    fz = (1 - ss((t - 0.55) / 0.6)) * 0.14 if (cam and t < T_CUT) else 0.0      # his cup softly out of focus at first
    if fz > 0.01: cv.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(16 * fz, 16 * fz), ColorFilter=skia.ColorFilters.Blend(C((40, 10, 18), 0.45 * fz), skia.BlendMode.kSrcATop)))
    cup(cv, hp, "his", tilt=lean - 3.0 * math.sin(math.pi * mv) + 2.0 * settle, ripple=rip, squash=0.4 * settle)
    if fz > 0.01: cv.restore()
    cup(cv, rp, "her", tilt=-lean - 1.2 * settle, ripple=rip * 0.5)
    glint = win(t, 0.15, 1.1, 0.25, 0.5) + 0.8 * win(t, T_RET, 6.3, 0.05, 0.6) + 0.9 * win(t, 8.4, 10.8, 0.5, 0.8)
    es = win(t, T_RET, 7.6, 0.25, 0.9) if not cam else 0.0                                   # the place on her saucer where the cube used to be, quietly lit
    if es > 0: A.fill(cv, A.ellipse(cube_rest(t)[0] - 4, GROUND - 7, 44, 9), (255, 236, 200), 0.28 * es, 7)
    sugar(cv, his_cube(t), 0, CUBE_S)                                                            # in the present only he takes sugar: her saucer is simply clear
    if cam and t < T_CUT:                                                                         # at first his side of the table lies in the room's shade; the widening brings him into the light
        sh = 1 - ss((t - 0.55) / 0.6)
        if sh > 0: cv.drawCircle(hp[0] - 20, hp[1] - 120, 300, skia.Paint(AntiAlias=True, Color=C((26, 6, 12), 0.20 * sh), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 120)))
    if t < 1.9:                                                                                   # his side of the table stays in shadow until the camera can hold both cups; then light finds him
        lp = win(t, 0.9, 1.9, 0.4, 0.6)
        if lp > 0: cv.drawCircle(hp[0], hp[1] - 160, 330, skia.Paint(AntiAlias=True, Color=C((255, 206, 150), 0.16 * lp), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 110)))
    cv.restore()
def umbrella_fountain(cv, t, rp):
    """her steam rises in three strands that twist into one column; at its crown the column spills outward in eight arcs, the way
    steam rolls over - and each falling arc is a rib. the stripes are painted between the arcs as they fall; the column becomes the shaft."""
    rise = eio((t - T_PL0) / 0.55); gk = eio((t - T_PL1 - 0.1) / 1.0)
    cx = lerp(rp[0], 540.0, gk); R_ = 300.0; ribs_t, scal_t = umb_geom(np.array([cx, 760.0]), R_)
    apex = np.array([cx, 574.0]); base = np.array([rp[0], cup_top_y(rp) + 4])
    top = lerp(base + np.array([0, -60.0]), apex, rise)
    shaft_bot = np.array([cx, top[1] + 0.62 * R_ + 0.95 * R_]); base = lerp(base, shaft_bot, ss((gk - 0.15) / 0.7))   # the column lets go of the cup and becomes the shaft
    for j in range(3):
        u = np.linspace(0, 1, 40)[:, None]; P = base * (1 - u) + top * u
        P[:, 0] += (1 - u[:, 0]) * (j - 1) * 26 * np.cos(u[:, 0] * 7 + t * 2.4 + j * 2.1) * (1 - 0.7 * gk)
        col = mix(IVORY, GOLD_L, ss((t - T_PL1) / 0.6))
        A.stroke(cv, A.path(P, False), IVORY, 16, 0.18 * (1 - 0.6 * gk), 8); ribbon(cv, P, lerp(7, 3.0, gk), col, 0.8, nib=0.6, glow=0.0, wmin=1.4)
    gs = [eio((t - T_PL1 - 0.05 * abs(k - 3.5)) / 0.75) for k in range(NR)]
    ribs = []
    for k in range(NR):
        r_ = ribs_t[k][::-1].copy(); r_ += top - apex
        r_[:, 0] += (1 - gs[k]) * 14 * np.sin(np.linspace(0, 3, len(r_)) + t * 4 + k)
        ribs.append(r_)
    for k in range(NR - 1):
        n_ = int(len(ribs[k]) * min(gs[k], gs[k + 1]) * 0.98)
        if n_ > 2:
            poly = np.vstack([ribs[k][:n_], ribs[k + 1][:n_][::-1]]); fa = ss((min(gs[k], gs[k + 1]) - 0.15) / 0.5)
            A.fill(cv, A.path(poly, True, False), BURG if k % 2 == 0 else (228, 214, 194), fa)
    for k, r_ in enumerate(ribs):
        pp = partial(r_, gs[k])
        if pp is not None:
            col = mix(IVORY, GOLD_L, ss(gs[k] * 1.3))
            A.stroke(cv, A.path(pp, False), IVORY, 12, 0.20 * (1 - gs[k]), 6); ribbon(cv, pp, lerp(8, 3.0, gs[k]), col, 1.0, nib=0.5, glow=0.0, wmin=1.4)
            if gs[k] < 1: cv.drawCircle(*pp[-1], 10, skia.Paint(AntiAlias=True, Color=C(IVORY, 0.5), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
    sa = ss((min(gs) - 0.85) / 0.15)
    scal = [q + (top - apex) for q in scal_t]
    if sa > 0:
        canopy(cv, [r[::-1] for r in ribs], scal, fill_a=sa, line_a=0.0)
        for q in scal: A.stroke(cv, A.path(q, False, False), GOLD_L, 2.6, sa)
        for k, r_ in enumerate(ribs): A.stroke(cv, A.path(r_, False), GOLD_L, 2.4, sa)
    if gk > 0.75: A.stroke(cv, A.path(A.arc(cx - 26, shaft_bot[1], 26, 0, math.pi, 14), False), GOLD_L, 4, ss((gk - 0.75) / 0.25))
    return [r[::-1] for r in ribs], scal, min(gs)
def umbrella_plume(cv, t, rp):
    """her steam rises as one soft plume; its crest rolls over and opens into a canopy; colour condenses inside the vapour; the ribs are
    drawn last, as fine gold, from the crown outward. returns the canopy geometry in screen space."""
    rise = eo((t - T_PL0) / 0.55); m = eio((t - T_PL1) / 0.8); m = min(1.0, m * (1 + 0.06 * math.sin(math.pi * m)))    # a slight overshoot as it opens
    dk = eio((t - T_PL1) / 1.0); cx = lerp(rp[0], 540.0, dk); cyc = 760.0
    R_ = 300.0; ribs, scal = umb_geom(np.array([cx, cyc]), R_); apex = np.array([cx, cyc - 0.62 * R_])
    a_y = lerp(cup_top_y(rp) - 60, apex[1], rise); dy = a_y - apex[1]
    sx = lerp(0.10, 1.0, m); sy = lerp(1.25, 1.0, m)
    def tf(P):
        Q = P.copy(); Q[:, 0] = cx + (P[:, 0] - cx) * sx; Q[:, 1] = apex[1] + (P[:, 1] - apex[1]) * sy * lerp(0.4, 1, rise) + dy
        Q[:, 0] += (1 - m) * 22 * np.sin(Q[:, 1] * 0.025 + t * 5.0); return Q
    ribs = [tf(r) for r in ribs]; scal = [tf(q) for q in scal]
    outline = np.vstack([ribs[0]] + [ribs[-1][::-1]] + [q[::-1] for q in scal[::-1]])
    base = np.array([rp[0], cup_top_y(rp) + 4]); bottom = np.mean([ribs[0][0], ribs[-1][0]], axis=0)
    # the stem: a column of vapour from her coffee that thins into the shaft
    stem = np.c_[np.linspace(base[0], bottom[0], 20), np.linspace(base[1], bottom[1], 20)]
    stem[:, 0] += 14 * np.sin(np.linspace(0, 3, 20) + t * 4) * (1 - m)
    va = 1 - ss((m - 0.55) / 0.45)
    if va > 0:
        A.stroke(cv, A.path(stem, False), IVORY, lerp(56, 12, m), 0.26 * va * rise, 16)
        A.fill(cv, A.path(outline, True, True), IVORY, 0.42 * va * rise, lerp(22, 3, m))
    pa = [ss((m - 0.30 - 0.05 * abs(k - 3)) / 0.45) for k in range(NR - 1)]
    if max(pa) > 0: canopy(cv, ribs, scal, fill_a=1.0, line_a=0.0, panel_a=pa)
    ga = ss((m - 0.55) / 0.35)
    if ga > 0:
        for k, r_ in enumerate(ribs):
            pp = partial(r_[::-1].copy(), ss((m - 0.55 - 0.02 * abs(k - 3.5)) / 0.4))
            if pp is not None: ribbon(cv, pp, 3.2, GOLD_L, ga, nib=0.4, glow=0.0, wmin=1.2)
        for q in scal: A.stroke(cv, A.path(q, False, False), GOLD_L, 2.6, ss((m - 0.75) / 0.25))
    sh_top = apex[1] + dy - 30 * m; sh_bot = lerp(bottom[1], cyc + 0.95 * R_, m)
    A.stroke(cv, A.path([(cx, sh_top), (cx, sh_bot)], False, False), mix(IVORY, GOLD_L, m), 4, ss((m - 0.35) / 0.45))
    if m > 0.85: A.stroke(cv, A.path(A.arc(cx - 26, sh_bot, 26, 0, math.pi, 14), False), GOLD_L, 4, ss((m - 0.85) / 0.15))
    kn = win(t, T_PL1 + 0.1, T_PL1 + 0.7, 0.2, 0.3)
    if kn > 0: cv.drawCircle(cx, apex[1] + dy, 36, skia.Paint(AntiAlias=True, Color=C(GOLD_L, 0.5 * kn), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
    return ribs, scal, m
def awning_screen(t):
    z, c, S = street_cam(t); ribs, scal = awn_geom((540.0, 966.0), 280, 340, 74)
    f = lambda P: S + z * (P - c)
    return [f(r) for r in ribs], [f(q) for q in scal]
def umbrella_to_awning(cv, t, rp):
    """the canopy flattens into the awning: the dome's curve straightens into a valance, its crown widens into the awning's top edge,
    the stripes stay the same stripes, the shaft draws up into the fabric."""
    if t < T_AW0:
        ribs, scal, m = umbrella_fountain(cv, t, rp)
    else:
        k = eio((t - T_AW0) / (T_AW1 - T_AW0)); ribs_u, scal_u = umb_geom(np.array([540.0, 760.0]), 300.0); ribs_a, scal_a = awning_screen(t)
        ribs = [lerp(a, b, k) for a, b in zip(ribs_u, ribs_a)]; scal = [lerp(a, b, k) for a, b in zip(scal_u, scal_a)]
        bend = math.sin(math.pi * k) * 26                                                         # the fabric breathes as it changes shape
        for q in scal: q[:, 1] += bend * np.sin(np.linspace(0, math.pi, len(q)))
        canopy(cv, ribs, scal, 1.0, 1.0, lerp(2.4, 1.6, k))
        sb = lerp(760 + 285, 760 - 100, k)
        if sb > 700: A.stroke(cv, A.path([(540, 760 - 186 - 30 * (1 - k)), (540, sb)], False, False), GOLD_L, 4, 1 - k)
        if k < 0.4: A.stroke(cv, A.path(A.arc(514, sb, 26, 0, math.pi, 14), False), GOLD_L, 4, 1 - k / 0.4)
    if t > 2.5:
        splashes(cv, ribs, t, ss((t - 2.5) / 0.3))
        for j, s_ in enumerate(scal):
            ph = (t * 1.6 + j * 0.37) % 1; q = s_[6]
            cv.drawCircle(q[0], q[1] + 8 + 220 * ph ** 2, 3.2, skia.Paint(AntiAlias=True, Color=C(mix(GOLD_L, (200, 214, 240), ss((t - 2.9) / 0.6)), 0.85 * (1 - ph) * ss((t - 2.45) / 0.2))))
def shrink_xform(cv, k):
    sW = ZA / ZEND; s_ = math.exp(lerp(0, math.log(sW), k)); y = lerp(ARCH["bot"], 960 + ZA * (WIN["bot"] - CA[1]), k)
    cv.translate(540, y); cv.scale(s_, s_); cv.translate(-540, -ARCH["bot"])
def facade_lines():
    """the storefront's gold lines, as polylines in street coordinates."""
    x0, x1 = WIN["x0"] - 150, WIN["x1"] + 150; out = []
    def rect(x, y, w, h): return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], float)
    out += [np.array([(x0 - 16, 882), (x1 + 16, 882)], float), rect(x0 + 36, 900, x1 - x0 - 72, 64), rect(x0 + 44, 907, x1 - x0 - 88, 50),
            rect(x0 + 40, 1080, 96, 250), rect(x0 + 52, 1092, 72, 226), rect(x1 - 128, 1320, 80, 100), np.array([(WIN["x0"] - 36, 1350), (WIN["x1"] + 36, 1350)], float)]
    for k in range(3): out.append(rect(WIN["x0"] - 20 + k * 84, 1374, 74, 52))
    for px in (x0, x1 - 26): out.append(rect(px + 6, 920, 14, 500))
    a = np.linspace(math.pi, 2 * math.pi, 30); r = (WIN["x1"] - WIN["x0"]) / 2 + 16; cy = WIN["top"] + r - 16
    out.append(np.vstack([[(540 - r, WIN["bot"] + 4)], np.c_[540 + r * np.cos(a), cy + r * np.sin(a)], [(540 + r, WIN["bot"] + 4)]]))
    return out
FACADE = facade_lines()
def unravel(cv, P, e, col, w, seed):
    """an architectural line letting go: it softens, starts to sway, and rises away as steam."""
    if e >= 1: return
    Q = np.array([lerp(P[i], P[i + 1], f) for i in range(len(P) - 1) for f in np.linspace(0, 1, 12, endpoint=False)] + [P[-1]])
    ph = np.linspace(0, 1, len(Q)); rng = np.random.default_rng(seed)
    Q[:, 1] -= (260 * e ** 1.4) * (0.7 + 0.6 * np.sin(ph * 3 + seed))
    Q[:, 0] += 30 * e * np.sin(ph * 9 + _T[0] * 3 + seed)
    A.stroke(cv, A.path(Q, False, True), mix(col, IVORY, e), w * (1 + 2 * e), (1 - e) ** 1.3, 1 + 10 * e)
def rising_steam(cv, t, rp):
    """her steam, followed by the camera, rises out of the room into the night; at the top it spreads into a soft cloud."""
    tip = lerp(1000.0, -1460.0, eio((t - T_RISE0) / (T_RISE1 - T_RISE0))); base = np.array([rp[0], cup_top_y(rp) + 6])
    h = max(380.0, base[1] - tip)
    a_ = 1 - ss((t - 3.4) / 0.6)
    if a_ > 0: soft_stream(cv, base, t, h, 2.0, (252, 238, 214), lean=(540 - rp[0]) * 0.6 * ss((t - 1.8) / 1.0), a=a_, width=lerp(1.0, 2.2, ss((t - 1.8) / 1.4)), top_fade=0.75)
def haze(cv, t, y_world_to_local):
    """the cloud her steam became; it thins as it turns to rain."""
    k = ss((t - 2.5) / 0.9) * (1 - ss((t - 3.9) / 1.0))
    if k <= 0: return
    cy = y_world_to_local(-1460.0); rd = np.random.default_rng(17)
    for j in range(9):
        x = 540 + rd.uniform(-420, 420) + 30 * math.sin(t * 0.6 + j); y = cy + rd.uniform(-80, 60); rx = rd.uniform(160, 300) * (0.6 + 0.4 * k); ry = rx * 0.32
        A.fill(cv, A.ellipse(x, y, rx, ry), mix((252, 238, 214), (150, 166, 210), ss((t - 3.0) / 1.0)), 0.16 * k, 30)
def parting(cv, t, hp, rp):
    """the café opens outward around the window that holds them: its upper storey and awning rise, its sides draw apart,
    its sill and the wet street sink away - and what is left is the arch, the warm light, the two cups."""
    srf = skia.Surface(W, H); c2 = srf.getCanvas(); street_world(c2, min(t, T_BACK0 - 0.001), hp, rp); img = srf.makeImageSnapshot()
    e = eio((t - T_BACK0) / (T_BACK1 - T_BACK0 - 0.2)); d = 1150 * e ** 1.3
    ap = arch_path(**ARCH); top_y = ARCH["top"] + (ARCH["x1"] - ARCH["x0"]) / 2
    regions = [(skia.Rect(-10, -10, W + 10, top_y), (0, -d)), (skia.Rect(-10, top_y, ARCH["x0"], ARCH["bot"]), (-d, 0)),
               (skia.Rect(ARCH["x1"], top_y, W + 10, ARCH["bot"]), (d, 0)), (skia.Rect(-10, ARCH["bot"], W + 10, H + 10), (0, d))]
    for rect, (dx, dy) in regions:
        cv.save(); cv.translate(dx, dy); cv.clipRect(rect); cv.clipPath(ap, skia.ClipOp.kDifference, True); cv.drawImage(img, 0, 0); cv.restore()
def window_screen(t):
    z, c, S_ = street_cam(t); m = skia.Matrix(); m.setScaleTranslate(z, z, S_[0] - z * c[0], S_[1] - z * c[1])
    p = skia.Path(arch_path(**WIN)); p.transform(m); f = lambda x, y: (S_[0] + z * (x - c[0]), S_[1] + z * (y - c[1]))
    return p, f(WIN["x0"], WIN["top"] + (WIN["x1"] - WIN["x0"]) / 2), f(WIN["x1"], WIN["bot"])
def gather(cv, t, hp, rp):
    """the memory forms around the window that is holding them: the storefront's upper storey with its awning comes down into place,
    its sides close in, the sill and the wet street rise to meet it; rain begins; her steam meets the glass and becomes its fog."""
    srf = skia.Surface(W, H); c2 = srf.getCanvas(); street_world(c2, t, hp, rp); img = srf.makeImageSnapshot()
    z, c, S_ = street_cam(t)
    cv.save(); to_street(cv, (z, c, S_)); present_to_street(cv); present(cv, t, hp, rp, cam=False); cv.restore()
    wp, (x0, ytop), (x1, ybot) = window_screen(t)
    cv.save(); cv.clipPath(wp, doAntiAlias=True); cv.drawImage(img, 0, 0); cv.restore()
    if t < 3.0:                                                                                      # her steam, rising - it will become the fog on the glass
        cv.save(); to_street(cv, (z, c, S_)); present_to_street(cv)
        soft_stream(cv, (rp[0], cup_top_y(rp) + 6), t, 380 + 260 * ss((t - 1.5) / 0.9), 2.0, (252, 238, 214), a=1 - ss((t - 2.2) / 0.7), width=lerp(1.0, 2.0, ss((t - 1.6) / 1.0)), top_fade=0.6)
        cv.restore()
    e = 1 - eio((t - 1.7) / 1.15); d = 1300 * e ** 1.2
    if True:
        regions = [(skia.Rect(-10, -10, W + 10, ytop), (0, -d)), (skia.Rect(-10, ytop, x0, ybot), (-d, 0)),
                   (skia.Rect(x1, ytop, W + 10, ybot), (d, 0)), (skia.Rect(-10, ybot, W + 10, H + 10), (0, d))]
        for rect, (dx, dy) in regions:
            cv.save(); cv.translate(dx, dy); cv.clipRect(rect); cv.clipPath(wp, skia.ClipOp.kDifference, True); cv.drawImage(img, 0, 0); cv.restore()
def veil(cv, t, k, warm=False):
    """a soft drift of her steam across the lens (or, on the way back, the café's warm light) - the cut happens inside it."""
    if k <= 0: return
    col = (255, 210, 156) if warm else (246, 236, 222); rd = np.random.default_rng(23)
    cv.drawPaint(skia.Paint(Color=C(col, 0.72 * k)))
    for j in range(10):
        x = rd.uniform(-100, 1180) + 60 * math.sin(t * 1.3 + j); y = rd.uniform(200, 1800) - 160 * t % 0.1; r = rd.uniform(260, 520)
        cv.drawCircle(x, y - 120 * (t % 3), r, skia.Paint(AntiAlias=True, Color=C(col, 0.28 * k), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 120)))
SHOW_TEXT = True      # the cover renders the illustration without the film's running text
def frame(t):
    _T[0] = t
    s = A.surface(); cv = s.getCanvas()
    hp, rp = his_pos(t), her_pos(t)
    if t < T_CUT:
        present(cv, t, hp, rp)
    elif t < T_RET:
        street_world(cv, t, hp, rp)
    else:
        cv.save(); present_after(cv, t)
        present(cv, t, hp, rp, warm=1.0 - 0.3 * ss((t - 5.6) / 2.0), end=ss((t - 5.3) / 1.3), cam=False)
        if t > 5.4: ending(cv, t)
        cv.restore()
    if SHOW_TEXT and t < 2.0:
        headline(cv, ["She only mentioned it once."], -0.3, t, 330, (A.TYPE["lead"],), ("SemiBold",), (IVORY,), 0, out=1.55)
        headline(cv, ["He remembered."], 0.9, t, 430, (A.TYPE["emphasis"],), ("SemiBoldItalic",), (GOLD_L,), 0, out=1.55)
    if SHOW_TEXT and 5.3 < t < 8.45:
        headline(cv, ["Sometimes being remembered"], 5.38, t, 330, (A.TYPE["lead"],), ("SemiBold",), (IVORY,), 0, out=8.1)
        headline(cv, ["feels like being loved."], 5.68, t, 428, (A.TYPE["emphasis"],), ("SemiBoldItalic",), (GOLD_L,), 0, out=8.1)
    if SHOW_TEXT and t > 8.25:
        headline(cv, ["Send this to someone who", "remembers the little things."], 8.35, t, 330, (A.TYPE["cta_lead"], A.TYPE["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
        a = ss((t - 9.2) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 1760, 26, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)
if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
