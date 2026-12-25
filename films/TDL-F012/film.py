"""LAW 11: SAY WHAT YOU WANT — object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on a front doorstep at the end of a date):
  BEFORE  "So... this was fun, I guess." A hint: fog rolls in from both sides, the wall lantern dims to a smudge and the
          door goes grey. She's left guessing.
  AFTER   "I had a great time. I'd like to see you again." The fog parts from the middle outwards in slow wisps (the
          signature move), the lantern burns clear, and the fanlight above the door lights up pane by pane.
  CLOSE   "Hinting feels safe. Clarity is attractive."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (14, 21, 44); FOG = (206, 204, 214)
DUR = 14.6
SHOW_TEXT = True

DCX = 540.0; DX0, DX1, DTOP, DBOT = 410.0, 670.0, 800.0, 1250.0    # the door
FAN_R = 130.0                                                     # the fanlight above it
LX, LY = 805.0, 905.0                                             # the wall lantern
T_FOG0, T_FOG1 = 2.0, 4.0                                         # the hint: fog rolls in
T_PART0, T_PART1 = 6.4, 8.2                                       # the plain words: fog parts
T_FAN = [7.3 + 0.13 * i for i in range(7)]                        # fanlight panes light, one by one


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mixc(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))


# ------------------------------------------------------------------ timing
def fog_in(t): return eio((t - T_FOG0) / (T_FOG1 - T_FOG0))
def part(t): return eio((t - T_PART0) / (T_PART1 - T_PART0))
def density(t): return 0.12 + 0.88 * fog_in(t) * (1 - 0.92 * part(t))
def lamp(t):
    k = 0.6 - 0.35 * fog_in(t) + 0.6 * part(t)
    return k * (0.96 + 0.04 * math.sin(t * 13) * math.sin(t * 5.3))
def fan_k(t, i): return ss((t - T_FAN[i]) / 0.25)


# ------------------------------------------------------------------ the doorstep
def wall(cv, t):
    lk = lamp(t); pk = part(t)
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 1000, 1400, [(*shade(BURG, 1.0), 1), (*shade(BURG, 0.72), 1), (*BURG_D, 1)], [0, 0.5, 1])))
    for r in range(26):                                           # brick courses, faint
        y = 560 + r * 34
        if y > 1330: break
        A.stroke(cv, A.path([(0, y), (W, y)], False, False), shade(BURG_D, 0.8), 1.2, 0.35)
        off = 0 if r % 2 else 36
        for x in np.arange(off, W, 72):
            A.stroke(cv, A.path([(x, y), (x, y + 34)], False, False), shade(BURG_D, 0.8), 1.0, 0.25)
    cv.drawPaint(skia.Paint(Shader=A.radial(LX, LY, 560, [(255, 200, 130, 0.08 + 0.2 * lk), (255, 180, 110, 0.0)])))
    cv.drawPaint(skia.Paint(Shader=A.radial(DCX, DTOP - 40, 520, [(255, 206, 140, 0.18 * pk), (255, 180, 110, 0.0)])))


def door(cv, t):
    pk = part(t)
    # the ivory surround and pilasters
    A.fill(cv, A.rrect(DX0 - 74, DTOP - FAN_R - 40, (DX1 - DX0) + 148, DBOT - DTOP + FAN_R + 40, 6), (8, 2, 6), 0.45, 26)
    sur = skia.Path(); sur.moveTo(DX0 - 60, DBOT); sur.lineTo(DX0 - 60, DTOP)
    sur.arcTo(skia.Rect(DCX - FAN_R - 60, DTOP - FAN_R - 60, DCX + FAN_R + 60, DTOP + FAN_R + 60), 180, 180, False)
    sur.lineTo(DX1 + 60, DBOT); sur.close()
    A.fill(cv, sur, (0, 0, 0), shader=A.linear((DX0 - 60, 0), (DX1 + 60, 0), [(*shade(IVORY, 0.72), 1), (*IVORY, 1), (*shade(IVORY, 0.8), 1), (*shade(IVORY, 0.6), 1)], [0, 0.3, 0.7, 1]))
    for x in (DX0 - 38, DX1 + 38):
        A.stroke(cv, A.path([(x, DTOP + 10), (x, DBOT - 10)], False, False), shade(IVORY, 0.62), 2.0, 0.8)
    # the fanlight: a half wheel of glass panes
    A.fill(cv, A.path(A.arc(DCX, DTOP, FAN_R + 8, math.pi, 2 * math.pi, 60).tolist() + [(DCX + FAN_R + 8, DTOP)]), shade(GOLD, 0.6), 1.0)
    for i in range(7):
        a0 = math.pi + i * math.pi / 7 + 0.025; a1 = math.pi + (i + 1) * math.pi / 7 - 0.025
        pts = [(DCX + 26 * math.cos(a0), DTOP + 26 * math.sin(a0))] + A.arc(DCX, DTOP, FAN_R, a0, a1, 10).tolist() + [(DCX + 26 * math.cos(a1), DTOP + 26 * math.sin(a1))]
        k = fan_k(t, i)
        A.fill(cv, A.path(pts, True, False), (0, 0, 0), shader=A.linear((0, DTOP - FAN_R), (0, DTOP), [(*mixc(NAVY_D, (255, 222, 160), k), 1), (*mixc(shade(NAVY_D, 0.8), (236, 168, 96), k), 1)]))
        if k > 0: A.fill(cv, A.path(pts, True, False), (255, 214, 150), 0.35 * k, 10)
    A.fill(cv, A.path(A.arc(DCX, DTOP, 26, math.pi, 2 * math.pi, 20).tolist() + [(DCX + 26, DTOP)]), shade(GOLD, 0.85), 1.0)
    A.fill(cv, A.rrect(DX0 - 14, DTOP - 6, DX1 - DX0 + 28, 14, 3), shade(GOLD, 0.7), 1.0)
    # the door itself: midnight blue, two raised panels, brass knocker and handle
    A.fill(cv, A.rrect(DX0, DTOP + 8, DX1 - DX0, DBOT - DTOP - 8, 3), (0, 0, 0), shader=A.linear((DX0, 0), (DX1, 0), [(*shade(NAVY, 0.8), 1), (*shade(NAVY, 1.15), 1), (*shade(NAVY, 0.75), 1)], [0, 0.4, 1]))
    for (py0, py1) in ((DTOP + 40, DTOP + 200), (DTOP + 240, DBOT - 36)):
        for (px0, px1) in ((DX0 + 28, DCX - 12), (DCX + 12, DX1 - 28)):
            A.fill(cv, A.rrect(px0, py0, px1 - px0, py1 - py0, 4), shade(NAVY, 0.85), 1.0)
            A.stroke(cv, A.rrect(px0, py0, px1 - px0, py1 - py0, 4), shade(NAVY, 1.35), 1.5, 0.7)
            A.stroke(cv, A.path([(px0 + 2, py1), (px1, py1), (px1, py0 + 2)], False, False), shade(NAVY_D, 0.8), 2, 0.8)
    kx, ky = DCX, DTOP + 120
    A.stroke(cv, A.ellipse(kx, ky + 26, 24, 28), GOLD, 5, 1.0); A.fill(cv, A.circle(kx, ky, 10), GOLD_L, 1.0)
    A.fill(cv, A.ellipse(kx - 8, ky + 18, 3, 6), (255, 248, 220), 0.25 + 0.5 * pk)
    A.fill(cv, A.circle(DX1 - 40, DTOP + 250, 10), GOLD, 1.0); A.fill(cv, A.circle(DX1 - 43, DTOP + 247, 4), GOLD_L, 0.6 + 0.4 * pk)
    # light from the fanlight falling on the door
    A.fill(cv, A.rrect(DX0, DTOP + 8, DX1 - DX0, 260, 3), (0, 0, 0), shader=A.linear((0, DTOP), (0, DTOP + 260), [(255, 206, 140, 0.16 * pk), (255, 200, 130, 0.0)]))
    # the steps
    for k_, (w_, y0, h_) in enumerate(((560, DBOT, 44), (660, DBOT + 44, 48))):
        A.fill(cv, A.rrect(DCX - w_ / 2, y0, w_, h_, 3), (0, 0, 0), shader=A.linear((0, y0), (0, y0 + h_), [(*shade(IVORY, 0.62 + 0.1 * pk), 1), (*shade(IVORY, 0.38), 1)]))
        A.stroke(cv, A.path([(DCX - w_ / 2, y0), (DCX + w_ / 2, y0)], False, False), (255, 248, 230), 1.5, 0.4)
    gy = DBOT + 92
    A.fill(cv, A.rrect(-300, gy, W + 600, 1200, 0), (0, 0, 0), shader=A.linear((0, gy), (0, H + 200), [(*shade(NAVY, 0.95), 1), (*NAVY_D, 1), (6, 8, 18, 1)], [0, 0.4, 1]))
    yy = gy; step = 22.0                                          # wet flagstones in perspective
    while yy < H + 200:
        A.stroke(cv, A.path([(-300, yy), (W + 300, yy)], False, False), shade(NAVY_D, 0.7), 1.6, 0.7); yy += step; step *= 1.35
    for k in range(-9, 10):
        x0 = DCX + k * 70; x1 = DCX + k * 420
        A.stroke(cv, A.path([(x0, gy), (x1, H + 200)], False, False), shade(NAVY_D, 0.7), 1.4, 0.6)
    lk = lamp(t)
    for j in range(16):                                           # the lantern and the fanlight shimmering on the wet stone
        y = gy + 20 + j * 26; wob = 8 * math.sin(t * 1.6 + j * 1.1)
        A.fill(cv, A.rrect(LX + wob - 18, y, 36, 6, 3), (255, 206, 140), 0.18 * cl(lk) * (1 - j / 16), 3)
        A.fill(cv, A.rrect(DCX + wob * 0.6 - 60, y + 10, 120, 6, 3), (255, 210, 150), 0.14 * pk * (1 - j / 16), 3)
    A.fill(cv, A.ellipse(DCX, DBOT + 100, 420, 30), (255, 200, 130), 0.18 * pk, 20)


def lantern(cv, t):
    lk = lamp(t)
    A.stroke(cv, A.path([(LX + 40, LY - 110), (LX + 40, LY - 70), (LX, LY - 70), (LX, LY - 58)], False, False), shade(GOLD, 0.7), 5)
    A.fill(cv, A.rrect(LX + 30, LY - 130, 20, 60, 4), shade(GOLD, 0.6), 1.0)
    A.fill(cv, A.circle(LX, LY + 10, 120), (255, 200, 130), 0.2 * lk, 50)
    cage = skia.Path(); cage.moveTo(LX - 30, LY - 40); cage.lineTo(LX + 30, LY - 40); cage.lineTo(LX + 24, LY + 50); cage.lineTo(LX - 24, LY + 50); cage.close()
    A.fill(cv, cage, mixc((60, 50, 50), (255, 222, 160), cl(lk)), 1.0)
    A.fill(cv, A.ellipse(LX, LY + 6, 8, 16), (255, 246, 220), cl(lk))
    A.stroke(cv, cage, GOLD, 3, 1.0); A.stroke(cv, A.path([(LX, LY - 40), (LX, LY + 50)], False, False), GOLD, 2, 0.8)
    roof = skia.Path(); roof.moveTo(LX - 40, LY - 40); roof.lineTo(LX, LY - 66); roof.lineTo(LX + 40, LY - 40); roof.close(); A.fill(cv, roof, shade(GOLD, 0.8), 1.0)
    A.fill(cv, A.rrect(LX - 30, LY + 48, 60, 10, 3), shade(GOLD, 0.8), 1.0)


# ------------------------------------------------------------------ the fog
_r = np.random.default_rng(21)
BLOBS = [(_r.uniform(-200, 1280), _r.uniform(640, 1500), _r.uniform(110, 240), _r.uniform(0, 6.3), _r.uniform(0.6, 1.0)) for _ in range(34)]


def fog(cv, t):
    d = density(t); fi = fog_in(t); pk = part(t)
    if d < 0.005: return
    wa = 0.3 * (d - 0.12) / 0.88 if d > 0.12 else 0.0
    if wa > 0.002:
        cv.drawRect(skia.Rect(-300, 0, W + 300, H + 300), skia.Paint(Shader=A.linear((0, 640), (0, 1500), [(*FOG, 0.0), (*FOG, wa * 0.8), (*FOG, wa)], [0, 0.45, 1])))
    for (bx, by, r, ph, w) in BLOBS:
        side = -1 if bx < DCX else 1
        x_in = lerp(bx + side * 640, bx, fi)                       # rolls in from the sides
        x = x_in + side * 760 * pk * (0.7 + 0.3 * w) + 26 * math.sin(t * 0.5 + ph)   # then parts outwards
        y = by + 14 * math.sin(t * 0.37 + ph * 2) - 40 * pk * w
        a = 0.3 * w * (0.25 + 0.75 * fi) * (1 - 0.85 * pk)
        if a > 0.004: A.fill(cv, A.ellipse(x, y, r * (1.5 + 0.3 * pk), r * 0.62), FOG, a, r * 0.5)


def scene(cv, t):
    wall(cv, t)
    door(cv, t)
    lantern(cv, t)
    fog(cv, t)
    if lamp(t) > 0.5:                                             # the lantern's halo reads through what fog is left
        A.fill(cv, A.circle(LX, LY + 6, 36), (255, 236, 190), 0.35 * (lamp(t) - 0.5), 14)


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.2 + 0.03 * ss(t / DUR)
    cv.save(); cv.translate(540, 1070); cv.scale(z, z); cv.translate(-540, -1000)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 620), skia.Paint(Shader=A.linear((0, 160), (0, 620), [(*BURG_D, 0.0), (*shade(BURG, 0.8), 0.7), (*shade(BURG, 0.9), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 3.55:
            headline(cv, ["End of the date, you hint:"], 0.1, t, 330, (T["lead"],), L, (IVORY,), 0, out=3.3)
            headline(cv, ["\u201cSo\u2026 this was fun, I guess.\u201d"], 1.6, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=3.3)
        if 3.45 < t < 4.95:
            headline(cv, ["She\u2019s left guessing."], 3.6, t, 330, (T["lead"],), L, (IVORY,), 0, out=4.7)
        if 4.85 < t < 9.0:
            headline(cv, ["Say it plainly:"], 5.0, t, 330, (T["lead"],), L, (IVORY,), 0, out=8.75)
            headline(cv, ["\u201cI had a great time.", "I\u2019d like to see you again.\u201d"], 6.0, t, 430, (T["emphasis"], T["emphasis"]), E * 2, (GOLD_L, GOLD_L), 92, out=8.75, stagger=0.95)
        if 9.0 < t < 12.25:
            headline(cv, ["Hinting feels safe."], 9.2, t, 330, (T["lead"],), L, (IVORY,), 0, out=11.95)
            headline(cv, ["Clarity is attractive."], 10.4, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=11.95)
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
