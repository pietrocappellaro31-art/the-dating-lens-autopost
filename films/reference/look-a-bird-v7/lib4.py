import json, math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30

INK = (23, 17, 13); CREAM = (243, 235, 221); PAPER = (238, 230, 216)
GOLD = (201, 162, 107); GREY = (122, 110, 96); PINK = (30, 23, 18)
CT = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/"
F_IT, F_RG, F_SB = CT + "CrimsonText-Italic.ttf", CT + "CrimsonText-Regular.ttf", CT + "CrimsonText-SemiBold.ttf"
IN = "/usr/share/fonts/opentype/inter/"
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

