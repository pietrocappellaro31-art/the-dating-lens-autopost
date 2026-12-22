"""Artistic Reset: 2D editorial illustration toolkit (skia, antialiased vector) in the Spotlight V3.4 / Look-a-Bird language:
flat designed shapes with soft illustrated shading, warm palette, paper grain, Crimson Text typography."""
import math, os, numpy as np, skia, cv2
W, H = 1080, 1920
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts") + os.sep   # bundled, SIL OFL
CT = FONTS
TF = {k: skia.Typeface.MakeFromFile(CT + f"CrimsonText-{k}.ttf") for k in ("Regular", "Italic", "SemiBold", "SemiBoldItalic", "Bold")}
TF["Inter"] = skia.Typeface.MakeFromFile(FONTS + "Inter-SemiBold.otf")
PAL = dict(espresso=(44, 28, 22), espresso2=(62, 40, 31), burgundy=(112, 30, 42), burg_d=(70, 20, 28), cream=(243, 235, 221), ivory=(236, 226, 210),
           gold=(214, 172, 108), gold_l=(246, 214, 150), rose=(214, 138, 140), green=(52, 74, 58), ink=(23, 17, 13), camel=(176, 136, 92), skin=(214, 160, 126))
def C(c, a=1.0): return skia.Color4f(c[0] / 255, c[1] / 255, c[2] / 255, a)
def cl(x): return max(0.0, min(1.0, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def lerp(a, b, k): return a + (b - a) * k
def win(t, a, b, fi=0.35, fo=0.35): return ss((t - a) / fi) * (1 - ss((t - b) / fo))

def surface(): return skia.Surface(W, H)
def to_rgb(s): return np.ascontiguousarray(s.makeImageSnapshot().toarray()[..., [2, 1, 0]])
def path(pts, closed=True, smooth=True):
    p = skia.Path(); pts = np.asarray(pts, float); n = len(pts)
    if not smooth or n < 3:
        p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
    else:
        if closed:
            m0 = (pts[-1] + pts[0]) / 2; p.moveTo(*m0)
            for i in range(n): a = pts[i]; b = pts[(i + 1) % n]; m = (a + b) / 2; p.quadTo(a[0], a[1], m[0], m[1])
        else:
            p.moveTo(*pts[0])
            for i in range(1, n - 1): m = (pts[i] + pts[i + 1]) / 2; p.quadTo(pts[i][0], pts[i][1], m[0], m[1])
            p.lineTo(*pts[-1])
    if closed: p.close()
    return p
def fill(cv, p, col, a=1.0, blur=0.0, shader=None):
    pt = skia.Paint(AntiAlias=True, Color=C(col, a))
    if shader is not None: pt.setShader(shader)
    if blur > 0: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    cv.drawPath(p, pt)
def stroke(cv, p, col, w, a=1.0, blur=0.0, cap=True):
    pt = skia.Paint(AntiAlias=True, Color=C(col, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap,
                    StrokeJoin=skia.Paint.kRound_Join)
    if blur > 0: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    cv.drawPath(p, pt)
def radial(cx, cy, r, cols, stops=None):
    return skia.GradientShader.MakeRadial(skia.Point(cx, cy), r, [C(c[:3], c[3] if len(c) > 3 else 1) for c in cols], stops)
def linear(p0, p1, cols, stops=None):
    return skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [C(c[:3], c[3] if len(c) > 3 else 1) for c in cols], stops)
def circle(cx, cy, r): p = skia.Path(); p.addCircle(cx, cy, r); return p
def ellipse(cx, cy, rx, ry): p = skia.Path(); p.addOval(skia.Rect(cx - rx, cy - ry, cx + rx, cy + ry)); return p
def rrect(x, y, w, h, r): p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x, y, x + w, y + h), r, r)); return p

# ---------------------------------------------------------------- texture: paper grain (static), applied at the end of each frame
_rng = np.random.default_rng(11)
GRAIN = cv2.GaussianBlur(_rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8) * 4.0 + cv2.resize(_rng.normal(0, 1, (H // 6, W // 6)).astype(np.float32), (W, H)) * 2.0
def finish(img, grain=1.0, vignette=0.22):
    f = img.astype(np.float32) + GRAIN[..., None] * grain
    if vignette > 0:
        yy, xx = np.ogrid[0:H, 0:W]; v = 1 - vignette * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.52) / (H * 0.7)) ** 2)
        f *= v[..., None]
    return np.clip(f, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- typography: large, readable, controlled line breaks
# ---- typography standard (founder, 2026-12-22): calm, readable, never shouting ----------------------------------
# Sizes in px on the 1080x1920 frame. A film uses at most two sizes at once (lead + emphasis); hero is for one short phrase.
TYPE = dict(label=24, cta_lead=50, lead=56, cta=66, emphasis=82, hero=112)
# Text-safe area for Reels (Instagram UI: top bar, right action rail, caption block at the bottom).
TEXT_SAFE = dict(top=280, bottom=1240, left=100, right=980)   # centred lines are at most 820 px wide
TEXT_MAX_W = 820
def fit(s, size, face="SemiBold", max_w=TEXT_MAX_W):
    """largest size <= size at which s fits max_w (so long lines shrink instead of crowding the margins)."""
    f = skia.Font(TF[face], size)
    w = f.measureText(s)
    return size if w <= max_w else max(20, int(size * max_w / w))
def text_line(cv, s, x, y, size, col, a=1.0, face="SemiBold", align="center", track=0.0, shadow=0.0):
    f = skia.Font(TF[face], size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kSubpixelAntiAlias)
    w = f.measureText(s) + track * max(0, len(s) - 1)
    x0 = x - w / 2 if align == "center" else (x - w if align == "right" else x)
    if shadow > 0:
        sp = skia.Paint(AntiAlias=True, Color=C((10, 6, 4), a * shadow), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * 0.12))
        cv.drawString(s, x0, y + size * 0.04, f, sp) if track == 0 else None
    p = skia.Paint(AntiAlias=True, Color=C(col, a))
    if track == 0: cv.drawString(s, x0, y, f, p)
    else:
        xx = x0
        for ch in s: cv.drawString(ch, xx, y, f, p); xx += f.measureText(ch) + track
    return w
def text_reveal(cv, s, x, y, size, col, t, face="SemiBold", per=0.035, rise=14, shadow=0.6):
    """word-by-word reveal: each word rises and fades in (meaningful typographic animation, stays readable)."""
    f = skia.Font(TF[face], size); words = s.split(" "); sp = f.measureText(" ")
    widths = [f.measureText(w_) for w_ in words]; total = sum(widths) + sp * (len(words) - 1); xx = x - total / 2
    for i, (w_, ww) in enumerate(zip(words, widths)):
        k = eo((t - i * per * len(words) ** 0.5 * 2) / 0.45)
        if k > 0: text_line(cv, w_, xx, y + rise * (1 - k), size, col, k, face, align="left", shadow=shadow)
        xx += ww + sp

# ---------------------------------------------------------------- objects
def wood_table(seed=3, base=(58, 37, 29), light=(0.55, 0.56)):
    """static top-down tabletop: planks, grain, soft lamplight pool. returns uint8 RGB."""
    s = surface(); cv = s.getCanvas(); rng = np.random.default_rng(seed)
    cv.drawPaint(skia.Paint(Shader=linear((0, 0), (W, H), [(*[min(255, c + 6) for c in base], 1), (*base, 1), (*[max(0, c - 14) for c in base], 1)])))
    for k in range(5):                                             # plank seams
        x = 70 + k * 236 + rng.uniform(-10, 10); stroke(cv, path([(x, -10), (x + 6, H + 10)], False, False), (26, 16, 12), 3, 0.55)
    for i in range(170):                                            # grain: long wavy strokes
        x0 = rng.uniform(-40, W + 40); amp = rng.uniform(4, 22); ph = rng.uniform(0, 6.28); fr = rng.uniform(0.002, 0.006)
        ys = np.linspace(-20, H + 20, 60); xs = x0 + amp * np.sin(ys * fr + ph) + 6 * np.sin(ys * fr * 3.1 + ph * 2)
        stroke(cv, path(np.c_[xs, ys], False), (30, 18, 13) if i % 3 else (96, 64, 46), rng.uniform(0.8, 2.4), rng.uniform(0.08, 0.22))
    for i in range(7):                                              # a few knots
        cx, cy = rng.uniform(80, W - 80), rng.uniform(200, H - 200)
        for r in range(4): stroke(cv, ellipse(cx, cy, 8 + r * 7, 22 + r * 14), (30, 18, 13), 1.4, 0.18)
    lx, ly = light
    cv.drawPaint(skia.Paint(Shader=radial(W * lx, H * ly, H * 0.62, [(255, 214, 160, 0.20), (255, 200, 140, 0.07), (0, 0, 0, 0.0)], [0, 0.45, 1.0])))
    return to_rgb(s)

def soft_shadow(cv, p, dx=26, dy=34, a=0.5, blur=26):
    m = skia.Matrix.Translate(dx, dy); q = skia.Path(p); q.transform(m); fill(cv, q, (12, 7, 5), a, blur)

def cup_top(cv, cx, cy, r=150, glaze=(236, 226, 210), glaze_in=(222, 208, 190), drink="latte", handle_ang=0.0, saucer=True, foam_swirl=0.0, light=(-0.45, -0.6)):
    """top-down cup on a saucer. drink: latte | black. Returns geometry for the foam (centre, radius)."""
    lx, ly = light
    if saucer:
        S = circle(cx, cy, r * 1.55); soft_shadow(cv, S, 22, 30, 0.45, 24)
        fill(cv, S, (238, 230, 218), shader=radial(cx + lx * r * 0.6, cy + ly * r * 0.6, r * 1.9, [(250, 244, 234, 1), (232, 222, 208, 1), (206, 192, 174, 1)], [0, 0.6, 1]))
        stroke(cv, circle(cx, cy, r * 1.08), (196, 182, 164), 3, 0.5); fill(cv, circle(cx, cy, r * 1.08), (190, 176, 158), 0.18, 10)
        stroke(cv, circle(cx, cy, r * 1.5), (255, 250, 242), 2.5, 0.55)
    # handle
    hx, hy = cx + math.cos(handle_ang) * r * 1.02, cy + math.sin(handle_ang) * r * 1.02
    cv.save(); cv.translate(hx, hy); cv.rotate(math.degrees(handle_ang))
    Hp = rrect(-r * 0.05, -r * 0.16, r * 0.42, r * 0.32, r * 0.16); fill(cv, Hp, (12, 7, 5), 0.35, 10)
    fill(cv, Hp, glaze); fill(cv, rrect(r * 0.08, -r * 0.07, r * 0.22, r * 0.14, r * 0.07), (*[max(0, c - 40) for c in glaze],), 0.55)
    cv.restore()
    O = circle(cx, cy, r); soft_shadow(cv, O, 14, 18, 0.45, 14)
    fill(cv, O, glaze, shader=radial(cx + lx * r * 0.5, cy + ly * r * 0.5, r * 1.25, [(*[min(255, c + 16) for c in glaze], 1), (*glaze, 1), (*[max(0, c - 34) for c in glaze], 1)], [0, 0.55, 1]))
    fill(cv, circle(cx, cy, r * 0.9), glaze_in, shader=radial(cx - lx * r * 0.3, cy - ly * r * 0.3, r * 0.95, [(*[max(0, c - 40) for c in glaze_in], 1), (*glaze_in, 1)], [0.3, 1]))
    rf = r * 0.8
    if drink == "latte":
        fill(cv, circle(cx, cy, rf), (0, 0, 0), shader=radial(cx, cy, rf, [(236, 214, 182, 1), (214, 176, 132, 1), (150, 96, 60, 1), (112, 68, 40, 1)], [0, 0.55, 0.9, 1.0]))
        for k in range(3):                                          # microfoam rings, slowly turning
            a0 = foam_swirl + k * 2.1; pts = [(cx + math.cos(a0 + u * 5.5) * rf * (0.32 + 0.14 * k + 0.04 * math.sin(u * 9)), cy + math.sin(a0 + u * 5.5) * rf * (0.32 + 0.14 * k + 0.04 * math.sin(u * 9))) for u in np.linspace(0, 1, 40)]
            stroke(cv, path(pts, False), (246, 230, 204), 3.0, 0.22)
    else:
        fill(cv, circle(cx, cy, rf), (0, 0, 0), shader=radial(cx, cy, rf, [(52, 30, 20, 1), (30, 16, 10, 1)], [0.2, 1]))
        fill(cv, ellipse(cx + lx * rf * 0.42, cy + ly * rf * 0.42, rf * 0.34, rf * 0.12), (255, 236, 210), 0.22, 8)
    stroke(cv, circle(cx, cy, r * 0.97), (255, 252, 246), 3, 0.5)
    return (cx, cy, rf)

def star_points(cx, cy, R, rot=-math.pi / 2, inner=0.46):
    pts = []
    for i in range(10):
        a = rot + i * math.pi / 5; rr = R if i % 2 == 0 else R * inner; pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return np.array(pts)

def in_poly(x, y, poly):
    return cv2.pointPolygonTest(np.asarray(poly, np.float32), (float(x), float(y)), False) >= 0

def dust_star(cx, cy, R, n=520, seed=4):
    """cinnamon dust particles inside a star stencil (positions relative to the centre) + their size/colour."""
    rng = np.random.default_rng(seed); pts = []; poly = star_points(0, 0, R)
    while len(pts) < n:
        x, y = rng.uniform(-R, R, 2)
        d = cv2.pointPolygonTest(poly.astype(np.float32), (float(x), float(y)), True)
        if d > -2 and rng.random() < (0.35 + 0.65 * cl((d + 2) / 8)): pts.append((x, y, rng.uniform(1.2, 3.2), rng.uniform(0.6, 1.0)))
    return np.array(pts)

def knit_sleeve(cv, pts_axis, widths, col, cuff_col=None, rib=True):
    """a sleeve as a tapered limb along an axis polyline, with rib lines (knit) and a cuff band at the end."""
    P = np.asarray(pts_axis, float); n = len(P); left, right = [], []
    for i in range(n):
        d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; nn = np.array([-d[1], d[0]]); w = widths[i] / 2
        left.append(P[i] + nn * w); right.append(P[i] - nn * w)
    poly = np.vstack([left, right[::-1]]); pth = path(poly, True)
    soft_shadow(cv, pth, 18, 24, 0.45, 20); fill(cv, pth, col)
    fill(cv, pth, (0, 0, 0), shader=linear(tuple(left[n // 2]), tuple(right[n // 2]), [(255, 240, 220, 0.10), (0, 0, 0, 0.0), (0, 0, 0, 0.28)]))
    if rib:
        for k in range(1, 9):
            f = k / 9; a = [lerp(l, r_, f) for l, r_ in zip(left, right)]
            stroke(cv, path(a, False), tuple(max(0, c - 22) for c in col), 2.2, 0.35)
    if cuff_col is not None:
        e = P[-1]; d = P[-1] - P[-2]; d /= np.linalg.norm(d); nn = np.array([-d[1], d[0]]); w = widths[-1] / 2 + 2
        band = [e - d * 46 + nn * w, e + nn * w, e - nn * w, e - d * 46 - nn * w]; fill(cv, path(band, True, False), cuff_col)
        for k in range(10): f = (k + 0.5) / 10; q0 = lerp(band[0], band[3], f); q1 = lerp(band[1], band[2], f); stroke(cv, path([q0, q1], False, False), tuple(max(0, c - 26) for c in cuff_col), 2, 0.5)
    return poly

def hand_top(cv, wrist, ang, s=1.0, skin=(212, 158, 124), spread=0.0, curl=0.0, side=1, wrap=None):
    """back of a hand seen from above. wrist: point, ang: direction of the fingers (radians). curl shortens fingers (bending under).
    wrap: (cx, cy, R) to lay the fingers along a cup's circumference instead (a hand around a cup)."""
    ca, sa = math.cos(ang), math.sin(ang)
    def X(u, v): return (wrist[0] + (u * ca - v * sa) * s, wrist[1] + (u * sa + v * ca) * s)
    palm = [X(0, -34 * side), X(30, -44 * side), X(78, -42 * side), X(96, -20 * side), X(98, 14 * side), X(84, 40 * side), X(40, 44 * side), X(4, 34 * side)]
    P = path(palm); soft_shadow(cv, P, 12, 16, 0.4, 12); fill(cv, P, skin)
    fill(cv, P, (0, 0, 0), shader=linear(X(0, -40 * side), X(0, 44 * side), [(255, 236, 214, 0.16), (0, 0, 0, 0.0), (90, 40, 30, 0.18)]))
    lens = (62, 70, 66, 52); offs = (-30, -10, 10, 29)
    for i, (ln, o) in enumerate(zip(lens, offs)):
        ln = ln * (1 - 0.55 * curl); a2 = (o / 60) * spread
        base = X(92, o * side)
        if wrap is not None:                                           # fingers follow the cup's edge
            cx, cy, R = wrap; ang0 = math.atan2(base[1] - cy, base[0] - cx); arc = (ln * s) / R
            us = np.linspace(0, 1, 8); pts = [(cx + math.cos(ang0 - side * arc * u) * (R + 2), cy + math.sin(ang0 - side * arc * u) * (R + 2)) for u in us]
            pts = [base] + pts[1:]
        else:
            d = (ca * math.cos(a2) - sa * math.sin(a2) * side, sa * math.cos(a2) + ca * math.sin(a2) * side)
            pts = [(base[0] + d[0] * ln * s * u, base[1] + d[1] * ln * s * u) for u in np.linspace(0, 1, 6)]
        wdt = (17, 18, 17, 14)[i] * s
        stroke(cv, path(pts, False), (12, 7, 5), wdt, 0.25, 6)
        stroke(cv, path(pts, False), skin, wdt); stroke(cv, path(pts, False), (255, 236, 214), wdt * 0.35, 0.18)
        tip = np.array(pts[-1]); prev = np.array(pts[-2]); dd = (tip - prev) / (np.linalg.norm(tip - prev) + 1e-6)
        nail = [tip - dd * 12 * s + np.array([-dd[1], dd[0]]) * 5 * s, tip - dd * 2 * s, tip - dd * 12 * s - np.array([-dd[1], dd[0]]) * 5 * s]
        fill(cv, path(nail), (236, 196, 176), 0.85)
        k1 = np.array(pts[2]); stroke(cv, path([k1 + np.array([-dd[1], dd[0]]) * 5 * s, k1 - np.array([-dd[1], dd[0]]) * 5 * s], False, False), (170, 112, 88), 1.6 * s, 0.5)
    th = [X(30, 40 * side), X(58, 64 * side), X(80, 72 * side)]
    stroke(cv, path(th, False), (12, 7, 5), 19 * s, 0.25, 6); stroke(cv, path(th, False), skin, 19 * s); stroke(cv, path(th, False), (255, 236, 214), 6 * s, 0.15)
    for k in range(4): b = X(80, offs[k] * side); fill(cv, circle(*b, 5 * s), (240, 196, 168), 0.5)

# ---------------------------------------------------------------- one-line drawings (each a single continuous polyline)
def resample(P, n=700):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.linspace(0, d[-1], n); return np.c_[np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])]
def arc(cx, cy, r, a0, a1, n=30, ry=None): a = np.linspace(a0, a1, n); return np.c_[cx + r * np.cos(a), cy + (ry or r) * np.sin(a)]
def seg(a, b, n=8): return np.c_[np.linspace(a[0], b[0], n), np.linspace(a[1], b[1], n)]
def join(*parts):
    out = [np.asarray(parts[0], float)]
    for p in parts[1:]:
        p = np.asarray(p, float); out.append(seg(out[-1][-1], p[0], 6)); out.append(p)
    return np.vstack(out)
def drawing(name):
    """designed in a 600x600 box centred on (0, 0)."""
    if name == "rain":       # one umbrella, two heads leaning together beneath it, a puddle
        dome = arc(0, -40, 230, math.pi, 2 * math.pi, 50, 150)
        scallop = np.vstack([arc(-230 + 57.5 * (2 * k + 1), -40, 57.5, 0, math.pi, 12, 22)[::-1] for k in range(4)][::-1])
        shaft = seg((0, -190), (0, 150), 20); hook = arc(-24, 150, 24, 0, math.pi, 14)
        head1 = arc(-62, 20, 30, -math.pi / 2, 1.5 * math.pi, 26); body1 = np.array([(-62, 50), (-112, 150), (-22, 150), (-50, 52)])
        head2 = arc(40, 30, 28, -math.pi / 2, 1.5 * math.pi, 26); body2 = np.array([(40, 58), (0, 150), (88, 150), (52, 60)])
        puddle = arc(0, 200, 190, 0, 2 * math.pi, 40, 20)
        return join(dome, scallop, shaft, hook, head1, body1, head2, body2, puddle)
    if name == "napkin":     # a folded napkin note with a little heart, beside a sugar cube crossed out
        nap = np.array([(-200, -150), (170, -190), (210, 160), (-170, 200), (-200, -150)])
        fold = seg((-185, 25), (190, -15), 12)
        wav = np.c_[np.linspace(-130, 110, 60), -80 + 10 * np.sin(np.linspace(0, 14, 60))]
        wav2 = np.c_[np.linspace(-130, 40, 40), -20 + 10 * np.sin(np.linspace(0, 10, 40))]
        t = np.linspace(0, 2 * math.pi, 50); heart = np.c_[60 + 34 * np.sin(t) ** 3, 95 - (27 * np.cos(t) - 11 * np.cos(2 * t) - 5 * np.cos(3 * t) - 2 * np.cos(4 * t)) * 1.2]
        cube = np.array([(-120, 70), (-60, 70), (-60, 130), (-120, 130), (-120, 70)]); cross = np.vstack([seg((-135, 55), (-45, 145)), seg((-45, 55), (-135, 145))])
        return join(nap, fold, cube, cross, heart)
    if name == "books":      # a shelf of spines; one book pulled out and tilted toward us, a ribbon bookmark
        shelf = seg((-260, 170), (260, 170), 20); spines = []
        x = -240
        for k, (w_, h_) in enumerate(((44, 260), (36, 230), (52, 280), (40, 240), (60, 0), (38, 250), (48, 270))):
            if h_ == 0: x += w_; continue
            spines.append(np.array([(x, 170), (x, 170 - h_), (x + w_, 170 - h_), (x + w_, 170)])); x += w_ + 6
        tilt = np.array([(10, 172), (-40, -60), (14, -82), (70, 150)])
        ribbon = np.c_[np.linspace(0, 20, 14), np.linspace(-70, 40, 14) + 8 * np.sin(np.linspace(0, 6, 14))]
        return join(shelf, *spines, tilt, ribbon)
    if name == "cups":       # the first table: two cups, their steam rising and meeting as a heart
        tbl = seg((-260, 200), (260, 200), 20)
        b1 = np.array([(-190, 70), (-172, 200), (-58, 200), (-40, 70)]); c1 = arc(-115, 70, 75, 0, 2 * math.pi, 40, 20)
        b2 = np.array([(40, 70), (58, 200), (172, 200), (190, 70)]); c2 = arc(115, 70, 75, 0, 2 * math.pi, 40, 20)
        u = np.linspace(0, 1, 50)
        s1 = np.c_[-115 + 115 * u + 22 * np.sin(u * 9), 40 - 200 * u]                         # left steam rises toward the middle
        t_ = np.linspace(0, 2 * math.pi, 70); heart = np.c_[0 + 70 * np.sin(t_) ** 3, -215 - (58 * np.cos(t_) - 23 * np.cos(2 * t_) - 10 * np.cos(3 * t_) - 4 * np.cos(4 * t_))]
        s2 = np.c_[115 - 115 * u + 22 * np.sin(u * 9 + 2), 40 - 200 * u][::-1]
        return join(tbl, b1, c1, s1, heart, s2, c2, b2)
    if name == "star":
        return join(star_points(0, 0, 200), star_points(0, 0, 200)[:1])
    if name == "spiral":
        a = np.linspace(0, 6 * math.pi, 200); r = np.linspace(4, 190, 200); return np.c_[r * np.cos(a), r * np.sin(a) * 0.9]
    raise KeyError(name)

def _stroke_path(pts, w):
    p = path(pts, False); pt = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    out = skia.Path(); pt.getFillPath(p, out); return out
def hand(cv, wrist, ang, s=1.0, side=1, skin=(212, 158, 124), fan=0.06, bend=0.0, wrap=None, shadow=True, nails=True):
    """editorial hand, back view from above: one merged silhouette, fingers together and softly curved.
    ang: direction the fingers point. side +1 left hand / -1 right hand (thumb on the other side). bend: fingertips curling under (0..1).
    wrap=(cx, cy, R): the four fingers lie along a cup's rim (a hand around a cup)."""
    ca, sa = math.cos(ang), math.sin(ang)
    def X(u, v): return np.array([wrist[0] + (u * ca - v * sa * side) * s, wrist[1] + (u * sa + v * ca * side) * s])
    palm = np.array([X(-10, -30), X(40, -37), X(94, -35), X(102, -12), X(102, 14), X(92, 33), X(44, 37), X(-10, 28)])
    shape = path(palm)
    specs = [(-24, 80, 16.5), (-7, 90, 17.5), (9, 84, 16.5), (24, 66, 14.0)]       # offset across, length, width
    centre_lines = []
    for i, (o, ln, wd) in enumerate(specs):
        ln = ln * (1 - 0.38 * bend)
        if wrap is not None:
            cx, cy, R = wrap; b0 = X(92, o); a0 = math.atan2(b0[1] - cy, b0[0] - cx)
            rr = np.linalg.norm(b0 - np.array([cx, cy])); arc_ = ln * s / max(R, 1)
            us = np.linspace(0, 1, 10); dirn = -side
            pts = [b0 + (np.array([cx + math.cos(a0 + dirn * arc_ * u) * (R + wd * s * 0.45), cy + math.sin(a0 + dirn * arc_ * u) * (R + wd * s * 0.45)]) - b0) * min(1, u * 3) for u in us]
        else:
            fa = o / 60 * fan
            pts = [X(94 + ln * u * math.cos(fa), o * (1 - 0.12 * u) + ln * u * math.sin(fa) + 4 * math.sin(math.pi * u) * (o / 24)) for u in np.linspace(0, 1, 8)]
        centre_lines.append((np.array(pts), wd))
        shape = skia.Op(shape, _stroke_path(pts, wd * s), skia.PathOp.kUnion_PathOp)
    th = [X(20, 28), X(48, 44), X(74, 50), X(96, 49)]
    shape = skia.Op(shape, _stroke_path(th, 18 * s), skia.PathOp.kUnion_PathOp)
    if shadow: soft_shadow(cv, shape, 12, 18, 0.42, 12)
    fill(cv, shape, skin)
    fill(cv, shape, (0, 0, 0), shader=linear(tuple(X(40, -46)), tuple(X(40, 46)), [(255, 238, 220, 0.18), (0, 0, 0, 0.0), (96, 44, 32, 0.20)]))
    fill(cv, shape, (0, 0, 0), shader=linear(tuple(X(0, 0)), tuple(X(170, 0)), [(96, 44, 32, 0.10), (0, 0, 0, 0.0), (255, 232, 214, 0.10)]))
    dark = tuple(max(0, c - 58) for c in skin)
    cv.save(); cv.clipPath(shape, doAntiAlias=True)
    for i in range(3):                                            # the soft creases between fingers
        a, wa = centre_lines[i]; b, wb = centre_lines[i + 1]; m = (a + b) / 2
        stroke(cv, path(m[1:-1], False), dark, 1.6 * s, 0.45)
    for (pts, wd) in centre_lines:                                  # knuckle highlights and creases
        k = pts[min(2, len(pts) - 1)]; d = pts[-1] - pts[0]; d = d / (np.linalg.norm(d) + 1e-6); nn = np.array([-d[1], d[0]])
        fill(cv, ellipse(*pts[0], 9 * s, 7 * s), (255, 236, 220), 0.18, 4 * s)
        stroke(cv, path([k + nn * wd * 0.3 * s, k - nn * wd * 0.3 * s], False, False), dark, 1.2 * s, 0.35)
        if nails:
            tip = pts[-1] - d * 9 * s
            nl = [tip + nn * wd * 0.28 * s - d * 6 * s, tip + nn * wd * 0.22 * s + d * 5 * s, tip - nn * wd * 0.22 * s + d * 5 * s, tip - nn * wd * 0.28 * s - d * 6 * s]
            fill(cv, path(nl), (240, 206, 188), 0.75)
    fill(cv, ellipse(*X(30, 0), 34 * s, 26 * s), (255, 238, 222), 0.10, 10 * s)     # tendon light on the back of the hand
    cv.restore()
    return shape
