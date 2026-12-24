"""LAW 3: LEAVE WHILE IT'S STILL GREAT — object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on the table of The Usual's room):
  BEFORE  A warm table at 10 pm: a tall candle, two half-full glasses, a small wall clock. "One more drink. And another."
          Time-lapse: the clock runs on to 1 am, the wine drains, the candle melts to a stub, the flame gutters, the room cools.
  REWIND  Everything runs back to 10 pm: wax climbs, wine rises, the candle grows tall (the film's signature move).
  AFTER   At the high point the two glasses slide together and touch; the clock stops at 10, the candle stays tall and warm.
          "I've loved tonight. Again on Thursday?"
  CLOSE   "End it while it's great. She'll want the next one."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (16, 24, 48); WINE = (92, 14, 30); WAX = (240, 230, 212)
DUR = 14.4
GROUND = 1440.0
ARCH = dict(x0=90.0, x1=990.0, top=GROUND + 34 - 280.0 * 900.0 / 270.0, bot=GROUND + 34)
SHOW_TEXT = True

T_LAPSE0, T_LAPSE1 = 1.5, 4.7      # the night runs on
T_REW0, T_REW1 = 4.85, 5.6         # ...and runs back
T_CLINK0, T_CLINK = 6.0, 6.75      # the two glasses meet
CANDLE_X, GL_X, GR_X = 330.0, 600.0, 860.0
CLOCK = (540.0, 780.0, 70.0)
CANDLE_FULL, CANDLE_STUB = 440.0, 96.0
HOLDER_H = 64.0


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)


def arch_path(x0, x1, top, bot, inset=0.0):
    x0 += inset; x1 -= inset; top += inset; r = (x1 - x0) / 2
    p = skia.Path(); p.moveTo(x0, bot); p.lineTo(x0, top + r)
    p.arcTo(skia.Rect(x0, top, x1, top + 2 * r), 180, 180, False); p.lineTo(x1, bot); p.close(); return p


def night(t):
    """0 at the warm high point (10 pm), 1 at the burnt-out end of the night (1 am)."""
    if t < T_LAPSE0: return 0.0
    if t < T_REW0: return eio((t - T_LAPSE0) / (T_LAPSE1 - T_LAPSE0))
    return 1.0 - eio((t - T_REW0) / (T_REW1 - T_REW0))


def warmth(t):
    w = 1.0 - 0.85 * night(t)
    return w + 0.25 * ss((t - T_CLINK) / 1.2)


def room(cv, t):
    n = night(t); w = warmth(t)
    k = 1.0 - 0.22 * n
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 1000, 1500, [(*shade(BURG, 1.22 * k), 1), (*shade(BURG, k), 1), (*BURG_D, 1)], [0, 0.45, 1])))
    ap = arch_path(**ARCH)
    A.fill(cv, ap, (0, 0, 0), 1.0, shader=A.radial(540, 1080, 760, [(*shade(BURG, 1.45 * k), 1), (*shade(BURG, 1.12 * k), 1), (*shade(BURG, 0.92 * k), 1)], [0, 0.6, 1]))
    for r, al in ((520, 0.10), (640, 0.07), (760, 0.05)):
        A.stroke(cv, A.path(A.arc(540, GROUND, r, math.pi, 2 * math.pi, 90), False), GOLD, 1.4, al)
    A.fill(cv, ap, (0, 0, 0), shader=A.radial(CANDLE_X + 60, 1120, 760, [(255, 196, 136, 0.04 + 0.22 * w), (255, 186, 126, 0.0)]))
    if n > 0: A.fill(cv, ap, (8, 14, 36), 0.22 * n)                                  # the late-night chill
    A.stroke(cv, ap, GOLD, 2.6, 0.75); A.stroke(cv, arch_path(**ARCH, inset=-16), GOLD, 1.0, 0.35)
    A.fill(cv, A.rrect(-700, GROUND, W + 1400, 3000, 0), (0, 0, 0), shader=A.linear((0, GROUND), (0, H), [(*shade(BURG, 0.78 * k), 1), (*BURG_D, 1)]))


# ------------------------------------------------------------------ the wall clock
def clock(cv, t):
    cx, cy, r = CLOCK; n = night(t)
    hours = 10.0 + 3.0 * n                                     # 10 pm .. 1 am
    A.fill(cv, A.circle(cx + 6, cy + 14, r + 8), (14, 4, 8), 0.35, 14)
    A.fill(cv, A.circle(cx, cy, r + 8), (0, 0, 0), shader=A.linear((cx - r, cy - r), (cx + r, cy + r), [(*GOLD_L, 1), (*GOLD, 1), (128, 90, 44, 1)]))
    A.fill(cv, A.circle(cx, cy, r), (0, 0, 0), shader=A.radial(cx - 18, cy - 22, r * 1.4, [(*IVORY, 1), (*shade(IVORY, 0.86), 1)]))
    for i in range(12):
        a = i / 12 * 2 * math.pi; L = 12 if i % 3 == 0 else 6
        A.stroke(cv, A.path([(cx + (r - 8) * math.sin(a), cy - (r - 8) * math.cos(a)), (cx + (r - 8 - L) * math.sin(a), cy - (r - 8 - L) * math.cos(a))], False, False),
                 NAVY_D, 3.0 if i % 3 == 0 else 1.6, 0.85)
    ah = (hours % 12) / 12 * 2 * math.pi; am = (hours % 1.0) * 2 * math.pi
    A.stroke(cv, A.path([(cx, cy), (cx + 34 * math.sin(ah), cy - 34 * math.cos(ah))], False, False), NAVY_D, 5.0, 0.95)
    A.stroke(cv, A.path([(cx, cy), (cx + 52 * math.sin(am), cy - 52 * math.cos(am))], False, False), NAVY_D, 3.0, 0.95)
    A.fill(cv, A.circle(cx, cy, 5), GOLD, 1.0)
    A.fill(cv, A.circle(cx, cy, r), (0, 0, 0), shader=A.linear((cx - r, cy - r), (cx + r * 0.2, cy), [(255, 255, 255, 0.18), (255, 255, 255, 0.0)]))


# ------------------------------------------------------------------ the candle
def candle_h(t):
    return lerp(CANDLE_FULL, CANDLE_STUB, night(t)) - 6.0 * ss((t - T_REW1) / 9.0)


def candle(cv, t):
    x = CANDLE_X; base = GROUND - HOLDER_H; h = candle_h(t); top = base - h; rw = 46.0; n = night(t)
    # brass holder: foot, stem, dish
    A.fill(cv, A.ellipse(x, GROUND - 4, 92, 14), (0, 0, 0), shader=A.linear((x - 92, 0), (x + 92, 0), [(128, 90, 44, 1), (*GOLD_L, 1), (*GOLD, 1), (110, 76, 36, 1)], [0, 0.35, 0.7, 1]))
    A.fill(cv, A.rrect(x - 22, GROUND - 48, 44, 44, 10), (0, 0, 0), shader=A.linear((x - 22, 0), (x + 22, 0), [(120, 84, 40, 1), (*GOLD_L, 1), (110, 76, 36, 1)]))
    A.fill(cv, A.ellipse(x, base + 6, 84, 16), (0, 0, 0), shader=A.linear((x - 84, 0), (x + 84, 0), [(128, 90, 44, 1), (*GOLD_L, 1), (*GOLD, 1), (110, 76, 36, 1)], [0, 0.35, 0.7, 1]))
    A.stroke(cv, A.path(A.arc(x, base + 6, 84, 0.1, math.pi - 0.1, 30, ry=16), False), (255, 236, 190), 1.2, 0.5)
    # pooled wax in the dish, growing as the candle melts
    if n > 0.02: A.fill(cv, A.ellipse(x, base + 2, 52 + 26 * n, 9 + 3 * n), shade(WAX, 0.92), 0.95)
    # wax body (a lit cylinder)
    body = A.rrect(x - rw, top, 2 * rw, h + 4, 6)
    A.fill(cv, body, (0, 0, 0), shader=A.linear((x - rw, 0), (x + rw, 0), [(*shade(WAX, 0.78), 1), (*WAX, 1), (*shade(WAX, 1.02), 1), (*shade(WAX, 0.7), 1)], [0, 0.32, 0.5, 1]))
    A.fill(cv, body, (0, 0, 0), shader=A.linear((0, top), (0, top + 160), [(255, 214, 150, 0.22 * (1 - n)), (255, 214, 150, 0.0)]))   # glow through the wax
    # drips: they lengthen as the night burns on (and climb back on the rewind)
    for i, (dx, L0, wdt) in enumerate(((-30, 50, 11), (-6, 90, 9), (22, 64, 12), (38, 120, 8))):
        L = min(L0 * (0.35 + 1.4 * n), h - 14)
        if L < 4: continue
        p = skia.Path(); p.moveTo(x + dx - wdt, top + 4); p.lineTo(x + dx - wdt, top + L)
        p.arcTo(skia.Rect(x + dx - wdt, top + L - wdt, x + dx + wdt, top + L + wdt), 180, -180, False); p.lineTo(x + dx + wdt, top + 4); p.close()
        A.fill(cv, p, shade(WAX, 1.03 if dx < 10 else 0.86), 0.95)
    A.fill(cv, A.ellipse(x, top + 2, rw, 10), shade(WAX, 0.9), 1.0)
    A.fill(cv, A.ellipse(x, top + 4, rw - 10, 6), shade(WAX, 0.8), 0.9)
    # wick and flame
    A.stroke(cv, A.path([(x, top + 2), (x + 2, top - 18)], False, False), (36, 22, 16), 3.0, 1.0)
    life = 1.0 - 0.75 * ss((n - 0.55) / 0.45)                 # the flame gutters at the end of the night
    fl = 0.5 * math.sin(2 * math.pi * 1.7 * t) + 0.3 * math.sin(2 * math.pi * 3.9 * t + 1.1) + 0.2 * math.sin(2 * math.pi * 6.3 * t)
    sway = 4.0 * fl * (1 + 1.5 * n); fh = (62 + 6 * fl) * life; fw = 15 * (0.7 + 0.3 * life)
    after = ss((t - T_CLINK) / 2.0); fh *= 1 + 0.12 * after
    fy = top - 16
    A.fill(cv, A.circle(x, fy - fh * 0.45, (150 + 60 * after) * life + 30), (255, 190, 120), 0.10 + 0.12 * life + 0.06 * after * (0.7 + 0.3 * math.sin(2 * math.pi * 0.35 * t)), 60)
    fp = skia.Path(); fp.moveTo(x - fw, fy - fh * 0.25)
    fp.cubicTo(x - fw, fy + 6, x + fw, fy + 6, x + fw, fy - fh * 0.25)
    fp.cubicTo(x + fw * 0.8, fy - fh * 0.62, x + sway + 2, fy - fh * 0.85, x + sway, fy - fh)
    fp.cubicTo(x + sway - 2, fy - fh * 0.85, x - fw * 0.8, fy - fh * 0.62, x - fw, fy - fh * 0.25); fp.close()
    A.fill(cv, fp, (0, 0, 0), shader=A.radial(x, fy - fh * 0.2, fh * 0.95, [(255, 250, 230, 1), (255, 214, 140, 1), (236, 140, 60, 0.9), (200, 90, 40, 0.0)], [0, 0.35, 0.75, 1]))
    A.fill(cv, A.ellipse(x, fy - fh * 0.12, fw * 0.45, fh * 0.16), (70, 90, 170), 0.35 * life)


# ------------------------------------------------------------------ the glasses
def wine_level(t):
    return 0.62 * (1.0 - night(t)) + 0.03 - 0.04 * ss((t - T_CLINK) / 6.0)


def glass_pos(t):
    k = eio((t - T_CLINK0) / (T_CLINK - T_CLINK0))
    settle = 0.0 if t < T_CLINK else 4.0 * math.exp(-(t - T_CLINK) * 6) * math.sin((t - T_CLINK) * 40)
    return lerp(GL_X, 655.0, k) - settle, lerp(GR_X, 805.0, k) + settle, k


def slosh(t):
    """the wine's surface angle: it leans as the glass slides, then rocks and settles after the rims touch."""
    a = 0.10 * math.sin(math.pi * cl((t - T_CLINK0) / (T_CLINK - T_CLINK0)))
    if t > T_CLINK: a += 0.12 * math.exp(-(t - T_CLINK) * 2.2) * math.sin((t - T_CLINK) * 2 * math.pi * 1.6)
    return a


def glass(cv, cx, t, tilt=0.0, side=1):
    rim = GROUND - 330.0; bb = GROUND - 170.0; hw = 66.0
    cv.save(); cv.translate(cx, GROUND); cv.rotate(tilt); cv.translate(-cx, -GROUND)
    ys = np.linspace(0, 1, 24)
    left = [(cx - hw * (0.86 + 0.32 * math.sin(math.pi * (0.25 + 0.75 * u))) * (1 - u ** 3 * 0.75), lerp(rim, bb, u)) for u in ys]
    right = [(2 * cx - px, py) for px, py in reversed(left)]
    bowl = A.path(left + right, True, False)
    # wine inside the bowl
    lv = wine_level(t)
    if lv > 0.01:
        wy = lerp(bb, rim, lv)
        cv.save(); cv.clipPath(bowl, doAntiAlias=True)
        sa = math.degrees(slosh(t)) * side; cv.save(); cv.translate(cx, wy); cv.rotate(sa); cv.translate(-cx, -wy)
        A.fill(cv, A.rrect(cx - 120, wy, 240, bb - wy + 80, 0), (0, 0, 0), shader=A.linear((cx - hw, 0), (cx + hw, 0), [(*shade(WINE, 0.7), 1), (*shade(WINE, 1.5), 1), (*shade(WINE, 0.8), 1)], [0, 0.35, 1]))
        whw = hw * (0.86 + 0.32 * math.sin(math.pi * (0.25 + 0.75 * (1 - lv)))) * (1 - (1 - lv) ** 3 * 0.75)
        A.fill(cv, A.ellipse(cx, wy, whw, 7), shade(WINE, 1.8), 0.9)
        A.stroke(cv, A.ellipse(cx, wy, whw - 2, 6), (255, 190, 170), 1.0, 0.3)
        cv.restore(); cv.restore()
    A.fill(cv, bowl, (255, 250, 240), 0.06)
    A.stroke(cv, bowl, (255, 244, 226), 2.0, 0.55)
    A.fill(cv, A.ellipse(cx, rim, hw * 0.86 + 1, 9), (255, 255, 255), 0.0)
    A.stroke(cv, A.ellipse(cx, rim, hw * 0.86, 8), (255, 246, 230), 1.8, 0.7)
    A.stroke(cv, A.path([(cx - hw * 0.62, rim + 30), (cx - hw * 0.74, rim + 80), (cx - hw * 0.6, rim + 130)], False), (255, 255, 255), 5.0, 0.28)   # highlight
    # stem and foot
    A.fill(cv, A.rrect(cx - 4, bb - 4, 8, GROUND - bb - 6, 4), (255, 246, 230), 0.45)
    A.fill(cv, A.ellipse(cx, GROUND - 6, 52, 9), (255, 246, 230), 0.32)
    A.stroke(cv, A.ellipse(cx, GROUND - 6, 52, 9), (255, 246, 230), 1.4, 0.6)
    # candlelight caught on the glass
    A.fill(cv, A.ellipse(cx - hw * 0.45, rim + 60, 6, 16), (255, 220, 160), 0.55 * warmth(t) / 1.25)
    cv.restore()


def objects(cv, t):
    clock(cv, t)
    candle(cv, t)
    xl, xr, k = glass_pos(t)
    tilt = math.radians(2.0) * math.sin(math.pi * k)
    glass(cv, xl, t, tilt, -1); glass(cv, xr, t, -tilt, 1)
    if t > T_CLINK - 0.02:                                     # where the rims meet: a small glint
        g = math.exp(-(t - T_CLINK) * 2.2)
        A.fill(cv, A.circle(730, GROUND - 278, 44), (255, 236, 190), 0.6 * g, 18)
        A.fill(cv, A.circle(730, GROUND - 278, 6), (255, 250, 236), 0.95 * g)


def shadows(cv, t):
    xl, xr, _ = glass_pos(t)
    A.fill(cv, A.ellipse(CANDLE_X, GROUND + 4, 120, 16), (16, 4, 8), 0.55, 10)
    for x in (xl, xr): A.fill(cv, A.ellipse(x + 10, GROUND + 3, 66, 10), (16, 4, 8), 0.4, 8)


def scene(cv, t):
    room(cv, t)
    cv.save(); cv.clipRect(skia.Rect(0, GROUND + 2, W, H))
    cv.saveLayerAlpha(None, 30); cv.translate(0, 2 * GROUND + 4); cv.scale(1, -1); candle(cv, t)
    xl, xr, k = glass_pos(t); glass(cv, xl, t); glass(cv, xr, t); cv.restore()
    cv.drawRect(skia.Rect(0, GROUND, W, H), skia.Paint(Shader=A.linear((0, GROUND), (0, GROUND + 380), [(*shade(BURG, 0.62), 0.0), (*BURG_D, 0.85)])))
    A.fill(cv, A.ellipse(CANDLE_X, GROUND + 40, 300, 60), (255, 196, 130), 0.06 * warmth(t), 40)
    cv.restore()
    shadows(cv, t)
    objects(cv, t)


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.0 + 0.03 * ss(t / DUR)
    cv.save(); cv.translate(540, 1000); cv.scale(z, z); cv.translate(-540, -1000)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 600), skia.Paint(Shader=A.linear((0, 160), (0, 600), [(*BURG_D, 0.0), (*shade(BURG, 0.9), 0.7), (*shade(BURG, 0.95), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 3.3:
            headline(cv, ["The date is going great."], -0.3, t, 330, (T["lead"],), L, (IVORY,), 0, out=3.0)
            headline(cv, ["One more drink. And another."], 1.5, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=3.0)
        if 3.2 < t < 5.0:
            headline(cv, ["Until the spark"], 3.3, t, 330, (T["lead"],), L, (IVORY,), 0, out=4.75)
            headline(cv, ["burns out."], 3.9, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=4.75)
        if 4.9 < t < 8.95:
            headline(cv, ["Leave at the high point."], 5.0, t, 330, (T["lead"],), L, (IVORY,), 0, out=8.7)
            headline(cv, ["\u201cI\u2019ve loved tonight.", "Again on Thursday?\u201d"], 6.5, t, 430, (T["emphasis"], T["emphasis"]), E * 2, (GOLD_L, GOLD_L), 92, out=8.7, stagger=0.9)
        if 8.85 < t < 12.05:
            headline(cv, ["End it while it\u2019s great."], 9.0, t, 330, (T["lead"],), L, (IVORY,), 0, out=11.75)
            headline(cv, ["She\u2019ll want the next one."], 10.5, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=11.75)
        if t > 11.95:
            headline(cv, ["Follow for more", "laws of attraction."], 12.0, t, 330, (T["cta_lead"], T["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
            a = ss((t - 12.7) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 506, 24, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
