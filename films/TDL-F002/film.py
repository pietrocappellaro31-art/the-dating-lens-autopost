"""THE INVITATION — object-led animated film for The Dating Lens. No hands, no people. Original artwork; practical guidance,
no research claim.

Mechanism (before -> after, one causal chain):
  BEFORE  "We should hang out sometime."  A desk calendar flips through a whole week on its own; the envelope beside it
          stays sealed. Sometime rarely comes.
  AFTER   "Make it easy to say yes."  The envelope opens, a card rises and writes itself: Thursday, 7 pm / Coffee at the
          corner café? / No pressure if the week is full. Because the card names a day, the calendar answers: two
          deliberate flips land on THU and the plan appears on the page in gold ink.
  CLOSE   "Clear is kind. Clear is confident."  CTA: save this for your next invitation.
Same world as The Usual: burgundy room, gold arch, polished floor, warm practical light.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (16, 24, 48); PAPER = (240, 231, 214); PAPER_D = (214, 201, 180); INK = (40, 46, 74)
DUR = 12.0
GROUND = 1440.0
ARCH = dict(x0=90.0, x1=990.0, top=GROUND + 34 - 280.0 * 900.0 / 270.0, bot=GROUND + 34)
SHOW_TEXT = True      # the cover renders the illustration without the film's running text


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)


def arch_path(x0, x1, top, bot, inset=0.0):
    x0 += inset; x1 -= inset; top += inset; r = (x1 - x0) / 2; cx = (x0 + x1) / 2
    p = skia.Path(); p.moveTo(x0, bot); p.lineTo(x0, top + r)
    p.arcTo(skia.Rect(x0, top, x1, top + 2 * r), 180, 180, False); p.lineTo(x1, bot); p.close(); return p


def room(cv, warm):
    """The Usual's room: burgundy, gold arch, polished floor; `warm` (0..1) is the practical light coming up."""
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 1000, 1500, [(*shade(BURG, 1.22), 1), (*BURG, 1), (*BURG_D, 1)], [0, 0.45, 1])))
    ap = arch_path(**ARCH)
    A.fill(cv, ap, (0, 0, 0), 1.0, shader=A.radial(540, 1080, 760, [(*shade(BURG, 1.45), 1), (*shade(BURG, 1.12), 1), (*shade(BURG, 0.92), 1)], [0, 0.6, 1]))
    for r, al in ((520, 0.10), (640, 0.07), (760, 0.05)):
        A.stroke(cv, A.path(A.arc(540, GROUND, r, math.pi, 2 * math.pi, 90), False), GOLD, 1.4, al)
    A.fill(cv, ap, (0, 0, 0), shader=A.radial(560, 1230, 640, [(255, 204, 146, 0.10 + 0.22 * warm), (255, 190, 130, 0.0)]))
    A.stroke(cv, ap, GOLD, 2.6, 0.75); A.stroke(cv, arch_path(**ARCH, inset=-16), GOLD, 1.0, 0.35)
    A.fill(cv, A.rrect(-700, GROUND, W + 1400, 3000, 0), (0, 0, 0), shader=A.linear((0, GROUND), (0, H), [(*shade(BURG, 0.78), 1), (*BURG_D, 1)]))


# ------------------------------------------------------------------ the calendar
CAL_X, CAL_W, CAL_TOP, CAL_H = 318.0, 300.0, 1098.0, 300.0
PAGES = [("MON", 8), ("TUE", 9), ("WED", 10), ("THU", 11), ("FRI", 12), ("SAT", 13), ("SUN", 14),
         ("MON", 15), ("TUE", 16), ("WED", 17), ("THU", 18)]
FLIPS = [0.42, 0.80, 1.16, 1.50, 1.82, 2.12, 2.40,          # a week passes; nothing happens
         5.62, 5.92, 6.24]                                   # the card names Thursday: the calendar answers
FLIP_D = 0.30
T_INK = 6.62                                                  # the plan appears on Thursday's page


def cal_state(t):
    """index of the page on top and the flip progress (0..1) of that page, or None if resting."""
    idx = 0
    for k, f in enumerate(FLIPS):
        if t >= f + FLIP_D: idx = k + 1
        elif t >= f: return k, (t - f) / FLIP_D
    return idx, None


def page(cv, day, num, x, top, w, h, ink=0.0):
    A.fill(cv, A.rrect(x - w / 2, top, w, h, 10), PAPER, 1.0)
    A.fill(cv, A.rrect(x - w / 2, top, w, h, 10), (0, 0, 0), shader=A.linear((0, top), (0, top + h), [(255, 255, 255, 0.10), (90, 70, 50, 0.10)]))
    band = skia.Path(); band.addRRect(skia.RRect.MakeRectXY(skia.Rect(x - w / 2, top, x + w / 2, top + 64), 10, 10))
    A.fill(cv, band, BURG, 1.0); A.fill(cv, A.rrect(x - w / 2, top + 40, w, 24, 0), BURG, 1.0)
    A.text_line(cv, day, x, top + 44, 26, IVORY, 0.95, face="Inter", track=5)
    A.text_line(cv, str(num), x, top + 196, 132, NAVY, 1.0, face="SemiBold")
    A.text_line(cv, "DECEMBER", x, top + h - 22, 17, GOLD, 0.9, face="Inter", track=4)
    if ink > 0:                                               # the plan, written in gold ink on Thursday
        A.text_line(cv, "7 pm · coffee", x, top + 246, 30, shade(GOLD, 0.86), ink, face="SemiBoldItalic")
        L = 150 * ink; A.stroke(cv, A.path([(x - L / 2, top + 258), (x + L / 2, top + 258)], False, False), GOLD, 1.6, 0.8 * ink)


def calendar(cv, t):
    x, w, top, h = CAL_X, CAL_W, CAL_TOP, CAL_H
    # easel back and base board (midnight blue with a gold edge)
    back = A.path([(x - w / 2 - 6, GROUND), (x - w / 2 + 14, top - 8), (x + w / 2 - 14, top - 8), (x + w / 2 + 6, GROUND)], True, False)
    A.fill(cv, back, NAVY_D, 1.0); A.stroke(cv, back, GOLD, 1.2, 0.35)
    A.fill(cv, A.rrect(x - w / 2 - 18, GROUND - 22, w + 36, 22, 6), NAVY, 1.0)
    A.stroke(cv, A.path([(x - w / 2 - 14, GROUND - 21), (x + w / 2 + 14, GROUND - 21)], False, False), GOLD, 1.4, 0.55)
    idx, prog = cal_state(t)
    # page stack edges (thickness)
    for k in range(3, 0, -1):
        A.fill(cv, A.rrect(x - w / 2 + 2, top + 4 * k, w - 4, h, 10), shade(PAPER_D, 1 - 0.05 * k), 1.0)
    nxt = idx + 1 if prog is not None else idx
    ink_k = ss((t - T_INK) / 0.55) if PAGES[min(nxt, len(PAGES) - 1)] == ("THU", 18) or idx == len(PAGES) - 1 else 0.0
    under = PAGES[min(nxt, len(PAGES) - 1)]
    page(cv, under[0], under[1], x, top, w, h, ink=ink_k if under == ("THU", 18) else 0.0)
    if prog is not None:                                      # the top page turns over the binding, foreshortened like paper
        th = eio(prog) * math.pi; s = math.cos(th)
        if s > 0.02:
            cv.save(); cv.translate(0, top); cv.scale(1, s); cv.translate(0, -top)
            day, num = PAGES[idx]; page(cv, day, num, x, top, w, h)
            cv.restore()
            A.fill(cv, A.rrect(x - w / 2, top, w, h * s, 10), (20, 10, 20), 0.35 * (1 - s))
            A.fill(cv, A.rrect(x - w / 2, top + h * s - 6, w, 16, 6), (20, 8, 12), 0.18 * s, 6)     # the lifting edge's shadow
        else:                                                 # past vertical: the page is going over the top, seen edge-on
            A.fill(cv, A.rrect(x - w / 2, top - 6 - 26 * (-s), w, 6 + 26 * (-s), 4), shade(PAPER_D, 0.9), 0.9 * (1 + s * 0.5))
    # binding rings
    for rx in (-96, -32, 32, 96):
        A.stroke(cv, A.ellipse(x + rx, top + 2, 9, 15), GOLD_L, 3.2, 0.95); A.stroke(cv, A.ellipse(x + rx - 1, top + 1, 6, 11), (120, 86, 40), 1.0, 0.6)


# ------------------------------------------------------------------ the envelope and the card
ENV_X, ENV_W, ENV_H = 760.0, 380.0, 236.0
ENV_TOP = GROUND - 28 - ENV_H
T_FLAP0, T_FLAP1 = 3.55, 4.35
T_CARD0, T_CARD1 = 4.30, 5.40
CARD_W, CARD_H, CARD_RISE = 336.0, 318.0, 268.0
CARD_LINES = [(5.30, "Thursday, 7 pm", 44, "SemiBoldItalic", INK), (5.78, "Coffee at the corner café?", 29, "SemiBold", INK),
              (6.30, "No pressure if the week is full.", 23, "Italic", shade(INK, 1.25))]


def holder(cv):
    """a small brass card holder the envelope stands in"""
    x0, x1 = ENV_X - ENV_W / 2 - 14, ENV_X + ENV_W / 2 + 14
    A.fill(cv, A.rrect(x0, GROUND - 30, x1 - x0, 30, 7), (0, 0, 0), shader=A.linear((0, GROUND - 30), (0, GROUND), [(*GOLD_L, 1), (*GOLD, 1), (120, 84, 40, 1)]))
    A.stroke(cv, A.path([(x0 + 8, GROUND - 26), (x1 - 8, GROUND - 26)], False, False), (255, 240, 200), 1.2, 0.6)


def flap_path(k):
    """k: 0 closed (apex down over the front) .. 1 open (apex up behind the card)"""
    a = math.cos(k * math.pi)                                 # +1 down, -1 up
    x0, x1 = ENV_X - ENV_W / 2, ENV_X + ENV_W / 2
    return A.path([(x0, ENV_TOP), (ENV_X, ENV_TOP + 142 * a), (x1, ENV_TOP)], True, False), a


def flap(cv, k):
    p, a = flap_path(k)
    if a > 0:
        A.fill(cv, p, shade(PAPER, 0.97), 1.0); A.fill(cv, p, (0, 0, 0), shader=A.linear((0, ENV_TOP), (0, ENV_TOP + 142), [(255, 255, 255, 0.06), (80, 60, 40, 0.12)]))
    else:
        A.fill(cv, p, shade(PAPER_D, 0.92), 1.0)              # its inside, seen as it stands open
    A.stroke(cv, p, shade(PAPER_D, 0.8), 1.2, 0.7)
    sy = ENV_TOP + 142 * a - 22 * a                           # the gold seal rides on the flap's tip
    r = 25 * (0.55 + 0.45 * abs(a))
    if abs(a) > 0.08:
        A.fill(cv, A.ellipse(ENV_X, sy, r, r * abs(a) ** 0.3), GOLD, 1.0)
        A.fill(cv, A.ellipse(ENV_X - r * 0.25, sy - r * 0.25, r * 0.45, r * 0.3), GOLD_L, 0.6)
        A.stroke(cv, A.ellipse(ENV_X, sy, r * 0.72, r * 0.72 * abs(a) ** 0.3), (130, 92, 44), 1.2, 0.7)


def card(cv, t):
    k = eio((t - T_CARD0) / (T_CARD1 - T_CARD0))
    if k <= 0: return
    cx = ENV_X; top = ENV_TOP + 14 - CARD_RISE * k
    A.fill(cv, A.rrect(cx - CARD_W / 2, top, CARD_W, CARD_H, 8), IVORY, 1.0)
    A.fill(cv, A.rrect(cx - CARD_W / 2, top, CARD_W, CARD_H, 8), (0, 0, 0), shader=A.linear((0, top), (0, top + CARD_H), [(255, 255, 255, 0.10), (120, 90, 60, 0.10)]))
    A.stroke(cv, A.rrect(cx - CARD_W / 2 + 12, top + 12, CARD_W - 24, CARD_H - 24, 4), GOLD, 1.4, 0.8)
    for i, (t0, s_, size, face, col) in enumerate(CARD_LINES):
        a = ss((t - t0) / 0.45)
        if a > 0: A.text_line(cv, s_, cx, top + 70 + 52 * i + (14 if i == 2 else 0) + 6 * (1 - a), A.fit(s_, size, face, CARD_W - 56), col, a, face=face)
    a = ss((t - 5.95) / 0.4)
    if a > 0: A.stroke(cv, A.path([(cx - 40, top + 132), (cx + 40, top + 132)], False, False), GOLD, 1.2, 0.8 * a)


def envelope(cv, t):
    k = eio((t - T_FLAP0) / (T_FLAP1 - T_FLAP0))
    x0 = ENV_X - ENV_W / 2
    A.fill(cv, A.rrect(x0, ENV_TOP, ENV_W, ENV_H, 4), shade(PAPER_D, 0.86), 1.0)          # inside of the back
    if k >= 0.5: flap(cv, k)                                   # open: stands behind the card
    card(cv, t)
    front = A.path([(x0, ENV_TOP + 6), (ENV_X, ENV_TOP + 128), (x0 + ENV_W, ENV_TOP + 6), (x0 + ENV_W, ENV_TOP + ENV_H), (x0, ENV_TOP + ENV_H)], True, False)
    A.fill(cv, front, PAPER, 1.0)
    A.fill(cv, front, (0, 0, 0), shader=A.linear((0, ENV_TOP), (0, ENV_TOP + ENV_H), [(255, 255, 255, 0.08), (90, 66, 44, 0.14)]))
    A.stroke(cv, A.path([(x0 + 4, ENV_TOP + 10), (ENV_X, ENV_TOP + 128), (x0 + ENV_W - 4, ENV_TOP + 10)], False, False), shade(PAPER_D, 0.78), 1.4, 0.65)
    A.stroke(cv, A.path([(x0 + 2, ENV_TOP + ENV_H - 2), (ENV_X - 60, ENV_TOP + 140)], False, False), shade(PAPER_D, 0.85), 1.0, 0.35)
    A.stroke(cv, A.path([(x0 + ENV_W - 2, ENV_TOP + ENV_H - 2), (ENV_X + 60, ENV_TOP + 140)], False, False), shade(PAPER_D, 0.85), 1.0, 0.35)
    if k < 0.5: flap(cv, k)                                    # closed: lies over the front
    holder(cv)


def objects(cv, t):
    calendar(cv, t); envelope(cv, t)


def contact_shadows(cv, warm):
    A.fill(cv, A.ellipse(CAL_X, GROUND + 4, 200, 16), (16, 4, 8), 0.55, 10)
    A.fill(cv, A.ellipse(ENV_X, GROUND + 4, 230, 14), (16, 4, 8), 0.55, 10)
    A.fill(cv, A.ellipse(540, GROUND - 160, 460, 220), (255, 214, 160), 0.05 + 0.06 * warm, 90)


def scene(cv, t):
    warm = ss((t - 4.4) / 2.2)
    room(cv, warm)
    # mirror on the polished floor
    cv.save(); cv.clipRect(skia.Rect(0, GROUND + 2, W, H))
    cv.saveLayerAlpha(None, 28); cv.translate(0, 2 * GROUND + 4); cv.scale(1, -1); objects(cv, t); cv.restore()
    cv.drawRect(skia.Rect(0, GROUND, W, H), skia.Paint(Shader=A.linear((0, GROUND), (0, GROUND + 380), [(*shade(BURG, 0.62), 0.0), (*BURG_D, 0.85)])))
    cv.restore()
    contact_shadows(cv, warm)
    objects(cv, t)
    A.fill(cv, A.rrect(0, 0, W, H, 0), (0, 0, 0), shader=A.radial(560, 1240, 900, [(255, 206, 150, 0.06 + 0.05 * warm), (0, 0, 0, 0.0)]))


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    z = 1.28 * (1.0 + 0.035 * ss(t / DUR))                      # framed close on the two objects; one slow, restrained push
    cv.save(); cv.translate(540, 1300); cv.scale(z, z); cv.translate(-559, -1300)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:                                               # a soft veil so the arch's gold line never crosses the words
        cv.drawRect(skia.Rect(0, 0, W, 640), skia.Paint(Shader=A.linear((0, 180), (0, 640), [(*BURG_D, 0.0), (*shade(BURG, 0.9), 0.78), (*shade(BURG, 0.95), 0.0)], [0, 0.45, 1])))
        T = A.TYPE
        if t < 3.2:
            headline(cv, ["\u201cWe should hang out sometime.\u201d"], -0.3, t, 330, (T["lead"],), ("SemiBoldItalic",), (IVORY,), 0, out=2.85)
            headline(cv, ["Sometime rarely comes."], 1.0, t, 430, (T["emphasis"],), ("SemiBoldItalic",), (GOLD_L,), 0, out=2.85)
        if 3.0 < t < 8.8:
            headline(cv, ["Make it easy to say yes."], 3.15, t, 330, (T["lead"],), ("SemiBold",), (IVORY,), 0, out=8.45)
            headline(cv, ["Name the day. Name the place."], 6.05, t, 430, (T["emphasis"],), ("SemiBoldItalic",), (GOLD_L,), 0, out=8.45)
        if 8.6 < t < 10.25:
            headline(cv, ["Clear is kind."], 8.75, t, 330, (T["lead"],), ("SemiBold",), (IVORY,), 0, out=9.95)
            headline(cv, ["Clear is confident."], 9.05, t, 430, (T["emphasis"],), ("SemiBoldItalic",), (GOLD_L,), 0, out=9.95)
        if t > 10.1:
            headline(cv, ["Save this for your", "next invitation."], 10.2, t, 330, (T["cta_lead"], T["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
            a = ss((t - 10.9) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 506, 24, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
