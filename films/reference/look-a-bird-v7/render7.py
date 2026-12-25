"""'Look, a bird.' v5: craft upgrade (Million-View Studio V6.5). VAR=A|B selects the opening.
Usage: python3 render4.py stills t1 t2 ... | clip NAME t0 t1 | video
"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
import lib4 as L
from rig5 import *

FPS = 30
VAR = os.environ.get("VAR", "B")
OPEN = os.environ.get("OPEN", "C")
TM = json.load(open(f"timing_{VAR}.json")); B = TM["beats"]
def wt(b, prefix):
    for w in B[b]["words"]:
        if w["word"].lower().startswith(prefix): return w["start"]
    return None
T_HE, T_PSY, T_BIDW = B[1]["start"], B[2]["start"], wt(2, "bid")
T_TINY = wt(2, "tiny") or T_BIDW + 0.45
T_ATT = wt(2, "attention") or T_BIDW + 0.9
T_MEANS = wt(0, "means"); T_CONNECT = wt(0, "connect")
T_GLANCE = max(0.95, T_HE - 1.9)
T_LAB = B[3]["start"]; T_AVG = B[4]["start"]; T_STILL = wt(4, "still"); T_86 = wt(4, "eighty")
T_DIVB, T_DIV, T_33 = B[5]["start"], wt(5, "divorced"), wt(5, "thirty")
T_SO, T_LOOK6, T_UP, T_NEVER, T_END = B[6]["start"], wt(6, "look"), B[7]["start"], B[8]["start"], B[8]["end"]
DUR = round(T_END + 1.75, 2)
INK, CREAM, GOLD = L.INK, L.CREAM, L.GOLD
THREAD = (255, 243, 212)
A_HIP, B_HIP = (430, 1412), (652, 1412)

# ---------------------------------------------------------------- camera: shots
CAM = Cam([
    (0.00, 556, 1170, 1.5), (T_HE - 0.01, 574, 1172, 1.66),             # 1 medium: the bid (slow dolly in)
    (T_HE, 614, 1176, 2.75), (T_PSY - 0.05, 622, 1180, 2.86),             # 2 close-up over her shoulder (hard cut)
    (T_PSY + 0.9, 548, 1150, 1.36), (T_LAB - 0.1, 548, 1142, 1.44),       # 3 medium-wide: the thread
    (T_LAB + 1.3, 545, 700, 0.62), (T_SO - 0.25, 545, 690, 0.60),         # 4-5 crane up into the evening sky: evidence
    (T_SO + 0.85, 612, 1176, 2.6), (T_UP + 0.55, 604, 1170, 2.45),        # 6 crane down into the close-up: the answer
    (T_NEVER + 0.45, 552, 1150, 1.5), (DUR, 552, 1146, 1.58),            # 7 medium: resolution
])

def night(t): return smooth((t - (T_AVG - 0.1)) / 1.2) * (1 - smooth((t - (T_SO - 0.3)) / 1.1))
NIGHT = np.empty_like(L.SKY_IMG)
_k = np.clip(L.yy / 1500.0, 0, 1)[..., None]
NIGHT[:] = np.array([30, 23, 22], np.float32) * (1 - _k) ** 1.5 + np.array([128, 78, 50], np.float32) * (1 - (1 - _k) ** 1.5)
rs = np.random.default_rng(9); STARS = [(rs.uniform(0, W), rs.uniform(0, 1150), rs.uniform(0.6, 1.8), rs.uniform(0, 6)) for _ in range(70)]

# ---------------------------------------------------------------- bird path (world) — the motif carries every scene
PERCH = (826, 1318)
def bird_state(t):
    """returns (x, y, wing or None, scale_world)"""
    TX = T_HE + 1.3
    if t < TX:
        u = t / TX; return 660 + 640 * u, 720 - 40 * math.sin(u * 4.2) - 230 * smooth((t - T_HE + 0.6) / 0.9), flap(t), 0.52
    if t < T_PSY + 0.6:
        u = io_((t - TX) / (T_PSY + 0.6 - TX)); x, y = arc((1380, 620), PERCH, u, 160); return x, y, flap(t), 0.52
    if t < T_LAB + 0.1:
        hop = -20 * pulse(t, T_ATT, 0.3); return PERCH[0], PERCH[1] + hop, None, 0.52
    if t < T_LAB + 1.4:
        u = io_((t - T_LAB - 0.1) / 1.3); x, y = arc(PERCH, (560, 330), u, 120); return x, y, flap(t), 0.52
    if t < T_AVG + 0.9:
        w = t - (T_LAB + 1.4); return 560 + 120 * math.sin(w * 2.0), 330 - 60 * math.sin(w * 3.0), flap(t), 0.52
    if t < T_AVG + 2.0:
        u = io_((t - T_AVG - 0.9) / 1.1); x0, y0 = 560 + 120 * math.sin((T_AVG + 0.9 - T_LAB - 1.4) * 2.0), 330 - 60 * math.sin((T_AVG + 0.9 - T_LAB - 1.4) * 3.0)
        x, y = arc((x0, y0), PERCH, u, -40); return x, y, flap(t), 0.52
    if t < T_SO + 0.15:
        return PERCH[0], PERCH[1], None, 0.52
    if t < T_LOOK6:                                                    # takes off and hangs in the air above him
        u = io_((t - T_SO - 0.15) / (T_LOOK6 - T_SO - 0.15)); x, y = arc(PERCH, (705, 845), u, 40); return x, y, flap(t, 6), 0.52
    if t < T_UP + 0.25:
        w = t - T_LOOK6; return 705 - 40 * math.sin(w * 2.4), 845 - 18 * math.sin(w * 3.6), flap(t, 6), 0.52
    u = t - (T_UP + 0.25); x0 = 705 - 40 * math.sin((T_UP + 0.25 - T_LOOK6) * 2.4); y0 = 845 - 18 * math.sin((T_UP + 0.25 - T_LOOK6) * 3.6)
    RET = T_NEVER + 0.9
    if t < RET:
        return x0 - 190 * u, y0 - 380 * u ** 1.15, flap(t, 6), 0.52
    if t < RET + 1.3:                                                  # it comes back and lands beside them, unnoticed
        uu = RET - (T_UP + 0.25); p0 = (x0 - 190 * uu, y0 - 380 * uu ** 1.15)
        k = io_((t - RET) / 1.3); x, y = arc((1300, 760), PERCH, k, 120); return x, y, flap(t, 5), 0.52
    tilt = pulse(t, RET + 1.8, 0.5)
    return PERCH[0], PERCH[1] - 6 * tilt, None, 0.52

def io_(x): return ease_io(x)
def flap(t, hz=5): return -60 + 100 * abs(math.sin(t * 2 * math.pi * hz))
def arc(p0, p1, u, h): return lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) - h * math.sin(math.pi * u)

# ---------------------------------------------------------------- choreography
BIDS = []                                                             # the lab montage: bids, some answered
for i, (dt, src, ok) in enumerate([(0.10, "A", 1), (0.36, "B", 1), (0.62, "A", 0), (0.86, "B", 1), (1.10, "A", 1), (1.34, "B", 0), (1.58, "A", 1), (1.80, "B", 1)]):
    BIDS.append(dict(t0=T_LAB + dt, src=src, ok=ok))

def poses(t):
    A, Bp = Pose(), Pose()
    A.breath = math.sin(t * 1.9); Bp.breath = math.sin(t * 1.6 + 1.0)
    bx, by, _, _ = bird_state(t)
    # ---- opening: she has seen the bird. Head leads, shoulder lifts, arm follows, wrist aims, finger last.
    A.target = (bx, by)
    A.reach = back_out(0.75 + t / 0.5, 1.2) if t < 0.25 else 1.0
    A.shrug = 0.55 * (1 - io_((t - 0.5) / 0.8))
    A.lean = 3.0 * (1 - io_((T_HE + 0.4 - 0.0 - t) * -1 / 0.6)) if t < T_HE else 3.0 * (1 - io_((t - T_HE - 0.3) / 0.6))
    glance = io_((t - 0.42) / 0.3) * (1 - io_((t - 1.45) / 0.3)) + io_((t - 2.15) / 0.35) * (1 - io_((t - (T_HE + 0.75)) / 0.5))
    A.yaw = 0.35 + 0.62 * glance                                                                # pointing at the bird, watching him
    A.roll = 6 * glance * (1 - io_((t - (T_HE - 0.3)) / 0.4))                                    # a hopeful tilt, that fades
    A.pitch = -0.45 * (1 - 0.7 * glance) * (1 - io_((t - T_HE) / 0.4)) + 0.42 * io_((t - (T_HE + 0.7)) / 0.55) * (1 - io_((t - T_PSY - 0.1) / 0.6))
    A.reach -= 0.14 * io_((t - (T_HE - 0.35)) / 0.3) * (1 - io_((t - T_PSY) / 0.2))                 # hesitation: the hand pauses, the finger softens
    A.drop = io_((t - (T_HE + 0.08)) / 0.75)                                                         # she gives up the gesture
    A.lean += -3.5 * io_((t - (T_HE + 0.55)) / 0.6) * (1 - io_((t - (T_PSY + 0.05)) / 0.5))          # a little more distance
    A.slump = 0.6 * io_((t - (T_HE + 0.65)) / 0.6) * (1 - io_((t - T_PSY + 0.1) / 0.7))           # and her shoulders settle
    # ---- the bid made visible: a small open-hand reach toward him
    g = io_((t - (T_PSY + 0.1)) / 0.45) * (1 - io_((t - (T_TINY + 0.2)) / 0.6))
    if g > 0:
        A.drop = max(0.0, 1 - g * 1.4) if t < T_TINY else 1 - g; A.reach = 0.55; A.target = (650, 1180); A.open_hand = 1.0
        A.yaw = max(A.yaw, 0.9 * g); A.lean = 6 * g; A.pitch = 0.1 * g
    if t < T_SO:                                                       # as her signal dissolves, her eyes go down
        dz = io_((t - (T_TINY + 0.25)) / 0.5) * (1 - io_((t - (T_LAB + 0.3)) / 0.5))
        A.pitch += 0.35 * dz; A.yaw -= 0.35 * dz
    # ---- the lab: heads turn toward answered bids, a little late (people respond, they are not triggered)
    for b in BIDS:
        p = pulse(t, b["t0"] + 0.3, 0.6)
        if b["ok"]:
            if b["src"] == "A": Bp.yaw -= 0.85 * p; Bp.pitch -= 0.9 * p; A.yaw += 0.7 * p; A.lean += 3 * p
            else: A.yaw += 0.95 * p; Bp.yaw -= 0.55 * p; Bp.lean -= 3 * p
        elif b["src"] == "A": A.yaw += 0.55 * p; A.slump += 0.2 * pulse(t, b["t0"] + 0.6, 0.6)
    st = io_((t - T_AVG) / 0.8) * (1 - io_((t - T_SO + 0.2) / 0.6))
    A.pitch -= 0.45 * st
    # ---- the second bid: anticipation, then the reach with overshoot and settle; finger tracks the bird
    if t >= T_SO:
        A.drop = 0.0; A.open_hand = 0.0
        A.shrug = 0.9 * pulse(t, T_LOOK6 - 0.45, 0.35) + 0.4 * io_((t - T_LOOK6 + 0.1) / 0.3) * (1 - io_((t - T_UP - 0.4) / 0.6))
        r = back_out((t - (T_LOOK6 - 0.15)) / 0.45, 1.25)
        A.reach = max(0.001, r); A.target = (bx, by)
        A.drop = io_((t - (T_UP + 0.6)) / 0.6) if r > 0.01 else 1.0
        A.yaw = 0.25 + 0.85 * back_out((t - (T_UP + 0.2)) / 0.45, 1.1)                  # she sees him look up and turns to him
        A.pitch = -0.45 * (1 - io_((t - (T_UP + 0.2)) / 0.4)) - 0.22 * pulse(t, T_UP + 0.14, 0.4)   # a small surprised lift: he looked
        A.lean = 7 * io_((t - (T_UP + 0.95)) / 1.0)
        A.slump = -0.15 * io_((t - (T_UP + 0.2)) / 0.5)
    # ---- him: on his phone (slumped, thumb scroll), until "look up"
    Bp.phone = 1 - io_((t - (T_UP + 0.05)) / 0.45)
    Bp.slump = 1 - io_((t - (T_UP + 0.12)) / 0.55)                                       # shoulders straighten a beat after the head
    lift = back_out((t - (T_UP + 0.12)) / 0.42, 1.35)                                    # a beat of hearing her first
    Bp.pitch += 1.0 + 0.16 * pulse(t, T_UP - 0.04, 0.16) - 1.55 * lift                   # a tiny dip, then the lift
    Bp.pitch += 0.55 * io_((t - (T_UP + 0.6)) / 0.4)
    turn = back_out((t - (T_UP + 0.52)) / 0.5, 1.15)
    Bp.yaw += 0.3 * lift * (1 - turn) - 1.0 * turn
    Bp.roll = -6 * turn
    Bp.lean = -6 * io_((t - (T_UP + 1.05)) / 0.95)
    Bp.shrug = 0.3 * max(0, math.sin(t * 7.0)) ** 8 * (1 - lift)
    A.counter = A.reach * (1 - A.drop)
    A.lean += 3.0 * A.counter                                          # the torso turns into the point
    return A, Bp

def hair_lag(t):
    a1, _ = poses(t); a0, _ = poses(max(0, t - 0.1))
    return max(-1, min(1, (a1.yaw - a0.yaw) * -4))

# ---------------------------------------------------------------- evidence grids (world coords at the wide shot)
WIDE = View(545, 700, 0.62)
def s2w(x, y): return (x - 540) / 0.62 + 545, (y - 960) / 0.62 + 700
GRIDS = [dict(x0=110, label="Still married", n=86, num_t=T_86), dict(x0=610, label="Divorced", n=33, num_t=T_86)]
G_Y0, CELL = 545, 36
CELLS = []
for gi, g in enumerate(GRIDS):
    for i in range(100):
        r, c = divmod(i, 10)
        cx, cy = g["x0"] + 18 + c * CELL, G_Y0 + 20 + r * CELL
        CELLS.append(dict(g=gi, i=i, ok=i < g["n"], w=s2w(cx, cy), launch=T_AVG + 0.35 + i * 0.029))
SRC = (541, 1150)

def cell_pos(cell, t):
    """flight from the couple into the grid, settle, then (transition) back down into the couple."""
    u = (t - cell["launch"]) / 0.55
    if u <= 0: return None, 0
    back = (t - (T_SO - 0.25 + 0.004 * cell["i"])) / 0.75
    if back > 0:
        k = io_(back); x, y = arc(cell["w"], (541, 1170), k, -120)
        return (x, y, 1 - 0.85 * k), 1 - smooth((back - 0.75) / 0.25)
    k = back_out(u, 1.1) if u < 1 else 1.0
    x, y = arc(SRC, cell["w"], min(1, io_(u)), 260)
    if u >= 1: x, y = cell["w"]
    return (x, y, 1.0), cl(u * 3)

# ---------------------------------------------------------------- captions (small, upper sky)
def phrases():
    out = []
    for bi, b in enumerate(B):
        cur = []
        for w in b["words"]:
            if cur and len(cur) >= 2 and w["word"].lower().strip(",.") in ("had", "make", "eighty-six"):
                out.append((bi, cur)); cur = []
            cur.append(w)
            if len(cur) >= 6 or w["word"][-1] in ",.?:":
                out.append((bi, cur)); cur = []
        if cur: out.append((bi, cur))
    res = []
    for i, (bi, p) in enumerate(out):
        s = p[0]["start"] - 0.06
        e = out[i + 1][1][0]["start"] - 0.08 if i + 1 < len(out) else DUR
        e = min(e, p[-1]["end"] + 0.7)
        txt = " ".join(w["word"] for w in p)
        if bi in (0, 8) or (bi == 2 and s > T_BIDW + 0.2) or (bi == 2 and VAR == "B"): continue   # shown as typography instead
        res.append((s, e, txt))
    return res
PHR = phrases()

def text_col(t):
    n = night(t); return tuple(int(lerp(a, b, n)) for a, b in zip(INK, CREAM))

CAP_Y = 1286
def captions(layer, t):
    vis = 0.0
    for s0, e, txt in PHR:
        if s0 <= t < e:
            k = ease_out((t - s0) / 0.22); fade = 1 - cl((t - (e - 0.12)) / 0.12); vis = k * fade
            f = L.font(L.F_ISB, 52); lines, cur = [], ""
            for w in txt.split():
                trial = (cur + " " + w).strip()
                if f.getlength(trial) > 840 and cur: lines.append(cur); cur = w
                else: cur = trial
            lines.append(cur)
            y0 = CAP_Y + (66 if len(lines) == 1 else 0)
            for j, ln in enumerate(lines):
                L.paste(layer, L.text_sprite(ln, L.F_ISB, 52, CREAM + (255,)), 540 - f.getlength(ln) / 2, y0 + j * 66 + (1 - k) * 10, vis)
    return vis

SCRIM = np.clip(1 - np.abs(np.arange(H) - 1352) / 190.0, 0, 1).astype(np.float32) ** 1.4 * 0.62

# ---------------------------------------------------------------- frame
CLOUDS = [(220, 420, 260, 26, 0.0), (760, 560, 320, 22, 1.3), (430, 700, 220, 16, 2.2), (980, 330, 240, 20, 0.7)]
rg = np.random.default_rng(5); GLITTER = [(rg.uniform(-80, 80), rg.uniform(1244, 1298), rg.uniform(10, 46), rg.uniform(0, 6)) for _ in range(26)]
def layer_fill(base, polys, depth, v, col, alpha=1.0, blur=0):
    m = np.zeros((H, W), np.uint8)
    for P in polys: fill(m, v.pts(P, depth))
    if blur > 0.5: m = cv2.GaussianBlur(m, (0, 0), blur)
    fa = m[..., None].astype(np.float32) * (alpha / 255.0)
    return base * (1 - fa) + np.array(col, np.float32) * fa, m

def tint(day, nite, n): return tuple(lerp(a, b, n) for a, b in zip(day, nite))

def frame(t):
    cx, cy, z = CAM.at(t); v = View(cx, cy, z)
    n = night(t)
    base = L.SKY_IMG * (1 - n) + NIGHT * n + np.array([46, 16, -8], np.float32) * (4 * n * (1 - n)) if n > 0 else L.SKY_IMG.copy()
    if n > 0.05:
        for sx, sy, r, ph in STARS:
            x, y = v.p(sx, sy, 0.06); a = n * (0.5 + 0.5 * math.sin(t * 1.3 + ph))
            if 0 <= x < W and 0 <= y < H: cv2.circle(base, (int(x), int(y)), max(1, int(r)), tuple(float(c) for c in np.array(CREAM) * a + base[int(y), int(x)] * (1 - a)), -1, cv2.LINE_AA)
    # clouds: soft, high, drifting (depth 0.1)
    cl_polys = [blob(x + 6 * t, y, w_, h_, 0, wob=(0.1, -0.15, 0.2, -0.1, 0.12, -0.05), n=12) for x, y, w_, h_, _ in CLOUDS]
    base, _ = layer_fill(base, cl_polys, 0.1, v, tint((244, 214, 172), (70, 50, 44), n), 0.42, blur=6)
    cool = smooth((t - (T_TOUCH + 0.4)) / 0.6) * (1 - smooth((t - (T_LAB + 0.2)) / 0.8))
    warm = smooth((t - (T_T1 + 0.2)) / 1.0)
    sx, sy = v.p(541, 1176 + 330 * n, 0.15); sk = (1 - 0.88 * n) * (1 - 0.25 * cool) * (1 + 0.18 * warm)
    base = add_sun(base, int(sx), int(sy), sk, 0.8 * v.s(0.15))
    # atmospheric perspective: each farther layer is closer to the sky colour
    base, _ = layer_fill(base, [MOUNTAINS], 0.2, v, tint((206, 150, 108), (74, 50, 42), n))
    hz = np.clip(1 - np.abs(np.arange(H) - v.p(0, 1150, 0.22)[1]) / 170.0, 0, 1)[:, None, None].astype(np.float32) * 0.28 * (1 - 0.7 * n)
    base = base * (1 - hz) + np.array([250, 222, 176], np.float32) * hz                       # horizon haze
    base, _ = layer_fill(base, [HILLS] + TREES, 0.35, v, tint((156, 102, 72), (54, 37, 31), n))
    # lake with the sun's glitter (depth 0.5)
    lake = [(-1500, 1238), (2600, 1238), (2600, 1318), (-1500, 1318)]
    base, lm = layer_fill(base, [lake], 0.5, v, tint((214, 150, 96), (64, 44, 38), n))
    gm = np.zeros((H, W), np.float32)
    for dx, gy, ln, ph in GLITTER:
        a = (0.5 + 0.5 * math.sin(t * 3.1 + ph)) * (1 - 0.8 * n)
        x0, y0 = v.p(541 + dx - ln / 2, gy, 0.5); x1, _ = v.p(541 + dx + ln / 2, gy, 0.5)
        cv2.line(gm, (int(x0), int(y0)), (int(x1), int(y0)), a, max(1, int(1.6 * v.s(0.5))), cv2.LINE_AA)
    gm *= lm.astype(np.float32) / 255
    base = base * (1 - gm[..., None]) + np.array([255, 236, 196], np.float32) * gm[..., None]
    base, _ = layer_fill(base, [MEADOW] + grass(t, 3, 80, 1318, 12, 34), 0.8, v, tint((96, 64, 46), (38, 27, 23), n))
    # subject plane: the knoll, the bench, the couple — one silhouette, lit only from the sun's side
    fig = np.zeros((H, W), np.uint8)
    A, Bp = poses(t); A.hair_lag = hair_lag(t)
    figure(fig, v, A_HIP, A, "A"); hb = figure(fig, v, B_HIP, Bp, "B")
    bench(fig, v)
    rim = rim_mask(fig, (sx, sy), 0.75 * (1 - 0.7 * n) * (1 - 0.3 * cool) * (1 + 0.35 * warm))
    fill(fig, v.pts(KNOLL))
    fa = fig[..., None].astype(np.float32) / 255; base = base * (1 - fa) + np.array(INK, np.float32) * fa
    base = base * (1 - rim[..., None]) + np.array([246, 196, 132], np.float32) * rim[..., None]
    # threads: the bid made visible (a soft, contained glow — not a halo)
    th = np.zeros((H, W), np.uint8)
    draw_bids(th, v, t, hb)
    draw_cells(th, v, t)
    glow = cv2.resize(cv2.GaussianBlur(cv2.resize(th, (W // 4, H // 4)).astype(np.float32), (0, 0), 2.2), (W, H)) / 255.0
    a_th = np.clip(th.astype(np.float32) / 255.0 + glow * 0.5, 0, 1)[..., None]
    base = base * (1 - a_th) + np.array(THREAD, np.float32) * a_th
    faint = np.zeros((H, W), np.uint8); draw_cells(faint, v, t, faint_mode=True)
    fa = faint[..., None].astype(np.float32) / 255 * 0.62
    base = base * (1 - fa) + np.array(CREAM, np.float32) * fa
    # foreground grass: nearest plane, softly out of focus in the close-ups
    fb = max(0.0, (z - 1.7) * 2.2)
    base, _ = layer_fill(base, grass(t), 1.3, v, INK, 1.0, blur=fb)
    if cool > 0.01: base = base * (1 - 0.07 * cool) + np.array([150, 150, 160], np.float32) * (0.07 * cool)
    if warm > 0.01: base = base + np.array([10, 5, -3], np.float32) * warm
    out = np.clip(base + GRAIN[int(t * FPS) % 3], 0, 255)
    # overlay: bird, typography, captions on a scrim
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bxw, byw, wing, bs = bird_state(t)
    bxs, bys = v.p(bxw, byw); sc = bs * v.s() / 1.55
    spr = L.bird(wing, wing is None, round(min(1.6, sc), 2), col=INK)
    if -300 < bxs < W + 300 and -300 < bys < H + 300:
        layer.alpha_composite(spr, (int(bxs - 150 * spr.width / 300), int(bys - 232 * spr.width / 300)))
    typography(layer, t, v)
    cap = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cv_ = captions(cap, t)
    if cv_ > 0:                                           # soft shadow around the letters only
        sh_ = cv2.GaussianBlur(np.asarray(cap)[..., 3].astype(np.float32) / 255, (0, 0), 9) * 0.75
        sh_ = np.clip(sh_ * 1.6, 0, 0.8)[..., None]
        out = out * (1 - sh_) + np.array(INK, np.float32) * sh_
    Lr = np.asarray(layer).astype(np.float32); al = Lr[..., 3:4] / 255
    out = out * (1 - al) + Lr[..., :3] * al
    Cr = np.asarray(cap).astype(np.float32); ca = Cr[..., 3:4] / 255
    return (out * (1 - ca) + Cr[..., :3] * ca).astype(np.uint8)

GRAIN = [np.random.default_rng(k).normal(0, 2.2, (H, W, 1)).astype(np.float32) for k in range(3)]

def add_sun(base, sx, sy, k, s):
    if k <= 0.01: return base
    spr = L.SUN
    if abs(s - 1) > 0.02:
        spr = cv2.resize(L.SUN, (int(900 * s), int(900 * s)), interpolation=cv2.INTER_LINEAR)
    h2 = spr.shape[0] // 2
    x0, y0 = sx - h2, sy - h2
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + spr.shape[1]), min(H, y0 + spr.shape[0])
    if xb <= xa or yb <= ya: return base
    sp = spr[ya - y0:yb - y0, xa - x0:xb - x0]
    a = sp[..., 3:4] * k
    base[ya:yb, xa:xb] = base[ya:yb, xa:xb] * (1 - a) + sp[..., :3] * a
    return base

def head_world(hip, kind, pose):
    return hip[0] + 15 * pose.yaw, hip[1] - 290

def curve(p0, c, p1, n=56): return qbez(p0, c, p1, n)
def stroke(th, v, P, width, alpha):
    if len(P) < 2 or alpha <= 0.01: return
    S = v.pts(P)
    cv2.polylines(th, [np.round(S * SC).astype(np.int32).reshape(-1, 1, 2)], False, int(255 * cl(alpha)), max(1, int(round(width * v.s()))), cv2.LINE_AA, SH)

def signal(th, v, p0, c, p1, grow, width=3.2, alpha=1.0, fray=0.0, seed=0):
    """a bid travelling from p0 toward p1. fray>0: it dissolves from the receiving end back, into drifting motes."""
    P = curve(p0, c, p1)[: max(2, int(56 * cl(grow)))]
    if fray <= 0:
        stroke(th, v, P, width, alpha); return P[-1]
    n = len(P); rng = np.random.default_rng(seed); keep = n
    for i in range(n - 1, -1, -1):
        u = i / max(1, n - 1); k = cl((fray * 1.4 - (1 - u)) / 0.4)
        if k <= 0: keep = i + 1; break
        jx, jy = rng.uniform(-1, 1), rng.uniform(0.4, 1.0)
        x = P[i][0] + jx * 26 * k; y = P[i][1] + jy * 90 * k * k
        sx, sy = v.p(x, y); r = max(0.6, width * 0.55 * v.s() * (1 - 0.5 * k))
        cv2.circle(th, (int(round(sx * SC)), int(round(sy * SC))), int(round(r * SC)), int(255 * alpha * (1 - k) ** 1.4), -1, cv2.LINE_AA, SH)
        keep = i
    stroke(th, v, P[:keep], width, alpha)
    return None

def bloom(th, v, pt, t, t0, d=0.6, r0=6, r1=26, a=0.7):
    k = (t - t0) / d
    if 0 <= k < 1:
        x, y = v.p(*pt); r = lerp(r0, r1, ease_out(k)) * v.s() / 1.5
        cv2.circle(th, (int(round(x * SC)), int(round(y * SC))), int(round(r * SC)), int(255 * a * (1 - k)), max(1, int(2 * v.s() / 1.5)), cv2.LINE_AA, SH)

A_PT, B_PT = (488, 1148), (606, 1132)
def bead(th, v, P, u, r=5.0, a=1.0, tail=0.12):
    """a point of light travelling along a drawn thread (u = 0..1 along P), with a short bright tail."""
    if not (0 <= u <= 1): return
    n = len(P); i = int(u * (n - 1)); j0 = max(0, int((u - tail) * (n - 1)))
    stroke(th, v, P[j0:i + 1], 5.2, a)
    x, y = v.p(*P[i]); rr = r * v.s() / 1.5
    cv2.circle(th, (int(round(x * SC)), int(round(y * SC))), int(round(rr * SC)), int(255 * a), -1, cv2.LINE_AA, SH)

T_TOUCH = T_PSY + 0.9
T_T1 = T_UP + 1.0; T_T2 = T_T1 + 0.55
def draw_bids(th, v, t, hb):
    # S3 — ignored: the thread reaches him, waits, and frays from his end back to her
    t0 = T_PSY + 0.1
    if t0 <= t < T_LAB + 1.0:
        grow = ease_out((t - t0) / 0.8)
        fray = cl((t - (T_TOUCH + 0.45)) / 1.0)
        signal(th, v, A_PT, (548, 1000 - 10 * math.sin(t * 2.0)), B_PT, grow, 3.2, 0.95, fray, seed=3)
        bloom(th, v, B_PT, t, T_TOUCH, 0.5, 4, 12, 0.35)
    # S4 — the lab: answered threads carry a light back; unanswered threads fray
    for i, b in enumerate(BIDS):
        u = (t - b["t0"]) / 0.3
        if u <= 0 or t > T_AVG + 0.7: continue
        lift = io_((t - (T_AVG - 0.15)) / 0.6); dy = -800 * lift
        p0, p1 = (A_PT, B_PT) if b["src"] == "A" else (B_PT, A_PT)
        p0 = (p0[0], p0[1] + dy); p1 = (p1[0], p1[1] + dy); c = (547, 1010 + dy)
        if b["ok"]:
            signal(th, v, p0, c, p1, ease_out(u), 2.8, 0.75 * (1 - lift))
            r = (t - b["t0"] - 0.34) / 0.34
            if 0 <= r <= 1: bead(th, v, curve(p1, c, p0), ease_io(r), 4.5, 1 - lift)
        else:
            signal(th, v, p0, c, p1, ease_out(u) * 0.9, 2.6, 0.75 * (1 - lift), cl((u - 1.2) / 1.6), seed=10 + i)
    # S6-S7 — acknowledged: the same thread, answered. The light comes back to her, then keeps travelling between them.
    t1 = T_UP + 0.55
    if t >= t1:
        br = 4 * math.sin(t * 2.0)
        c = (547, 1036 + br)
        signal(th, v, A_PT, c, B_PT, ease_out((t - t1) / 0.45), 3.4, 0.8)
        bloom(th, v, B_PT, t, t1 + 0.45, 0.6, 5, 20, 0.5)
        P_back = curve(B_PT, c, A_PT); P_fwd = curve(A_PT, c, B_PT)
        r = (t - T_T1) / 0.55
        if 0 <= r <= 1: bead(th, v, P_back, ease_io(r), 5.5, 1.0)               # his answer travels back to her
        bloom(th, v, A_PT, t, T_T2, 0.7, 5, 24, 0.55)
        if t > T_T2:                                                            # and then it simply keeps going: a conversation
            w = ((t - T_T2) / 1.6) % 2.0
            P = P_fwd if w < 1 else P_back
            bead(th, v, P, ease_io(w if w < 1 else w - 1), 4.0, 0.7, 0.08)

def draw_cells(th, v, t, faint_mode=False):
    dis = io_((t - (T_DIV - 0.1)) / 1.2)                                     # once the comparison is read, the unanswered ones fade further
    pul = 0.88 + 0.12 * math.sin(t * 3.0)
    for c in CELLS:
        if c["ok"] == faint_mode: continue
        pos, a = cell_pos(c, t)
        if pos is None or a <= 0.02: continue
        x, y = v.p(pos[0], pos[1]); s = min(v.s() / 0.62, 1.6) * pos[2]
        w = 13 * s; h = 7 * s
        if not faint_mode:                                                    # answered: her arc and his reply, a closed loop
            a *= pul if t > T_86 else 1.0
            P = np.array([[x - w + 2 * w * u, y - h * math.sin(math.pi * u)] for u in np.linspace(0, 1, 14)])
            cv2.polylines(th, [np.round(P * SC).astype(np.int32).reshape(-1, 1, 2)], False, int(255 * a * 0.8), max(1, int(2.2 * s)), cv2.LINE_AA, SH)
            bu = 0.5 + 0.35 * math.sin(t * 2.4 + c["i"] * 0.7) if t > T_86 else 0.5
            cv2.circle(th, (int(round((x - w + 2 * w * bu) * SC)), int(round((y - h * math.sin(math.pi * bu)) * SC))), max(1, int(2.6 * s * SC)), int(255 * a), -1, cv2.LINE_AA, SH)
        else:                                                                 # unanswered: a single arc, already coming apart
            for j, u in enumerate(np.linspace(0.08, 0.92, 5)):
                px = x - w + 2 * w * u; py = y - h * math.sin(math.pi * u) + 5 * s * dis * (0.5 + 0.5 * math.sin(j * 1.7 + c["i"]))
                cv2.circle(th, (int(round(px * SC)), int(round(py * SC))), max(1, int(1.6 * s * SC)), int(255 * a * (1 - 0.45 * dis)), -1, cv2.LINE_AA, SH)

def typography(layer, t, v):
    col = text_col(t)
    # S1 her line, spoken in the sky above her — in B it turns into what it really means
    if t < T_HE + 0.2:
        a = 1 - cl((t - (T_HE - 0.1)) / 0.25)
        if OPEN == "C":                           # the meaning is under the line from the first second: nothing is replaced
            comp = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
            for j, (ln, x) in enumerate((("\u201cLook,", 96), ("a bird.\u201d", 150))):
                L.paste(comp, L.text_sprite(ln, L.F_IT, 118, INK + (255,)), x, 0 + j * 124)
            k1 = ease_out((t - 0.30) / 0.35); k2 = ease_out((t - 0.62) / 0.45)
            L.paste(comp, L.text_sprite("sometimes means", L.F_IT, 58, (110, 78, 54, 255)), 156, 268 + 10 * (1 - k1), k1)
            L.paste(comp, L.text_sprite("\u201cConnect with me.\u201d", L.F_IT, 92, (104, 62, 32, 255)), 128, 330 + 14 * (1 - k2), k2)
            if a < 0.999:
                comp = comp.copy(); comp.putalpha(comp.getchannel("A").point(lambda q: int(q * a)))
            layer.alpha_composite(comp, (0, 270))
        else:                                     # R: the old phrase rolls fully out before the new one rolls in
            wp = ease_io((t - (T_MEANS - 0.05)) / (T_CONNECT + 0.5 - T_MEANS)) if T_MEANS else 0.0
            old = Image.new("RGBA", (W, 360), (0, 0, 0, 0)); new = Image.new("RGBA", (W, 360), (0, 0, 0, 0))
            for j, (ln, x) in enumerate((("\u201cLook,", 96), ("a bird.\u201d", 150))):
                L.paste(old, L.text_sprite(ln, L.F_IT, 118, INK + (255,)), x, 20 + j * 128)
            for j, (ln, x) in enumerate((("Connect", 96), ("with me.", 150))):
                L.paste(new, L.text_sprite(ln, L.F_IT, 118, (104, 62, 32, 255)), x, 20 + j * 128)
            src_img, off = (old, -150 * smooth(wp / 0.5)) if wp < 0.5 else (new, 150 * (1 - smooth((wp - 0.5) / 0.5)))
            S_ = np.asarray(src_img).astype(np.float32); outA = np.zeros_like(S_)
            for j in range(2):
                y0 = 8 + j * 128; y1 = min(360, y0 + 150); h_ = y1 - y0
                my = (np.arange(h_, dtype=np.float32)[:, None] - off).repeat(W, 1)
                mx = np.broadcast_to(np.arange(W, dtype=np.float32)[None, :], my.shape).copy()
                outA[y0:y1] = np.maximum(outA[y0:y1], cv2.remap(S_[y0:y1], mx, my + 0, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0))
            comp = Image.fromarray(np.clip(outA, 0, 255).astype(np.uint8))
            if a < 0.999:
                comp = comp.copy(); comp.putalpha(comp.getchannel("A").point(lambda q: int(q * a)))
            layer.alpha_composite(comp, (0, 450))
    # S3 the name of the thing, written along the thread
    if T_BIDW - 0.05 <= t < T_LAB + 0.2:
        a = ease_out((t - (T_BIDW - 0.05)) / 0.35) * (1 - cl((t - (T_LAB - 0.1)) / 0.3))
        ax, ay = v.p(556, 935)
        f = L.font(L.F_IT, 150)
        L.paste(layer, L.text_sprite("bid", L.F_IT, 150, INK + (255,)), ax - f.getlength("bid") / 2, ay - 200 + 18 * (1 - a), a)
        if VAR == "A":
            words = ["a", "tiny", "ask", "for", "attention."]; times = [B[2]["words"][i]["start"] for i in range(5, 10)]
        else:
            words = ["a", "small", "ask", "for", "connection."]; times = [T_BIDW + 0.25 + 0.09 * i for i in range(5)]
        fs = L.font(L.F_IT, 56); tot = fs.getlength(" ".join(words)); x = ax - tot / 2
        for w, tw in zip(words, times):
            k = ease_out((t - tw + 0.04) / 0.25) * (1 - cl((t - (T_LAB - 0.1)) / 0.3))
            L.paste(layer, L.text_sprite(w, L.F_IT, 56, INK + (255,)), x, ay - 30 + 12 * (1 - k), k)
            x += fs.getlength(w + " ")
    # S5 evidence labels: both groups together, numbers together, enough time to read
    la = ease_out((t - (T_STILL - 0.1)) / 0.45) * (1 - cl((t - (T_SO - 0.45)) / 0.3))
    if la > 0:
        hdr = "BIDS TURNED TOWARD, OUT OF 100"
        fh = L.font(L.F_ISB, 30); hw = sum(fh.getlength(c) + 3 for c in hdr) - 3
        L.paste(layer, L.text_sprite(hdr, L.F_ISB, 30, (238, 214, 170, 255), 3), 540 - hw / 2, 372, la)
        for g in GRIDS:
            cxs = g["x0"] + 180; f = L.font(L.F_IT, 66)
            L.paste(layer, L.text_sprite(g["label"], L.F_IT, 66, CREAM + (255,)), cxs - f.getlength(g["label"]) / 2, 430, la)
            na = ease_out((t - (g["num_t"] - 0.05)) / 0.4) * (1 - cl((t - (T_SO - 0.45)) / 0.3))
            if na > 0:
                s = f"{g['n']}%"; fn = L.font(L.F_SB, 176)
                L.paste(layer, L.text_sprite(s, L.F_SB, 176, CREAM + (255,)), cxs - fn.getlength(s) / 2, 918 + 16 * (1 - na), na)
        fa = la * ease_out((t - (T_86 + 0.5)) / 0.5)
        for j, foot in enumerate(("Observed group averages, not individual predictions", "Newlyweds in Gottman\u2019s lab \u00b7 6-year follow-up")):
            ff = L.font(L.F_IM, 30)
            L.paste(layer, L.text_sprite(foot, L.F_IM, 30, (226, 212, 192, 255)), 540 - ff.getlength(foot) / 2, 1128 + j * 42, fa)
    # S7 the final sentence, and the invitation with it
    if t >= T_NEVER - 0.05:
        words = ["It", "was", "never", "about", "the", "bird."]; times = [w["start"] for w in B[8]["words"]]
        f = L.font(L.F_IT, 86); tot = f.getlength(" ".join(words)); x = 540 - tot / 2
        for w, tw in zip(words, times):
            k = ease_out((t - tw + 0.04) / 0.3)
            L.paste(layer, L.text_sprite(w, L.F_IT, 86, INK + (255,)), x, 300 + 12 * (1 - k), k)
            x += f.getlength(w + " ")
        ca = ease_out((t - (T_NEVER + 0.6)) / 0.5)
        for j, ln in enumerate(("Send this to someone", "who always looks up.")):
            fc = L.font(L.F_IT, 66)
            L.paste(layer, L.text_sprite(ln, L.F_IT, 66, (52, 36, 26, 255)), 540 - fc.getlength(ln) / 2, 438 + j * 80 + 12 * (1 - ca), ca)
        sa = ease_out((t - (T_NEVER + 1.15)) / 0.5)
        fb = L.font(L.F_ISB, 24); bw = sum(fb.getlength(c) + 8 for c in "THE DATING LENS") - 8
        L.paste(layer, L.text_sprite("THE DATING LENS", L.F_ISB, 24, (70, 52, 40, 255), 8), 540 - bw / 2, 624, sa * 0.85)

def render(path, t0, t1):
    n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-maxrate", "16M", "-bufsize", "32M",
                          "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", path], stdin=subprocess.PIPE)
    for i in range(n0, n1):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 150 == 0: print("frame", i, flush=True)
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for s in sys.argv[2:]: Image.fromarray(frame(float(s))).save(f"v7{VAR}_{float(s):05.2f}.png")
    elif sys.argv[1] == "clip":
        render(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
    else:
        render(f"silent7_{VAR}.mp4", 0, DUR)
