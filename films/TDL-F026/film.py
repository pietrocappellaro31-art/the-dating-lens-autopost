"""LAW 25: ASK ABOUT THE DETAIL. "Look, a bird." v7 standard (DUSK engine): a rooftop over the city at dusk.

  BEFORE  Two strangers at two tables on the rooftop, each on a phone, a lit screen glowing round each silhouette.
          "She sends a photo: look where I am." Her photo floats in the sky: a harbour at sunset, a tiny sailboat.
          "Most men reply: nice pic." (close over his shoulder) A small nod as he sends it; the words land flat.
          "Nothing to answer. The chat dies." (close on her) The photo greys and fades; her head tilts away.
  AFTER   "Reply to one detail." The photo comes back, small, and a ring of light finds the tiny boat.
          "Okay. Whose boat are you stealing?" On "boat" the little sailboat lifts out of the photo and sails across the
          sky to her phone (the signature moment). "Now she has a story to tell you." Her screen brightens; she laughs
          and types back; his screen lights, his head lifts.
  WHY     The camera cranes up into the sky: "A detail shows you looked. A question lets her answer." As it rises the
          scene dissolves: the same rooftop, later, the two of them side by side at one table, two cups.
  CLOSE   Down to the couple. "Skip the compliment. Ask about the detail." Follow for a new law every day, Law 26 next.
No study is cited: the law stands as practical advice. Every time comes from the narration's word timings (dusk.timing()).
"""
import json, math, os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter
import dusk as D
from dusk import (W, H, INK, CREAM, Cam, View, Pose, figure, light_figures, layer_fill, fill, tube, catmull, blob,
                  glow_points, ease_io as io, back_out, smooth, pulse, ease_out, cl, lerp)

SHOW_TEXT = True
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, "meta.json")))
PRESET = D.preset_for(META["id"])
TM = D.timing(os.path.join(HERE, "meta.json"))
LN = TM["lines"]
S = [l["start"] for l in LN]; E = [l["end"] for l in LN]
T_PHOTO = D.wt(TM, 0, "photo"); T_LOOK = D.wt(TM, 0, "look")
T_NICE = D.wt(TM, 1, "nice"); T_NOTH = S[2]; T_DIES = D.wt(TM, 2, "dies")
T_REP = S[3]; T_DET = D.wt(TM, 3, "detail")
T_OK = S[4]; T_BOAT = D.wt(TM, 4, "boat"); T_STEAL = D.wt(TM, 4, "steal")
T_NOW = S[5]; T_STORY = D.wt(TM, 5, "story")
T_DET2 = S[6]; T_QUES = D.wt(TM, 6, "question")
T_SKIP = S[7]; T_ASK = D.wt(TM, 7, "ask"); T_END = E[7]; T_FOL = S[8]
DUR = round(E[8] + 1.6, 2)
COVER_T = round(T_ASK + 0.6, 2)                      # the cover: together at one table, close and lit
T_SENT = T_BOAT - 0.05                               # the boat leaves the photo...
T_ARRIVE = min(T_SENT + 1.6, S[5] - 0.05)                             # ...and reaches her phone
T_DISS0, T_DISS1 = S[6] + 0.9, S[6] + 1.75          # the dissolve to the date, while the camera rises
A0, B0 = (296, 1412), (812, 1412)                    # apart: two tables
A1, B1 = (430, 1412), (652, 1412)                    # together: one table
TXT = CREAM if PRESET == "dusk" else INK
SOFT = (226, 206, 188) if PRESET == "dusk" else (92, 76, 66)
LABEL = (250, 230, 196) if PRESET == "dusk" else (96, 66, 44)

CAM = Cam([
    (0.00, 554, 1060, 1.22), (S[1] - 0.01, 556, 1066, 1.29),             # 1 wide: two strangers, two tables
    (S[1], 790, 1186, 2.4), (S[2] - 0.01, 796, 1190, 2.52),               # 2 close over his shoulder: "nice pic"
    (S[2], 300, 1186, 2.4), (S[3] - 0.01, 296, 1190, 2.5),                # 3 close on her: the chat dies
    (S[3], 560, 1064, 1.28), (S[5] + 0.14, 554, 1058, 1.22),              # 4 medium-wide: the boat crosses the sky
    (S[5] + 0.15, 330, 1104, 1.95), (S[6] - 0.1, 344, 1100, 2.05),               # 5 medium on her: a story to tell
    (S[6] + 1.4, 545, 700, 0.62), (S[7] - 0.25, 545, 690, 0.60),          # 6 crane up into the sky
    (S[7] + 0.85, 548, 1150, 1.5), (DUR, 548, 1146, 1.58),                # 7 down to the couple, together
])


def laugh(t, t0):
    if t < t0 - 0.2: return 0.0
    e = cl((t - (t0 - 0.2)) / 0.3) * math.exp(-max(0.0, t - (t0 + 0.6)) / 0.7)
    return e * abs(math.sin((t - t0) * 11.0))


# ---------------------------------------------------------------- poses, apart (before) and together (the date)
def poses_apart(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    # her: head down to her phone; a small lift as she sends the photo
    A.drop = 1.0; A.slump = 0.3; A.pitch = 0.75; A.yaw = -0.08
    A.pitch -= 0.15 * pulse(t, T_PHOTO - 0.1, 0.6)
    A.shrug = 0.45 * pulse(t, T_NOTH + 0.2, 0.6)                          # "nothing to answer": a little shrug
    A.roll = -6 * io((t - (T_DIES - 0.1)) / 0.4) * (1 - io((t - (T_ARRIVE - 0.2)) / 0.5))   # her head tilts away
    A.slump += 0.2 * io((t - T_DIES) / 0.5) * (1 - io((t - (T_ARRIVE - 0.2)) / 0.5))
    # the boat reaches her phone: her head comes up, she laughs, then leans in to type back
    up = io((t - (T_ARRIVE - 0.05)) / 0.35)
    A.pitch = lerp(A.pitch, 0.22, up) - 0.32 * laugh(t, T_ARRIVE + 0.2)
    A.shrug += 1.0 * laugh(t, T_ARRIVE + 0.2)
    A.yaw += 0.45 * pulse(t, T_ARRIVE + 0.35, 1.3)                       # a glance across the rooftop, toward him
    A.slump = lerp(A.slump, 0.0, up)
    A.lean = 5 * io((t - (T_STORY - 0.1)) / 0.6)
    if t > T_STORY: A.pitch = lerp(A.pitch, 0.6, io((t - T_STORY) / 0.5))   # typing back
    # him: on his phone; "nice pic" with a small nod, then he sinks; he looks again, a thinking tilt, then sends
    B.phone = 1.0; B.pitch = 0.95; B.slump = 0.5; B.yaw = 0.06
    B.pitch += 0.15 * pulse(t, T_NICE - 0.05, 0.4)
    B.slump += 0.35 * io((t - (T_NOTH + 0.3)) / 0.7) * (1 - io((t - (T_REP - 0.05)) / 0.5))
    B.slump -= 0.5 * io((t - (T_REP - 0.05)) / 0.5)
    B.pitch -= 0.35 * pulse(t, T_REP, 0.9)                                # he lifts his head: looks at the photo again
    B.roll = 7 * pulse(t, T_DET - 0.1, 1.0)                               # a thinking tilt on "detail"
    B.pitch += 0.18 * pulse(t, T_BOAT - 0.15, 0.45)                       # a decisive nod as he sends it
    lift = io((t - (T_ARRIVE + 1.15)) / 0.5)                              # her reply: his head lifts, a beat
    B.pitch -= 0.45 * lift; B.roll -= 5 * lift
    return A, B


def talk(t, t0, t1, k=1.0):
    if not (t0 - 0.4 < t < t1 + 0.6): return 0.0, (0, 0)
    g = io((t - t0 + 0.3) / 0.45) * (1 - io((t - t1) / 0.5)) * k
    return g, (604 + 34 * math.sin(t * 4.7), 1152 - 42 * abs(math.sin(t * 3.3)) - 18 * math.sin(t * 2.1))


def poses_together(t):
    A, B = Pose(), Pose()
    A.breath = math.sin(t * 1.9); B.breath = math.sin(t * 1.6 + 1.0)
    g, tg = talk(t, T_DISS1 - 0.2, T_SKIP + 0.6, 0.75)                    # she tells him the boat story, hands going
    g2, tg2 = talk(t, T_ASK + 0.3, DUR, 0.45)
    g, tg = max((g, tg), (g2, tg2), key=lambda x: x[0])
    if g > 0.01:
        A.reach = 0.55 * g; A.target = tg; A.open_hand = 1.0; A.drop = max(0.0, 1 - g * 1.4)
    else:
        A.drop = 1.0
    A.yaw = 0.9; A.lean = 4 + 3 * io((t - T_SKIP) / 1.0)
    A.shrug = 0.7 * laugh(t, T_ASK + 0.05); A.pitch = -0.2 * laugh(t, T_ASK + 0.05)
    B.yaw = -0.82; B.lean = -3 - 2 * io((t - T_SKIP) / 1.0)
    B.pitch = 0.1 * math.sin((t - T_DISS1) * 4.2) * (0.5 + 0.5 * math.sin(t * 0.9))   # he listens: small nods
    B.roll = 5 * pulse(t, T_ASK + 0.05, 0.8)
    return A, B


# ---------------------------------------------------------------- the rooftop: parapet, chairs, cups
def roof_at(mask, v, hips, cups, top=1394):
    fill(mask, v.pts([(-900, top), (2000, top), (2000, 4000), (-900, 4000)]))
    fill(mask, v.pts([(-900, top - 8), (2000, top - 8), (2000, top + 2), (-900, top + 2)]))
    for cx_ in cups:
        fill(mask, v.pts(catmull([(cx_ - 14, top - 8), (cx_ - 15, top - 30), (cx_ + 15, top - 30), (cx_ + 14, top - 8)], 3)))
        fill(mask, v.pts(blob(cx_ + 19, top - 19, 6, 7, 0, n=8)))
    for hx in hips:
        for sd in (-1, 1):
            fill(mask, v.pts(tube([(hx + sd * 70, 1430), (hx + sd * 74, 1360), (hx + sd * 62, 1318)], [6, 5, 5])))
        fill(mask, v.pts(tube([(hx - 64, 1322), (hx, 1310), (hx + 64, 1322)], [6, 6, 6])))


def screen_glow(base, v, x, y, k, r=130):
    if k <= 0.01: return base
    sx, sy = v.p(x, y); rr = r * v.s()
    m = np.zeros((H // 4, W // 4), np.float32)
    cv2.circle(m, (int(sx / 4), int(sy / 4)), max(1, int(rr / 4)), 1.0, -1, cv2.LINE_AA)
    m = np.clip(cv2.resize(cv2.GaussianBlur(m, (0, 0), rr / 10), (W, H)) * 1.3, 0, 1)[..., None] * 0.62 * min(1.4, k)
    return base * (1 - m) + np.array([214, 226, 255], np.float32) * m


# ---------------------------------------------------------------- her photo: a harbour at sunset with one tiny sailboat
PW, PH = 340, 255
BOAT_IN = (232, 168)                                 # where the boat sits in the photo (photo pixels)


def boat_sprite(s=1.0, col=INK):
    """a tiny sailboat silhouette, centred on its waterline, s=1 -> about 60 px wide."""
    n = int(80 * s) + 4; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = n / 2; k = s
    d.polygon([(c - 30 * k, c), (c + 30 * k, c), (c + 22 * k, c + 9 * k), (c - 22 * k, c + 9 * k)], fill=col + (255,))   # hull
    d.line([(c - 2 * k, c), (c - 2 * k, c - 46 * k)], fill=col + (255,), width=max(1, int(3 * k)))                    # mast
    d.polygon([(c, c - 44 * k), (c + 22 * k, c - 4 * k), (c, c - 4 * k)], fill=col + (255,))                          # mainsail
    d.polygon([(c - 5 * k, c - 38 * k), (c - 5 * k, c - 4 * k), (c - 24 * k, c - 4 * k)], fill=col + (255,))          # jib
    return im


def _photo(with_boat=True):
    im = Image.new("RGB", (PW, PH)); px = np.zeros((PH, PW, 3), np.float32)
    yy = np.arange(PH)[:, None] / PH
    sky = np.array([238, 168, 128]) * (1 - yy / 0.62) + np.array([252, 214, 150]) * (yy / 0.62)
    sea = np.array([150, 104, 96]) * (1 - (yy - 0.62) / 0.38) + np.array([96, 64, 66]) * ((yy - 0.62) / 0.38)
    for y in range(PH):
        px[y, :] = sky[y] if yy[y, 0] < 0.62 else sea[y]
    im = Image.fromarray(px.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.ellipse([140, 128, 196, 184], fill=(255, 236, 190))                                 # the sun on the horizon
    for k in range(6):                                                                    # glitter on the water
        y = int(PH * 0.66) + 12 * k; w = 46 - 6 * k
        d.line([(168 - w / 2, y), (168 + w / 2, y)], fill=(255, 222, 170), width=2)
    hx = [(0, 150), (24, 140), (60, 146), (92, 132), (104, 158)]                          # the far headland, left
    d.polygon(hx + [(104, 160), (0, 160)], fill=(120, 80, 76))
    d.polygon([(0, int(PH * 0.62)), (70, int(PH * 0.62)), (40, PH), (0, PH)], fill=(60, 40, 36))   # a pier post, left
    if with_boat:
        b = boat_sprite(0.55, (44, 30, 28)); im.paste(b, (int(BOAT_IN[0] - b.width / 2), int(BOAT_IN[1] - b.height / 2)), b)
    return im


PHOTO = _photo(True); PHOTO_EMPTY = _photo(False)
PHOTO_GREY = PHOTO.convert("L").convert("RGB")


def card(layer, t, cx, cy, sc, a, grey=0.0, boat=True, ring=0.0):
    """the photo as a print with a cream border and a soft shadow, pasted into the sky layer."""
    if a <= 0.01: return None
    ph = PHOTO if boat else PHOTO_EMPTY
    if grey > 0.01: ph = Image.blend(ph, PHOTO_GREY if boat else PHOTO_EMPTY.convert("L").convert("RGB"), min(1, grey))
    bw = 14
    c = Image.new("RGBA", (PW + 2 * bw, PH + 2 * bw + 20), CREAM + (255,)); c.paste(ph, (bw, bw))
    if ring > 0.01:                                                       # a ring of light finds the detail
        d = ImageDraw.Draw(c); r = 34 + 6 * math.sin(t * 6)
        x, y = BOAT_IN[0] + bw, BOAT_IN[1] + bw - 6
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 244, 210, int(255 * ring)), width=7)
    w, h = int(c.width * sc), int(c.height * sc)
    c = c.resize((max(2, w), max(2, h)), Image.LANCZOS)
    shadow = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([20, 26, w + 20, h + 26], fill=INK + (110,))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    D.paste(layer, shadow, cx - w / 2 - 20, cy - h / 2 - 20, a)
    D.paste(layer, c, cx - w / 2, cy - h / 2, a)
    return (cx - w / 2 + (BOAT_IN[0] + bw) * sc, cy - h / 2 + (BOAT_IN[1] + bw) * sc, sc)   # the boat's screen spot


def card_state(t):
    """(cx, cy, scale, alpha, grey, boat_in_photo, ring)"""
    if t < T_REP - 0.1:
        a = ease_out((t - 0.12) / 0.35) * (1 - cl((t - (T_DIES + 0.2)) / 0.5))
        grey = smooth((t - (T_NOTH - 0.1)) / 0.7)
        drift = 22 * smooth((t - T_NOTH) / 1.2)
        rise = 30 * (1 - ease_out((t - 0.12) / 0.45))
        return 540, 470 + drift + rise, 0.95, a, grey, True, 0.0
    a = ease_out((t - (T_REP - 0.1)) / 0.4) * (1 - cl((t - (T_NOW - 0.1)) / 0.35))
    ring = ease_out((t - (T_DET - 0.05)) / 0.3) * (1 - cl((t - T_SENT) / 0.25))
    sc = lerp(0.84, 0.8, smooth((t - T_OK) / 0.6))
    return 540, 826, sc, a, 0.0, t < T_SENT, ring


def boat_path(t, start, end):
    """the boat sails out of the photo, along the skyline, down to her phone; returns (x, y, scale, alpha)."""
    if t < T_SENT or t > T_ARRIVE + 0.25: return None
    u = smooth((t - T_SENT) / (T_ARRIVE - T_SENT)) * 0.6 + 0.4 * cl((t - T_SENT) / (T_ARRIVE - T_SENT))
    (x0, y0, s0), (x1, y1) = start, end
    x = lerp(x0, x1, u); y = lerp(y0, y1 - 150, u) - 70 * math.sin(math.pi * u) + 10 * math.sin(t * 6) + 150 * io((u - 0.82) / 0.18)
    s = lerp(0.55 * s0, 2.0, math.sin(math.pi * cl(u * 1.2)) ** 0.5) * (1 - 0.6 * io((u - 0.82) / 0.18))
    a = 1 - cl((t - T_ARRIVE) / 0.25)
    return x, y, s, a


# ---------------------------------------------------------------- captions (lines not shown as typography)
PHR = D.phrases(TM, skip=(0, 1, 3, 4, 6, 7, 8))
PHR += [(S[1] - 0.06, T_NICE - 0.08, "Most men reply:")]
PHR = sorted(PHR)
PHR = [(s0, min(e, PHR[i + 1][0] - 0.08) if i + 1 < len(PHR) else e, x) for i, (s0, e, x) in enumerate(PHR)]   # one at a time


def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    k = smooth((t - T_DISS0) / (T_DISS1 - T_DISS0))                       # 0 apart, 1 together on the date
    warm = smooth((t - (T_ARRIVE - 0.1)) / 1.2)
    cool = smooth((t - (T_NOTH + 0.1)) / 0.6) * (1 - smooth((t - (T_REP - 0.1)) / 0.8))
    base = D.mix_sky(PRESET, "rose", 0.25 * warm)
    base = D.clouds(base, v, t)
    sx, sy = v.p(548, 1200 + 30 * t / DUR, 0.15)
    base = D.add_sun(base, sx, sy, (1 - 0.25 * cool) * (1 + 0.18 * warm), 0.8 * v.s(0.15))
    base = D.city(base, v, t, PRESET, 0.35 + 0.45 * smooth((t - T_DISS0) / 2.5))
    if k < 1:                                                             # the phone screens (apart only)
        ga = (0.8 + 0.4 * pulse(t, T_PHOTO, 0.5) - 0.25 * cool + 0.9 * pulse(t, T_ARRIVE - 0.05, 0.6)) * (1 - k)
        gb = (0.8 - 0.35 * io((t - (T_NOTH + 0.3)) / 0.7) * (1 - io((t - T_REP) / 0.5)) + 0.9 * pulse(t, T_ARRIVE + 1.1, 0.6)) * (1 - k)
        base = screen_glow(base, v, A0[0] + 10, 1262, ga); base = screen_glow(base, v, B0[0] - 10, 1262, gb)

    def plane(hips, cups, P):
        m = np.zeros((H, W), np.uint8)
        figure(m, v, hips[0], P[0], "A"); figure(m, v, hips[1], P[1], "B")
        roof_at(m, v, (hips[0][0], hips[1][0]), cups)
        return m
    fig = None
    if k < 1: fig = plane((A0, B0), (), poses_apart(t)).astype(np.float32) * (1 - k)
    if k > 0:
        f1 = plane((A1, B1), (824, 862), poses_together(t)).astype(np.float32) * k
        fig = f1 if fig is None else fig + f1
    fig = np.clip(fig, 0, 255).astype(np.uint8)
    base = light_figures(base, fig, (sx, sy), 0.75 * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    if cool > 0.01: base = base * (1 - 0.08 * cool) + np.array([150, 150, 165], np.float32) * (0.08 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    layer = D.new_layer(); cap = D.new_layer(); cv_ = 0.0
    # the photo and the boat are part of the picture, so they stay with SHOW_TEXT off
    pcx, pcy, psc, pa, pg, pboat, ring = card_state(t)
    spot = card(layer, t, pcx, pcy, psc, pa, pg, pboat, ring)
    if spot is None: spot = (pcx + 30, pcy - 10, psc)
    bp = boat_path(t, spot, v.p(A0[0] + 10, 1258))
    if bp:
        wake = []
        for j in range(1, 10):                                            # a glowing wake behind it
            q = boat_path(t - 0.045 * j, spot, v.p(A0[0] + 10, 1258))
            if q: wake.append((q[0] + 10 * q[2], q[1] + 4 * q[2], 0.5 * q[3] * (1 - j / 10)))
        base = glow_points(base, wake, (255, 226, 168), r=14, a=0.8)
        x, y, s, a = bp; spr = boat_sprite(s, (255, 228, 172))
        D.paste(layer, spr, x - spr.width / 2, y - spr.height / 2, a)
        base = glow_points(base, [(x, y - 12, 0.55 * a)], (255, 228, 170), r=70, a=0.55)
    if SHOW_TEXT:
        typography(layer, t, v)
        cv_ = D.captions(cap, t, PHR)
    return D.finish(base, layer, cap, t, cv_)


def typography(layer, t, v):
    D.series_tag(layer, t, META.get("law"), col=LABEL)
    if t < S[1] + 0.1:                                                     # her message under the photo
        ws = [w["start"] for w in LN[0]["words"]]
        k = ease_out((t - ws[0]) / 0.3) * (1 - cl((t - (S[1] - 0.15)) / 0.25))
        D.line(layer, "SHE SENDS A PHOTO", 282, 26, LABEL, 0.9 * k, face=D.F_ISB, track=6)
        D.words_line(layer, ["\u201cLook", "where", "I", "am.\u201d"], ws[4:8], 650, 66, TXT, t=t, out=S[1] - 0.2)
    if T_NICE - 0.05 <= t < S[2] + 0.1:                                    # "nice pic", flat, under the photo
        a = ease_out((t - (T_NICE - 0.05)) / 0.25) * (1 - cl((t - (S[2] - 0.2)) / 0.25))
        D.line(layer, "\u201cNice pic.\u201d", 646, 82, SOFT, a)
    if T_REP - 0.05 <= t < S[4] - 0.1:                                     # the law, held through the pause
        ws = [w["start"] for w in LN[3]["words"]]
        o = S[4] - 0.4
        D.words_line(layer, ["Reply", "to"], ws[:2], 360, 104, TXT, t=t, out=o)
        D.words_line(layer, ["one", "detail."], ws[2:4], 480, 104, TXT, t=t, out=o)
    if T_OK - 0.05 <= t < S[5] + 0.4:                                      # the strong reply
        ws = [w["start"] for w in LN[4]["words"]]
        o = S[5] + 0.1
        D.words_line(layer, ["\u201cOkay."], ws[:1], 340, 82, TXT, t=t, out=o)
        D.words_line(layer, ["Whose", "boat"], ws[1:3], 446, 104, TXT, t=t, out=o)
        D.words_line(layer, ["are", "you", "stealing?\u201d"], ws[3:6], 572, 82, TXT, t=t, out=o)
        ka = ease_out((t - (T_OK - 0.05)) / 0.3) * (1 - cl((t - o) / 0.3))
        D.line(layer, "REPLY THIS INSTEAD", 282, 26, LABEL, 0.9 * ka, face=D.F_ISB, track=6)
    la = ease_out((t - (T_DET2 - 0.1)) / 0.45) * (1 - cl((t - (S[7] - 0.45)) / 0.3))
    if la > 0:                                                             # why it works
        D.line(layer, "WHY IT WORKS", 372, 30, LABEL, la, face=D.F_ISB, track=3)
        k1 = ease_out((t - (T_DET2 - 0.05)) / 0.4) * la; k2 = ease_out((t - (T_QUES - 0.1)) / 0.4) * la
        D.line(layer, "A detail shows you looked.", 436, 66, TXT, k1)
        D.line(layer, "A question lets her answer.", 516, 66, TXT, k2)
    if t >= T_SKIP - 0.05:                                                 # the close
        ws = [w["start"] for w in LN[7]["words"]]
        D.words_line(layer, ["Skip", "the", "compliment."], ws[:3], 300, 74, TXT, t=t)
        D.words_line(layer, ["Ask", "about", "the", "detail."], ws[3:7], 390, 74, TXT, t=t)
        D.end_card(layer, t, T_FOL - 0.05, META.get("law"), ink=TXT, soft=SOFT)


if __name__ == "__main__":
    import sys
    ts = [float(x) for x in sys.argv[1:]]
    ims = [Image.fromarray(frame(tt)).resize((270, 480)) for tt in ts]
    cols = min(6, len(ims)); c = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    [c.paste(im, ((i % cols) * 270, (i // cols) * 480)) for i, im in enumerate(ims)]; c.save("still.png")
    print("DUR", DUR, [round(s, 2) for s in S])
