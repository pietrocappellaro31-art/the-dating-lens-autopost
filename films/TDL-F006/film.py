"""LAW 5: ONE MESSAGE, THEN LIVE YOUR LIFE — object-led animated film for The Dating Lens. No hands, no people. Original
artwork; practical guidance, no research claim.

Mechanism (before -> after, one causal chain, on the table of The Usual's room):
  BEFORE  Her last message was Tuesday. He sends "hey?", "hello?", "did I do something?" on three days; each send jolts the
          phone, the screen dims, the bubbles pile up. "Double texting feels like a chase."
  REWIND  The three bubbles pop back out, newest first.
  AFTER   One light message goes out. The phone lies down, face to the table, and slides aside; his life fills the table:
          a stack of books, two concert tickets fluttering down onto them, a cup of coffee whose steam rises (the film's
          signature move). Later the face-down phone glows softly at its edges: a reply, waiting. He is in no hurry.
  CLOSE   "Her reply can wait. Your life won't."  CTA: follow for more laws of attraction.
"""
import math, sys, numpy as np, skia
import art as A
from art import W, H, C, cl, ss, eo, eio, lerp

BURG = (104, 26, 38); BURG_D = (50, 12, 20); IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150)
NAVY = (30, 44, 82); NAVY_D = (16, 24, 48); NIGHT = (14, 20, 40); INK = (40, 46, 74)
DUR = 14.3
GROUND = 1440.0
ARCH = dict(x0=90.0, x1=990.0, top=GROUND + 34 - 280.0 * 900.0 / 270.0, bot=GROUND + 34)
SHOW_TEXT = True

# ------------------------------------------------------------------ the phone
PX0, PX1, PTOP, PBOT, PR = 320.0, 760.0, 600.0, 1418.0, 62.0
PW = PX1 - PX0
SX0, SX1, STOP, SBOT = PX0 + 18, PX1 - 18, PTOP + 18, PBOT - 18
HEAD_H = 112.0; BAR_H = 92.0
CHAT_TOP, CHAT_BOT = STOP + HEAD_H, SBOT - BAR_H
BUB_MAX = 340.0; PAD_X, PAD_Y = 22.0, 17.0
FS = 31; LH = 40.0
SLAB = 30.0                                  # the phone's thickness when it lies on the table

HER = "haha that's so true"
CHASE = [("Wed 9:14 pm", "hey?", 1.6), ("Thu 8:02 pm", "hello?", 2.2), ("Fri 10:41 pm", "did I do something?", 2.8)]
LIGHT = "Hope your week's been good! Tell me about the trip."
T_DEL0, T_DEL1 = 4.9, 5.4
T_S0, T_S1 = 5.6, 6.35
T_LIE0, T_LIE1 = 6.85, 7.45
T_SLIDE0, T_SLIDE1 = 7.4, 7.95
T_BOOKS, T_CUP, T_TICK = 7.55, 7.75, 8.05
T_ZOOM0, T_ZOOM1 = 7.2, 8.5
T_GLOW = 9.1


def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)


def arch_path(x0, x1, top, bot, inset=0.0):
    x0 += inset; x1 -= inset; top += inset; r = (x1 - x0) / 2
    p = skia.Path(); p.moveTo(x0, bot); p.lineTo(x0, top + r)
    p.arcTo(skia.Rect(x0, top, x1, top + 2 * r), 180, 180, False); p.lineTo(x1, bot); p.close(); return p


def warm_k(t): return ss((t - T_BOOKS) / 1.6)


def room(cv, t):
    w = warm_k(t); dim = ss((t - 3.0) / 0.8) * (1 - ss((t - T_DEL0) / 0.5)); k = 1.0 - 0.12 * dim
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 1000, 1500, [(*shade(BURG, 1.22 * k), 1), (*shade(BURG, k), 1), (*BURG_D, 1)], [0, 0.45, 1])))
    ap = arch_path(**ARCH)
    A.fill(cv, ap, (0, 0, 0), 1.0, shader=A.radial(540, 1080, 760, [(*shade(BURG, 1.45 * k), 1), (*shade(BURG, 1.12 * k), 1), (*shade(BURG, 0.92 * k), 1)], [0, 0.6, 1]))
    for r, al in ((520, 0.10), (640, 0.07), (760, 0.05)):
        A.stroke(cv, A.path(A.arc(540, GROUND, r, math.pi, 2 * math.pi, 90), False), GOLD, 1.4, al)
    A.fill(cv, ap, (0, 0, 0), shader=A.radial(640, 1120, 720, [(255, 204, 146, 0.05 + 0.24 * w), (255, 190, 130, 0.0)]))
    A.stroke(cv, ap, GOLD, 2.6, 0.75); A.stroke(cv, arch_path(**ARCH, inset=-16), GOLD, 1.0, 0.35)
    A.fill(cv, A.rrect(-700, GROUND, W + 1400, 3000, 0), (0, 0, 0), shader=A.linear((0, GROUND), (0, H), [(*shade(BURG, 0.78), 1), (*BURG_D, 1)]))


def wrap(s, size=FS, face="SemiBold", maxw=BUB_MAX - 2 * PAD_X):
    f = skia.Font(A.TF[face], size); out, cur = [], ""
    for w_ in s.split(" "):
        nxt = (cur + " " + w_).strip()
        if f.measureText(nxt) <= maxw or not cur: cur = nxt
        else: out.append(cur); cur = w_
    if cur: out.append(cur)
    return out


def text_w(s, size=FS, face="SemiBold"): return skia.Font(A.TF[face], size).measureText(s)


def messages(t):
    """(kind, text, pop) on screen at t; kind 'her' (left, ivory), 'him' (right, gold) or 'stamp' (a small centred day)."""
    m = [("stamp", "Tue 7:30 pm", 1.0), ("her", HER, 1.0)]
    for i, (stamp, txt, at) in enumerate(CHASE):
        if t < at: continue
        if t < T_DEL0: pop = ss((t - at) / 0.22)
        else:                                                        # deleted newest first
            d0 = T_DEL0 + (2 - i) * (T_DEL1 - T_DEL0) / 3; pop = 1 - ss((t - d0) / 0.16)
        if pop > 0.01: m += [("stamp", stamp, pop), ("him", txt, pop)]
    if t >= T_S0:
        n = int(round(len(LIGHT) * cl((t - T_S0) / (T_S1 - T_S0))))
        if n > 0: m += [("stamp", "Sat 11:20 am", ss((t - T_S0) / 0.2)), ("him", LIGHT[:n], 1.0)]
    return m


def bubble_size(text):
    lines = wrap(text); w = max(text_w(l) for l in lines) + 2 * PAD_X
    return max(76.0, w), len(lines) * LH + 2 * PAD_Y - 8


def draw_bubble(cv, side, text, pop, y_bot):
    if side == "stamp":
        a = cl(pop); A.text_line(cv, text, (SX0 + SX1) / 2, y_bot - 6, 19, shade(IVORY, 0.7), 0.75 * a, face="Inter"); return 30.0
    w, h = bubble_size(text)
    x = SX0 + 24 if side == "her" else SX1 - 24 - w
    s = 0.6 + 0.4 * eo(pop); cx = x if side == "her" else x + w
    cv.save(); cv.translate(cx, y_bot); cv.scale(s, s); cv.translate(-cx, -y_bot)
    a = min(1.0, max(0.0, pop * 1.6))
    col = (232, 224, 208) if side == "her" else GOLD
    A.fill(cv, A.rrect(x, y_bot - h, w, h, 24), (0, 0, 0), 0.25 * a, 6)
    A.fill(cv, A.rrect(x, y_bot - h, w, h, 24), col, a)
    A.fill(cv, A.rrect(x, y_bot - h, w, h, 24), (0, 0, 0), shader=A.linear((0, y_bot - h), (0, y_bot), [(255, 255, 255, 0.10 * a), (60, 40, 20, 0.08 * a)]))
    tc = INK if side == "her" else (58, 22, 26)
    for i, l in enumerate(wrap(text)):
        A.text_line(cv, l, x + PAD_X, y_bot - h + PAD_Y + 25 + i * LH, FS, tc, a, face="SemiBold", align="left")
    cv.restore()
    return h


def screen(cv, t):
    scr = A.rrect(SX0, STOP, SX1 - SX0, SBOT - STOP, PR - 18)
    A.fill(cv, scr, (0, 0, 0), shader=A.linear((0, STOP), (0, SBOT), [(*shade(NIGHT, 1.6), 1), (*NIGHT, 1)]))
    cv.save(); cv.clipPath(scr, doAntiAlias=True)
    cv.save(); cv.clipRect(skia.Rect(SX0, CHAT_TOP, SX1, CHAT_BOT))
    y = CHAT_BOT - 24
    msgs = messages(t)
    last_him = msgs[-1][0] == "him"
    if last_him:
        A.text_line(cv, "Delivered", SX1 - 28, y + 2, 19, shade(IVORY, 0.7), 0.75, face="Inter", align="right"); y -= 28
    for kind, text, pop in reversed(msgs):
        h = draw_bubble(cv, kind, text, pop, y)
        y -= (h + 14) * (0.6 + 0.4 * eo(pop)) if kind != "stamp" else h * cl(pop)
    cv.restore()
    A.fill(cv, A.rrect(SX0, STOP, SX1 - SX0, HEAD_H, 0), shade(NAVY_D, 1.1), 0.96)
    A.fill(cv, A.ellipse(SX0 + 66, STOP + 62, 26, 26), GOLD, 0.95); A.text_line(cv, "M", SX0 + 66, STOP + 73, 29, NAVY_D, 1.0, face="SemiBold")
    A.text_line(cv, "Maya", SX0 + 108, STOP + 72, 30, IVORY, 0.95, face="SemiBold", align="left")
    A.stroke(cv, A.path([(SX0, STOP + HEAD_H), (SX1, STOP + HEAD_H)], False, False), GOLD, 1.0, 0.4)
    A.fill(cv, A.rrect(540 - 56, STOP + 15, 112, 24, 12), (4, 6, 14), 1.0)
    A.fill(cv, A.rrect(SX0, CHAT_BOT, SX1 - SX0, BAR_H, 0), shade(NAVY_D, 1.1), 0.96)
    A.stroke(cv, A.rrect(SX0 + 20, CHAT_BOT + 20, SX1 - SX0 - 104, 50, 25), shade(IVORY, 0.6), 1.2, 0.5)
    A.text_line(cv, "Message", SX0 + 44, CHAT_BOT + 53, 21, shade(IVORY, 0.55), 0.6, face="Inter", align="left")
    A.fill(cv, A.ellipse(SX1 - 50, CHAT_BOT + 45, 25, 25), GOLD, 0.9)
    A.stroke(cv, A.path([(SX1 - 60, CHAT_BOT + 45), (SX1 - 40, CHAT_BOT + 45), (SX1 - 48, CHAT_BOT + 37)], False, False), NAVY_D, 3.0, 0.9)
    dim = ss((t - 3.0) / 0.6) * (1 - ss((t - T_DEL0) / 0.35))
    if dim > 0: A.fill(cv, scr, (2, 4, 10), 0.4 * dim)
    A.fill(cv, scr, (0, 0, 0), shader=A.linear((SX0, STOP), (SX1, STOP + 500), [(255, 255, 255, 0.035), (255, 255, 255, 0.0)]))
    cv.restore()
    A.stroke(cv, scr, (0, 0, 0), 2.0, 0.6)


def jolt(t):
    """a small shake each time he sends one of the chasing texts."""
    j = 0.0
    for _, _, at in CHASE:
        if at <= t < at + 0.35: j += 5.0 * math.exp(-(t - at) * 10) * math.sin((t - at) * 70)
    return j


def lie_k(t): return eio((t - T_LIE0) / (T_LIE1 - T_LIE0))


def slab_x(t): return lerp(540.0, 150.0, eio((t - T_SLIDE0) / (T_SLIDE1 - T_SLIDE0)))


def glow_k(t):
    if t < T_GLOW: return 0.0
    u = t - T_GLOW
    return 0.55 * math.exp(-((u - 0.25) / 0.2) ** 2) + 0.55 * math.exp(-((u - 0.85) / 0.2) ** 2) + 0.45 * ss((u - 1.0) / 0.6)


def stand(cv, dx=0.0):
    A.fill(cv, A.rrect(PX0 + 40 + dx, GROUND - 26, PW - 80, 26, 8), (0, 0, 0), shader=A.linear((0, GROUND - 26), (0, GROUND), [(*GOLD_L, 1), (*GOLD, 1), (120, 84, 40, 1)]))


def phone(cv, t, reflect=False):
    k = lie_k(t)
    if k < 0.5:                                             # standing, then tipping toward the table (front still visible)
        sy = 1.0 - 0.9 * eio(k / 0.5) * 0.98
        cv.save(); cv.translate(540 + jolt(t), GROUND); cv.scale(1.0, sy); cv.translate(-540, -GROUND)
        body = A.rrect(PX0, PTOP, PW, PBOT - PTOP, PR)
        if not reflect: A.fill(cv, A.rrect(PX0 + 8, PTOP + 26, PW, PBOT - PTOP, PR), (14, 4, 8), 0.45, 26)
        A.fill(cv, body, (0, 0, 0), shader=A.linear((PX0, 0), (PX1, 0), [(*shade(NAVY, 1.15), 1), (*NAVY_D, 1), (*shade(NAVY, 0.9), 1)], [0, 0.55, 1]))
        A.stroke(cv, body, GOLD, 2.4, 0.85)
        screen(cv, t)
        cv.restore()
        stand(cv); return
    # lying face down on its brass stand: a thin navy slab with a gold edge; the two slide aside together
    x = slab_x(t); u = (k - 0.5) / 0.5; th = lerp(60.0, SLAB, eo(u))
    jit = 2.0 * math.sin(t * 90) * (glow_k(t) > 0.2 and t < T_GLOW + 1.1)
    x0 = x - PW / 2 + jit
    g = glow_k(t)
    stand(cv, x - 540.0)
    GR = GROUND - 26.0
    if g > 0 and not reflect:
        A.fill(cv, A.ellipse(x + jit, GR - 6, PW * 0.6, 46), (255, 236, 214), 0.42 * g, 26)
        A.fill(cv, A.ellipse(x + jit + PW * 0.42, GR - 4, 60, 20), (255, 244, 230), 0.5 * g, 12)
        A.fill(cv, A.ellipse(x + jit, GROUND - 2, PW * 0.52, 8), (255, 248, 236), 0.6 * g, 4)
    if not reflect: A.fill(cv, A.rrect(x0 + 4, GR - th - 2, PW, th, 10), (14, 4, 8), 0.0)
    A.fill(cv, A.rrect(x0, GR - th, PW, th, min(th / 2, 10)), (0, 0, 0), shader=A.linear((0, GR - th), (0, GROUND), [(*shade(NAVY, 1.3), 1), (*NAVY_D, 1)]))
    A.stroke(cv, A.rrect(x0, GR - th, PW, th, min(th / 2, 10)), GOLD, 2.0, 0.85)
    A.stroke(cv, A.path([(x0 + 18, GR - th + 3), (x0 + PW - 18, GR - th + 3)], False, False), GOLD_L, 1.0, 0.5)
    if g > 0: A.stroke(cv, A.path([(x0 + 14, GR - 1), (x0 + PW - 14, GR - 1)], False, False), (255, 246, 232), 2.5, 0.9 * g)


# ------------------------------------------------------------------ his life
def books(cv, t):
    k = t - T_BOOKS
    if k < 0: return
    specs = [(480.0, 214.0, 46.0, NAVY, 0.0), (487.0, 194.0, 40.0, BURG, 0.12), (475.0, 200.0, 36.0, (196, 170, 128), 0.24)]
    y = GROUND
    for cx, w, h, col, d in specs:
        u = k - d
        if u < 0: break
        drop = (1 - eo(u / 0.32)) * 160; bounce = 4.0 * math.exp(-max(0, u - 0.32) * 14) * math.sin(max(0, u - 0.32) * 40)
        a = cl(u / 0.12)
        yy = y - drop + bounce
        A.fill(cv, A.rrect(cx - w / 2 + 6, yy - h + 8, w, h, 4), (14, 4, 8), 0.3 * a, 8)
        A.fill(cv, A.rrect(cx - w / 2, yy - h, w, h, 4), (0, 0, 0), shader=A.linear((0, yy - h), (0, yy), [(*shade(col, 1.25), a), (*shade(col, 0.85), a)]))
        A.fill(cv, A.rrect(cx + w / 2 - 14, yy - h + 4, 10, h - 8, 3), IVORY, 0.85 * a)               # page block
        for j in range(3): A.stroke(cv, A.path([(cx + w / 2 - 12, yy - h + 10 + j * (h - 18) / 2), (cx + w / 2 - 6, yy - h + 10 + j * (h - 18) / 2)], False, False), (180, 160, 130), 1.0, 0.6 * a)
        A.stroke(cv, A.path([(cx - w / 2 + 26, yy - h / 2), (cx + w / 2 - 70, yy - h / 2)], False, False), GOLD, 2.0, 0.8 * a)   # spine title rule
        A.fill(cv, A.rrect(cx - w / 2 + 14, yy - h + 6, 6, h - 12, 2), GOLD, 0.7 * a)
        y -= h


def tickets(cv, t):
    k = t - T_TICK
    if k < 0: return
    top = GROUND - 46 - 40 - 36
    for i, (dx, rot0, d) in enumerate(((-40, -28, 0.0), (30, 22, 0.12))):
        u = cl((k - d) / 0.9)
        if k - d < 0: continue
        x = 480 + dx * 0.8 + 30 * math.sin(u * math.pi * 2.0) * (1 - u); y = lerp(top - 320, top - 7 - 6 * i, eo(u))
        rot = lerp(rot0, -4 + 7 * i, eo(u)) + 10 * math.sin(u * 7) * (1 - u)
        sx = 0.35 + 0.65 * abs(math.cos(u * 5.5 * (1 - u)))                                  # paper turning as it falls
        cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(1, sx)
        A.fill(cv, A.rrect(-70, -18, 140, 36, 4), (0, 0, 0), shader=A.linear((-70, 0), (70, 0), [(*GOLD_L, 1), (*GOLD, 1)]))
        A.stroke(cv, A.path([(30, -16), (30, 16)], False, False), (120, 80, 36), 1.4, 0.8)
        for j in range(3): A.stroke(cv, A.path([(-54, -6 + 6 * j), (14 - 10 * j, -6 + 6 * j)], False, False), (120, 80, 36), 1.6, 0.6)
        cv.restore()


def cup(cv, t):
    k = t - T_CUP
    if k < 0: return
    x = lerp(1150.0, 725.0, eo(k / 0.45)); a = 1.0
    base = GROUND
    A.fill(cv, A.ellipse(x, base - 6, 92, 12), (0, 0, 0), shader=A.linear((x - 92, 0), (x + 92, 0), [(*shade(IVORY, 0.8), 1), (*IVORY, 1), (*shade(IVORY, 0.75), 1)]))
    body = skia.Path(); body.moveTo(x - 70, base - 130); body.lineTo(x + 70, base - 130)
    body.cubicTo(x + 68, base - 60, x + 50, base - 16, x, base - 14); body.cubicTo(x - 50, base - 16, x - 68, base - 60, x - 70, base - 130); body.close()
    hp = skia.Path(); hp.addOval(skia.Rect(x + 50, base - 112, x + 104, base - 58))
    A.stroke(cv, hp, NAVY, 13.0, 1.0); A.stroke(cv, hp, shade(NAVY, 1.4), 4.0, 0.6)
    A.fill(cv, body, (0, 0, 0), shader=A.linear((x - 70, 0), (x + 70, 0), [(*shade(NAVY, 0.8), 1), (*shade(NAVY, 1.35), 1), (*NAVY_D, 1)], [0, 0.4, 1]))
    A.stroke(cv, A.path([(x - 66, base - 116), (x + 66, base - 116)], False, False), GOLD, 2.0, 0.8)
    A.fill(cv, A.ellipse(x, base - 130, 70, 13), shade(NAVY_D, 0.9), 1.0)
    A.fill(cv, A.ellipse(x, base - 129, 62, 10), (70, 42, 28), 1.0)
    A.fill(cv, A.ellipse(x - 10, base - 131, 30, 4), (150, 100, 70), 0.5)
    # steam: soft ribbons that rise, drift and thin out like steam
    s0 = T_CUP + 0.5
    if t > s0:
        grow = ss((t - s0) / 1.2)
        for j in range(3):
            pts = []
            for i in range(26):
                u = i / 25; yy = base - 140 - u * 330 * grow
                xx = x - 24 + 24 * j + 22 * math.sin(u * 5.0 + t * 1.6 + j * 2.1) * u + 10 * math.sin(t * 0.7 + j) * u
                pts.append((xx, yy))
            p = A.path(pts, False)
            al = (0.10 + 0.05 * math.sin(t * 1.3 + j)) * grow
            A.stroke(cv, p, (255, 240, 222), 14.0, al, blur=7)
            A.stroke(cv, p, (255, 246, 234), 4.0, al * 0.9, blur=2)


def scene(cv, t):
    room(cv, t)
    cv.save(); cv.clipRect(skia.Rect(0, GROUND + 2, W, H))
    cv.saveLayerAlpha(None, 26); cv.translate(0, 2 * GROUND + 4); cv.scale(1, -1); phone(cv, t, True); books(cv, t); cup(cv, t); cv.restore()
    cv.drawRect(skia.Rect(0, GROUND, W, H), skia.Paint(Shader=A.linear((0, GROUND), (0, GROUND + 380), [(*shade(BURG, 0.62), 0.0), (*BURG_D, 0.85)])))
    cv.restore()
    if lie_k(t) <= 0: A.fill(cv, A.ellipse(540, GROUND + 4, 250, 16), (16, 4, 8), 0.55, 10)
    else: A.fill(cv, A.ellipse(slab_x(t), GROUND + 3, PW * 0.45, 10), (16, 4, 8), 0.5, 8)
    if t > T_BOOKS: A.fill(cv, A.ellipse(480, GROUND + 3, 120, 10), (16, 4, 8), 0.45, 8)
    if t > T_CUP: A.fill(cv, A.ellipse(lerp(1150.0, 725.0, eo((t - T_CUP) / 0.45)), GROUND + 3, 96, 10), (16, 4, 8), 0.45, 8)
    phone(cv, t)
    books(cv, t); tickets(cv, t); cup(cv, t)


def headline(cv, lines, t0, t, y0, sizes, faces, cols, gap, out=None, rise=18, dur=0.3, stagger=0.0):
    for i, s_ in enumerate(lines):
        k = eo((t - t0 - i * stagger) / dur); fo = 1.0 if out is None else 1 - ss((t - out) / 0.3)
        a = k * fo
        if a > 0.01: A.text_line(cv, s_, 540, y0 + i * gap + rise * (1 - k), A.fit(s_, sizes[i], faces[i]), cols[i], a, face=faces[i], shadow=0.75)


def frame(t):
    s = A.surface(); cv = s.getCanvas()
    kz = eio((t - T_ZOOM0) / (T_ZOOM1 - T_ZOOM0))           # the camera moves in on the table as his life arrives
    z = (1.0 + 0.03 * ss(t / DUR)) * lerp(1.0, 1.7, kz); px, py = lerp(540, 575, kz), lerp(1000, 1569, kz)
    cv.save(); cv.translate(px, py); cv.scale(z, z); cv.translate(-px, -py)
    scene(cv, t)
    cv.restore()
    if SHOW_TEXT:
        cv.drawRect(skia.Rect(0, 0, W, 560), skia.Paint(Shader=A.linear((0, 160), (0, 560), [(*BURG_D, 0.0), (*shade(BURG, 0.9), 0.7), (*shade(BURG, 0.95), 0.0)], [0, 0.45, 1])))
        T = A.TYPE; L, E = ("SemiBold",), ("SemiBoldItalic",)
        if t < 3.4:
            headline(cv, ["She went quiet."], -0.3, t, 330, (T["lead"],), L, (IVORY,), 0, out=3.1)
            headline(cv, ["So you send three more."], 1.1, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=3.1)
        if 3.25 < t < 5.45:
            headline(cv, ["Double texting"], 3.35, t, 330, (T["lead"],), L, (IVORY,), 0, out=5.15)
            headline(cv, ["feels like a chase."], 4.0, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=5.15)
        if 5.35 < t < 9.25:
            headline(cv, ["Send one light message."], 5.5, t, 330, (T["lead"],), L, (IVORY,), 0, out=8.95)
            headline(cv, ["Then live your life."], 7.0, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=8.95)
        if 9.15 < t < 11.85:
            headline(cv, ["Her reply can wait."], 9.3, t, 330, (T["lead"],), L, (IVORY,), 0, out=11.55)
            headline(cv, ["Your life won\u2019t."], 10.5, t, 430, (T["emphasis"],), E, (GOLD_L,), 0, out=11.55)
        if t > 11.75:
            headline(cv, ["Follow for more", "laws of attraction."], 11.9, t, 330, (T["cta_lead"], T["cta"]), ("SemiBold", "SemiBoldItalic"), (IVORY, GOLD_L), 84, stagger=0.15)
            a = ss((t - 12.6) / 0.5); A.text_line(cv, "THE DATING LENS", 540, 506, 24, GOLD, 0.85 * a, face="Inter", track=6)
    return A.finish(A.to_rgb(s), 1.0, 0.22)


if __name__ == "__main__":
    from PIL import Image
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
