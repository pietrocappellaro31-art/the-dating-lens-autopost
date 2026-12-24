"""LAW 7: ANSWER THE FEELING — object-led animated film for The Dating Lens. No hands, no people. Original artwork;
practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on a rain-fogged arched window in The Usual's room; the chat is written in the
condensation, her lines on the left, his on the right):
  BEFORE  She texts "ugh, Monday." He answers with his schedule ("Mine too. Gym at 7, meetings till 6, then emails.").
          The rain gets heavier, the glass greys, and the fog creeps back over his words until they are gone.
  AFTER   "Sounds like Monday owes you a dessert." The rain eases, the clouds part and warm evening light comes through;
          the drops on the glass turn gold (the film's signature move) and she writes back "ha, it really does."
  CLOSE   "Answer the feeling, not the facts."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (16, 24, 48); NIGHT = (12, 18, 38)
DUR = 14.2
SHOW_TEXT = True

WX0, WX1, WTOP, WBOT = 170.0, 910.0, 566.0, 1232.0          # the glass
WR = (WX1 - WX0) / 2; WCX, WCY = (WX0 + WX1) / 2, WTOP + WR
FS = 56
# (side, text, y, t0, t1): each line is drawn in the fog from left to right between t0 and t1
HER1 = ("her", "ugh, Monday.", 806.0, 0.45, 1.25)
WEAK = [("him", "Mine too. Gym at 7,", 896.0, 1.6, 2.35), ("him", "meetings till 6,", 966.0, 2.35, 2.95), ("him", "then emails.", 1036.0, 2.95, 3.4)]
STRONG = [("him", "Sounds like Monday", 906.0, 7.3, 8.05), ("him", "owes you a dessert.", 976.0, 8.05, 8.75)]
HER2 = ("her", "ha, it really does.", 1064.0, 9.35, 10.05)
T_HEAVY = 2.0           # the rain thickens while he lists facts
T_REFOG0, T_REFOG1 = 4.1, 5.6
T_CLEAR0, T_CLEAR1 = 8.2, 10.0


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def mixc(a, b, k): return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))


def arch_path(x0, x1, top, bot, inset=0.0):
    x0 += inset; x1 -= inset; top += inset; r = (x1 - x0) / 2
    p = skia.Path(); p.moveTo(x0, bot); p.lineTo(x0, top + r)
    p.arcTo(skia.Rect(x0, top, x1, top + 2 * r), 180, 180, False); p.lineTo(x1, bot); p.close(); return p


def rain_k(t): return 0.55 + 0.45 * ss((t - T_HEAVY) / 1.2) - 0.95 * ss((t - T_CLEAR0) / 1.6)
def clear_k(t): return ss((t - T_CLEAR0) / (T_CLEAR1 - T_CLEAR0))
def grey_k(t): return ss((t - T_HEAVY) / 1.5) * (1 - ss((t - 5.8) / 1.0))


# ------------------------------------------------------------------ outside: an evening city in the rain
_rng = np.random.default_rng(7)
ROOFS = []
x = WX0 - 40
while x < WX1 + 40:
    w = _rng.uniform(70, 150); h = _rng.uniform(40, 120); ROOFS.append((x, w, h, _rng.integers(0, 3))); x += w + _rng.uniform(-6, 10)
LIGHTS = [(_rng.uniform(WX0, WX1), _rng.uniform(1140, 1205), _rng.uniform(0, 1)) for _ in range(40)]
STREAKS = [(_rng.uniform(WX0 - 120, WX1), _rng.uniform(0, 1), _rng.uniform(0.7, 1.3), _rng.uniform(0.3, 1.0)) for _ in range(150)]
DROPS = [(_rng.uniform(WX0 + 10, WX1 - 10), _rng.uniform(WTOP + 60, WBOT - 20), _rng.uniform(3, 9), _rng.uniform(0, 1)) for _ in range(70)]
RUNS = [(_rng.uniform(WX0 + 30, WX1 - 30), _rng.uniform(0, 1), _rng.uniform(0.5, 1.0)) for _ in range(9)]


def outside(cv, t):
    ck = clear_k(t); g = grey_k(t)
    top = mixc(shade(NIGHT, 1.0 - 0.15 * g), (52, 40, 78), ck); mid = mixc(shade(NAVY, 0.9 - 0.15 * g), (150, 64, 66), ck)
    low = mixc(shade(NAVY, 1.15 - 0.2 * g), (236, 160, 96), ck)
    cv.drawPaint(skia.Paint(Shader=A.linear((0, WTOP), (0, 1150), [(*top, 1), (*mid, 1), (*low, 1)], [0, 0.6, 1])))
    # clouds: soft bands that part from the centre as the weather clears
    for i, (cy, rx, a0) in enumerate(((700, 300, 0.55), (790, 360, 0.5), (880, 260, 0.45), (960, 330, 0.35))):
        off = (180 + 60 * i) * eio(ck) + 8 * math.sin(t * 0.4 + i)
        col = mixc((70, 76, 104), (120, 70, 80), ck)
        for side in (-1, 1):
            A.fill(cv, A.ellipse(WCX + side * (140 + off) + 30 * math.sin(i * 2.1), cy, rx, 44 + 8 * i), col, a0 * (1 - 0.45 * ck), 30)
    # the low warm sun behind the roofs once it clears
    if ck > 0: A.fill(cv, A.circle(WCX + 60, 1090, 120), (255, 214, 150), 0.55 * ck, 40)
    # roofs
    for (x0, w, h, kind) in ROOFS:
        y0 = 1214 - h
        A.fill(cv, A.rrect(x0, y0, w, h + 40, 2), mixc(shade(NAVY_D, 0.9), (60, 22, 34), ck), 1.0)
        if kind == 1: A.fill(cv, A.path([(x0, y0 + 1), (x0 + w / 2, y0 - 34), (x0 + w, y0 + 1)], True, False), mixc(shade(NAVY_D, 0.9), (60, 22, 34), ck), 1.0)
        if kind == 2: A.fill(cv, A.rrect(x0 + w * 0.6, y0 - 30, 14, 32, 2), mixc(shade(NAVY_D, 0.9), (60, 22, 34), ck), 1.0)
    for (lx, ly, ph) in LIGHTS:
        on = 0.45 + 0.35 * ck if ph < 0.6 + 0.3 * ck else 0.0
        if on: A.fill(cv, A.rrect(lx, ly, 9, 12, 1), (255, 206, 130), on)
    # falling rain
    rk = max(0.0, rain_k(t))
    if rk > 0.01:
        for (sx, ph, sp, al) in STREAKS:
            y = WTOP - 80 + ((ph + t * 1.25 * sp) % 1.0) * (WBOT - WTOP + 160); xx = sx + (y - WTOP) * 0.12
            A.stroke(cv, A.path([(xx, y), (xx + 7, y + 56)], False, False), (190, 204, 230), 1.6, 0.30 * al * rk)


# ------------------------------------------------------------------ the fogged glass and the writing in it
WET = []   # the written lines of this frame, re-inked as darker wet glass so they stay legible on a bright sky


def fog_layer(t):
    """the condensation as its own layer: written lines are wiped out of it (DstOut), and fog slowly re-forms over them."""
    s = skia.Surface(W, H); cv = s.getCanvas(); g = grey_k(t); ck = clear_k(t)
    glass = arch_path(WX0, WX1, WTOP, WBOT)
    fogc = mixc(mixc((206, 210, 222), (176, 180, 192), g), (246, 222, 196), ck)
    A.fill(cv, glass, fogc, 0.62 + 0.12 * g - 0.1 * ck)
    A.fill(cv, glass, (0, 0, 0), shader=A.radial(WCX, WBOT - 60, 520, [(255, 255, 255, 0.10), (255, 255, 255, 0.0)]))
    # the warm light clears a soft window in the fog from the bottom up
    if ck > 0:
        er = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut, Color=C((0, 0, 0), 0.38 * ck))
        er.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 60)); cv.drawOval(skia.Rect(WX0 - 60, 1060 - 260 * ck, WX1 + 60, 1340), er)
    WET.clear()
    lines = [HER1] + WEAK + STRONG + [HER2]
    for (side, s_, y, t0, t1) in lines:
        if t < t0: continue
        f = skia.Font(A.TF["SemiBoldItalic"], FS); w = f.measureText(s_)
        x0 = WX0 + 52 if side == "her" else WX1 - 52 - w
        if side == "her" and y < 860: x0 = WX0 + 70
        reveal = cl((t - t0) / (t1 - t0)); keep = 1.0
        if (side, s_) in [(a, b) for a, b, *_ in WEAK]: keep = 1 - ss((t - T_REFOG0 - 0.25 * WEAK.index(next(l for l in WEAK if l[1] == s_))) / (T_REFOG1 - T_REFOG0 - 0.5))
        if keep <= 0.01: continue
        cv.save(); cv.clipRect(skia.Rect(x0 - 10, y - FS, x0 - 10 + (w + 20) * reveal, y + FS * 0.5))
        er = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut, Color=C((0, 0, 0), 0.94 * keep))
        er.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.4 + 3.0 * (1 - keep)))
        cv.drawString(s_, x0, y, f, er)
        WET.append((s_, x0, y, keep, reveal, w))
        cv.restore()
        # little drips run down from the bottom of a finished line
        if False:
            for k in range(3):
                dx = x0 + w * (0.18 + 0.31 * k) + 7 * math.sin(len(s_) + k)
                ln = 18 * ss((t - t1 - 0.2 - 0.3 * k) / 1.6) * keep
                if ln > 1:
                    dp = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut, Color=C((0, 0, 0), 0.85 * keep), Style=skia.Paint.kStroke_Style, StrokeWidth=2.6, StrokeCap=skia.Paint.kRound_Cap)
                    cv.drawLine(dx, y + 10, dx, y + 10 + ln, dp)
    return s.makeImageSnapshot()


def drops(cv, t):
    """beads of water on the glass: cool and grey in the rain, gold once the evening light comes through."""
    ck = clear_k(t)
    for (dx, dy, r, ph) in DROPS:
        if not A.in_poly(dx, dy, ARCH_POLY) or any(y - FS - 6 < dy < y + 22 for (_, _, y, _, _) in [HER1] + WEAK + STRONG + [HER2]): continue
        col = mixc((200, 212, 232), (255, 214, 150), ck)
        A.fill(cv, A.circle(dx + 1, dy + 2, r), (10, 12, 24), 0.22)
        A.fill(cv, A.circle(dx, dy, r), col, 0.35 + 0.12 * ck)
        A.fill(cv, A.circle(dx - r * 0.35, dy - r * 0.35, r * 0.35), (255, 250, 236), 0.55)
    rk = max(0.0, rain_k(t))
    for (rx, ph, sp) in RUNS:                                   # a few drops running down the pane
        u = (ph + t * 0.18 * sp) % 1.0; y = WTOP + 120 + u * (WBOT - WTOP - 140)
        if not A.in_poly(rx, y, ARCH_POLY): continue
        a = min(1.0, rk + 0.3)
        A.stroke(cv, A.path([(rx, y - 70 * a), (rx + 2, y)], False, False), mixc((210, 220, 236), (255, 214, 150), ck), 3.0, 0.25 * a)
        A.fill(cv, A.circle(rx + 2, y + 2, 6), mixc((210, 220, 236), (255, 214, 150), ck), 0.5 * a)


ARCH_POLY = np.array([(WX0, WBOT)] + [(WCX + WR * math.cos(a), WCY + WR * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 40)] + [(WX1, WBOT)])


# ------------------------------------------------------------------ the room
def room(cv, t):
    ck = clear_k(t); g = grey_k(t)
    k = 1.0 - 0.1 * g
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 1000, 1500, [(*shade(BURG, 1.2 * k), 1), (*shade(BURG, k), 1), (*BURG_D, 1)], [0, 0.45, 1])))
    for r, al in ((470, 0.10), (560, 0.07)):
        A.stroke(cv, A.path(A.arc(WCX, WCY, r, math.pi, 2 * math.pi, 90), False), GOLD, 1.4, al)
    # warm evening light falling into the room through the window
    if ck > 0: cv.drawPaint(skia.Paint(Shader=A.radial(WCX, 1100, 900, [(255, 196, 130, 0.22 * ck), (255, 180, 110, 0.0)])))
    # the window's wooden frame
    A.fill(cv, arch_path(WX0 - 30, WX1 + 30, WTOP - 30, WBOT + 6), (12, 4, 8), 0.45, 26)
    A.fill(cv, arch_path(WX0 - 30, WX1 + 30, WTOP - 30, WBOT + 6), (0, 0, 0), shader=A.linear((WX0, 0), (WX1, 0), [(*shade(BURG_D, 1.3), 1), (*shade(BURG_D, 1.0), 1), (*shade(BURG_D, 0.8), 1)]))
    A.stroke(cv, arch_path(WX0 - 30, WX1 + 30, WTOP - 30, WBOT + 6), GOLD, 2.4, 0.8)
    glass = arch_path(WX0, WX1, WTOP, WBOT)
    cv.save(); cv.clipPath(glass, doAntiAlias=True)
    outside(cv, t)
    cv.drawImage(fog_layer(t), 0, 0)
    f = skia.Font(A.TF["SemiBoldItalic"], FS)
    for (s_, x0, y, keep, reveal, w) in WET:
        cv.save(); cv.clipRect(skia.Rect(x0 - 10, y - FS, x0 - 10 + (w + 20) * reveal, y + FS * 0.5))
        cv.drawString(s_, x0, y, f, skia.Paint(AntiAlias=True, Color=C(NAVY_D, 0.5 * keep), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.0 + 3.0 * (1 - keep))))
        cv.restore()
    drops(cv, t)
    A.fill(cv, glass, (0, 0, 0), shader=A.linear((WX0, WTOP), (WX1, WBOT), [(255, 255, 255, 0.05), (255, 255, 255, 0.0), (255, 255, 255, 0.03)], [0, 0.5, 1]))
    cv.restore()
    A.stroke(cv, glass, GOLD_L, 1.6, 0.55)
    # the sill
    A.fill(cv, A.rrect(WX0 - 70, WBOT, WX1 - WX0 + 140, 40, 6), (0, 0, 0), shader=A.linear((0, WBOT), (0, WBOT + 40), [(*shade(IVORY, 0.92), 1), (*shade(IVORY, 0.7), 1)]))
    A.fill(cv, A.rrect(WX0 - 70, WBOT, WX1 - WX0 + 140, 40, 6), (255, 200, 140), 0.18 * ck)
    A.fill(cv, A.rrect(WX0 - 60, WBOT + 40, WX1 - WX0 + 120, 26, 4), (12, 4, 8), 0.4, 14)
    # wall below
    A.fill(cv, A.rrect(-100, WBOT + 60, W + 200, 900, 0), (0, 0, 0), shader=A.linear((0, WBOT + 60), (0, H), [(*shade(BURG, 0.75), 1), (*BURG_D, 1)]))
    cup(cv, t)


def cup(cv, t):
    """a small ivory cup of tea on the sill, steam curling up in front of the glass."""
    ck = clear_k(t); cx, by = 806.0, WBOT + 2
    A.fill(cv, A.ellipse(cx + 6, by, 70, 10), (12, 4, 8), 0.45, 6)
    A.fill(cv, A.ellipse(cx, by - 4, 64, 11), shade(IVORY, 0.85), 1.0)
    body = skia.Path(); body.moveTo(cx - 52, by - 84); body.cubicTo(cx - 52, by - 20, cx - 34, by - 8, cx, by - 8); body.cubicTo(cx + 34, by - 8, cx + 52, by - 20, cx + 52, by - 84); body.close()
    A.fill(cv, body, (0, 0, 0), shader=A.linear((cx - 52, 0), (cx + 52, 0), [(*shade(IVORY, 0.8), 1), (*IVORY, 1), (*shade(IVORY, 0.72), 1)], [0, 0.4, 1]))
    A.fill(cv, body, (255, 196, 130), 0.14 * ck)
    A.stroke(cv, A.path([(cx + 50, by - 72), (cx + 74, by - 66), (cx + 72, by - 40), (cx + 44, by - 34)], False), shade(IVORY, 0.85), 7, 1.0)
    A.fill(cv, A.ellipse(cx, by - 84, 52, 10), shade(IVORY, 0.95), 1.0); A.fill(cv, A.ellipse(cx, by - 83, 44, 7), (150, 92, 52), 1.0)
    A.stroke(cv, A.path([(cx - 50, by - 60), (cx + 50, by - 60)], False, False), GOLD, 2.0, 0.8)
    for j in range(3):                                          # steam
        ph = t * 0.9 + j * 2.1; us = np.linspace(0, 1, 26)
        pts = [(cx - 12 + 12 * j + 16 * u * math.sin(ph + u * 5.0), by - 96 - 150 * u) for u in us]
        A.stroke(cv, A.path(pts, False), (255, 248, 236), 6 - j, 0.10 + 0.04 * ck, 4)


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.0 + 0.03 * ss(t / DUR)
    cv.save(); cv.translate(540, 1000); cv.scale(z, z); cv.translate(-540, -1000)
    room(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 560), skia.Paint(Shader=A.linear((0, 160), (0, 560), [(*BURG_D, 0.0), (*shade(BURG, 0.9), 0.7), (*shade(BURG, 0.95), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 3.55:
            headline(cv, ["She texts \u201cugh, Monday.\u201d"], -0.3, t, 330, (T["lead"],), L, (IVORY,), 0, out=3.3)
            headline(cv, ["You send your schedule."], 1.6, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=3.3)
        if 3.4 < t < 6.05:
            headline(cv, ["That answers the facts,"], 3.5, t, 330, (T["lead"],), L, (IVORY,), 0, out=5.8)
            headline(cv, ["not the feeling."], 4.45, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=5.8)
        if 5.9 < t < 9.7:
            headline(cv, ["Reply to how she feels."], 6.0, t, 330, (T["lead"],), L, (IVORY,), 0, out=9.45)
        if 9.6 < t < 11.95:
            headline(cv, ["Answer the feeling,"], 9.75, t, 330, (T["lead"],), L, (IVORY,), 0, out=11.65)
            headline(cv, ["not the facts."], 10.75, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=11.65)
        if t > 11.85:
            headline(cv, ["Follow for more", "laws of attraction."], 11.95, t, 330, (T["cta_lead"], T["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
            a = ss((t - 12.65) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 506, 24, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
