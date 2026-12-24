"""LAW 8: COMPLIMENT HER CHOICES — object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on an arched jukebox in a dim bar):
  BEFORE  "You're really hot." A gold coin drops into the jukebox, rattles through and is returned to the cup; the light
          tubes flicker down. She has heard it a hundred times.
  REWIND  The coin hops out of the cup and flies back up.
  AFTER   "You picked the best song in this whole bar." The coin drops in and stays; a button lights, the tone arm swings
          onto the record, it spins, and light climbs both arches of the jukebox to meet at the top (the signature move).
  CLOSE   "Anyone can notice her looks. Her taste is all hers."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (16, 24, 48); WOOD = (92, 34, 30)
DUR = 14.6
GROUND = 1440.0
SHOW_TEXT = True

JX0, JX1, JTOP, JBOT = 290.0, 790.0, 596.0, 1430.0          # the jukebox's arched body
JR = (JX1 - JX0) / 2; JCX = (JX0 + JX1) / 2
SLOT = (712.0, 1018.0)                                        # coin slot
CUP = (700.0, 1352.0)                                         # coin return cup
T_C1 = 1.55; T_IN1 = 2.05; T_OUT1 = 2.55                       # the first coin falls, goes in, is returned
T_BACK0, T_BACK1 = 4.85, 5.35                                  # it hops back out and up
T_C2 = 7.05; T_IN2 = 7.55                                      # the second coin, accepted
T_BTN = 7.75; T_ARM0, T_ARM1 = 7.9, 8.45; T_LIGHT0, T_LIGHT1 = 8.3, 9.6


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mixc(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))


def arch_path(x0, x1, top, bot, inset=0.0):
    x0 += inset; x1 -= inset; top += inset; r = (x1 - x0) / 2
    p = skia.Path(); p.moveTo(x0, bot); p.lineTo(x0, top + r)
    p.arcTo(skia.Rect(x0, top, x1, top + 2 * r), 180, 180, False); p.lineTo(x1, bot); p.close(); return p


def arch_pts(inset, bot, n=80):
    """one side of an arch as points, from the bottom left up to the apex (mirror for the right side)."""
    x0 = JX0 + inset; r = JR - inset; cy = JTOP + JR
    side = [(x0, bot), (x0, cy)] + [(JCX + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(math.pi, 1.5 * math.pi, n)]
    return side


def sub_pts(P, frac):
    L = [0.0]
    for i in range(len(P) - 1): L.append(L[-1] + math.dist(P[i], P[i + 1]))
    want = L[-1] * cl(frac); out = [P[0]]
    for i in range(len(P) - 1):
        if L[i + 1] >= want:
            u = (want - L[i]) / max(1e-6, L[i + 1] - L[i]); out.append((lerp(P[i][0], P[i + 1][0], u), lerp(P[i][1], P[i + 1][1], u))); return out
        out.append(P[i + 1])
    return out


# ------------------------------------------------------------------ timing
def idle_k(t):
    """the jukebox's resting glow: modest, flickers down after the rejected coin, back up once the coin is gone."""
    k = 0.42 - 0.3 * ss((t - T_OUT1) / 0.4) + 0.3 * ss((t - T_BACK1) / 0.6)
    if T_OUT1 < t < T_OUT1 + 0.9: k *= 0.75 + 0.25 * math.sin(t * 47) ** 2
    return k
def light_k(t): return eio((t - T_LIGHT0) / (T_LIGHT1 - T_LIGHT0))
def spin(t): return max(0.0, t - T_ARM1) * 2.6 * (1 - math.exp(-max(0.0, t - T_ARM1) * 2.5))


def coin_state(t):
    """(x, y, visible, squash) of the gold coin."""
    sx, sy = SLOT
    if T_C1 - 0.5 <= t < T_IN1:
        u = cl((t - (T_C1 - 0.5)) / (T_IN1 - T_C1 + 0.5)); y = lerp(470, sy, u * u); return sx, y, True, abs(math.cos(t * 9))
    if T_OUT1 <= t < T_BACK0:
        cx, cy = CUP; u = t - T_OUT1; bounce = 26 * abs(math.sin(u * 9)) * math.exp(-u * 5)
        return cx, cy - 8 - bounce, True, 1.0
    if T_BACK0 <= t < T_BACK1 + 0.2:
        u = cl((t - T_BACK0) / (T_BACK1 + 0.2 - T_BACK0)); cx, cy = CUP
        return lerp(cx, sx + 60, u), lerp(cy - 8, 380, eo(u)) - 120 * math.sin(math.pi * u), True, abs(math.cos(t * 11))
    if T_C2 - 0.5 <= t < T_IN2:
        u = cl((t - (T_C2 - 0.5)) / (T_IN2 - T_C2 + 0.5)); y = lerp(470, sy, u * u); return sx, y, True, abs(math.cos(t * 9))
    return 0, 0, False, 1.0


# ------------------------------------------------------------------ the bar
BOKEH = [(x, y, r, ph) for x, y, r, ph in zip(np.random.default_rng(5).uniform(40, 1040, 22), np.random.default_rng(6).uniform(560, 1300, 22),
                                           np.random.default_rng(7).uniform(16, 46, 22), np.random.default_rng(8).uniform(0, 6.3, 22))]


def room(cv, t):
    lk = light_k(t); ik = idle_k(t)
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 980, 1500, [(*shade(BURG, 1.1), 1), (*shade(BURG, 0.8), 1), (*BURG_D, 1)], [0, 0.45, 1])))
    for (x, y, r, ph) in BOKEH:                                  # the bar behind, out of focus
        if JX0 - 20 < x < JX1 + 20 and y > 640: continue
        A.fill(cv, A.circle(x, y, r), (255, 200, 140), (0.05 + 0.02 * math.sin(t * 0.8 + ph)) * (1 + 1.3 * lk), r * 0.25)
    for r, al in ((560, 0.08), (680, 0.06)):
        A.stroke(cv, A.path(A.arc(540, GROUND, r, math.pi, 2 * math.pi, 90), False), GOLD, 1.4, al)
    # the jukebox's light on the wall
    cv.drawPaint(skia.Paint(Shader=A.radial(JCX, 860, 700, [(255, 200, 130, 0.05 + 0.12 * ik + 0.22 * lk), (255, 180, 110, 0.0)])))
    A.fill(cv, A.rrect(-700, GROUND, W + 1400, 3000, 0), (0, 0, 0), shader=A.linear((0, GROUND), (0, H), [(*shade(BURG, 0.6), 1), (*BURG_D, 1)]))


# ------------------------------------------------------------------ the jukebox
def tubes(cv, t):
    ik = idle_k(t); lk = light_k(t)
    for inset, wdt, ph in ((20.0, 16.0, 0.0), (48.0, 10.0, 0.25)):
        P = arch_pts(inset, JBOT - 340); Pr = [(2 * JCX - x, y) for x, y in P]
        for side in (P, Pr):
            A.stroke(cv, A.path(side, False), (255, 236, 200), wdt, 0.08 + 0.55 * ik)
            if ik > 0.05: A.stroke(cv, A.path(side, False), (255, 200, 130), wdt * 2.2, 0.22 * ik, 10)                # glass tube, softly lit
            f = cl(lk * 1.15 - ph * 0.6)
            if f > 0.002:
                seg = sub_pts(side, f)
                A.stroke(cv, A.path(seg, False), (255, 190, 110), wdt * 2.6, 0.35, 12)               # glow
                A.stroke(cv, A.path(seg, False), GOLD_L, wdt, 0.95)
                A.stroke(cv, A.path(seg, False), (255, 250, 230), wdt * 0.35, 0.9)
                hx, hy = seg[-1]; A.fill(cv, A.circle(hx, hy, wdt * 1.6), (255, 240, 200), 0.6 * (1 - ss((f - 0.97) / 0.03)), 6)


def record(cv, t):
    """the record behind the dome glass: platter, grooves, label; the tone arm swings in and it spins."""
    lk = light_k(t); cx, cy = JCX, 880.0; rx, ry = 150.0, 48.0
    A.fill(cv, A.ellipse(cx, cy + 10, rx + 16, ry + 8), (20, 8, 10), 0.7)
    A.fill(cv, A.ellipse(cx, cy, rx, ry), (0, 0, 0), shader=A.radial(cx, cy, rx, [(40, 30, 34, 1), (16, 10, 14, 1)]))
    for k in range(7): A.stroke(cv, A.ellipse(cx, cy, rx * (0.45 + 0.075 * k), ry * (0.45 + 0.075 * k)), (70, 56, 60), 1.0, 0.5)
    a = spin(t)
    for j in range(2):                                           # the sheen sweeping round as it turns
        ang = a + j * math.pi; pts = [(cx + rx * 0.92 * math.cos(ang + u), cy + ry * 0.92 * math.sin(ang + u)) for u in np.linspace(-0.35, 0.35, 12)]
        A.stroke(cv, A.path(pts, False), (255, 230, 200), 5, 0.12 + 0.25 * lk, 2)
    A.fill(cv, A.ellipse(cx, cy, rx * 0.3, ry * 0.3), BURG, 1.0); A.stroke(cv, A.ellipse(cx, cy, rx * 0.3, ry * 0.3), GOLD, 1.4, 0.8)
    mx, my = cx + rx * 0.2 * math.cos(a * 1.0), cy + ry * 0.2 * math.sin(a * 1.0); A.fill(cv, A.ellipse(mx, my, 6, 3), GOLD_L, 0.9)
    A.fill(cv, A.ellipse(cx, cy, 5, 2.5), (20, 10, 10), 1.0)
    # tone arm: pivots at the right, swings in over the grooves
    px, py = cx + 200, cy - 64; k = eio((t - T_ARM0) / (T_ARM1 - T_ARM0))
    ang = math.radians(lerp(100, 148, k)); L = 170
    ex, ey = px + L * math.cos(ang), py + L * math.sin(ang) * 0.55
    A.stroke(cv, A.path([(px, py), ((px + ex) / 2 + 6, (py + ey) / 2 - 8), (ex, ey)], False), (20, 10, 10), 9, 0.4, 4)
    A.stroke(cv, A.path([(px, py), ((px + ex) / 2 + 6, (py + ey) / 2 - 14), (ex, ey - 6)], False), GOLD_L, 6, 1.0)
    A.fill(cv, A.rrect(ex - 12, ey - 14, 24, 14, 3), GOLD, 1.0)
    A.fill(cv, A.circle(px, py, 16), GOLD, 1.0); A.fill(cv, A.circle(px - 4, py - 4, 6), GOLD_L, 1.0)


def jukebox(cv, t):
    ik = idle_k(t); lk = light_k(t)
    body = arch_path(JX0, JX1, JTOP, JBOT)
    A.fill(cv, A.rrect(JX0 + 14, JTOP + 40, JX1 - JX0, JBOT - JTOP, 60), (10, 2, 6), 0.45, 30)
    A.fill(cv, body, (0, 0, 0), shader=A.linear((JX0, 0), (JX1, 0), [(*shade(WOOD, 0.8), 1), (*shade(WOOD, 1.25), 1), (*shade(WOOD, 0.95), 1), (*shade(WOOD, 0.65), 1)], [0, 0.35, 0.7, 1]))
    A.stroke(cv, body, GOLD, 3.0, 0.9)
    # the dome window
    dome = arch_path(JX0 + 70, JX1 - 70, JTOP + 70, 960.0)
    A.fill(cv, dome, (0, 0, 0), shader=A.linear((0, JTOP + 70), (0, 960), [(*shade(NAVY_D, 1.3), 1), (*NAVY_D, 1)]))
    A.fill(cv, dome, (255, 196, 130), 0.06 + 0.10 * ik + 0.22 * lk)
    cv.save(); cv.clipPath(dome, doAntiAlias=True); record(cv, t)
    A.fill(cv, dome, (0, 0, 0), shader=A.linear((JX0 + 70, JTOP + 70), (JX1 - 70, 960), [(255, 255, 255, 0.10), (255, 255, 255, 0.0), (255, 255, 255, 0.04)], [0, 0.45, 1]))
    cv.restore()
    A.stroke(cv, dome, GOLD_L, 2.0, 0.8)
    tubes(cv, t)
    # selector panel: two rows of ivory buttons; one lights when the song is chosen
    A.fill(cv, A.rrect(JX0 + 60, 982, JX1 - JX0 - 120, 120, 12), shade(WOOD, 0.55), 1.0)
    A.stroke(cv, A.rrect(JX0 + 60, 982, JX1 - JX0 - 120, 120, 12), GOLD, 1.6, 0.8)
    bk = ss((t - T_BTN) / 0.25)
    for row in range(2):
        for i in range(7):
            bx = JX0 + 100 + i * 46; by = 1014 + row * 52
            on = (row == 0 and i == 3)
            A.fill(cv, A.rrect(bx - 15, by - 14, 30, 28, 6), mixc(shade(IVORY, 0.8), (255, 220, 150), bk if on else 0.0), 1.0)
            if on and bk > 0: A.fill(cv, A.rrect(bx - 20, by - 19, 40, 38, 8), (255, 200, 120), 0.5 * bk, 8)
            A.stroke(cv, A.rrect(bx - 15, by - 14, 30, 28, 6), GOLD, 1.0, 0.7)
    # coin slot
    sx, sy = SLOT
    A.fill(cv, A.rrect(sx - 26, sy - 34, 52, 68, 8), (0, 0, 0), shader=A.linear((sx - 26, 0), (sx + 26, 0), [(*GOLD_L, 1), (*GOLD, 1), (120, 84, 40, 1)]))
    A.fill(cv, A.rrect(sx - 4, sy - 22, 8, 44, 3), (20, 8, 6), 1.0)
    # speaker grille: gold slats over warm cloth that breathes with the music
    gx0, gx1, gy0, gy1 = JX0 + 60, JX1 - 60, 1124.0, 1316.0
    pulse = lk * (0.6 + 0.4 * abs(math.sin(t * 4.1)) * abs(math.sin(t * 2.3 + 1)))
    A.fill(cv, A.rrect(gx0, gy0, gx1 - gx0, gy1 - gy0, 14), (0, 0, 0), shader=A.linear((0, gy0), (0, gy1), [(*shade(BURG, 0.7), 1), (*shade(BURG, 0.45), 1)]))
    A.fill(cv, A.rrect(gx0, gy0, gx1 - gx0, gy1 - gy0, 14), (255, 190, 120), 0.25 * pulse, 20)
    for i in range(1, 12):
        x = gx0 + i * (gx1 - gx0) / 12; A.stroke(cv, A.path([(x, gy0 + 8), (x, gy1 - 8)], False, False), GOLD, 3.0, 0.75)
    A.stroke(cv, A.rrect(gx0, gy0, gx1 - gx0, gy1 - gy0, 14), GOLD, 1.8, 0.85)
    # coin return cup and the plinth
    cx, cy = CUP
    A.fill(cv, A.rrect(cx - 42, cy - 22, 84, 44, 12), (14, 4, 6), 1.0); A.stroke(cv, A.rrect(cx - 42, cy - 22, 84, 44, 12), GOLD, 1.8, 0.85)
    A.fill(cv, A.rrect(JX0 - 10, JBOT - 40, JX1 - JX0 + 20, 40, 8), (0, 0, 0), shader=A.linear((0, JBOT - 40), (0, JBOT), [(*GOLD_L, 1), (*GOLD, 1), (110, 76, 36, 1)]))


def coin(cv, t):
    x, y, vis, sq = coin_state(t)
    if not vis: return
    w = 26 * max(0.18, sq)
    A.fill(cv, A.ellipse(x + 3, y + 4, w, 26), (20, 8, 6), 0.35, 4)
    A.fill(cv, A.ellipse(x, y, w, 26), (0, 0, 0), shader=A.linear((x - w, y - 26), (x + w, y + 26), [(*GOLD_L, 1), (*GOLD, 1), (140, 96, 44, 1)]))
    A.stroke(cv, A.ellipse(x, y, w * 0.72, 19), (255, 240, 200), 1.4, 0.6)


def scene(cv, t):
    room(cv, t)
    cv.save(); cv.clipRect(skia.Rect(0, GROUND + 2, W, H))
    cv.saveLayerAlpha(None, 34); cv.translate(0, 2 * GROUND + 4); cv.scale(1, -1); jukebox(cv, t); cv.restore()
    cv.drawRect(skia.Rect(0, GROUND, W, H), skia.Paint(Shader=A.linear((0, GROUND), (0, GROUND + 380), [(*shade(BURG, 0.55), 0.0), (*BURG_D, 0.85)])))
    cv.restore()
    A.fill(cv, A.ellipse(540, GROUND, 300, 14), (12, 2, 6), 0.55, 10)
    jukebox(cv, t)
    # the coin passes behind the slot plate once it is in, and sits in front of the cup when returned
    x, y, vis, _ = coin_state(t)
    if vis:
        if y < SLOT[1] - 28 or t >= T_OUT1: coin(cv, t)
        else:
            cv.save(); cv.clipRect(skia.Rect(0, 0, W, SLOT[1] - 30)); coin(cv, t); cv.restore()


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.12 * (1.0 + 0.03 * ss(t / DUR))
    cv.save(); cv.translate(540, 1000); cv.scale(z, z); cv.translate(-540, -1000)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 560), skia.Paint(Shader=A.linear((0, 160), (0, 560), [(*BURG_D, 0.0), (*shade(BURG, 0.9), 0.7), (*shade(BURG, 0.95), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 3.05:
            headline(cv, ["You want to compliment her."], -0.3, t, 330, (T["lead"],), L, (IVORY,), 0, out=2.8)
            headline(cv, ["\u201cYou\u2019re really hot.\u201d"], 1.45, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=2.8)
        if 2.9 < t < 5.0:
            headline(cv, ["She\u2019s heard it"], 3.0, t, 330, (T["lead"],), L, (IVORY,), 0, out=4.75)
            headline(cv, ["a hundred times."], 3.55, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=4.75)
        if 4.95 < t < 9.6:
            headline(cv, ["Compliment her choices instead."], 5.1, t, 330, (T["lead"],), L, (IVORY,), 0, out=9.3)
            headline(cv, ["\u201cYou picked the best song", "in this whole bar.\u201d"], 6.95, t, 430, (T["emphasis"], T["emphasis"]), E * 2, (GOLD_L, GOLD_L), 92, out=9.3, stagger=0.9)
        if 9.45 < t < 12.4:
            headline(cv, ["Anyone can notice her looks."], 9.55, t, 330, (T["lead"],), L, (IVORY,), 0, out=12.05)
            headline(cv, ["Her taste is all hers."], 11.1, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=12.05)
        if t > 12.25:
            headline(cv, ["Follow for more", "laws of attraction."], 12.35, t, 330, (T["cta_lead"], T["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
            a = ss((t - 13.05) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 506, 24, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
