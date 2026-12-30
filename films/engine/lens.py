"""LENS: a flat-cartoon, neon-on-graphite engine (1920x1080) for first-person dating laws, in The Dating Lens identity.

The narrator is the only figure in colour: burgundy with a gold rim, as in the profile picture. Everybody and everything
else is graphite and ivory. Gold marks the key words, numbers and labels. Drawn with skia; glow, vignette, grain and whip
blur are added in numpy. A film builds a list of Scene objects and a Movie; see films/TDL-F032, the first film of this standard (founder, 2026-12-30).
"""
import json, math, os
import numpy as np, cv2, skia
cv2.setNumThreads(1)                                                  # render.py runs one process per core

W, H, FPS = 1920, 1080, 30
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
_tf = {k: skia.Typeface.MakeFromFile(os.path.join(FD, f)) for k, f in dict(
    black="NunitoSans-Black.ttf", bold="NunitoSans-Bold.ttf", it="CrimsonText-Italic.ttf").items()}

BG0, BG1, BG2 = "#09070A", "#131014", "#1E1A20"                       # graphite, a breath of wine in it
G1, G2, G3, G4, G5 = "#2A252D", "#3E3842", "#5C5562", "#8A8290", "#BDB5C0"
IVORY, GOLD, GOLDHI, WINE, WINED = "#F8F1E6", "#F2B94B", "#FFD98A", "#9C1F38", "#4A0F1D"
SKIN = "#0F0C11"

# ------------------------------------------------------------------ maths
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, k): return a + (b - a) * k
def u(t, t0, d): return cl((t - t0) / d)
def io(x): x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ei(x): x = cl(x); return x ** 3
def back(x, s=1.9): x = cl(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def pop(t, t0, d=.32): return 0.0 if t <= t0 else back((t - t0) / d)
def key(t, ks, e=io):
    """ks = [(time, value or tuple), ...]"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t < b:
            k = e((t - a) / (b - a))
            return tuple(lerp(p, q, k) for p, q in zip(va, vb)) if isinstance(va, tuple) else lerp(va, vb, k)
    return ks[-1][1]
def osc(t, hz, ph=0.0): return math.sin(2 * math.pi * hz * t + ph)
def rnd(*k): return np.random.default_rng(abs(hash(k)) % (2 ** 32)) if all(isinstance(i, (int, float)) for i in k) else np.random.default_rng(7)

# ------------------------------------------------------------------ paint
def col(h, a=1.0):
    h = h.lstrip("#"); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(cl(a) * 255))
def mix(a, b, k):
    a, b = a.lstrip("#"), b.lstrip("#")
    return "#" + "".join("%02X" % int(round(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), cl(k)))) for i in (0, 2, 4))
def F(c, a=1.0, blur=0):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def S(c, w=4, a=1.0, blur=0, dash=None):
    p = skia.Paint(AntiAlias=True, Color=col(c, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    return p
def grad(p0, p1, c0, c1, a0=1.0, a1=1.0):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [col(c0, a0), col(c1, a1)]))
def radial(x, y, r, c, a0=1.0, a1=0.0, c1=None):
    return skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), r, [col(c, a0), col(c1 or c, a1)]))
def path(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p
def rr(c, x, y, w, h, r, p): c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, p)
def line(c, x0, y0, x1, y1, p): c.drawLine(x0, y0, x1, y1, p)
class at:
    """with at(canvas, x, y, scale, rot, alpha): draw around the origin"""
    def __init__(s, c, x=0, y=0, sc=1.0, rot=0.0, a=1.0, sx=None): s.c, s.v = c, (x, y, sc, rot, a, sx)
    def __enter__(s):
        x, y, sc, rot, a, sx = s.v; c = s.c
        if a < 1: c.saveLayerAlpha(None, int(cl(a) * 255))
        else: c.save()
        c.translate(x, y)
        if rot: c.rotate(rot)
        c.scale(sc if sx is None else sx, sc)
        return c
    def __exit__(s, *e): s.c.restore()

_fo = {}
def font(kind, size):
    k = (kind, round(size, 1))
    if k not in _fo: f = skia.Font(_tf[kind], size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); _fo[k] = f
    return _fo[k]
def tw(s, size, kind="black", track=0): return font(kind, size).measureText(s) + track * max(0, len(s) - 1)
def text(c, s, x, y, size, color=IVORY, kind="black", align="c", a=1.0, track=0, paint=None):
    f = font(kind, size); w = tw(s, size, kind, track); x = x - w / 2 if align == "c" else x - w if align == "r" else x
    p = paint or F(color, a)
    if not track: c.drawString(s, x, y, f, p); return w
    for ch in s: c.drawString(ch, x, y, f, p); x += f.measureText(ch) + track
    return w

# ------------------------------------------------------------------ interface pieces (labels, bubbles, counters, phone)
def pill(c, s, x, y, t, t0, size=38, hot=False, out=None, rot=-1.5):
    k = pop(t, t0) * (1 - ei(u(t, out, .2)) if out else 1)
    if k <= .01: return
    w = tw(s, size) + size * 1.3; h = size * 1.75
    with at(c, x, y, k, rot):
        if hot:
            rr(c, -w / 2, -h / 2, w, h, h * .28, F(WINE)); rr(c, -w / 2, -h / 2, w, h, h * .28, S(GOLD, 4))
        else:
            rr(c, -w / 2, -h / 2, w, h, h * .28, F(BG0)); rr(c, -w / 2, -h / 2, w, h, h * .28, S(IVORY, 4))
        text(c, s, 0, size * .36, size)
        sh = u(t, t0 + .25, .45)
        if 0 < sh < 1: c.save(); q = skia.Path(); q.addRoundRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), h * .28, h * .28); c.clipPath(q, doAntiAlias=True); xx_ = lerp(-w, w, sh); c.drawPath(path([(xx_, -h), (xx_ + h * .7, -h), (xx_ + h * .1, h), (xx_ - h * .6, h)]), F("#FFFFFF", .35)); c.restore()

def bubble(c, s, x, y, t, t0, size=36, hot=False, cps=26, out=None, tail=0, w=None, typed=True):
    """speech bubble whose tail tip sits at (x, y); the text types itself"""
    k = pop(t, t0) * (1 - ei(u(t, out, .18)) if out else 1)
    if k <= .01: return
    lines = s.split("\n"); w = (w or max(tw(l, size, "bold") for l in lines)) + size * 1.5; h = size * 1.28 * len(lines) + size * .95
    n = int((t - t0 - .12) * cps) if typed else 999
    with at(c, x, y, k, -1):
        bx = -w / 2 + tail; by = -h - size * .75
        p = skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(bx, by, w, h), size * .55, size * .55)
        m = cl(0, bx + size * 1.1, bx + w - size * 1.1); q = path([(m - size * .38, by + h - 3), (m + size * .38, by + h - 3), (lerp(m, 0, .45), by + h + size * .62)]); p = skia.Op(p, q, skia.kUnion_PathOp)
        c.drawPath(p, F(BG0)); c.drawPath(p, S(GOLD if hot else IVORY, 4.5))
        for i, l in enumerate(lines):
            text(c, l[:max(0, n)], bx + size * .75, by + size * (1.33 + 1.28 * i), size, kind="bold", align="l"); n -= len(l)

def counter(c, label, val, x, y, t, t0, size=104, hot=True, lsize=30, out=None, bump=None):
    k = eo(u(t, t0, .3)) * (1 - u(t, out, .2) if out else 1)
    if k <= 0: return
    b = 1 + .16 * (1 - u(t, bump, .22)) if bump and t > bump else 1
    with at(c, x, y + (1 - k) * 24, 1, -1.5, k):
        text(c, label, 0, 0, lsize, G5, "bold", track=4)
        with at(c, 0, size * .55, b): text(c, val, 0, size * .42, size, GOLD if hot else IVORY)

def cross(c, x, y, r, t, t0, w=22):
    a, b = eo(u(t, t0, .13)), eo(u(t, t0 + .11, .13))
    if a > 0: line(c, x - r, y - r * .8, x - r + 2 * r * a, y - r * .8 + 1.6 * r * a, S(WINE, w + 9)); line(c, x - r, y - r * .8, x - r + 2 * r * a, y - r * .8 + 1.6 * r * a, S(GOLD, w * .55))
    if b > 0: line(c, x + r, y - r * .8, x + r - 2 * r * b, y - r * .8 + 1.6 * r * b, S(WINE, w + 9)); line(c, x + r, y - r * .8, x + r - 2 * r * b, y - r * .8 + 1.6 * r * b, S(GOLD, w * .55))

def burst(c, x, y, t, t0, n=14, r=170, d=.6, color=GOLD, seed=0):
    """a crack of small streaks and dots"""
    k = (t - t0) / d
    if not 0 < k < 1: return
    g = np.random.default_rng(seed)
    for i in range(n):
        a = 2 * math.pi * (i + g.random() * .7) / n; q = r * (.6 + .7 * g.random()); r0, r1 = q * eo(k) * .55, q * eo(k); al = 1 - k ** 2
        if i % 2: line(c, x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a), S(color, 6 * (1 - k) + 1, al))
        else: c.drawCircle(x + r1 * math.cos(a), y + r1 * math.sin(a) + 90 * k * k, 7 * (1 - k * .6), F(IVORY if i % 4 else color, al))
def ring(c, x, y, t, t0, r=200, d=.5, color=IVORY):
    k = (t - t0) / d
    if 0 < k < 1: c.drawCircle(x, y, r * eo(k), S(color, 9 * (1 - k) + 1, 1 - k))

def heart(s=1.0):
    p = skia.Path(); p.moveTo(0, 34 * s); p.cubicTo(-62 * s, -8 * s, -34 * s, -50 * s, 0, -20 * s); p.cubicTo(34 * s, -50 * s, 62 * s, -8 * s, 0, 34 * s); p.close(); return p

def phone(c, x, y, w, h, lit=1.0):
    rr(c, x - w / 2, y - h / 2, w, h, w * .13, F("#0B090D")); rr(c, x - w / 2, y - h / 2, w, h, w * .13, S(IVORY, 8))
    rr(c, x - w * .13, y - h / 2 + 20, w * .26, 20, 10, F(G2))

def chat(c, s, x, y, t, t0, side="l", hot=False, size=36, typed=False):
    """a message inside a phone; x is the edge it hangs from"""
    k = pop(t, t0, .28)
    if k <= .01: return
    w = tw(s, size, "bold") + size * 1.3; h = size * 1.85
    with at(c, x, y, k):
        x0 = 0 if side == "l" else -w
        rr(c, x0, -h / 2, w, h, size * .5, F(WINE if hot else IVORY if side == "r" else G2))
        if hot: rr(c, x0, -h / 2, w, h, size * .5, S(GOLD, 4))
        n = int((t - t0) * 30) if typed else 999
        text(c, s[:n], x0 + size * .65, size * .34, size, "#15111A" if side == "r" and not hot else IVORY, "bold", "l")

def lens(c, x, y, r, rot=45, glass=.10, a=1.0):
    """the magnifying glass of the profile picture"""
    with at(c, x, y, 1, rot - 45, a):
        k = math.sqrt(.5); line(c, r * k, r * k, r * k + r * .75, r * k + r * .75, S("#8A5B17", r * .22)); line(c, r * k, r * k, r * k + r * .75, r * k + r * .75, S(GOLD, r * .12))
        if glass: c.drawCircle(0, 0, r, F(IVORY, glass))
        c.drawCircle(0, 0, r, S(GOLD, r * .11)); c.drawArc(skia.Rect.MakeLTRB(-r * .78, -r * .78, r * .78, r * .78), 195, 50, False, S(IVORY, r * .05, .9))

VOICE = None                                                          # loudness of the narration, 0..1 at 100 Hz (load_voice)
def load_voice(p):
    global VOICE
    import wave
    if not os.path.exists(p): return
    with wave.open(p) as f: sr = f.getframerate(); x = np.frombuffer(f.readframes(-1), np.int16).astype(np.float32) / 32768
    n = sr // 100; e = np.sqrt(np.add.reduceat(x[:len(x) // n * n] ** 2, np.arange(0, len(x) // n * n, n)) / n); VOICE = np.clip(np.convolve(e, np.ones(4) / 4, "same") / np.percentile(e, 92), 0, 1)
PUNCH = []                                                            # times of the key words: the camera leans in on each
def punch(t):
    k = 0.0
    for p in PUNCH:
        if 0 <= t - p < .5: k = max(k, min(1, (t - p) / .07) * (1 - (t - p) / .5) ** 2)
    return k

# ------------------------------------------------------------------ characters: 500 units tall, feet at y=0, head radius 50
def ik(ax, ay, bx, by, l1, l2, bend):
    dx, dy = bx - ax, by - ay; d = math.hypot(dx, dy) or 1e-6; m = (l1 + l2) * .999
    if d > m: bx, by = ax + dx * m / d, ay + dy * m / d; d = m; dx, dy = bx - ax, by - ay
    d = max(d, abs(l1 - l2) + 1); a = math.acos(cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)); th = math.atan2(dy, dx) + bend * a
    return (ax + l1 * math.cos(th), ay + l1 * math.sin(th)), (bx, by)

LOOKS = {   # hair, hair colour, outfit, outfit colour
    "him": ("swept", "#5E1424", "jacket", WINE), "her": ("wave", "#4A3F4C", "dress", IVORY),
    "f1": ("puff", "#17131A", "tee", G3), "f2": ("bun", "#A79FAC", "dress", G2), "f3": ("crop", "#8A8290", "tee", G4),
    "f4": ("pony", "#DDD5DD", "dress", G3), "f5": ("cap", "#5C5562", "tee", G5), "f6": ("curt", "#6B6371", "dress", G4), "kid": ("spike", "#A79FAC", "tee", G4)}
ARMS = {    # hand targets (left, right) from the shoulder line centre, and elbow bends
    "down": ((-84, 158), (84, 158), 1, -1), "hips": ((-46, 128), (46, 128), 1, -1), "up": ((-105, -125), (105, -125), -1, 1),
    "phone": ((-14, 62), (14, 62), 1, -1), "point": ((-84, 158), (150, 20), 1, 1), "shrug": ((-150, 40), (150, 40), -1, 1), "wave": ((-84, 158), (122, -100), 1, 1),
    "cheer": ((-46, 128), (100, -115), 1, 1), "fold": ((36, 78), (-36, 84), 1, -1), "head": ((-52, -70), (52, -70), -1, 1), "lens": ((-46, 128), (118, -30), 1, 1)}

def arms(a, b=None, k=0.0):
    A = ARMS[a] if isinstance(a, str) else a
    if b is None or k <= 0: return A
    B = ARMS[b] if isinstance(b, str) else b; k = io(k)
    return (tuple(lerp(p, q, k) for p, q in zip(A[0], B[0])), tuple(lerp(p, q, k) for p, q in zip(A[1], B[1])), lerp(A[2], B[2], k), lerp(A[3], B[3], k))

def face(c, t, eyes, mouth, brow, look, ink, talk, seed, tilt=0):
    lx, ly = look; bl = (t * .31 + seed * .37) % 1 < .035
    for sx in (-1, 1):
        x, y = sx * 19 + lx * 7, -2 + ly * 5
        if eyes == "happy": c.drawArc(skia.Rect.MakeLTRB(x - 11, y - 8, x + 11, y + 12), 200, 140, False, S(ink, 5))
        elif eyes == "closed" or bl: line(c, x - 10, y + 2, x + 10, y + 2, S(ink, 5))
        else:
            r = {"wide": 13.5, "open": 11, "smug": 11.5, "sad": 11.5, "flat": 11}[eyes]
            c.drawCircle(x, y, r, F(ink)); c.drawCircle(x + lx * 5, y + ly * 4 + (1 if eyes != "wide" else 0), r * (.38 if eyes == "wide" else .5), F("#120E14"))
            if eyes in ("smug", "flat"):
                c.save(); c.clipRect(skia.Rect.MakeLTRB(x - 16, y - 16, x + 16, y - 1)); c.drawCircle(x, y, r + 1.5, F(_lid)); c.restore(); line(c, x - r - 1, y - 1, x + r + 1, y - 1, S(ink, 4))
        by = y - 21
        if brow == "up": c.drawArc(skia.Rect.MakeLTRB(x - 11, by - 7, x + 11, by + 9), 205, 130, False, S(ink, 4))
        elif brow == "cocky": line(c, x - 10, by + (3 if sx < 0 else -3), x + 10, by + (4 if sx < 0 else -7), S(ink, 4.5))
        elif brow == "sad": line(c, x - 9, by + (4 if sx < 0 else -3), x + 9, by + (-3 if sx < 0 else 4), S(ink, 4.5))
        elif brow == "flat": line(c, x - 9, by + 2, x + 9, by + 2, S(ink, 4))
    mx, my = lx * 7, 25 + ly * 3
    if talk:
        o = float(VOICE[min(len(VOICE) - 1, int(t * 100 + 3))]) if VOICE is not None else abs(osc(t, 4.3, seed))
        if o > .12: ww = 13 - 5 * abs(osc(t, 1.7)); c.drawOval(skia.Rect.MakeLTRB(mx - ww, my - 3 - 7 * o, mx + ww, my + 3 + 13 * o), F(ink)); c.drawOval(skia.Rect.MakeLTRB(mx - ww * .55, my + 1 + 5 * o, mx + ww * .55, my + 3 + 11 * o), F("#B5404F", min(1, o * 1.6))); return
    if mouth == "smile": c.drawArc(skia.Rect.MakeLTRB(mx - 15, my - 15, mx + 15, my + 7), 25, 130, False, S(ink, 5))
    elif mouth == "grin":
        p = skia.Path(); p.moveTo(mx - 16, my - 6); p.lineTo(mx + 16, my - 6); p.cubicTo(mx + 14, my + 17, mx - 14, my + 17, mx - 16, my - 6); p.close(); c.drawPath(p, F(ink)); c.drawPath(p, S(ink, 3))
    elif mouth == "smirk": p = skia.Path(); p.moveTo(mx - 11, my + 2); p.quadTo(mx + 4, my + 7, mx + 15, my - 7); c.drawPath(p, S(ink, 5))
    elif mouth == "o": c.drawOval(skia.Rect.MakeLTRB(mx - 7, my - 8, mx + 7, my + 9), F(ink))
    elif mouth == "flat": line(c, mx - 11, my, mx + 11, my, S(ink, 5))
    elif mouth == "frown": c.drawArc(skia.Rect.MakeLTRB(mx - 13, my - 3, mx + 13, my + 16), 205, 130, False, S(ink, 5))
_lid = SKIN

def hair_back(c, kind, hc, ol, t, sway):
    if kind == "wave":
        p = skia.Path(); s = sway * 6
        p.moveTo(-54, -10); p.cubicTo(-66, 25, -50, 45, -66 + s, 78); p.cubicTo(-72 + s, 100, -44 + s, 112, -30 + s, 98); p.lineTo(30 + s, 98)
        p.cubicTo(44 + s, 112, 72 + s, 100, 66 + s, 78); p.cubicTo(50, 45, 66, 25, 54, -10); p.cubicTo(46, -72, -46, -72, -54, -10); p.close()
        c.drawPath(p, S(ol, 9)); c.drawPath(p, F(hc))
    elif kind == "puff":
        for k in range(11):
            a = math.pi * (.92 + 1.16 * k / 10); c.drawCircle(58 * math.cos(a), -8 + 58 * math.sin(a), 24, S(ol, 8))
        for k in range(11):
            a = math.pi * (.92 + 1.16 * k / 10); c.drawCircle(58 * math.cos(a), -8 + 58 * math.sin(a), 24, F(hc))
        c.drawCircle(0, -14, 60, F(hc))
    elif kind == "pony":
        p = skia.Path(); p.moveTo(30, -48); p.cubicTo(100, -70, 92 + sway * 8, 20, 74 + sway * 10, 70); p.cubicTo(62, 20, 56, -10, 30, -20); p.close(); c.drawPath(p, S(ol, 9)); c.drawPath(p, F(hc))
    elif kind == "curt": rr(c, -58, -56, 116, 122, 40, S(ol, 9)); rr(c, -58, -56, 116, 122, 40, F(hc))
    elif kind == "bun":
        for s in (-1, 1): c.drawCircle(s * 36, -50, 21, S(ol, 9)); c.drawCircle(s * 36, -50, 21, F(hc))

def hair_front(c, kind, hc, ol):
    c.save(); hp = skia.Path(); hp.addCircle(0, 0, 51)
    if kind in ("wave", "pony", "curt", "bun"):
        c.clipPath(hp, doAntiAlias=True); p = skia.Path(); p.moveTo(-60, 0)
        if kind == "curt": p.lineTo(-52, -16); p.lineTo(52, -16); p.lineTo(60, 0)
        else: p.cubicTo(-40, -4, -14, -20, -4, -36); p.cubicTo(12, -18, 38, -6, 60, 0)
        p.lineTo(60, -60); p.lineTo(-60, -60); p.close(); c.drawPath(p, F(hc)); c.restore(); return
    c.restore()
    p = skia.Path()
    if kind == "swept":      # the narrator's: volume brushed to one side
        p.moveTo(-51, -8); p.cubicTo(-62, -50, -30, -80, 10, -74); p.cubicTo(24, -86, 50, -70, 46, -56); p.cubicTo(60, -44, 56, -20, 50, -8); p.cubicTo(46, -24, 38, -32, 26, -34); p.cubicTo(0, -28, -30, -32, -40, -30); p.cubicTo(-46, -24, -48, -16, -51, -8)
    elif kind == "crop": p.moveTo(-51, -12); p.cubicTo(-50, -72, 50, -72, 51, -12); p.cubicTo(30, -32, 0, -34, -20, -28); p.cubicTo(-36, -26, -46, -20, -51, -12)
    elif kind == "spike":
        p.moveTo(-50, -14)
        for k in range(5): p.lineTo(-44 + k * 20, -76 + abs(k - 2) * 7); p.lineTo(-32 + k * 20, -44)
        p.lineTo(50, -14); p.cubicTo(30, -34, -30, -34, -50, -14)
    elif kind == "cap":
        p.addRoundRect(skia.Rect.MakeLTRB(-50, -66, 50, -22), 18, 18); p.addRoundRect(skia.Rect.MakeLTRB(-54, -32, 76, -20), 6, 6)
    elif kind == "puff": p.moveTo(-50, -10); p.cubicTo(-50, -72, 50, -72, 50, -10); p.cubicTo(30, -34, -30, -34, -50, -10)
    p.close(); c.drawPath(p, S(ol, 8)); c.drawPath(p, F(hc))

def fig(c, who, x, y, s=1.0, t=0.0, arm="down", arm2=None, k=0.0, eyes="happy", mouth="smile", brow=None, look=(0, 0), legs="stand", step=0.0, talk=False, flip=False,
        rot=0.0, headrot=0.0, dim=1.0, hold=None, seed=0, bob=1.0, a=1.0, outfit=None):
    """one figure; (x, y) = ground point between the feet (or the seat when legs == 'sit'). hold(c, side, hx, hy) draws props in the hands."""
    global _lid
    hk, hc, of, oc = LOOKS[who]; him = who == "him"; of = outfit or of
    ol = GOLD if him else mix(G3, IVORY, .25 + .75 * dim); limb = WINED if him else SKIN; ink = "#FFF4DE" if him else mix(G4, IVORY, dim); lw = 4.5
    oc = oc if him else mix(G1, oc, .35 + .65 * dim); hc = hc if him else mix(G1, hc, .35 + .65 * dim); br = osc(t, .42, seed * 1.7) * bob
    hy, sy = -212, -372 + br * 2.5                                # hip, shoulder
    A = arms(arm, arm2, k); lv = 1 if legs in ("stand", "sit") else .4; rot += lv * (1.5 * osc(t, .31, seed * 2.1) + 1.6 * look[0]); headrot += 4.5 * look[0] + 2.4 * osc(t, .47, seed * 1.3)
    if talk and VOICE is not None: hb = float(VOICE[min(len(VOICE) - 1, int(t * 100))]); headrot += 3.5 * hb * osc(t, .9); br -= 1.6 * hb
    def limbp(pts, w):
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        c.drawPath(p, S(ol, w + 2 * lw)); c.drawPath(p, S(limb, w))
    with at(c, x, y, s, rot, a, sx=-s if flip else None):
        if him: c.drawCircle(0, -250, 300, radial(0, -250, 300, "#C7793A", .17))
        with at(c, 0, sy - 76, 1, headrot): hair_back(c, hk, hc, ol, t, osc(t, .35, seed))
        # legs
        if legs == "sit":
            for q in (-1, 1): limbp([(q * 24, hy + 6), (q * 40, hy + 86), (q * 34, hy + 212)], 32)
        elif legs == "walk":
            for q in (-1, 1):
                ph = step + (0 if q < 0 else math.pi); fx = math.sin(ph) * 62; lift = max(0, math.cos(ph)) * 34; kn, ft = ik(q * 10, hy, fx, -8 - lift, 104, 104, -1); limbp([(q * 10, hy), kn, ft], 32)
        elif legs == "climb":
            for q in (-1, 1): kn, ft = ik(q * 20, hy, q * 62, -40 - 38 * math.sin(step + (0 if q < 0 else math.pi)), 104, 104, -q); limbp([(q * 20, hy), kn, ft], 32)
        elif legs == "kick":
            for q in (-1, 1): kn, ft = ik(q * 20, hy, q * 30 + 40 * math.sin(step + q), -30 - 40 * abs(math.sin(step * .8 + q)), 104, 104, -q); limbp([(q * 20, hy), kn, ft], 32)
        else:
            for q in (-1, 1): limbp([(q * 24, hy), (q * 25, -14)], 32)
        # torso
        p = skia.Path()
        if of == "dress":
            p.moveTo(-34, sy - 6); p.cubicTo(-46, sy + 10, -34, sy + 60, -33, sy + 82); hem = -150 if legs != "sit" else hy + 62; sw = osc(t, .4, seed) * 3
            p.cubicTo(-44, sy + 130, -66 + sw, hem - 40, -80 + sw, hem); p.quadTo(0, hem + 14, 80 + sw, hem); p.cubicTo(66 + sw, hem - 40, 44, sy + 130, 33, sy + 82); p.cubicTo(34, sy + 60, 46, sy + 10, 34, sy - 6)
        else:
            p.moveTo(-30, sy - 14); p.cubicTo(-58, sy - 12, -66, sy, -62, sy + 30); p.lineTo(-50, hy + 16); p.quadTo(0, hy + 24, 50, hy + 16); p.lineTo(62, sy + 30); p.cubicTo(66, sy, 58, sy - 12, 30, sy - 14)
        p.close(); c.drawPath(p, S(ol, 2 * lw))
        c.drawPath(p, grad((0, sy), (0, hy + 40), mix(oc, "#FFFFFF", .05) if not him else "#A3213C", mix(oc, "#000000", .28) if not him else "#5A1222"))
        if of == "jacket":                                        # lapels and an open collar
            c.drawPath(path([(-24, sy - 13), (0, sy + 66), (24, sy - 13)]), F("#2A0A12")); c.drawPath(path([(-24, sy - 13), (0, sy + 66), (24, sy - 13)], False), S(GOLD, 3, .75)); line(c, 0, sy + 66, 0, hy + 16, S(GOLD, 3, .45))
        rr(c, -14, sy - 40, 28, 40, 10, F(limb))
        # head
        with at(c, 0, sy - 76, 1, headrot):
            c.drawCircle(0, 0, 50, S(ol, 2 * lw)); hcol = "#6A1526" if him else SKIN; c.drawCircle(0, 0, 50, F(hcol)); _lid = hcol
            hair_front(c, hk, hc, ol); c.drawArc(skia.Rect.MakeLTRB(-40, -58 if hk != "swept" else -66, 34, 10), 215, 48, False, S(mix(hc, "#FFFFFF", .45), 5, .8)); face(c, t, eyes, mouth, brow, look, ink, talk, seed)
            if who == "her":
                for q in (-1, 1): c.drawCircle(q * 50, 22, 6, F(IVORY))
        # arms
        for i, q in ((0, -1), (1, 1)):
            sx0 = q * (50 if of != "dress" else 40); tx, ty = A[i]; el, hd = ik(sx0, sy + 14, tx, sy + ty, 88, 86, A[2 + i])
            if hold and getattr(hold, "behind", False): hold(c, q, *hd)
            limbp([(sx0, sy + 14), el, hd], 27)
            if hold and not getattr(hold, "behind", False): hold(c, q, *hd)

def held_phone(c, q, x, y):
    if q > 0: rr(c, x - 34, y - 48, 40, 66, 8, F(IVORY)); rr(c, x - 34, y - 48, 40, 66, 8, S("#15111A", 4))

# ------------------------------------------------------------------ scenery
def wall(c, c0=BG1, c1=BG0, y=860, floor=True):
    c.drawRect(skia.Rect.MakeLTRB(-700, -500, 2700, 1700), grad((0, -200), (0, 1100), c0, c1))
    if floor: c.drawRect(skia.Rect.MakeLTRB(-700, y, 2700, 1700), F(BG0, .75)); line(c, -700, y, 2700, y, S(G2, 4))
def bricks(c, x0=-600, x1=2600, y0=-300, y1=860, a=.5, w=130, h=54):
    p = S(G1, 2.5, a); r = 0; y = y0
    while y < y1:
        line(c, x0, y, x1, y, p); x = x0 + (r % 2) * w / 2
        while x < x1: line(c, x, y, x, y + h, p); x += w
        y += h; r += 1
def spot(c, x, y0, y1, w0, w1, a=.2, color=IVORY):
    c.drawPath(path([(x - w0, y0), (x + w0, y0), (x + w1, y1), (x - w1, y1)]), _g(x, y0, y1, color, a))
def _g(x, y0, y1, color, a):
    p = grad((x, y0), (x, y1), color, color, a, 0); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)); return p
def skyline(c, seed, base, hmin, hmax, color, win=G3, wa=.55, x0=-600, x1=2600):
    r = np.random.default_rng(seed); x = x0
    while x < x1:
        w = int(r.integers(90, 210)); h = int(r.integers(hmin, hmax)); c.drawRect(skia.Rect.MakeXYWH(x, base - h, w, h + 900), F(color)); line(c, x, base - h, x + w, base - h, S(G2, 2.5, .7))
        for yy in range(base - h + 24, base + 60, 34):
            for xx in range(x + 16, x + w - 18, 28):
                if r.random() < .3: c.drawRect(skia.Rect.MakeXYWH(xx, yy, 9, 13), F(win, wa * (.4 + .6 * r.random())))
        x += w + int(r.integers(0, 26))
def stars(c, seed, n=90, y1=600):
    r = np.random.default_rng(seed)
    for _ in range(n): c.drawCircle(r.uniform(-600, 2600), r.uniform(-400, y1), r.uniform(1, 3), F(G5, r.uniform(.2, .8)))
def bulbs(c, x0, y0, x1, y1, sag=90, n=16, t=0, lit=1.0):
    P = [(lerp(x0, x1, k / n), lerp(y0, y1, k / n) + sag * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]
    c.drawPath(path(P, False), S(G3, 3))
    for i, (x, y) in enumerate(P[1:-1]): c.drawCircle(x, y + 9, 8, F(IVORY, lit * (.6 + .4 * osc(t, .5, i * 1.9))))
def plant(c, x, y, s=1.0, color=G1):
    with at(c, x, y, s):
        for k in range(9):
            a = math.radians(-160 + k * 17.5); p = skia.Path(); ex, ey = 150 * math.cos(a), 170 * math.sin(a); p.moveTo(-8, 0); p.quadTo(ex * .45 - 12, ey * .75, ex, ey); p.quadTo(ex * .45 + 14, ey * .55, 8, 0); p.close(); c.drawPath(p, F(color)); c.drawPath(p, S(G3, 2.5, .7))
        c.drawPath(path([(-44, 0), (44, 0), (34, 84), (-34, 84)]), F(G1)); c.drawPath(path([(-44, 0), (44, 0), (34, 84), (-34, 84)]), S(G3, 3))

def near(c, pts=None, shape=None, blur=11):
    """something dark and out of focus right in front of the camera"""
    p = shape or path(pts); c.drawPath(p, F("#050406", 1, blur)); c.drawPath(p, S(G3, 5, .55, blur * .8))
def near_leaves(c, x, y, s, t, side=1):
    for k in range(6): a = math.radians(-150 + k * 24 + 3 * osc(t, .3, k)); p = skia.Path(); ex, ey = x + side * 420 * s * math.cos(a), y + 430 * s * math.sin(a); p.moveTo(x - 30, y); p.quadTo(lerp(x, ex, .4) - 50 * s, lerp(y, ey, .7), ex, ey); p.quadTo(lerp(x, ex, .5) + 60 * s, lerp(y, ey, .45), x + 40, y); p.close(); near(c, shape=p)
def near_crowd(c, xs, t, y=1120, up=True):
    for i, x in enumerate(xs):
        j = 16 * abs(osc(t, 1.1, i * 1.3)); p = skia.Path(); p.addCircle(x, y - 120 - j, 92); p.addRoundRect(skia.Rect.MakeLTRB(x - 170, y - 40 - j, x + 170, y + 500), 90, 90); near(c, shape=p, blur=13)

# ------------------------------------------------------------------ scenes, camera, finish
class Scene:
    """bg(c): still scenery, cached, parallax depth .62 | draw(c, t): everything that moves | cam: [(t, (cx, cy, zoom, rot)), ...]"""
    def __init__(s, t0, bg, draw, cam, into="whip", d=1, depth=.62, blur=2.0, over=None, fg=None): s.over, s.fg = over, fg; s.t0, s.bg, s.draw, s.cam, s.into, s.d, s.depth, s.blur = t0, bg, draw, cam, into, d, depth, blur

_bgc = {}
OX, OY, BW, BH = 560, 420, 1920 + 1120, 1080 + 840
def _bg(sc):
    k = id(sc)
    if k not in _bgc:
        if len(_bgc) > 2: _bgc.pop(next(iter(_bgc)))
        sf = skia.Surface(BW, BH); c = sf.getCanvas(); c.clear(col(BG0)); c.translate(OX, OY); sc.bg(c); a = sf.toarray(colorType=skia.kRGBA_8888_ColorType)
        if sc.blur: a = cv2.GaussianBlur(a, (0, 0), sc.blur)
        _bgc[k] = skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType)
    return _bgc[k]

def draw_scene(c, sc, t, ox=0.0, oy=0.0, zoom=1.0, rot=0.0, over=False):
    cx, cy, z, r = key(t, sc.cam); cx += 7 * osc(t, .13, 1) + ox; cy += 5 * osc(t, .17, 2) + oy; r += .45 * osc(t, .11, .5) + rot; z *= zoom * (1 + .010 * osc(t, .21)) * (1 + .055 * punch(t)); cx += 9 * osc(t, .29, 2); cy += 6 * osc(t, .37, 1)
    if over: c.save(); c.translate(W / 2, H / 2); c.rotate(r); c.scale(z, z); c.translate(-cx, -cy); sc.over(c, t); c.restore(); return
    c.save(); c.translate(W / 2, H / 2); d = sc.depth; zb = 1 + (z - 1) * d; zb = max(zb, .75); c.rotate(r); c.scale(zb, zb); c.translate(-W / 2 - (cx - W / 2) * d, -H / 2 - (cy - H / 2) * d)
    c.drawImage(_bg(sc), -OX, -OY, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
    c.save(); c.translate(W / 2, H / 2); c.rotate(r); c.scale(z, z); c.translate(-cx, -cy); sc.draw(c, t); c.restore()
    if sc.fg: c.save(); c.translate(W / 2, H / 2); c.rotate(r); zf = 1 + (z - 1) * 1.7; c.scale(zf, zf); c.translate(-W / 2 - (cx - W / 2) * 1.9, -H / 2 - (cy - H / 2) * 1.5); sc.fg(c, t); c.restore()

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.10 - .62 * (((xx - W / 2) / (W * .62)) ** 2 + ((yy - H * .47) / (H * .72)) ** 2) ** 1.15, .24, 1)
VIG *= 1 - .34 * np.clip((yy - H * .84) / (H * .16), 0, 1); VIG = VIG[..., None].astype(np.float32)
GRAIN = [cv2.GaussianBlur(np.random.default_rng(i).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7)[..., None] * 3.4 for i in range(4)]

def finish(a, i):
    """neon bloom, vignette, grain. a: HxWx3 uint8"""
    s = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32); m = np.clip((s.max(2, keepdims=True) - 105) / 120, 0, 1); s *= m
    b = cv2.GaussianBlur(s, (0, 0), 3.2) * .50 + cv2.GaussianBlur(s, (0, 0), 13) * .34; b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    x = a.astype(np.float32); x = x + 9 * np.clip(1 - x / 60, 0, 1) * np.array([1.0, .92, 1.08], np.float32); x = x + b * (1 - x / 290); return np.clip(x * VIG + GRAIN[i % 4], 0, 255)

def dust(c, t):
    for i in range(26):
        x = (i * 397.3 + t * (9 + i % 7 * 4)) % (W + 80) - 40; y = (i * 211.7 - t * (7 + i % 5 * 5)) % (H + 80) - 40; c.drawCircle(x, y, 1.6 + i % 3, F(IVORY, .10 + .16 * (.5 + .5 * osc(t, .2, i))))

def caption(c, t, pages, y=968, size=58):
    """pages: [(t_in, t_out, [(word, start, key), ...])]; the page is grey until each word is spoken"""
    for a, b, ws in pages:
        if not a <= t < b: continue
        sp = size * .27; w = sum(tw(x[0], size) for x in ws) + sp * (len(ws) - 1); x = W / 2 - w / 2; k = eo((t - a) / .12)
        rr(c, x - 60, y - 62, w + 120, 86, 40, F("#000000", .55, 24))
        for s, st, kw in ws:
            on = cl((t - st + .05) / .09); base = GOLD if kw else IVORY
            with at(c, x + tw(s, size) / 2, y + (1 - k) * 8, 1 + (.07 * (1 - u(t, st, .2)) if kw and t > st else 0)):
                text(c, s, 0, 0, size, mix("#5B535F", base, on), a=k)
            x += tw(s, size) + sp

def pages_from(tm, hold=.28):
    P = []
    for ln in tm["lines"]:
        for pi in sorted({w["page"] for w in ln["words"]}):
            ws = [w for w in ln["words"] if w["page"] == pi]; P.append([ws[0]["start"] - .07, ws[-1]["end"] + hold, [(w["w"], w["start"], w["key"]) for w in ws]])
    for p, q in zip(P, P[1:]): p[1] = min(p[1], q[0]) if q[0] - p[1] < .25 else p[1]; p[1] = q[0] if q[0] - p[1] < .25 else p[1]
    return P

# ------------------------------------------------------------------ the end card of every film: our lens, the handle, FOLLOW
_CARD = [(300, 470, "chat"), (300, 700, "heart"), (1620, 470, "cal"), (1620, 700, "lens")]
def follow_scene(t0, tl, tn, te, t_end, dur, into="flash"):
    """t0: the cut. tl: "The" of the channel name (the button pops). tn: "for a new law" (the cards). te: the last words. t_end: voice ends"""
    def bg13(c):
        wall(c, "#1B1319", BG0, 960); bricks(c, y1=960, a=.6); c.drawCircle(960, 330, 640, radial(960, 330, 640, "#8A3040", .30))
        for x0 in (-160, 1600):
            rr(c, x0, 60, 480, 900, 10, F("#110E13")); rr(c, x0, 60, 480, 900, 10, S(G2, 5))
            for r in range(5):
                y = 220 + r * 165; line(c, x0, y, x0 + 480, y, S(G3, 6)); x = x0 + 18; g = np.random.default_rng(r + x0 + 500)
                while x < x0 + 440: ww = int(g.integers(18, 38)); hh = int(g.integers(76, 126)); rr(c, x, y - hh, ww, hh, 3, F([G1, G2, G3, "#4A1A26"][int(g.integers(0, 4))])); x += ww + 5
    def dr13(c, t):
        X, Y = 960, 300
        # the round window is the lens of the profile picture
        k = pop(t, t0 + .02, .5); 
        with at(c, X, Y, max(.01, k)):
            c.drawCircle(0, 0, 232, F("#D9CFBD")); c.drawCircle(0, 0, 232, radial(-60, -80, 330, "#FFFFFF", .3, 0)); lens(c, 0, 0, 232, 45, 0)
            pass
        a = eo(u(t, tl, .4)); text(c, "the", X - 268 - 20 * (1 - a), 332, 84, "#F1DCC8", "it", "r", a); text(c, "lens", X + 268 + 20 * (1 - a), 332, 84, "#F1DCC8", "it", "l", a)
        spot(c, 960, 400, 1150, 200, 380, .22, "#E8A060")
        kk = eo(u(t, tl - .2, .35)); fig(c, "him", 960, 1405, 1.3, t, arm="hips", arm2=((-150, -40), (150, -40), -1, 1), k=kk, eyes="smug" if t < te else "happy", mouth="smirk" if t < te else "grin", brow="cocky", look=(0, -.1), talk=tl - .4 < t < t_end)
        p = pop(t, tl + .12, .4); burst(c, 960, 612, t, tl + .2, 30, 700, .7, seed=41)
        if p > .01:
            with at(c, 960, 612, p * (1 + .02 * osc(t, 1.2)), -1): s = "FOLLOW  @THEDATINGLENS_"; ww = tw(s, 56) + 110; rr(c, -ww / 2, -56, ww, 112, 56, F(WINE, .8, 26)); rr(c, -ww / 2, -56, ww, 112, 56, F(WINE)); rr(c, -ww / 2, -56, ww, 112, 56, S(GOLD, 5)); text(c, s, 0, 20, 56)
        for i, (x, y, n) in enumerate(_CARD):
            z = pop(t, tn + i * .16)
            if z <= .01: continue
            with at(c, x, y + 8 * osc(t, .4, i), z, 3 * math.sin(i * 2 + 1)):
                rr(c, -78, -88, 156, 176, 24, F(BG0)); rr(c, -78, -88, 156, 176, 24, S(IVORY, 6)); g = S(GOLD, 8)
                if n == "chat": rr(c, -46, -40, 92, 62, 18, g); c.drawPath(path([(-18, 22), (-24, 46), (8, 22)], False), g)
                elif n == "heart": c.drawPath(heart(1.1), g)
                elif n == "cal": rr(c, -44, -36, 88, 78, 12, g); line(c, -44, -12, 44, -12, g); line(c, -20, -48, -20, -30, g); line(c, 20, -48, 20, -30, g)
                else: c.drawCircle(-8, -8, 34, g); line(c, 18, 18, 46, 46, S(GOLD, 13))
    def over13(c, t):
        k = pop(t, t0 + .02, .5)
        if k > .01:
            with at(c, 960, 300, k): text(c, "dating", 0, 44, 176, "#6A1526", "it")
    return Scene(t0, bg13, dr13, [(t0, (960, 380, 1.5, 3.0)), (tl + .3, (960, 540, 1.02, -1.0)), (dur, (960, 530, 1.10, 1.0))], into=into, over=over13)

# ------------------------------------------------------------------ the running meter at the top
def meter(c, t, label, HUD, out):
    """HUD: [(second, percent), ...]; it only moves when something earns it. It leaves at `out`."""
    a = u(t, HUD[0][0], .3) * (1 - u(t, out, .2))
    if a <= 0: return
    v = HUD[0][1]; j = -9
    for (ta, va), (tb, vb) in zip(HUD, HUD[1:]):
        if t >= tb: v = vb; j = tb
        if tb <= t < tb + .4: v = lerp(va, vb, eo((t - tb) / .4))
    x, y, ww = 660, 62, 600; hot = 1 - u(t, j, .5); c.saveLayerAlpha(None, int(255 * a)); rr(c, x - 30, y - 50, ww + 60, 92, 30, F("#000000", .5, 20))
    text(c, label, x, y - 12, 25, align="l"); text(c, f"{int(round(v))}%", x + ww, y - 12, 27, GOLD, align="r"); rr(c, x, y, ww, 22, 11, F(BG0)); rr(c, x + 3, y + 3, max(16, (ww - 6) * v / 100), 16, 8, F(mix(GOLD, "#FFFFFF", hot * .7))); rr(c, x, y, ww, 22, 11, S(IVORY, 3.5)); c.restore()

# ------------------------------------------------------------------ the film: scenes, cuts, finish, interface
HANDLE = "@thedatinglens_"
TR = dict(whip=.17, up=.17, lens=.42, zoom=.20, flash=.30)
def surf(): return skia.Surface(W, H)
def shot(sc, t, **k):
    s = surf(); c = s.getCanvas(); c.clear(col(BG0)); draw_scene(c, sc, t, **k); return s
def rgb(s): return np.ascontiguousarray(s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3])

class Movie:
    """sc: scenes in order | pages: caption pages | hud(c, t): the meter | mb: [(from, to)] real motion blur (averaged sub-frames)"""
    def __init__(self, sc, pages, dur, hud=None, mb=()): self.sc, self.pages, self.dur, self.hud, self.mb = sc, pages, dur, hud, mb
    def frame(self, t, i=None, ui=True):
        SC, MB = self.sc, self.mb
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
        if ui and sc.over and t > sc.t0 + .02: draw_scene(c, sc, t, over=True)
        if ui:
            if self.hud: self.hud(c, t)
            caption(c, t, self.pages); text(c, HANDLE, W - 48, 58, 24, G5, "bold", "r", .8)
        z = o.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32); al = z[..., 3:] / 255; x = x * (1 - al) + z[..., :3] * al
        end = 1 - eo(u(t, self.dur - .4, .36)); return np.clip(x * end, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ the voice's clock
def timing(here):
    """word times: the render's own ($FILM_TIMING), else a timing.json beside the film (copy it from the media branch), else an estimate"""
    import voice_lens as V
    p = os.environ.get("FILM_TIMING") or os.path.join(here, "timing.json"); v = os.environ.get("FILM_VOICE")
    if v: load_voice(v)                                                # the mouth follows the real voice
    if os.path.exists(p): return json.load(open(p))
    return V.estimate(json.load(open(os.path.join(here, "meta.json"))))
def clock(tm): return (lambda i, k=0: tm["lines"][i]["words"][k]["start"]), (lambda i: tm["lines"][i]["end"])
def key_times(tm, skip=()): return [x["start"] for i, l in enumerate(tm["lines"]) if i not in skip for x in l["words"] if x["key"]]

def stills(movie, args, here):
    ts = [float(x) for x in args] or [movie.dur * (k + .5) / 12 for k in range(12)]; T = [cv2.resize(movie.frame(t), (960, 540), interpolation=cv2.INTER_AREA) for t in ts]
    if len(T) % 2: T.append(T[0] * 0)
    p = os.path.join(here, "still.png"); cv2.imwrite(p, np.vstack([np.hstack(T[i:i + 2]) for i in range(0, len(T), 2)])[..., ::-1]); print(p, "film length", movie.dur)
