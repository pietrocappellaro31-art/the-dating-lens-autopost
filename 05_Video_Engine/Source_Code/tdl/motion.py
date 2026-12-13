"""Motion layer (engine v7): living background, kinetic captions, camera moves and the "Follow" outro.

Guided by the founder's two references (2026-12-13): a premium product-promo reel (soft drifting colour fields,
depth-of-field, push-ins, UI cards that pop with overshoot, blur-to-sharp type) and a "Follow" masterclass
(profile card pops in -> tap Follow -> push in on the button -> avatar jumps onto it -> the pill becomes the
handle -> it fills the screen).
"""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .common import ROOT, ease_in_out, ease_out, hex_rgb, lerp


def ease_out_back(t, s=1.70158):
    t = max(0.0, min(1.0, t))
    t -= 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def smooth(t):
    return ease_in_out(max(0.0, min(1.0, t)))


# --------------------------------------------------------------------------- background
class LivingBackground:
    """Near-black base with two soft colour fields drifting slowly (computed at 1/4 size, upscaled)."""

    def __init__(self, brand, accent, W, H, seed=5):
        self.W, self.H = W, H
        self.w, self.h = W // 4, H // 4
        c = brand["colors"]
        self.base = np.array(hex_rgb(c["background"]), np.float32)
        self.cols = [np.array(hex_rgb(c["gold"]), np.float32) * 0.13, np.array(hex_rgb(accent), np.float32) * 0.10,
                     np.array(hex_rgb(c["champagne"]), np.float32) * 0.06]
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.yy, self.xx = yy, xx
        rng = np.random.default_rng(seed)
        self.ph = rng.uniform(0, 2 * math.pi, (3, 2))
        v = np.sqrt(((xx - self.w / 2) / (self.w * 0.75)) ** 2 + ((yy - self.h / 2) / (self.h * 0.7)) ** 2)
        self.vig = np.clip(1.08 - 0.38 * v, 0.55, 1)[..., None]
        self.grain = np.random.default_rng(3).normal(0, 3.0, (H, W, 1)).astype(np.float32)

    def frame(self, t):
        img = np.empty((self.h, self.w, 3), np.float32)
        img[:] = self.base
        specs = [(0.50, 0.42, 0.55), (0.30, 0.70, 0.42), (0.75, 0.25, 0.35)]
        for k, ((cx, cy, r), col) in enumerate(zip(specs, self.cols)):
            px = (cx + 0.10 * math.sin(t * 0.21 + self.ph[k, 0])) * self.w
            py = (cy + 0.07 * math.sin(t * 0.17 + self.ph[k, 1])) * self.h
            rr = r * self.w * (1 + 0.06 * math.sin(t * 0.3 + k))
            d2 = ((self.xx - px) ** 2 + (self.yy - py) ** 2) / (rr * rr)
            img += np.exp(-d2 * 1.6)[..., None] * col
        img *= self.vig
        big = cv2.resize(img, (self.W, self.H), interpolation=cv2.INTER_LINEAR)
        big += self.grain
        return np.clip(big, 0, 255).astype(np.uint8)


# --------------------------------------------------------------------------- kinetic captions
BLUR_LEVELS = (14, 7, 0)


def caption_variants(spr):
    """Pre-blurred copies of a word sprite (pad so the blur isn't clipped)."""
    pad = 24
    base = Image.new("RGBA", (spr.width + 2 * pad, spr.height + 2 * pad), (0, 0, 0, 0))
    base.alpha_composite(spr, (pad, pad))
    return [base.filter(ImageFilter.GaussianBlur(b)) if b else base for b in BLUR_LEVELS], pad


def word_state(t, t_in, t_out=None):
    """Returns (alpha, dy, blur_index, scale) for a caption word: blur-to-sharp rise in, blur-up out."""
    k = (t - t_in) / 0.26
    if k <= 0:
        return 0.0, 0, 0, 1.0
    a = ease_out(min(1, k))
    dy = (1 - ease_out_back(min(1, k), 1.2)) * 46
    bi = 0 if k < 0.35 else (1 if k < 0.7 else 2)
    sc = 1.0
    if t_out is not None and t > t_out:
        o = min(1, (t - t_out) / 0.18)
        a *= 1 - o
        dy -= 34 * ease_in_out(o)
        bi = 2 if o < 0.3 else (1 if o < 0.65 else 0)
    return a, dy, bi, sc


def paste_alpha(frame, spr, x, y, a):
    if a <= 0.01:
        return
    if a < 0.999:
        spr = spr.copy()
        spr.putalpha(spr.getchannel("A").point(lambda v: int(v * a)))
    frame.alpha_composite(spr, (int(x), int(y)))


# --------------------------------------------------------------------------- camera on the graphic stage
def camera(layer, scale, blur=0.0, alpha=1.0):
    """Scale a stage layer about its centre (push-in / zoom-through), optional blur, keep its size."""
    w, h = layer.size
    if abs(scale - 1) > 0.003:
        nw, nh = int(w * scale), int(h * scale)
        big = layer.resize((nw, nh), Image.BILINEAR)
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        out.alpha_composite(big.crop(((nw - w) // 2, (nh - h) // 2, (nw - w) // 2 + w, (nh - h) // 2 + h)) if scale > 1
                            else big, (0, 0) if scale > 1 else ((w - nw) // 2, (h - nh) // 2))
        layer = out
    if blur > 0.5:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 0.999:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    return layer


# --------------------------------------------------------------------------- outro
class FollowOutro:
    """Brand version of the Follow masterclass, timed so the tap lands on the spoken "Follow"."""
    DUR = 3.4
    TAP = 1.0           # seconds after outro start: the finger taps Follow (= when "Follow" is said)

    def __init__(self, brand, fonts, W, H, handle="thedatinglens_", name="The Dating Lens",
                 bio="The psychology of attraction & connection"):
        self.b, self.f, self.W, self.H = brand, fonts, W, H
        c = brand["colors"]
        self.gold, self.text, self.sec = hex_rgb(c["gold"]), hex_rgb(c["text"]), hex_rgb(c["secondary"])
        self.dark = (16, 16, 16)
        self.handle, self.name, self.bio = handle, name, bio
        logo = Image.open(ROOT / "media" / "selftest.jpg").convert("RGB")
        self.avatar = {}
        self._logo = logo
        self.card_w, self.card_h = 860, 520
        self.cx, self.cy = W // 2, int(H * 0.47)

    def _av(self, d):
        d = int(d)
        if d not in self.avatar:
            im = self._logo.resize((d, d), Image.LANCZOS).convert("RGBA")
            m = Image.new("L", (d * 3, d * 3), 0)
            ImageDraw.Draw(m).ellipse([0, 0, d * 3 - 1, d * 3 - 1], fill=255)
            im.putalpha(m.resize((d, d), Image.LANCZOS))
            ring = Image.new("RGBA", (d + 12, d + 12), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse([0, 0, d + 11, d + 11], fill=(*self.gold, 255))
            ring.alpha_composite(im, (6, 6))
            self.avatar[d] = ring
        return self.avatar[d]

    def card(self, followed, btn_glow):
        """The profile card, drawn once per state at 2x for crisp corners, returned at 1x."""
        S = 2
        w, h = self.card_w, self.card_h
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=44 * S, fill=(14, 14, 14, 250), outline=(*self.gold, 120), width=2 * S)
        f_h = self.f.get("bold", 46 * S)
        f_n = self.f.get("semi", 32 * S)
        f_b = self.f.get("regular", 28 * S)
        d.text((w * S / 2, 70 * S), self.handle, font=f_h, fill=(*self.text, 255), anchor="mm")
        d.text((250 * S, 185 * S), self.name, font=f_n, fill=(*self.text, 255), anchor="lm")
        d.text((250 * S, 232 * S), self.bio, font=f_b, fill=(*self.sec, 255), anchor="lm")
        self.btn = (48, 330, 48 + 470, 330 + 104)          # Follow button box (1x, card coords)
        x0, y0, x1, y1 = self.btn
        if followed:
            d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=26 * S, fill=(28, 28, 28, 255), outline=(*self.gold, 255), width=3 * S)
            d.text(((x0 + x1) / 2 * S, (y0 + y1) / 2 * S), "Following  ✓", font=self.f.get("semi", 36 * S), fill=(*self.gold, 255), anchor="mm")
        else:
            d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=26 * S, fill=(*self.gold, 255))
            d.text(((x0 + x1) / 2 * S, (y0 + y1) / 2 * S), "Follow", font=self.f.get("bold", 38 * S), fill=(10, 10, 10, 255), anchor="mm")
        d.rounded_rectangle([540 * S, 330 * S, 812 * S, 434 * S], radius=26 * S, fill=(34, 34, 34, 255))
        d.text((676 * S, 382 * S), "Message", font=self.f.get("semi", 34 * S), fill=(*self.text, 255), anchor="mm")
        out = im.resize((w, h), Image.LANCZOS)
        if btn_glow > 0:
            g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(g).rounded_rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], radius=32, outline=(*self.gold, int(200 * btn_glow)), width=6)
            out.alpha_composite(g.filter(ImageFilter.GaussianBlur(8)))
        return out

    def prepare(self):
        self.card_a = self.card(False, 0)
        self.card_b = self.card(True, 0)

    def draw(self, frame, u):
        """Draw outro at local time u (s) over `frame` (RGBA, full size). Returns frame."""
        W, H = self.W, self.H
        if not hasattr(self, "card_a"):
            self.prepare()
        # 1) darken whatever is behind (the last scene) as the card arrives
        dim = smooth(u / 0.35)
        if dim > 0:
            ov = Image.new("RGBA", (W, H), (6, 6, 6, int(240 * dim)))
            frame.alpha_composite(ov)
        bx0, by0, bx1, by1 = (48, 330, 518, 434)
        cardx = self.cx - self.card_w / 2
        cardy = self.cy - self.card_h / 2
        btn_cx, btn_cy = cardx + (bx0 + bx1) / 2, cardy + (by0 + by1) / 2
        # camera: push in toward the Follow button after the tap
        push = smooth((u - (self.TAP + 0.15)) / 0.6)
        zoom = lerp(1.0, 1.9, push)
        fx = lerp(self.cx, btn_cx, push)
        fy = lerp(self.cy, btn_cy, push)

        def to_screen(x, y):
            return (W / 2 + (x - fx) * zoom, self.cy + (y - fy) * zoom)

        expand = smooth((u - 2.35) / 0.55)               # pill grows to fill the screen
        morph = smooth((u - 1.75) / 0.45)                # card dissolves into the pill
        # 2) the card (pops in with overshoot, then scales with the camera)
        if morph < 1:
            pop = ease_out_back(u / 0.42, 1.4)
            sc = lerp(0.72, 1.0, pop) * zoom
            followed = u >= self.TAP + 0.12
            base = self.card_b if followed else self.card_a
            glow = 0.5 + 0.5 * math.sin(u * 9) if u < self.TAP else 0
            if glow and u > 0.4:
                base = self.card(False, glow)
            cw, ch = int(self.card_w * sc), int(self.card_h * sc)
            if cw > 4:
                c = base.resize((cw, ch), Image.BILINEAR)
                a = min(1, u / 0.2) * (1 - morph)
                sx, sy = to_screen(cardx + self.card_w / 2, cardy + self.card_h / 2)
                paste_alpha(frame, c, sx - cw / 2, sy - ch / 2, a)
        # 3) tap: a finger-dot press with a ripple
        tu = u - self.TAP
        if -0.25 < tu < 0.55:
            d = ImageDraw.Draw(frame)
            px, py = to_screen(btn_cx + 90, btn_cy + 20)
            press = 1 - 0.25 * smooth(1 - abs(tu) / 0.12) if abs(tu) < 0.12 else 1
            r = 34 * press
            a_in = smooth((tu + 0.25) / 0.2) * (1 - smooth((tu - 0.3) / 0.25))
            d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255, int(150 * a_in)))
            if tu > 0:
                rr = 34 + 160 * ease_out(tu / 0.5)
                d.ellipse([px - rr, py - rr, px + rr, py + rr], outline=(*self.gold, int(200 * (1 - tu / 0.55))), width=4)
        # 4) avatar: sits on the card, jumps out, lands on the left of the pill
        av_d = 150 * zoom * (1 - 0.55 * morph)
        start_x, start_y = to_screen(cardx + 140, cardy + 205)
        pill_w = lerp(470 * 1.9, 760, morph)
        pill_h = 104 * 1.9 * lerp(1, 0.75, morph)
        pcx, pcy = W / 2, self.cy
        land_x, land_y = pcx - pill_w / 2 + pill_h / 2, pcy
        if u < 1.75:
            ax, ay = start_x, start_y
        else:
            j = smooth((u - 1.75) / 0.45)
            ax = lerp(start_x, land_x, j)
            ay = lerp(start_y, land_y, j) - math.sin(math.pi * j) * 260
        # 5) pill (from the Follow button) -> full-screen gold
        if morph > 0:
            pw = lerp(pill_w, W + 40, expand)
            ph = lerp(pill_h, H + 40, expand)
            rad = lerp(pill_h / 2, 0, expand)
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dd = ImageDraw.Draw(layer)
            col = (*self.gold, int(255 * morph))
            dd.rounded_rectangle([pcx - pw / 2, pcy - ph / 2, pcx + pw / 2, pcy + ph / 2], radius=rad, fill=col)
            f = self.f.get("bold", int(lerp(52, 86, expand)))
            tx = lerp(land_x + pill_h / 2 + 30, W / 2, expand)
            dd.text((tx, pcy), "@" + self.handle, font=f, fill=(10, 10, 10, int(255 * morph)), anchor="lm" if expand < 0.5 else "mm")
            if expand > 0:
                ka = smooth((u - 2.75) / 0.35) * smooth((expand - 0.7) / 0.3)
                fs = self.f.get("semi", 34)
                txt = "FOLLOW FOR MORE"
                tw = sum(fs.getlength(ch) + 8 for ch in txt) - 8
                x = W / 2 - tw / 2
                for ch in txt:
                    dd.text((x, pcy - 120), ch, font=fs, fill=(10, 10, 10, int(220 * ka)), anchor="lm")
                    x += fs.getlength(ch) + 8
                for dx in (-26, 26):
                    dd.ellipse([W / 2 + dx - 40, pcy + 110, W / 2 + dx + 40, pcy + 190], outline=(10, 10, 10, int(230 * ka)), width=5)
            frame.alpha_composite(layer)
        # avatar drawn last (above card and pill), shrinks away as the gold fills the screen
        av = self._av(max(20, av_d * (1 - expand)))
        a = min(1, u / 0.2) * (1 - smooth((u - 2.45) / 0.25))
        if u > 1.75:
            ax2 = ax if expand <= 0 else lerp(ax, pcx - (W + 40) / 2 + 120, expand)
            ax = ax2
        paste_alpha(frame, av, ax - av.width / 2, ay - av.height / 2, a)
        return frame


# --------------------------------------------------------------------------- v8 (reference 3: type hierarchy, rolls, 3D)
def tilt(layer, ang, alpha=1.0):
    """3D-ish Y-axis tilt of a stage layer (perspective warp), used on entrances. ang in degrees."""
    if abs(ang) < 0.3:
        return layer
    w, h = layer.size
    a = math.radians(ang)
    dx = w * (1 - math.cos(a)) / 2
    dz = h * 0.18 * math.sin(abs(a))
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    if ang > 0:      # right edge further away
        dst = np.float32([[dx, 0], [w - dx, dz], [w - dx, h - dz], [dx, h]])
    else:
        dst = np.float32([[dx, dz], [w - dx, 0], [w - dx, h], [dx, h - dz]])
    M = cv2.getPerspectiveTransform(src, dst)
    arr = cv2.warpPerspective(np.asarray(layer), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    out = Image.fromarray(arr, "RGBA")
    if alpha < 0.999:
        out.putalpha(out.getchannel("A").point(lambda v: int(v * alpha)))
    return out


def scaled(spr, sc):
    if abs(sc - 1) < 0.01:
        return spr
    return spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BILINEAR)
