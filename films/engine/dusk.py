"""DUSK: the engine of "Look, a bird." v7 (founder standard since 2026-12-25).

2D editorial silhouettes at golden hour: organic Catmull-Rom characters seen from behind on a hierarchical skeleton
(Pose, figure), a multiplane landscape with atmospheric perspective, directional rim light from the sun, a gliding
camera (Cam/View), Crimson Text typography timed to the spoken words, and Inter captions on a soft scrim.
Ported from films/reference/look-a-bird-v7 (lib4 + rig5 + render7). New films import this module:

    import dusk as D
    TM = D.timing()                 # word timings of the voice (Kokoro on GitHub; an estimate in local previews)

Everything here draws into float32 HxWx3 images or uint8 masks; frame(t) must return HxWx3 uint8 RGB.
"""
import json, math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30

INK = (23, 17, 13); CREAM = (243, 235, 221); PAPER = (238, 230, 216)
GOLD = (201, 162, 107); GREY = (122, 110, 96); PINK = (30, 23, 18)
import os as _os
CT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fonts") + "/"
F_IT, F_RG, F_SB = CT + "CrimsonText-Italic.ttf", CT + "CrimsonText-Regular.ttf", CT + "CrimsonText-SemiBold.ttf"
IN = CT
F_ISB, F_IM = IN + "Inter-SemiBold.otf", IN + "Inter-Medium.otf"
_fc = {}
def font(p, s):
    k = (p, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(p, int(s))
    return _fc[k]

def cl(x): return max(0.0, min(1.0, x))
def eo(x): x = cl(x); return 1 - 2 ** (-10 * x) if x < 1 else 1.0            # precision entrance (expo out)
def io(x): x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2   # controlled transformation
def lerp(a, b, k): return a + (b - a) * k
# ---------------------------------------------------------------- backgrounds (precomputed, 3 grain variants)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def grainy(base, amp, seed):
    out = []
    for k in range(3):
        g = np.random.default_rng(seed + k).normal(0, amp, (H, W, 1)).astype(np.float32)
        out.append(np.clip(base + g, 0, 255).astype(np.uint8))
    return out
key = np.exp(-(((xx - 0.28 * W) / (0.75 * W)) ** 2 + ((yy - 0.32 * H) / (0.55 * H)) ** 2))[..., None]
vig = np.clip(1.06 - 0.32 * np.sqrt(((xx - W / 2) / (0.7 * W)) ** 2 + ((yy - H / 2) / (0.62 * H)) ** 2), 0.6, 1)[..., None]
ink_base = (np.array(INK, np.float32) + key * np.array([22, 15, 9], np.float32)) * vig
INK_BG = grainy(ink_base, 3.2, 10)
blot = cv2.resize(np.random.default_rng(4).normal(0, 1, (H // 24, W // 24)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
fib = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8)
paper_base = (np.array(PAPER, np.float32) + (blot * 3.5 + fib * 2.2)[..., None]) * (0.86 + 0.14 * vig)
PAPER_BG = grainy(paper_base, 2.0, 20)
gold_grad = np.array(GOLD, np.float32) * (1.06 - 0.16 * (yy / H))[..., None]
GOLD_IMG = np.clip(gold_grad, 0, 255)
_sk = np.clip(yy / 1470.0, 0, 1)[..., None]                                # dusk sky for the ending
SKY_IMG = np.array([228, 201, 158], np.float32) * (1 - _sk) + np.array([216, 158, 98], np.float32) * _sk
SUN = np.zeros((900, 900, 4), np.float32)
_r = np.sqrt((np.mgrid[0:900, 0:900][0] - 450.0) ** 2 + (np.mgrid[0:900, 0:900][1] - 450.0) ** 2)
SUN[..., :3] = (250, 236, 206); SUN[..., 3] = np.clip(np.clip(100.5 - _r, 0, 1) + 0.55 * np.exp(-((_r / 260) ** 2)), 0, 1)

# ---------------------------------------------------------------- sprites
_sc = {}
def text_sprite(s, fp, size, fill, track=0):
    k = (s, fp, int(size), fill, track)
    if k in _sc: return _sc[k]
    f = font(fp, size)
    if track:
        wds = [f.getlength(c) + track for c in s]; tw = int(sum(wds) - track) + 4
    else:
        tw = int(f.getlength(s)) + 4
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (tw + 20, asc + desc + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if track:
        x = 10
        for c, w in zip(s, wds): d.text((x, 10), c, font=f, fill=fill); x += w
    else:
        d.text((10, 10), s, font=f, fill=fill)
    _sc[k] = im
    return im

def paste(img, spr, x, y, a=1.0, sc=1.0, rot=0.0):
    if a <= 0.01: return
    if sc != 1.0:
        spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)
    if rot:
        spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 0.999:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(spr, (int(round(x - 10 * sc)), int(round(y - 10 * sc))))

_bc = {}
def _bz(p0, p1, p2, p3, n=20):
    u = np.linspace(0, 1, n)[:, None]; P = [np.array(p, float) for p in (p0, p1, p2, p3)]
    return [tuple(v) for v in ((1 - u) ** 3 * P[0] + 3 * (1 - u) ** 2 * u * P[1] + 3 * (1 - u) * u * u * P[2] + u ** 3 * P[3])]
_BODY = (_bz((206, 132), (204, 106), (168, 102), (157, 124)) + _bz((157, 124), (140, 142), (120, 158), (103, 175))
         + [(70, 186), (46, 196), (43, 204), (50, 211), (58, 214), (82, 206), (104, 190)]
         + _bz((104, 190), (126, 214), (180, 216), (199, 183)) + _bz((199, 183), (213, 166), (215, 150), (206, 132)))
_WING = _bz((116, 162), (136, 138), (180, 140), (190, 166)) + [(182, 178), (172, 176), (164, 186), (152, 180), (142, 190), (132, 180), (118, 182)]
def bird(wing, legs=True, s=1.0, col=None, blink=False):
    """Songbird facing left. wing None = folded, else flap angle (deg). Feet at sprite (150,232)/300 * s."""
    col = col or GOLD
    k = (None if wing is None else int(wing / 4) * 4, legs, round(s, 2), col, blink)
    if k in _bc: return _bc[k]
    S = 3; im = Image.new("RGBA", (300 * S, 300 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P = lambda pts: [((300 - x) * S, y * S) for x, y in pts]
    c = col + (255,); sh = tuple(int(v * 0.78) for v in col) + (255,)
    if legs:
        for x0 in (140, 158):
            d.line(P([(x0, 205), (x0 - 3, 232)]), fill=c, width=4 * S)
            d.line(P([(x0 - 9, 232), (x0 + 9, 232)]), fill=c, width=3 * S)
    d.polygon(P(_BODY), fill=c)
    d.polygon(P([(205, 127), (236, 137), (205, 145)]), fill=c)
    if wing is None:
        d.polygon(P(_WING), fill=sh)
    else:
        a = math.radians(wing * 1.3); cx, cy = 168, 152
        rot = [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in _WING]
        d.polygon(P(rot), fill=sh)
    ex, ey = (300 - 190) * S, 125 * S
    if col == GOLD:
        if blink: d.line([(ex - 5 * S, ey), (ex + 5 * S, ey)], fill=INK + (255,), width=2 * S)
        else: d.ellipse([ex - 4.5 * S, ey - 4.5 * S, ex + 4.5 * S, ey + 4.5 * S], fill=INK + (255,))
    out = im.resize((int(300 * s), int(300 * s)), Image.LANCZOS)
    _bc[k] = out
    return out


# ================================================================ rig (v5/v7)
SH = 3; SC = 1 << SH

def ease_io(x): x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def ease_out(x): x = cl(x); return 1 - (1 - x) ** 3
def back_out(x, s=1.4): x = cl(x); x -= 1; return 1 + x * x * ((s + 1) * x + s)
def smooth(x): x = cl(x); return x * x * (3 - 2 * x)
def pulse(t, t0, d): return math.sin(math.pi * cl((t - t0) / d)) if t0 <= t < t0 + d else 0.0

# ---------------------------------------------------------------- curves
def catmull(pts, n=8, closed=True):
    P = np.asarray(pts, float); m = len(P)
    if m < 3: return P
    out = []
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = P[(i - 1) % m] if closed else P[max(i - 1, 0)]
        p1 = P[i]; p2 = P[(i + 1) % m] if closed else P[i + 1]
        p3 = P[(i + 2) % m] if closed else P[min(i + 2, m - 1)]
        for u in np.linspace(0, 1, n, endpoint=False):
            u2, u3 = u * u, u * u * u
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    if not closed: out.append(P[-1])
    return np.array(out)

def qbez(p0, c, p1, n=40, upto=1.0):
    u = np.linspace(0, upto, n)[:, None]; P0, C, P1 = (np.array(v, float) for v in (p0, c, p1))
    return (1 - u) ** 2 * P0 + 2 * (1 - u) * u * C + u * u * P1

def rot(v, a): c, s = math.cos(a), math.sin(a); return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def norm(a): d = math.hypot(*a) or 1; return (a[0] / d, a[1] / d)

# ---------------------------------------------------------------- camera
class Cam:
    def __init__(self, keys): self.keys = keys
    def at(self, t):
        k = self.keys
        if t <= k[0][0]: return k[0][1:]
        for a, b in zip(k, k[1:]):
            if t <= b[0]:
                u = ease_io((t - a[0]) / max(1e-6, b[0] - a[0]))
                return tuple(lerp(x, y, u) for x, y in zip(a[1:], b[1:]))
        return k[-1][1:]

class View:
    def __init__(self, cx, cy, z): self.cx, self.cy, self.z = cx, cy, z
    def p(self, x, y, depth=1.0):
        z = 1 + (self.z - 1) * depth
        return (x - lerp(540, self.cx, depth)) * z + 540, (y - lerp(960, self.cy, depth)) * z + 960
    def s(self, depth=1.0): return 1 + (self.z - 1) * depth
    def pts(self, P, depth=1.0):
        P = np.asarray(P, float)
        z = 1 + (self.z - 1) * depth
        return np.stack([(P[:, 0] - lerp(540, self.cx, depth)) * z + 540, (P[:, 1] - lerp(960, self.cy, depth)) * z + 960], 1)

def fill(mask, spts, val=255):
    if len(spts) < 3: return
    cv2.fillPoly(mask, [np.round(spts * SC).astype(np.int32)], val, lineType=cv2.LINE_AA, shift=SH)

def blob(cx, cy, rx, ry, ang=0.0, wob=(), n=12):
    """organic closed shape: ellipse with per-vertex radius modulation, smoothed by Catmull-Rom."""
    pts = []
    for i in range(n):
        u = 2 * math.pi * i / n; r = 1 + (wob[i % len(wob)] if wob else 0)
        x, y = rx * r * math.cos(u), ry * r * math.sin(u)
        x, y = rot((x, y), math.radians(ang)); pts.append((cx + x, cy + y))
    return catmull(pts, 5)

def tube(points, radii, n=6):
    """tapered limb through joint points with per-joint radius; returns an organic outline."""
    P = [np.array(p, float) for p in points]; L, R = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); d /= (np.linalg.norm(d) or 1)
        nrm = np.array([-d[1], d[0]])
        L.append(p + nrm * radii[i]); R.append(p - nrm * radii[i])
    cap0 = [P[0] - (P[1] - P[0]) / (np.linalg.norm(P[1] - P[0]) or 1) * radii[0] * 0.9]
    cap1 = [P[-1] + (P[-1] - P[-2]) / (np.linalg.norm(P[-1] - P[-2]) or 1) * radii[-1] * 0.9]
    ring = L + cap1 + R[::-1] + cap0
    return catmull(ring, n)

def ik2(sh, target, l1, l2, bend=1):
    dx, dy = target[0] - sh[0], target[1] - sh[1]; d = math.hypot(dx, dy)
    d = max(1e-3, min(d, l1 + l2 - 0.5)); base = math.atan2(dy, dx)
    a = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    e = (sh[0] + l1 * math.cos(base - bend * a), sh[1] + l1 * math.sin(base - bend * a))
    return e, (sh[0] + d * math.cos(base), sh[1] + d * math.sin(base))

# ---------------------------------------------------------------- character design (seen from behind)
DESIGN = {
    # half-widths of the torso outline at heights above the hip: hip, waist, ribs, shoulder, shoulder-top, trapezius, neck
    "A": dict(w=[70, 62, 68, 78, 64, 24, 15], h=[0, 62, 118, 158, 176, 196, 214], arm=(22, 15, 10.5), hand=1.0, neckw=15, head=(37, 45)),
    "B": dict(w=[80, 78, 86, 96, 82, 28, 18], h=[0, 60, 118, 156, 177, 196, 212], arm=(24, 17, 12), hand=1.08, neckw=18, head=(39, 44)),
}

class Pose:
    def __init__(self, **kw):
        self.lean = 0.0; self.slump = 0.0; self.yaw = 0.0; self.pitch = 0.0; self.roll = 0.0
        self.reach = 0.0; self.target = (0, 0); self.drop = 0.0; self.shrug = 0.0; self.open_hand = 0.0
        self.hair_lag = 0.0; self.breath = 0.0; self.phone = 0.0; self.counter = 0.0
        self.__dict__.update(kw)

def figure(mask, v, hip, pose, kind):
    """Builds the hierarchy pelvis -> spine -> chest -> clavicles -> arms / neck -> head and fills one silhouette."""
    D = DESIGN[kind]; hx, hy = hip
    lean = math.radians(pose.lean)
    up = (math.sin(lean), -math.cos(lean)); side = (math.cos(lean), math.sin(lean))
    sl = pose.slump; br = 1.5 * pose.breath
    def T(x, y):                                   # spine frame -> world; upper spine rounds forward when slumped
        yy = y * (1 - 0.05 * sl * (y / 214) ** 2) + br * (y / 214)
        return (hx + side[0] * x + up[0] * yy, hy + side[1] * x + up[1] * yy)
    w, h = D["w"], D["h"]
    shr = 12 * pose.shrug
    lpts, rpts = [], []
    for i in range(len(w)):
        k = 1.0
        if i in (3, 4): k = 1 + 0.03 * sl
        lift_r = shr if i in (3, 4, 5) else 0
        drop_sl = -10 * sl if i in (3, 4, 5) else 0
        lift_l = -8 * pose.counter if i in (3, 4, 5) else 0                       # opposite shoulder settles to balance the reach
        lpts.append(T(-w[i] * k, h[i] + drop_sl + lift_l)); rpts.append(T(w[i] * k, h[i] + drop_sl + lift_r))
    if kind == "B":                                  # jacket: collar notch and a slightly flared hem
        lpts.insert(6, T(-24, 208 - 10 * sl)); rpts.insert(6, T(24, 208 - 10 * sl))
        lpts[0] = T(-84, -4); rpts[0] = T(84, -4)
    outline = lpts + rpts[::-1] + [T(0, -8)]
    fill(mask, v.pts(catmull(outline, 7)))
    # ---- head (inherits spine), with yaw revealing cheek / jaw contour on the turning side
    neck_top = T(0, h[-1] - 10 * sl)
    pitch = pose.pitch; yaw = max(-1.2, min(1.2, pose.yaw))
    hr = (D["head"][0], D["head"][1])
    hc = add(neck_top, rot((16 * yaw, -(hr[1] + 18) + 26 * max(0, pitch) - 8 * max(0, -pitch)), lean * 0.7 + math.radians(pose.roll)))
    ang = math.radians(pose.roll + 9 * yaw) + lean * 0.7
    neck_pts = [add(neck_top, rot((-D["neckw"], 8), lean)), add(neck_top, rot((D["neckw"], 8), lean)),
                add(hc, rot((D["neckw"] * 0.9, hr[1] * 0.55), ang)), add(hc, rot((-D["neckw"] * 0.9, hr[1] * 0.55), ang))]
    fill(mask, v.pts(catmull(neck_pts, 4)))
    rx, ry = hr; s_ = 1 if yaw >= 0 else -1; ay = abs(yaw)
    hp = [(0, -ry), (rx * 0.72, -ry * 0.78), (rx, -ry * 0.18), (rx * 0.96, ry * 0.3), (rx * 0.62, ry * 0.78), (0, ry * 0.92),
          (-rx * 0.62, ry * 0.78), (-rx * 0.96, ry * 0.3), (-rx, -ry * 0.18), (-rx * 0.72, -ry * 0.78)]
    hp = [(x, y * (1 - 0.07 * max(0, pitch))) for x, y in hp]
    if ay > 0.15:                                    # cheekbone, nose tip and jaw come into silhouette as the head turns
        k = cl((ay - 0.15) / 0.85)
        k *= 0.45 if kind == "A" else 1.0               # her hair hides most of the cheek
        prof = [(s_ * (rx + 1 + 3 * k), -ry * 0.08), (s_ * (rx + 3 + 6 * k), ry * 0.14 - 3 * pitch), (s_ * (rx + 1 + 3 * k), ry * 0.34), (s_ * (rx * 0.86 + 3 * k), ry * 0.66)]
        idx = 3 if s_ > 0 else 7
        hp = hp[:idx] + prof + hp[idx + 1:] if s_ > 0 else hp[:idx] + prof[::-1] + hp[idx + 1:]
    head = [add(hc, rot(p, ang)) for p in hp]
    fill(mask, v.pts(catmull(head, 5)))
    if kind == "A":                                  # long hair: volume over the skull, falling past the shoulders, ends lag behind the head
        lg = pose.hair_lag * 14
        hair = [(-rx - 3, -ry * 0.25), (-rx * 0.78, -ry * 0.86), (-rx * 0.3, -ry - 6), (rx * 0.3, -ry - 6), (rx * 0.78, -ry * 0.86), (rx + 3, -ry * 0.25), (rx + 6, ry * 0.6)]
        hair = [add(hc, rot(p, ang)) for p in hair]
        tip_y = hc[1] + ry + 58                         # shoulder length, so her shoulders still read beside it
        ends = [(hc[0] + rx + 9 + lg, tip_y - 4), (hc[0] + rx - 6 + lg * 1.2, tip_y + 8), (hc[0] + 8 + lg * 1.3, tip_y + 2),
                (hc[0] - 14 + lg * 1.2, tip_y + 10), (hc[0] - rx + 4 + lg, tip_y + 2), (hc[0] - rx - 9 + lg, tip_y - 6)]
        back = [add(hc, rot((-rx - 6, ry * 0.6), ang))]
        fill(mask, v.pts(catmull(hair + ends + back, 6)))
    else:                                            # short hair: textured crown, ears that hide as he turns
        crown = [add(hc, rot((x, y), ang)) for x, y in [(-rx + 1, -ry * 0.1), (-rx * 0.84, -ry * 0.7), (-rx * 0.42, -ry - 4), (0, -ry - 2), (rx * 0.44, -ry - 5), (rx * 0.84, -ry * 0.7), (rx - 1, -ry * 0.1), (0, -ry * 0.3)]]
        fill(mask, v.pts(catmull(crown, 5)))
        for sd in (-1, 1):
            vis = 1 - cl(sd * yaw) * 0.95
            if vis > 0.1:
                e = add(hc, rot((sd * (rx - 1), 4), ang))
                fill(mask, v.pts(blob(e[0], e[1], 6 * vis, 11, math.degrees(ang), wob=(0.05, -0.08, 0.1, 0.0))))
    # ---- arms
    ar = D["arm"]
    for sd in (-1, 1):
        S = T(sd * (w[3] - 14), h[3] + 4 + (shr if sd > 0 else 0) - 10 * sl)
        if kind == "A" and sd > 0 and pose.reach > 0.01 and pose.drop < 0.98:
            arm_point(mask, v, S, pose, ar, D["hand"], up)
        else:
            out = 10 + 8 * pose.phone if kind == "B" else 8
            E = add(S, rot((sd * out, 98), lean))
            Wr = add(E, rot((-sd * 22, 46 - 26 * pose.phone), lean))   # forearm comes forward (foreshortened)
            fill(mask, v.pts(tube([S, E, Wr], [ar[0], ar[1], ar[2]])))
    return hc

def arm_point(mask, v, S, pose, ar, hs, up):
    tgt = pose.target
    rest = add(S, (12, 150))
    k = pose.reach
    goal = (lerp(rest[0], tgt[0], k), lerp(rest[1], tgt[1], k))
    d = norm(sub(tgt, S))
    wrist_goal = sub(goal, mul(d, 30 * hs)) if k > 0.3 else goal
    dv = sub(wrist_goal, S); dl = math.hypot(*dv) or 1; mx = (98 + 90) * 0.975   # a soft, not locked, elbow
    if dl > mx: wrist_goal = add(S, mul(dv, mx / dl))
    E, Wr = ik2(S, wrist_goal, 98, 90, bend=-1)
    if pose.drop > 0:                                  # lowering toward the camera: foreshortened, hidden by her own body
        f = 1 - pose.drop
        E = add(S, mul(sub(E, S), f)); Wr = add(S, mul(sub(Wr, S), f ** 1.3))
        E = add(E, (-18 * pose.drop, 26 * pose.drop)); Wr = add(Wr, (-30 * pose.drop, 40 * pose.drop))
    fill(mask, v.pts(tube([S, E, Wr], [ar[0], ar[1] * 0.95, ar[2]])))
    # hand: wrist aims the index finger at the target; fingers curl as it points
    hd = norm(sub(tgt, Wr)) if pose.drop < 0.5 else norm(sub(Wr, E))
    hn = (-hd[1], hd[0])
    pt = cl((k - 0.55) / 0.4) * (1 - cl(pose.drop * 2.5)) * (1 - pose.open_hand)
    palm_c = add(Wr, mul(hd, 13 * hs))
    palm = [add(palm_c, add(mul(hd, a * hs), mul(hn, b * hs))) for a, b in [(-12, -10), (6, -12), (14, -6), (14, 7), (4, 11), (-12, 10)]]
    fill(mask, v.pts(catmull(palm, 5)))
    if pt > 0.05:                                       # index finger extended, others curled under, thumb along the side
        base = add(palm_c, mul(hd, 10 * hs))
        tip = add(base, mul(hd, 30 * hs * pt))
        fill(mask, v.pts(tube([base, add(base, mul(hd, 15 * hs * pt)), tip], [5.2 * hs, 4.4 * hs, 3.4 * hs], 4)))
        knuckles = add(palm_c, add(mul(hd, 12 * hs), mul(hn, 7 * hs)))
        fill(mask, v.pts(blob(knuckles[0], knuckles[1], 9 * hs, 6 * hs, math.degrees(math.atan2(hd[1], hd[0])))))
    else:                                               # relaxed / open hand: fingers together, slightly curved
        f0 = add(palm_c, mul(hd, 10 * hs)); f1 = add(f0, add(mul(hd, 16 * hs), mul(hn, 3 * hs)))
        fill(mask, v.pts(tube([f0, add(f0, mul(hd, 8 * hs)), f1], [8 * hs, 7 * hs, 5 * hs], 4)))
    th = add(palm_c, add(mul(hd, 4 * hs), mul(hn, -11 * hs)))
    fill(mask, v.pts(tube([add(palm_c, mul(hn, -7 * hs)), th, add(th, add(mul(hd, 8 * hs), mul(hn, -3 * hs)))], [5 * hs, 4.5 * hs, 3.5 * hs], 4)))

# ---------------------------------------------------------------- bench (cast-iron ends, two slats)
def bench(mask, v):
    for yb in (1316, 1360):
        fill(mask, v.pts(catmull([(252, yb + 2), (543, yb - 3), (832, yb + 2), (832, yb + 17), (543, yb + 13), (252, yb + 17)], 6)))
    fill(mask, v.pts(catmull([(240, 1402), (846, 1402), (846, 1416), (240, 1416)], 3)))
    for x0, sd in ((256, -1), (828, 1)):
        frame = [(x0, 1300), (x0 + sd * 10, 1296), (x0 + sd * 14, 1330), (x0 + sd * 6, 1400), (x0 + sd * 18, 1440), (x0 + sd * 26, 1490),
                 (x0 + sd * 12, 1490), (x0 + sd * 4, 1448), (x0 - sd * 8, 1490), (x0 - sd * 20, 1490), (x0 - sd * 6, 1420), (x0 - sd * 4, 1330)]
        fill(mask, v.pts(catmull(frame, 5)))

# ---------------------------------------------------------------- landscape (multiplane)
def ridge(x0, x1, base, amps, freqs, phase, step=24):
    xs = np.arange(x0, x1 + step, step, dtype=float)
    y = base + sum(a * np.sin(xs * f + p) for a, f, p in zip(amps, freqs, phase))
    return list(zip(xs, y)) + [(x1, 4000), (x0, 4000)]

MOUNTAINS = ridge(-2200, 3300, 1150, (64, 30, 12), (0.0016, 0.0047, 0.013), (0.6, 2.1, 0.3))
HILLS = ridge(-1800, 2900, 1218, (30, 14, 5), (0.0028, 0.0069, 0.021), (1.7, 0.4, 2.2))
MEADOW = ridge(-1400, 2500, 1312, (8, 3), (0.004, 0.017), (0.2, 1.3))
KNOLL = ridge(-900, 2000, 1478, (8, 3), (0.005, 0.02), (0.0, 0.7))

def tree_line():
    rng = np.random.default_rng(21); out = []
    for x in np.concatenate([np.arange(-900, 250, 30), np.arange(840, 2000, 28)]):
        x += rng.uniform(-10, 10)
        base = 1218 + 30 * math.sin(x * 0.0028 + 1.7) + 14 * math.sin(x * 0.0069 + 0.4) + 5 * math.sin(x * 0.021 + 2.2)
        s = rng.uniform(0.55, 1.25)
        if rng.random() < 0.6:   # rounded deciduous
            out.append(blob(x, base - 30 * s, 22 * s, 30 * s, 0, wob=tuple(rng.uniform(-0.12, 0.12, 6)), n=10))
        else:                    # slender cypress
            out.append(catmull([(x - 8 * s, base), (x - 10 * s, base - 30 * s), (x, base - 74 * s), (x + 10 * s, base - 30 * s), (x + 8 * s, base)], 5))
        out.append([(x - 1.5, base + 4), (x + 1.5, base + 4), (x + 1.5, base - 8), (x - 1.5, base - 8)])
    return out
TREES = tree_line()

def grass(t, rng_seed=11, n=90, base=1566, hmin=60, hmax=170, xr=(-420, 1500)):
    rng = np.random.default_rng(rng_seed); out = []
    for i in range(n):
        x = rng.uniform(*xr); hgt = rng.uniform(hmin, hmax); wd = rng.uniform(4, 9); ph = rng.uniform(0, 6)
        sway = 10 * math.sin(t * 1.3 + x * 0.004 + ph) + 5 * math.sin(t * 2.9 + ph)
        curve = rng.uniform(-18, 18)
        P = [(x - wd, base), (x - wd * 0.6 + curve * 0.4 + sway * 0.3, base - hgt * 0.45), (x + curve + sway, base - hgt), (x + wd * 0.5 + curve * 0.4 + sway * 0.3, base - hgt * 0.45), (x + wd, base)]
        out.append(catmull(P, 4))
        if rng.random() < 0.18:   # seed head
            tip = (x + curve + sway, base - hgt)
            out.append(blob(tip[0] + 2, tip[1] - 10, 5, 13, 10 + sway, n=8))
    return out

def rim_mask(mask, sun_xy, strength):
    """thin directional light on the edges that face the sun; fades with distance from it."""
    m = mask.astype(np.float32) / 255
    sx, sy = sun_xy
    dx, dy = norm((sx - 540, sy - 900)); dx, dy = dx * 2.2, max(1.6, dy * 2.2)
    M = np.float32([[1, 0, -dx], [0, 1, -dy]])
    shifted = cv2.warpAffine(m, M, (W, H), borderValue=0)
    edge = np.clip(m - shifted, 0, 1)
    yy, xx = np.mgrid[0:H:8, 0:W:8]
    fall = np.exp(-(((xx - sx) / 900.0) ** 2 + ((yy - sy) / 700.0) ** 2)).astype(np.float32)
    fall = cv2.resize(fall, (W, H))
    return cv2.GaussianBlur(edge, (0, 0), 0.8) * fall * strength

def draw_thread(canvas, v, p0, c, p1, upto, width, alpha=1.0, n=48):
    if upto <= 0.005: return None
    P = qbez(p0, c, p1, n, upto); S = v.pts(P)
    cv2.polylines(canvas, [np.round(S * SC).astype(np.int32).reshape(-1, 1, 2)], False, int(255 * cl(alpha)), max(1, int(round(width * v.s()))), lineType=cv2.LINE_AA, shift=SH)
    return S[-1]


# ================================================================ light: sky presets, sun, layers, grain
SKIES = {   # top colour, horizon colour (RGB). v7 is "golden"; the others keep the same warm family for variety
    "golden": ((228, 201, 158), (216, 158, 98)),
    "sunset": ((222, 176, 140), (214, 120, 78)),
    "rose":   ((206, 168, 168), (222, 150, 108)),
    "dusk":   ((108, 92, 118), (214, 132, 92)),
    "night":  ((30, 23, 22), (128, 78, 50)),
}
LAND = {    # far mountains, hills/trees, lake, meadow (day); every preset is lit from the same low sun
    "golden": ((206, 150, 108), (156, 102, 72), (214, 150, 96), (96, 64, 46)),
    "sunset": ((198, 128, 96), (146, 88, 64), (210, 128, 84), (88, 56, 42)),
    "rose":   ((180, 132, 120), (134, 90, 80), (204, 140, 110), (84, 56, 48)),
    "dusk":   ((112, 84, 96), (82, 60, 70), (150, 100, 84), (52, 38, 40)),
    "night":  ((74, 50, 42), (54, 37, 31), (64, 44, 38), (38, 27, 23)),
}
_SKYC = {}
def sky(preset="golden"):
    if preset not in _SKYC:
        top, hor = (np.array(c, np.float32) for c in SKIES[preset])
        k = np.clip(yy / 1470.0, 0, 1)[..., None]
        _SKYC[preset] = top * (1 - k) + hor * k
    return _SKYC[preset].copy()

def mix_sky(a, b, k):
    return sky(a) if k <= 0 else sky(b) if k >= 1 else sky(a) * (1 - k) + sky(b) * k

def mix_col(pa, pb, k, i):
    return tuple(lerp(x, y, k) for x, y in zip(LAND[pa][i], LAND[pb][i]))

def add_sun(base, sx, sy, k, s):
    if k <= 0.01: return base
    spr = SUN if abs(s - 1) <= 0.02 else cv2.resize(SUN, (int(900 * s), int(900 * s)), interpolation=cv2.INTER_LINEAR)
    h2 = spr.shape[0] // 2; x0, y0 = int(sx) - h2, int(sy) - h2
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + spr.shape[1]), min(H, y0 + spr.shape[0])
    if xb <= xa or yb <= ya: return base
    sp = spr[ya - y0:yb - y0, xa - x0:xb - x0]; a = sp[..., 3:4] * k
    base[ya:yb, xa:xb] = base[ya:yb, xa:xb] * (1 - a) + sp[..., :3] * a
    return base

def layer_fill(base, polys, depth, v, col, alpha=1.0, blur=0):
    m = np.zeros((H, W), np.uint8)
    for P in polys: fill(m, v.pts(P, depth))
    if blur > 0.5: m = cv2.GaussianBlur(m, (0, 0), blur)
    fa = m[..., None].astype(np.float32) * (alpha / 255.0)
    return base * (1 - fa) + np.array(col, np.float32) * fa, m

def tint(day, nite, n): return tuple(lerp(a, b, n) for a, b in zip(day, nite))
GRAIN = [np.random.default_rng(k).normal(0, 2.2, (H, W, 1)).astype(np.float32) for k in range(3)]
CLOUDS = [(220, 420, 260, 26), (760, 560, 320, 22), (430, 700, 220, 16), (980, 330, 240, 20)]

def clouds(base, v, t, col=(244, 214, 172), alpha=0.42):
    polys = [blob(x + 6 * t, y, w_, h_, 0, wob=(0.1, -0.15, 0.2, -0.1, 0.12, -0.05), n=12) for x, y, w_, h_ in CLOUDS]
    return layer_fill(base, polys, 0.1, v, col, alpha, blur=6)[0]

def haze(base, v, y=1150, strength=0.28, col=(250, 222, 176)):
    hz = np.clip(1 - np.abs(np.arange(H) - v.p(0, y, 0.22)[1]) / 170.0, 0, 1)[:, None, None].astype(np.float32) * strength
    return base * (1 - hz) + np.array(col, np.float32) * hz

rg_ = np.random.default_rng(5); GLITTER = [(rg_.uniform(-80, 80), rg_.uniform(1244, 1298), rg_.uniform(10, 46), rg_.uniform(0, 6)) for _ in range(26)]
def lakeside(base, v, t, preset="golden", glitter=1.0, sun_x=541):
    """v7's landscape: mountains, haze, hills and trees, a lake with the sun's glitter, the meadow."""
    base, _ = layer_fill(base, [MOUNTAINS], 0.2, v, LAND[preset][0])
    base = haze(base, v)
    base, _ = layer_fill(base, [HILLS] + TREES, 0.35, v, LAND[preset][1])
    lake = [(-1500, 1238), (2600, 1238), (2600, 1318), (-1500, 1318)]
    base, lm = layer_fill(base, [lake], 0.5, v, LAND[preset][2])
    gm = np.zeros((H, W), np.float32)
    for dx, gy, ln, ph in GLITTER:
        a = (0.5 + 0.5 * math.sin(t * 3.1 + ph)) * glitter
        x0, y0 = v.p(sun_x + dx - ln / 2, gy, 0.5); x1, _ = v.p(sun_x + dx + ln / 2, gy, 0.5)
        cv2.line(gm, (int(x0), int(y0)), (int(x1), int(y0)), a, max(1, int(1.6 * v.s(0.5))), cv2.LINE_AA)
    gm *= lm.astype(np.float32) / 255
    base = base * (1 - gm[..., None]) + np.array([255, 236, 196], np.float32) * gm[..., None]
    base, _ = layer_fill(base, [MEADOW] + grass(t, 3, 80, 1318, 12, 34), 0.8, v, LAND[preset][3])
    return base

# ---------------------------------------------------------------- the city: skyline, rooftops, lit windows
def _skyline(seed, x0, x1, base_y, hmin, hmax, wmin, wmax):
    rng = np.random.default_rng(seed); out = []; wins = []; x = x0
    while x < x1:
        w_ = rng.uniform(wmin, wmax); h_ = rng.uniform(hmin, hmax); top = base_y - h_
        P = [(x, 4000), (x, top), (x + w_, top), (x + w_, 4000)]
        if rng.random() < 0.25:                                     # a few roofs with character: dome, spire, stepped top
            kind = rng.integers(3)
            if kind == 0: P = [(x, 4000), (x, top)] + [(x + w_ / 2 + w_ / 2 * math.cos(a), top - w_ * 0.35 * math.sin(a)) for a in np.linspace(math.pi, 0, 9)] + [(x + w_, top), (x + w_, 4000)]
            elif kind == 1: P = [(x, 4000), (x, top), (x + w_ * 0.45, top), (x + w_ / 2, top - h_ * 0.35), (x + w_ * 0.55, top), (x + w_, top), (x + w_, 4000)]
            else: P = [(x, 4000), (x, top), (x + w_ * 0.2, top), (x + w_ * 0.2, top - 26), (x + w_ * 0.8, top - 26), (x + w_ * 0.8, top), (x + w_, top), (x + w_, 4000)]
        out.append(P)
        for wy in np.arange(top + 22, base_y - 10, 30):
            for wx in np.arange(x + 10, x + w_ - 14, 22):
                if rng.random() < 0.22: wins.append((wx, wy, rng.uniform(0, 6)))
        x += w_ + rng.uniform(-6, 10)
    return out, wins
CITY_FAR, WIN_FAR = _skyline(31, -1600, 2700, 1250, 60, 230, 50, 120)
CITY_NEAR, WIN_NEAR = _skyline(47, -1400, 2500, 1290, 30, 120, 70, 160)

def city(base, v, t, preset="golden", lights=0.0):
    """a city at golden hour instead of the lake: far towers in haze, nearer rooftops; windows light up as `lights` -> 1."""
    base, _ = layer_fill(base, CITY_FAR, 0.22, v, LAND[preset][0])
    base = haze(base, v, 1210, 0.24)
    base, _ = layer_fill(base, CITY_NEAR, 0.4, v, LAND[preset][1])
    if lights > 0.01:
        m = np.zeros((H, W), np.float32)
        for (wins, d) in ((WIN_FAR, 0.22), (WIN_NEAR, 0.4)):
            for wx, wy, ph in wins:
                a = lights * (0.55 + 0.45 * math.sin(ph + 0.2 * t))
                (x0, y0), (x1, y1) = v.p(wx, wy, d), v.p(wx + 8, wy + 12, d)
                cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), a, -1)
        base = base * (1 - m[..., None]) + np.array([255, 214, 150], np.float32) * m[..., None]
    return base

# ---------------------------------------------------------------- props on the subject plane (fill into the figure mask)
def terrace(mask, v, cups=True, top=1394, cup_x=(824, 862)):
    """a rooftop terrace: a low parapet just below the couple's backs, two cups on it, two bistro chairs under them."""
    fill(mask, v.pts([(-600, top), (1700, top), (1700, 4000), (-600, 4000)]))
    fill(mask, v.pts([(-600, top - 8), (1700, top - 8), (1700, top + 2), (-600, top + 2)]))                # coping stone
    if cups:
        for cx_ in cup_x:
            fill(mask, v.pts(catmull([(cx_ - 14, top - 8), (cx_ - 15, top - 30), (cx_ + 15, top - 30), (cx_ + 14, top - 8)], 3)))
            fill(mask, v.pts(blob(cx_ + 19, top - 19, 6, 7, 0, n=8)))
    for hx in (430, 652):                                                                                 # chair backs
        for sd in (-1, 1):
            fill(mask, v.pts(tube([(hx + sd * 70, 1430), (hx + sd * 74, 1360), (hx + sd * 62, 1318)], [6, 5, 5])))
        fill(mask, v.pts(tube([(hx - 64, 1322), (hx, 1310), (hx + 64, 1322)], [6, 6, 6])))

def street_lamp(mask, v, x=900, top=900, ground=1500, depth=1.0):
    fill(mask, v.pts([(x - 5, ground), (x - 4, top + 40), (x + 4, top + 40), (x + 5, ground)], depth))
    fill(mask, v.pts(tube([(x, top + 40), (x - 10, top + 10), (x - 46, top)], [4, 4, 4]), depth))
    fill(mask, v.pts(catmull([(x - 70, top + 34), (x - 58, top - 4), (x - 34, top - 4), (x - 22, top + 34)], 4), depth))

def ground(mask, v, y=1478):
    fill(mask, v.pts(ridge(-900, 2000, y, (8, 3), (0.005, 0.02), (0.0, 0.7))))

def light_figures(base, fig, sun_xy, strength, rim_col=(246, 196, 132)):
    """the subject plane as one ink silhouette with a thin rim of sunlight on the edges facing the sun."""
    rim = rim_mask(fig, sun_xy, strength)
    fa = fig[..., None].astype(np.float32) / 255
    base = base * (1 - fa) + np.array(INK, np.float32) * fa
    return base * (1 - rim[..., None]) + np.array(rim_col, np.float32) * rim[..., None]

def glow_points(base, pts, col=(255, 226, 170), r=10, a=0.8):
    """small warm lights (a phone screen, a lamp, a candle) with a soft halo, drawn at quarter size."""
    m = np.zeros((H // 4, W // 4), np.float32)
    for (x, y, k) in pts:
        if k > 0.01: cv2.circle(m, (int(x / 4), int(y / 4)), max(1, int(r / 4)), k, -1, cv2.LINE_AA)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 3.0), (W, H)) * a
    for (x, y, k) in pts:
        if k > 0.01: cv2.circle(m, (int(x), int(y)), max(1, int(r * 0.35)), k, -1, cv2.LINE_AA)
    m = np.clip(m, 0, 1)[..., None]
    return base * (1 - m) + np.array(col, np.float32) * m


# ================================================================ the voice: timings, captions, words in the sky
def timing(meta_path=None):
    """Word timings of the narration. On GitHub, render.py synthesises the voice first and passes FILM_TIMING (json:
    {"duration", "lines": [{"text", "start", "end", "words": [{"word", "start", "end"}]}]}). In a local preview without
    Kokoro the timings are estimated from meta.voiceover (about 3 words a second, calibrated on v7), so stills line up closely."""
    p = _os.environ.get("FILM_TIMING")
    if p and _os.path.exists(p): return json.load(open(p))
    import inspect
    if meta_path is None:
        caller = inspect.stack()[1].filename; meta_path = _os.path.join(_os.path.dirname(_os.path.abspath(caller)), "meta.json")
    meta = json.load(open(meta_path)); cur = 0.1; lines = []
    for ln in meta["voiceover"]:
        cur = max(cur, float(ln.get("t", 0)))
        words = []; s = cur
        for wd in ln["text"].split():
            d = 0.11 + 0.04 * len(wd.strip(",.?!:;\u201c\u201d\""))
            words.append({"word": wd, "start": round(s, 3), "end": round(s + d, 3)}); s += d
            if wd[-1] in ",:;": s += 0.12
        lines.append({"text": ln["text"], "start": round(cur, 3), "end": round(s, 3), "words": words, "estimated": True})
        cur = s + float(ln.get("pause", 0.3))
    return {"duration": round(cur, 3), "lines": lines, "estimated": True}

def wt(TM, line, prefix, default=None):
    """start time of the first word in line `line` beginning with `prefix` (case-insensitive)."""
    for w in TM["lines"][line]["words"]:
        if w["word"].lower().strip("\u201c\"'").startswith(prefix.lower()): return w["start"]
    return default if default is not None else TM["lines"][line]["start"]

def phrases(TM, skip=(), max_words=6):
    """caption phrases (start, end, text) from the spoken lines; lines in `skip` are shown as typography instead."""
    out = []
    for li, ln in enumerate(TM["lines"]):
        if li in skip: continue
        cur = []
        for w in ln["words"]:
            cur.append(w)
            if len(cur) >= max_words or w["word"][-1] in ",.?:!": out.append(cur); cur = []
        if cur: out.append(cur)
    res = []
    for i, p in enumerate(out):
        s = p[0]["start"] - 0.06
        e = out[i + 1][0]["start"] - 0.08 if i + 1 < len(out) else p[-1]["end"] + 0.7
        res.append((s, min(e, p[-1]["end"] + 0.7), " ".join(w["word"] for w in p)))
    return res

CAP_Y = 1286
SCRIM = np.clip(1 - np.abs(np.arange(H) - 1352) / 190.0, 0, 1).astype(np.float32) ** 1.4 * 0.62
def captions(layer, t, PHR, col=CREAM, size=52):
    """v7 captions: Inter SemiBold 52 in the lower third, a soft shadow round the letters (added in finish())."""
    vis = 0.0
    for s0, e, txt in PHR:
        if s0 <= t < e:
            k = ease_out((t - s0) / 0.22); vis = k * (1 - cl((t - (e - 0.12)) / 0.12))
            f = font(F_ISB, size); lines, cur = [], ""
            for w in txt.split():
                trial = (cur + " " + w).strip()
                if f.getlength(trial) > 840 and cur: lines.append(cur); cur = w
                else: cur = trial
            lines.append(cur)
            y0 = CAP_Y + (66 if len(lines) == 1 else 0)
            for j, ln in enumerate(lines):
                paste(layer, text_sprite(ln, F_ISB, size, col + (255,)), 540 - f.getlength(ln) / 2, y0 + j * 66 + (1 - k) * 10, vis)
    return vis

def words_line(layer, words, times, y, size=86, col=INK, face=None, t=0.0, out=None, cx=540):
    """a sentence whose words arrive as they are spoken (v7's closing line). Returns the line's width."""
    face = face or F_IT; f = font(face, size); tot = f.getlength(" ".join(words)); x = cx - tot / 2
    fo = 1.0 if out is None else 1 - cl((t - out) / 0.3)
    for w, tw in zip(words, times):
        k = ease_out((t - tw + 0.04) / 0.3) * fo
        paste(layer, text_sprite(w, face, size, col + (255,)), x, y + 12 * (1 - k), k)
        x += f.getlength(w + " ")
    return tot

def line(layer, s, y, size, col, a, face=None, cx=540, track=0, rise=0.0):
    face = face or F_IT; f = font(face, size)
    w = (sum(f.getlength(c) + track for c in s) - track) if track else f.getlength(s)
    paste(layer, text_sprite(s, face, size, col + (255,), track), cx - w / 2, y + rise, a)

def finish(out, layer, cap, t, cap_vis):
    """grain, the typography layer, and the captions with a soft ink shadow round the letters only."""
    out = np.clip(out + GRAIN[int(t * 30) % 3], 0, 255)
    if cap_vis > 0:
        sh_ = cv2.GaussianBlur(np.asarray(cap)[..., 3].astype(np.float32) / 255, (0, 0), 9) * 0.75
        sh_ = np.clip(sh_ * 1.6, 0, 0.8)[..., None]
        out = out * (1 - sh_) + np.array(INK, np.float32) * sh_
    Lr = np.asarray(layer).astype(np.float32); al = Lr[..., 3:4] / 255
    out = out * (1 - al) + Lr[..., :3] * al
    Cr = np.asarray(cap).astype(np.float32); ca = Cr[..., 3:4] / 255
    return (out * (1 - ca) + Cr[..., :3] * ca).astype(np.uint8)

def new_layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def flap(t, hz=5): return -60 + 100 * abs(math.sin(t * 2 * math.pi * hz))
def arc(p0, p1, u, h): return lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) - h * math.sin(math.pi * u)

def preset_for(fid):
    """sky preset by film number, so the profile grid alternates gently: golden -> rose -> dusk."""
    import re as _re
    m = _re.search(r"(\d+)$", fid); n = int(m.group(1)) if m else 0
    return ("golden", "rose", "dusk")[n % 3]


# ================================================================ the follow (founder, 2026-12-26: "good views but nobody follows")
FOLLOW_LINE = "Follow for a new law every day."      # the spoken last line of every law, and its end card

def series_tag(layer, t, law, until=3.2, y=206, col=(96, 66, 44)):
    """the first seconds say this is a series worth following: 'LAW 15  ·  ONE LAW A DAY'."""
    if law is None or t > until + 0.4: return
    a = ease_out((t - 0.05) / 0.35) * (1 - cl((t - until) / 0.4))
    line(layer, f"LAW {int(law)}  \u00b7  ONE LAW A DAY", y, 26, col, 0.9 * a, face=F_ISB, track=6)

def end_card(layer, t, t0, law, ink=INK, soft=(70, 52, 40), y=520):
    """the close: the follow line as it is spoken, the next law's promise, the handle."""
    a = ease_out((t - t0) / 0.45)
    if a <= 0: return
    line(layer, FOLLOW_LINE, y + 12 * (1 - a), 60, ink, a)
    b = ease_out((t - (t0 + 0.9)) / 0.45)
    if law is not None: line(layer, f"Law {int(law) + 1} is next.", y + 92 + 10 * (1 - b), 46, soft, b)
    c = ease_out((t - (t0 + 1.3)) / 0.45)
    line(layer, "@THEDATINGLENS_", y + 176, 26, soft, 0.9 * c, face=F_ISB, track=8)
