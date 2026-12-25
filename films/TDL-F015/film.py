"""LAW 14: SAY A TIME, THEN KEEP IT. An object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, in a cafe entrance on a rainy night):
  BEFORE  "I'll be there around eight-ish." Her ivory umbrella hangs alone on a brass rail under the wall clock. The hands
          race past eight to twenty to nine; her umbrella drips faster, the puddle spreads and the room goes cold blue.
  AFTER   "Eight o'clock. See you there." The hands wind back; the second hand sweeps the last seconds, the minute hand
          clicks onto twelve, the clock chimes, and a midnight-blue umbrella swings onto the hook beside hers and settles
          (the signature move). The cold lifts and the wall lamp glows.
  CLOSE   "Vague feels casual. Keeping your word is attractive."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (14, 21, 44); INK = (36, 40, 66)
DUR = 14.6
SHOW_TEXT = True

CKX, CKY, CKR = 540.0, 800.0, 175.0     # the wall clock
RAIL_Y = 1040.0; RX0, RX1 = 300.0, 800.0
HOOK_HER, HOOK_HIS = 430.0, 660.0
FLOOR_Y = 1590.0
US = 1.22
UMB_LEN = 380.0                          # hook to tip
T_RACE0, T_RACE1 = 3.3, 5.0              # eight-ish: the hands race
T_BACK0, T_BACK1 = 5.25, 6.1             # wind back
T_EIGHT = 7.8                            # the minute hand clicks onto twelve
T_SWING = 7.95                           # his umbrella swings onto the hook


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mixc(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))


# ------------------------------------------------------------------ time on the clock, in minutes after 7:00
def clock_min(t):
    if t < T_RACE0: return 56.0 + t * 0.25
    if t < T_BACK0:
        m0 = 56.0 + T_RACE0 * 0.25; return lerp(m0, 100.0, eio((t - T_RACE0) / (T_RACE1 - T_RACE0)))
    if t < T_EIGHT:
        mb = lerp(100.0, 59.0, eio((t - T_BACK0) / (T_BACK1 - T_BACK0)))
        if t < T_BACK1: return mb
        return 59.0 + 0.6 * ss((t - T_BACK1) / (T_EIGHT - T_BACK1 - 0.1))        # creeps toward the last seconds
    u = t - T_EIGHT
    return 60.0 + 0.01 * u
def seconds(t):
    if T_BACK1 <= t < T_EIGHT: return 60.0 * (1 - (T_EIGHT - t) / (T_EIGHT - T_BACK1)) * 0.999
    if t >= T_EIGHT: return ((t - T_EIGHT) * 1.0) % 60
    return (t * 6.0) % 60
def cold(t): return ss((t - T_RACE0 - 0.3) / 1.2) * (1 - ss((t - T_EIGHT) / 0.9))
def warmk(t): return ss((t - T_EIGHT) / 1.2)


def swing(t):
    """his umbrella: (angle about its hook, hook offset x, y). It arcs in from off frame right, catches the hook and swings
    to rest like a pendulum."""
    if t < T_SWING: return None
    u = t - T_SWING; T_IN = 0.38
    if u < T_IN:
        k = eo(u / T_IN)
        return lerp(-1.6, -0.4, k), lerp(700.0, 0.0, k), -240.0 * (1 - k) ** 2
    v = u - T_IN
    return -0.4 * math.exp(-v * 2.4) * math.cos(v * 6.2), 0.0, 0.0


# ------------------------------------------------------------------ the room
def room(cv, t):
    wk = warmk(t)
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 900, 1400, [(*shade(BURG, 1.06), 1), (*shade(BURG, 0.72), 1), (*BURG_D, 1)], [0, 0.5, 1])))
    for i in range(14):                                           # faint wallpaper stripes
        x = 40 + i * 78
        A.stroke(cv, A.path([(x, 560), (x, 1180)], False, False), shade(BURG_D, 0.9), 1.4, 0.25)
    A.fill(cv, A.rrect(-200, 1180, W + 400, FLOOR_Y - 1180, 0), (0, 0, 0), shader=A.linear((0, 1180), (0, FLOOR_Y), [(*shade(BURG, 0.62), 1), (*shade(BURG_D, 0.9), 1)]))
    A.stroke(cv, A.path([(-20, 1180), (W + 20, 1180)], False, False), GOLD, 2.0, 0.5)
    for x in (40, 300, 560, 820):                                 # wainscot panels
        A.stroke(cv, A.rrect(x, 1210, 220, FLOOR_Y - 1250, 6), shade(BURG_D, 0.8), 2.0, 0.6)
        A.stroke(cv, A.rrect(x + 3, 1213, 214, FLOOR_Y - 1256, 5), shade(BURG, 1.1), 1.0, 0.25)
    # the floor: midnight tiles, wet
    A.fill(cv, A.rrect(-20, FLOOR_Y, W + 40, H - FLOOR_Y + 40, 0), (0, 0, 0), shader=A.linear((0, FLOOR_Y), (0, H), [(*shade(NAVY, 0.95), 1), (*NAVY_D, 1), (6, 8, 18, 1)], [0, 0.4, 1]))
    yy = FLOOR_Y; step = 26.0
    while yy < H + 100:
        A.stroke(cv, A.path([(-20, yy), (W + 20, yy)], False, False), shade(NAVY_D, 0.7), 1.4, 0.6); yy += step; step *= 1.3
    for k in range(-8, 9):
        A.stroke(cv, A.path([(540 + k * 90, FLOOR_Y), (540 + k * 460, H + 100)], False, False), shade(NAVY_D, 0.7), 1.3, 0.5)
    # a brass wall lamp, left, that glows once he arrives
    lx, ly = 200.0, 760.0
    A.fill(cv, A.circle(lx, ly + 40, 300), (255, 196, 120), 0.06 + 0.22 * wk, 80)
    A.fill(cv, A.rrect(lx - 8, ly - 10, 16, 70, 4), shade(GOLD, 0.7), 1.0)
    shade_p = skia.Path(); shade_p.moveTo(lx - 50, ly + 40); shade_p.lineTo(lx - 30, ly - 30); shade_p.lineTo(lx + 30, ly - 30); shade_p.lineTo(lx + 50, ly + 40); shade_p.close()
    A.fill(cv, shade_p, mixc((150, 120, 100), (255, 226, 170), 0.35 + 0.65 * wk), 1.0)
    A.stroke(cv, shade_p, GOLD, 2.0, 0.9)
    A.fill(cv, A.ellipse(lx, ly + 44, 52, 8), (255, 236, 190), 0.3 + 0.6 * wk, 4)


def clock(cv, t):
    x, y, R = CKX, CKY, CKR; wk = warmk(t)
    A.fill(cv, A.circle(x + 16, y + 22, R + 18), (10, 4, 8), 0.45, 22)
    A.fill(cv, A.circle(x, y, R + 18), (0, 0, 0), shader=A.linear((x - R, y - R), (x + R, y + R), [(*GOLD_L, 1), (*GOLD, 1), (*shade(GOLD, 0.45), 1)], [0, 0.45, 1]))
    A.fill(cv, A.circle(x, y, R), (0, 0, 0), shader=A.radial(x - 40, y - 60, R * 1.5, [(*IVORY, 1), (*shade(IVORY, 0.84), 1)]))
    for i in range(60):
        a = i / 60 * 2 * math.pi - math.pi / 2; big = i % 5 == 0
        r0 = R - 12; r1 = R - (32 if big else 20)
        A.stroke(cv, A.path([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], False, False), INK, 4.0 if big else 1.4, 0.85 if big else 0.5)
    for n, lab in ((0, "12"), (3, "3"), (6, "6"), (9, "9")):
        a = n / 12 * 2 * math.pi - math.pi / 2
        A.text_line(cv, lab, x + (R - 62) * math.cos(a), y + (R - 62) * math.sin(a) + 14, 40, INK, 0.9, face="SemiBold")
    m = clock_min(t); hr = 7 + m / 60
    ha = (hr % 12) / 12 * 2 * math.pi - math.pi / 2; ma = (m % 60) / 60 * 2 * math.pi - math.pi / 2
    if t >= T_EIGHT:                                              # the click onto twelve: a small mechanical overshoot
        u = t - T_EIGHT; ma = -math.pi / 2 + 0.05 * math.exp(-u * 14) * math.sin(u * 50)
    sa = seconds(t) / 60 * 2 * math.pi - math.pi / 2
    def hand(a, L_, w, col, tail=26):
        A.stroke(cv, A.path([(x - tail * math.cos(a), y - tail * math.sin(a)), (x + L_ * math.cos(a), y + L_ * math.sin(a))], False, False), (10, 6, 6), w + 2, 0.18, 4)
        A.stroke(cv, A.path([(x - tail * math.cos(a), y - tail * math.sin(a)), (x + L_ * math.cos(a), y + L_ * math.sin(a))], False, False), col, w, 1.0)
    hand(ha, R * 0.5, 10, NAVY_D); hand(ma, R * 0.78, 7, NAVY_D)
    hand(sa, R * 0.84, 2.4, BURG, 36)
    A.fill(cv, A.circle(x, y, 12), shade(GOLD, 0.9), 1.0); A.fill(cv, A.circle(x - 3, y - 3, 4), GOLD_L, 1.0)
    A.stroke(cv, A.path(A.arc(x, y, R - 6, math.pi * 1.05, math.pi * 1.45, 20), False), (255, 255, 255), 10, 0.18, 4)  # glass
    if t >= T_EIGHT:                                              # a ring of warm light at the chime
        u = (t - T_EIGHT) / 1.0
        if u < 1: A.stroke(cv, A.circle(x, y, R + 18 + 60 * eo(u)), GOLD_L, 3, 0.5 * (1 - u), 6)


def rail(cv, t):
    A.fill(cv, A.rrect(RX0 - 20, RAIL_Y - 18, RX1 - RX0 + 40, 36, 8), (0, 0, 0), shader=A.linear((0, RAIL_Y - 18), (0, RAIL_Y + 18), [(*shade(BURG, 0.7), 1), (*shade(BURG_D, 0.9), 1)]))
    A.fill(cv, A.rrect(RX0 - 20, RAIL_Y + 14, RX1 - RX0 + 40, 14, 4), (10, 4, 6), 0.4, 8)
    A.fill(cv, A.rrect(RX0, RAIL_Y - 6, RX1 - RX0, 12, 6), (0, 0, 0), shader=A.linear((0, RAIL_Y - 6), (0, RAIL_Y + 6), [(*GOLD_L, 1), (*GOLD, 1), (*shade(GOLD, 0.5), 1)]))
    for hx in (HOOK_HER, HOOK_HIS):                               # two brass hooks
        hk = skia.Path(); hk.moveTo(hx, RAIL_Y); hk.lineTo(hx, RAIL_Y + 30); hk.quadTo(hx, RAIL_Y + 52, hx + 22, RAIL_Y + 46)
        A.stroke(cv, hk, shade(GOLD, 0.85), 7); A.stroke(cv, hk, GOLD_L, 2, 0.6)
        A.fill(cv, A.circle(hx + 22, RAIL_Y + 44, 5), GOLD, 1.0)


def umbrella(cv, hx, ang, canopy, strap, wet, t, ph, ox=0.0, oy=0.0):
    """a closed umbrella hanging by its crook from a hook at (hx, RAIL_Y + 40); ang = swing about the hook."""
    py = RAIL_Y + 40
    cv.save(); cv.translate(hx + ox, py + oy); cv.rotate(math.degrees(ang)); cv.scale(US, US)
    # the crook handle (wood, gold band)
    crook = skia.Path(); crook.moveTo(0, 40); crook.lineTo(0, 10); crook.cubicTo(0, -26, 44, -26, 44, 6); crook.lineTo(44, 14)
    A.stroke(cv, crook, (58, 32, 22), 15); A.stroke(cv, crook, (120, 74, 48), 4, 0.6)
    A.fill(cv, A.rrect(-9, 40, 18, 16, 4), GOLD, 1.0)
    A.stroke(cv, A.path([(0, 56), (0, 90)], False, False), shade(GOLD, 0.6), 6)
    # the folded canopy: a long soft taper with pleats
    top, bot = 84.0, UMB_LEN - 30
    cp = skia.Path(); cp.moveTo(-6, top); cp.cubicTo(-46, top + 70, -40, bot - 120, -6, bot); cp.lineTo(6, bot); cp.cubicTo(40, bot - 120, 50, top + 70, 6, top); cp.close()
    A.fill(cv, A.rrect(-50 + 14, top + 20, 96, bot - top, 40), (6, 4, 8), 0.3, 14)
    A.fill(cv, cp, (0, 0, 0), shader=A.linear((-46, 0), (46, 0), [(*shade(canopy, 0.62), 1), (*shade(canopy, 1.08), 1), (*shade(canopy, 0.9), 1), (*shade(canopy, 0.55), 1)], [0, 0.35, 0.65, 1]))
    for dx in (-22, -8, 8, 22):
        A.stroke(cv, A.path([(dx * 0.2, top + 10), (dx, top + 120), (dx * 0.9, bot - 150), (dx * 0.15, bot - 10)], False), shade(canopy, 0.7), 1.6, 0.7)
    A.stroke(cv, A.path([(-14, top + 40), (-26, top + 160), (-14, bot - 80)], False), (255, 255, 255), 3, 0.18, 2)
    A.fill(cv, A.rrect(-30, top + 150, 60, 20, 6), strap, 1.0); A.fill(cv, A.circle(22, top + 160, 5), GOLD, 1.0)
    # rain on the canopy
    _r = np.random.default_rng(ph)
    for i in range(14):
        yy = _r.uniform(top + 30, bot - 30); xx = _r.uniform(-24, 24) * (1 - abs(yy - (top + bot) / 2) / (bot - top))
        A.fill(cv, A.ellipse(xx, yy, 2.4, 3.4), (255, 255, 255), 0.35 * wet)
    A.fill(cv, A.rrect(-4, bot, 8, 34, 3), shade(GOLD, 0.8), 1.0)
    cv.restore()
    # the tip in screen space (for drips)
    return hx + ox - math.sin(ang) * (UMB_LEN + 4) * US, py + oy + math.cos(ang) * (UMB_LEN + 4) * US


def drop_times(rate, t0, t1, ph):
    out, acc, t, dt = [], 0.35, t0, 1 / 240
    while t < t1:
        acc += rate(t) * dt; t += dt
        if acc >= 1: acc -= 1; out.append(t + 0.05 * math.sin(len(out) * 3.1 + ph))
    return out


def drips(cv, t, tip, times, pud):
    x, y = tip; g = 2400.0; fall = math.sqrt(2 * max(1.0, FLOOR_Y - y - 8) / g)
    for tf in times:
        u = t - tf
        if u < 0 or u > 0.25 + fall + 0.45: continue
        if u < 0.25: A.fill(cv, A.ellipse(x, y + 2 + 6 * (u / 0.25), 4, 5 + 2 * u), (220, 228, 250), 0.6, 1)   # swelling
        elif u < 0.25 + fall: A.fill(cv, A.ellipse(x, y + 8 + 0.5 * g * (u - 0.25) ** 2, 3, 7), (220, 228, 250), 0.55, 1)
        else:                                                     # a ring on the puddle
            v = cl((u - 0.25 - fall) / 0.45)
            A.stroke(cv, A.ellipse(x, FLOOR_Y + 10, 10 + 40 * v, 3 + 8 * v), (220, 228, 250), 1.6, 0.5 * (1 - v))
    A.fill(cv, A.ellipse(x, FLOOR_Y + 10, 26 + 80 * pud, 6 + 14 * pud), (150, 170, 220), 0.25 + 0.15 * pud, 3)
    A.fill(cv, A.ellipse(x - 10, FLOOR_Y + 7, 10 + 30 * pud, 2 + 3 * pud), (230, 236, 255), 0.25, 2)


HER_DROPS = drop_times(lambda t: 0.8 + 1.8 * cold(t), -1.0, DUR, 1.0)
HIS_DROPS = drop_times(lambda t: 1.3, T_SWING + 0.9, DUR, 2.0)


def scene(cv, t):
    room(cv, t); clock(cv, t); rail(cv, t)
    sw_her = 0.012 * math.sin(t * 1.3)
    pud_her = 0.15 + 0.85 * ss((t - 0.5) / 5.0)
    tip = umbrella(cv, HOOK_HER, sw_her, IVORY, BURG, 0.8, t, 3)
    drips(cv, t, tip, HER_DROPS, pud_her)
    sw = swing(t)
    if sw is not None:
        tip2 = umbrella(cv, HOOK_HIS, sw[0], NAVY, GOLD, 1.0, t, 8, sw[1], sw[2])
        if t > T_SWING + 0.6: drips(cv, t, tip2, HIS_DROPS, 0.12 + 0.3 * ss((t - T_SWING - 1) / 4))
    ck = cold(t)
    if ck > 0.01: cv.drawPaint(skia.Paint(Color=C((40, 70, 140), 0.22 * ck)))
    wk = warmk(t)
    if wk > 0.01: cv.drawPaint(skia.Paint(Shader=A.radial(400, 900, 900, [(255, 196, 120, 0.08 * wk), (255, 180, 110, 0.0)])))


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.2 + 0.04 * ss(t / DUR)
    cv.save(); cv.translate(540, 1090); cv.scale(z, z); cv.translate(-540, -1060)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 620), skia.Paint(Shader=A.linear((0, 160), (0, 620), [(*BURG_D, 0.0), (*shade(BURG, 0.8), 0.6), (*shade(BURG, 0.9), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L_, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 3.45:
            headline(cv, ["You say:"], 0.1, t, 330, (T["lead"],), L_, (IVORY,), 0, out=3.15)
            headline(cv, ["\u201cI\u2019ll be there around eight-ish.\u201d"], 0.8, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=3.15)
        if 3.35 < t < 5.6:
            headline(cv, ["Eight-ish becomes", "twenty to nine."], 3.4, t, 330, (T["lead"], T["emphasis"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 100, out=5.35, stagger=0.5)
        if 5.5 < t < 9.05:
            headline(cv, ["Say a time, and keep it:"], 5.5, t, 330, (T["lead"],), L_, (IVORY,), 0, out=8.8)
            headline(cv, ["\u201cEight o\u2019clock. See you there.\u201d"], 6.8, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=8.8)
        if 9.0 < t < 12.45:
            headline(cv, ["Vague feels casual."], 9.2, t, 330, (T["lead"],), L_, (IVORY,), 0, out=12.15)
            headline(cv, ["Keeping your word is attractive."], 10.4, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=12.15)
        if t > 12.35:
            headline(cv, ["Follow for more", "laws of attraction."], 12.4, t, 330, (T["cta_lead"], T["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
            a = ss((t - 13.1) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 506, 24, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
