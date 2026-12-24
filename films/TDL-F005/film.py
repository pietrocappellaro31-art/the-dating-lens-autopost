"""LAW 4: LEAD THE PLAN — object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on a framed city map in The Usual's room):
  BEFORE  She asks where to go. "I don't mind. You choose." A faint dashed route leaves the gold "here" pin and wanders the
          streets in loops, doubling back, going nowhere; it greys and the map dims.
  REWIND  The wandering line pulls itself back into the pin.
  AFTER   "I know a little wine bar, ten minutes away. Shall we?" One clean gold route runs straight through the streets to a
          small bar; its window lights and its awning unrolls (the film's signature move). The room warms.
  CLOSE   "Suggest the place. Let her say yes."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (16, 24, 48); PAPER = (238, 228, 208); BLOCK = (226, 212, 186)
DUR = 14.2
GROUND = 1440.0
ARCH = dict(x0=90.0, x1=990.0, top=GROUND + 34 - 280.0 * 900.0 / 270.0, bot=GROUND + 34)
SHOW_TEXT = True

MX0, MX1, MY0, MY1 = 190.0, 890.0, 640.0, 1320.0
XS = [290.0, 390.0, 490.0, 590.0, 690.0, 790.0]            # street centrelines
YS = [737.0, 834.0, 931.0, 1028.0, 1125.0, 1222.0]
START = (290.0, 1222.0)
BAR = (590.0, 737.0, 790.0, 834.0)                          # the bar's block (x0, y0, x1, y1); door on the street below
WEAK = [START, (490, 1222), (490, 1125), (390, 1125), (390, 1028), (590, 1028), (590, 1125), (690, 1125), (690, 1028),
        (790, 1028), (790, 1125), (690, 1125), (690, 1222), (590, 1222), (590, 1125), (490, 1125), (490, 1028)]
STRONG = [START, (290, 931), (690, 931), (690, 834)]
T_W0, T_W1 = 1.4, 3.6        # the wandering line
T_GREY = 3.7
T_BACK0, T_BACK1 = 4.85, 5.45
T_S0, T_S1 = 6.75, 7.85      # the clear route
T_LIT = 7.9


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)


def arch_path(x0, x1, top, bot, inset=0.0):
    x0 += inset; x1 -= inset; top += inset; r = (x1 - x0) / 2
    p = skia.Path(); p.moveTo(x0, bot); p.lineTo(x0, top + r)
    p.arcTo(skia.Rect(x0, top, x1, top + 2 * r), 180, 180, False); p.lineTo(x1, bot); p.close(); return p


def warm_k(t): return ss((t - T_LIT) / 1.2)


def dim_k(t): return ss((t - T_GREY) / 0.8) * (1 - ss((t - T_BACK0) / 0.5))


def room(cv, t):
    w = warm_k(t); k = 1.0 - 0.12 * dim_k(t)
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 1000, 1500, [(*shade(BURG, 1.22 * k), 1), (*shade(BURG, k), 1), (*BURG_D, 1)], [0, 0.45, 1])))
    ap = arch_path(**ARCH)
    A.fill(cv, ap, (0, 0, 0), 1.0, shader=A.radial(540, 1000, 760, [(*shade(BURG, 1.45 * k), 1), (*shade(BURG, 1.12 * k), 1), (*shade(BURG, 0.92 * k), 1)], [0, 0.6, 1]))
    for r, al in ((520, 0.10), (640, 0.07), (760, 0.05)):
        A.stroke(cv, A.path(A.arc(540, GROUND, r, math.pi, 2 * math.pi, 90), False), GOLD, 1.4, al)
    A.fill(cv, ap, (0, 0, 0), shader=A.radial(700, 820, 700, [(255, 204, 146, 0.04 + 0.20 * w), (255, 190, 130, 0.0)]))
    A.stroke(cv, ap, GOLD, 2.6, 0.75); A.stroke(cv, arch_path(**ARCH, inset=-16), GOLD, 1.0, 0.35)
    A.fill(cv, A.rrect(-700, GROUND, W + 1400, 3000, 0), (0, 0, 0), shader=A.linear((0, GROUND), (0, H), [(*shade(BURG, 0.78), 1), (*BURG_D, 1)]))


# ------------------------------------------------------------------ routes
def poly_len(P): return sum(math.dist(P[i], P[i + 1]) for i in range(len(P) - 1))


def sub_poly(P, frac):
    """the first frac of polyline P (and its end point)."""
    total = poly_len(P); want = total * cl(frac); out = [P[0]]; acc = 0.0
    for i in range(len(P) - 1):
        d = math.dist(P[i], P[i + 1])
        if acc + d >= want:
            u = (want - acc) / d if d else 0; out.append((lerp(P[i][0], P[i + 1][0], u), lerp(P[i][1], P[i + 1][1], u))); return out
        acc += d; out.append(P[i + 1])
    return out


def route_path(P):
    p = skia.Path(); p.moveTo(*P[0]); [p.lineTo(*q) for q in P[1:]]; return p


def stroke_dash(cv, p, col, w, a, dash=None, phase=0.0):
    pt = skia.Paint(AntiAlias=True, Color=C(col, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    if dash: pt.setPathEffect(skia.DashPathEffect.Make(dash, phase))
    cv.drawPath(p, pt)


def weak_frac(t):
    if t < T_BACK0: return eio((t - T_W0) / (T_W1 - T_W0)) if t >= T_W0 else 0.0
    return 1.0 - eio((t - T_BACK0) / (T_BACK1 - T_BACK0))


def strong_frac(t): return eio((t - T_S0) / (T_S1 - T_S0)) if t >= T_S0 else 0.0


# ------------------------------------------------------------------ the map
def bar(cv, t):
    x0, y0, x1, y1 = BAR; lit = ss((t - T_LIT) / 0.5); unroll = eo((t - T_LIT - 0.15) / 0.6)
    bx0, bx1, by0, by1 = x0 + 12, x1 - 12, y0 + 2, y1 - 8                 # the little facade sits in its block
    A.fill(cv, A.rrect(bx0 + 3, by0 + 6, bx1 - bx0, by1 - by0, 4), (40, 20, 16), 0.25, 4)
    A.fill(cv, A.rrect(bx0, by0, bx1 - bx0, by1 - by0, 4), (0, 0, 0), shader=A.linear((0, by0), (0, by1), [(*shade(NAVY, 1.2), 1), (*NAVY_D, 1)]))
    # pitched roof line and a gold cornice
    A.fill(cv, A.rrect(bx0 - 4, by0 - 6, bx1 - bx0 + 8, 8, 2), GOLD, 0.95)
    # two windows and a door between them: dark glass, then warm
    cx_ = (bx0 + bx1) / 2
    panes = [(bx0 + 12, cx_ - 26, by0 + 36, by1 - 10), (cx_ + 26, bx1 - 12, by0 + 36, by1 - 10), (cx_ - 16, cx_ + 16, by0 + 30, by1)]
    for wx0, wx1, wy0, wy1 in panes:
        A.fill(cv, A.rrect(wx0, wy0, wx1 - wx0, wy1 - wy0, 3), (0, 0, 0), shader=A.linear((0, wy0), (0, wy1), [(*shade(NAVY_D, 0.8), 1), (*shade(NAVY_D, 0.6), 1)]))
        if lit > 0:
            A.fill(cv, A.rrect(wx0, wy0, wx1 - wx0, wy1 - wy0, 3), (0, 0, 0), shader=A.linear((0, wy0), (0, wy1), [(255, 214, 150, lit), (236, 150, 84, lit)]))
        A.stroke(cv, A.rrect(wx0, wy0, wx1 - wx0, wy1 - wy0, 3), GOLD, 1.6, 0.9)
    for wx0, wx1, wy0, wy1 in panes[:2]: A.stroke(cv, A.path([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], False, False), GOLD, 1.4, 0.8)
    if lit > 0: A.fill(cv, A.ellipse(cx_, by1, 150, 60), (255, 200, 130), 0.35 * lit, 30)
    # the awning unrolls over the window: burgundy and ivory stripes with a scalloped edge
    if unroll > 0:
        ay0 = by0 + 10; ah = 26 * unroll; n = 10; sw = (bx1 - bx0 + 8) / n
        for i in range(n):
            col = BURG if i % 2 == 0 else IVORY
            p = skia.Path(); xa = bx0 - 4 + i * sw; p.moveTo(xa, ay0); p.lineTo(xa + sw, ay0); p.lineTo(xa + sw, ay0 + ah)
            p.arcTo(skia.Rect(xa, ay0 + ah - sw / 2, xa + sw, ay0 + ah + sw / 2), 0, 180, False); p.close()
            A.fill(cv, p, col, 0.97)
        A.stroke(cv, A.path([(bx0 - 4, ay0), (bx1 + 4, ay0)], False, False), GOLD, 2.0, 0.9)
    # a small lantern by the door
    A.fill(cv, A.circle(cx_ + 26, by1 - 30, 4), GOLD_L if lit > 0.5 else shade(GOLD, 0.7), 1.0)
    if lit > 0: A.fill(cv, A.circle(cx_ + 26, by1 - 30, 18), (255, 210, 140), 0.45 * lit, 8)


def map_art(cv, t):
    dk = dim_k(t)
    # frame and paper
    A.fill(cv, A.rrect(MX0 + 10, MY0 + 30, MX1 - MX0, MY1 - MY0, 6), (14, 4, 8), 0.45, 26)
    A.fill(cv, A.rrect(MX0 - 16, MY0 - 16, MX1 - MX0 + 32, MY1 - MY0 + 32, 6), (0, 0, 0), shader=A.linear((MX0, MY0), (MX1, MY1), [(*GOLD_L, 1), (*GOLD, 1), (120, 84, 40, 1)]))
    paper = A.rrect(MX0, MY0, MX1 - MX0, MY1 - MY0, 2)
    A.fill(cv, paper, (0, 0, 0), shader=A.radial(560, 920, 640, [(*shade(PAPER, 1.03), 1), (*shade(PAPER, 0.9), 1)]))
    cv.save(); cv.clipPath(paper, doAntiAlias=True)
    # river, under the blocks' corner, with a soft bank
    river = A.path([(MX0 - 40, 900), (300, 875), (420, 905), (560, 960), (700, 1000), (MX1 + 40, 985)], False)
    # city blocks between the streets
    gx = [MX0 - 60] + XS + [MX1 + 60]; gy = [MY0 - 60] + YS + [MY1 + 60]; g = 11.0
    for i in range(len(gx) - 1):
        for j in range(len(gy) - 1):
            x0, x1, y0, y1 = gx[i] + g, gx[i + 1] - g, gy[j] + g, gy[j + 1] - g
            if gy[j] == BAR[1] and BAR[0] <= gx[i] < BAR[2]: continue
            park = (i, j) in ((1, 4), (2, 4))
            col = (206, 200, 160) if park else BLOCK
            A.fill(cv, A.rrect(x0, y0, x1 - x0, y1 - y0, 6), col, 0.92)
            if park:
                for k in range(5): A.fill(cv, A.circle(x0 + 16 + (k * 37) % (x1 - x0 - 30), y0 + 22 + (k * 23) % (y1 - y0 - 40), 9), (156, 150, 104), 0.6)
    # the river crosses the blocks: bridges are the streets
    A.stroke(cv, river, shade(PAPER, 0.8), 40, 1.0, cap=False)
    rp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=30, Shader=A.linear((0, 860), (0, 1010), [(*shade(NAVY, 1.75), 1), (*shade(NAVY, 1.45), 1)]))
    cv.drawPath(river, rp)
    A.stroke(cv, A.path([(MX0 - 40, 896), (300, 871), (420, 901), (560, 956), (700, 996), (MX1 + 40, 981)], False), (255, 255, 255), 2.0, 0.22)
    bar(cv, t)
    # weak route: faint dashed ink that wanders and loops, greys, then pulls back into the pin
    wf = weak_frac(t)
    if wf > 0.002:
        P = sub_poly(WEAK, wf); grey = ss((t - T_GREY) / 0.8)
        col = tuple(int(lerp(a, b, grey)) for a, b in zip(NAVY, (150, 140, 128)))
        stroke_dash(cv, route_path(P), col, 6.0, 0.8 - 0.35 * grey, [14, 12], -t * 40)
        hx, hy = P[-1]
        if t < T_GREY + 0.6: A.fill(cv, A.circle(hx, hy, 9), NAVY, 0.9 * (1 - grey))
    # strong route: one clean gold line, straight to the door
    sf = strong_frac(t)
    if sf > 0.002:
        P = sub_poly(STRONG, sf)
        stroke_dash(cv, route_path(P), (120, 70, 30), 13.0, 0.25)
        stroke_dash(cv, route_path(P), GOLD, 9.0, 1.0)
        stroke_dash(cv, route_path(P), GOLD_L, 3.0, 0.8)
        hx, hy = P[-1]; A.fill(cv, A.circle(hx, hy, 11), GOLD_L, 1.0); A.stroke(cv, A.circle(hx, hy, 11), (120, 70, 30), 1.6, 0.7)
    # the "here" pin
    px, py = START; pulse = 0.5 + 0.5 * math.sin(2 * math.pi * 0.9 * t)
    A.fill(cv, A.circle(px, py, 34 + 8 * pulse), GOLD, 0.22, 4)
    A.fill(cv, A.circle(px + 2, py + 4, 21), (60, 30, 10), 0.3, 4)
    A.fill(cv, A.circle(px, py, 21), (0, 0, 0), shader=A.radial(px - 6, py - 6, 26, [(*GOLD_L, 1), (*GOLD, 1)])); A.fill(cv, A.circle(px, py, 8), NAVY_D, 1.0)
    # the map dims while the evening goes nowhere
    if dk > 0: A.fill(cv, paper, (30, 26, 40), 0.22 * dk)
    A.fill(cv, paper, (0, 0, 0), shader=A.linear((MX0, MY0), (MX1, MY1), [(255, 255, 255, 0.06), (255, 255, 255, 0.0), (40, 20, 10, 0.06)], [0, 0.5, 1]))
    cv.restore()
    A.stroke(cv, paper, (90, 60, 30), 1.4, 0.6)
    A.stroke(cv, A.rrect(MX0 - 9, MY0 - 9, MX1 - MX0 + 18, MY1 - MY0 + 18, 4), (255, 236, 190), 1.0, 0.45)


def scene(cv, t):
    room(cv, t)
    # the frame hangs on the wall above a low ledge; the ledge's reflection catches it
    cv.save(); cv.clipRect(skia.Rect(0, GROUND + 2, W, H))
    cv.drawRect(skia.Rect(0, GROUND, W, H), skia.Paint(Shader=A.linear((0, GROUND), (0, GROUND + 380), [(*shade(BURG, 0.62), 0.0), (*BURG_D, 0.85)])))
    A.fill(cv, A.ellipse(540, GROUND + 30, 420, 50), (255, 196, 130), 0.05 + 0.05 * warm_k(t), 40)
    cv.restore()
    A.stroke(cv, A.path([(MX0 + 40, MY0 - 16), (540, MY0 - 62), (MX1 - 40, MY0 - 16)], False, False), GOLD, 1.6, 0.6)   # hanging cord
    A.fill(cv, A.circle(540, MY0 - 62, 7), GOLD_L, 1.0)
    map_art(cv, t)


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
        cv.drawRect(skia.Rect(0, 0, W, 560), skia.Paint(Shader=A.linear((0, 160), (0, 560), [(*BURG_D, 0.0), (*shade(BURG, 0.9), 0.7), (*shade(BURG, 0.95), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 3.7:
            headline(cv, ["She asks where to go."], -0.3, t, 330, (T["lead"],), L, (IVORY,), 0, out=3.4)
            headline(cv, ["\u201cI don\u2019t mind. You choose.\u201d"], 1.4, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=3.4)
        if 3.55 < t < 5.4:
            headline(cv, ["And the evening"], 3.65, t, 330, (T["lead"],), L, (IVORY,), 0, out=5.1)
            headline(cv, ["goes nowhere."], 4.15, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=5.1)
        if 5.3 < t < 9.95:
            headline(cv, ["Lead the plan instead."], 5.4, t, 330, (T["lead"],), L, (IVORY,), 0, out=9.6)
            headline(cv, ["\u201cI know a little wine bar,", "ten minutes away. Shall we?\u201d"], 6.75, t, 430, (T["emphasis"], T["emphasis"]), E * 2, (GOLD_L, GOLD_L), 92, out=9.6, stagger=1.1)
        if 9.7 < t < 12.05:
            headline(cv, ["Suggest the place."], 9.8, t, 330, (T["lead"],), L, (IVORY,), 0, out=11.75)
            headline(cv, ["Let her say yes."], 10.95, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=11.75)
        if t > 11.95:
            headline(cv, ["Follow for more", "laws of attraction."], 12.05, t, 330, (T["cta_lead"], T["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
            a = ss((t - 12.75) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 506, 24, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
