"""v5 rig: organic Catmull-Rom vector characters on a hierarchical skeleton, multiplane landscape, directional light."""
import math
import numpy as np, cv2

W, H = 1080, 1920
SH = 3; SC = 1 << SH

def cl(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a) * k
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
