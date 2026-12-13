"""Reusable animated graphics for The Dating Lens.

Every scene draws into a transparent RGBA layer the size of the graphic stage.
State values (e.g. circle gap) are tweened by render.py between beats.
"""
import math

from PIL import Image, ImageDraw, ImageFilter

from .common import ease_out, hex_rgb

SS = 2  # supersampling factor for smooth strokes


class Stage:
    """Graphic stage geometry (full-frame coordinates)."""
    def __init__(self, brand):
        sz = brand["safeZone"]
        W, H = brand["video"]["width"], brand["video"]["height"]
        self.x0, self.x1 = sz["left"], W - sz["right"]
        self.y0, self.y1 = 820, H - sz["bottom"]
        self.w, self.h = self.x1 - self.x0, self.y1 - self.y0
        self.cx, self.cy = self.w // 2, self.h // 2 + 40


def _rgba(hexcol, a=255):
    return (*hex_rgb(hexcol), int(max(0, min(255, a))))


def glow_sprite(radius, hexcol, strength=1.0):
    size = radius * 4
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([size / 2 - radius / 3, size / 2 - radius / 3, size / 2 + radius / 3, size / 2 + radius / 3], fill=_rgba(hexcol, 255 * strength))
    return im.filter(ImageFilter.GaussianBlur(radius / 2.2))


def message_times(items):
    """When each chat bubble appears (beat-relative s); incoming messages get a typing indicator first.
    Returns list of (dots_start or None, bubble_t). Shared with sfx.py so sounds land on the pop."""
    out, t = [], 0.1
    for it in items:
        if it.get("from") == "me":
            out.append((None, t))
            t += 0.6
        else:
            out.append((t, t + 0.5))
            t += 1.05
    return out


def _back(k, s=1.6):
    k = max(0.0, min(1.0, k)) - 1
    return 1 + (s + 1) * k ** 3 + s * k ** 2


class Painter:
    def __init__(self, brand, fonts, palette):
        self.b = brand
        self.c = brand["colors"]
        self.f = fonts
        self.accent = self.c[brand["palettes"][palette]["accent"]]
        self.accent2 = self.c[brand["palettes"][palette]["accent2"]]
        self.st = Stage(brand)
        self.glow = glow_sprite(170, self.c["goldGlow"])
        self.glow_small = glow_sprite(60, self.c["goldGlow"])

    # ---------- helpers ----------
    def new_layer(self):
        return Image.new("RGBA", (self.st.w * SS, self.st.h * SS), (0, 0, 0, 0))

    def finish(self, layer):
        return layer.resize((self.st.w, self.st.h), Image.LANCZOS)

    def label(self, d, x, y, text, col, size=26, anchor="mm", alpha=255, spacing=6):
        font = self.f.get("semi", size * SS)
        # manual letter-spacing for tracked small caps
        widths = [font.getlength(ch) for ch in text]
        total = sum(widths) + spacing * SS * (len(text) - 1)
        if anchor == "mm":
            cx = x * SS - total / 2
        elif anchor == "lm":
            cx = x * SS
        else:
            cx = x * SS - total
        for ch, w in zip(text, widths):
            d.text((cx, y * SS), ch, font=font, fill=_rgba(col, alpha), anchor="lm")
            cx += w + spacing * SS

    # ---------- scenes ----------
    def circles(self, d_layer, s, t, alpha):
        """s: dict(gap, glow, pulse, labels, overlapLabels). gap in radii between centres."""
        d = ImageDraw.Draw(d_layer)
        R = 150
        pulse = 1 + (0.025 * math.sin(t * 2 * math.pi * 1.1) if s.get("pulse") else 0)
        r = R * pulse
        gap = s.get("gap", 3.0)
        cx, cy = self.st.cx, self.st.cy
        ax, bx = cx - gap * R / 2, cx + gap * R / 2
        # overlap fill
        if gap < 2.0:
            ov = Image.new("L", d_layer.size, 0)
            m1 = Image.new("L", d_layer.size, 0)
            ImageDraw.Draw(ov).ellipse([(ax - r) * SS, (cy - r) * SS, (ax + r) * SS, (cy + r) * SS], fill=255)
            ImageDraw.Draw(m1).ellipse([(bx - r) * SS, (cy - r) * SS, (bx + r) * SS, (cy + r) * SS], fill=255)
            from PIL import ImageChops
            inter = ImageChops.multiply(ov, m1)
            k = min(1.0, (2.0 - gap) / 0.9)
            fill = Image.new("RGBA", d_layer.size, _rgba(self.accent, 255))
            d_layer.alpha_composite(Image.composite(fill, Image.new("RGBA", d_layer.size, (0, 0, 0, 0)), inter.point(lambda v: int(v * 0.30 * k * alpha))))
        if s.get("glow") and gap < 2.05:
            k = min(1.0, (2.05 - gap) / 0.6) * alpha
            g = self.glow.resize((self.glow.width * SS, self.glow.height * SS))
            g.putalpha(g.getchannel("A").point(lambda v: v * 0.55 * k))
            d_layer.alpha_composite(g, (int(cx * SS - g.width / 2), int(cy * SS - g.height / 2)))
        w = 5 * SS
        d.ellipse([(ax - r) * SS, (cy - r) * SS, (ax + r) * SS, (cy + r) * SS], outline=_rgba(self.c["text"], 235 * alpha), width=w)
        d.ellipse([(bx - r) * SS, (cy - r) * SS, (bx + r) * SS, (cy + r) * SS], outline=_rgba(self.c["gold"], 255 * alpha), width=w)
        if s.get("glow") and gap < 2.05:
            k = min(1.0, (2.05 - gap) / 0.6) * alpha
            d.ellipse([(cx - 9) * SS, (cy - 9) * SS, (cx + 9) * SS, (cy + 9) * SS], fill=_rgba(self.c["goldGlow"], 255 * k))
        labels = s.get("labels")
        if labels:
            self.label(d, ax, cy + R + 50, labels[0], self.c["secondary"], alpha=200 * alpha)
            self.label(d, bx, cy + R + 50, labels[1], self.c["secondary"], alpha=200 * alpha)
        ol = s.get("overlapLabels")
        if ol and gap < 1.6:
            k = min(1.0, (1.6 - gap) / 0.4) * alpha
            n = len(ol)
            for i, txt in enumerate(ol):
                yy = cy - R - 60 - (n - 1 - i) * 42
                self.label(d, cx, yy, txt, self.accent2, size=26, alpha=255 * k)
            d.line([(cx * SS, (cy - R - 38) * SS), (cx * SS, (cy - 24) * SS)], fill=_rgba(self.accent2, 120 * k), width=2 * SS)

    def arrows(self, layer, s, t, alpha, bt):
        d = ImageDraw.Draw(layer)
        r = 105
        ax, bx, cy = self.st.cx - 270, self.st.cx + 270, self.st.cy
        mode = s.get("mode", "none")
        dim = 0.45 if s.get("fade") else 1.0
        d.ellipse([(ax - r) * SS, (cy - r) * SS, (ax + r) * SS, (cy + r) * SS], outline=_rgba(self.c["text"], 235 * alpha), width=5 * SS)
        d.ellipse([(bx - r) * SS, (cy - r) * SS, (bx + r) * SS, (cy + r) * SS], outline=_rgba(self.c["gold"], 255 * alpha * dim), width=5 * SS)
        labels = s.get("labels") or ["YOU", "THEM"]
        self.label(d, ax, cy + r + 48, labels[0], self.c["secondary"], alpha=200 * alpha)
        self.label(d, bx, cy + r + 48, labels[1], self.c["secondary"], alpha=200 * alpha * dim)
        grow = ease_out(bt / 0.8)

        def lane(y, direction, col):
            x_from, x_to = (ax + r + 22, bx - r - 22) if direction > 0 else (bx - r - 22, ax + r + 22)
            x_end = x_from + (x_to - x_from) * grow
            d.line([(x_from * SS, y * SS), (x_end * SS, y * SS)], fill=_rgba(col, 110 * alpha), width=3 * SS)
            # travelling chevrons
            L = abs(x_to - x_from)
            for k in range(3):
                p = ((t * 0.55 + k / 3) % 1.0)
                x = x_from + direction * p * L
                if (x - x_end) * direction > 0:
                    continue
                a = math.sin(p * math.pi) * alpha
                h = 14
                d.line([((x - direction * h) * SS, (y - h) * SS), (x * SS, y * SS), ((x - direction * h) * SS, (y + h) * SS)], fill=_rgba(col, 255 * a), width=4 * SS)
        if mode == "one_way":
            lane(cy, +1, self.c["text"])
        elif mode == "two_way":
            lane(cy - 34, +1, self.c["text"])
            lane(cy + 34, -1, self.accent)

    def messages(self, layer, s, alpha, bt):
        d = ImageDraw.Draw(layer)
        font = self.f.get("regular", 50 * SS)
        items = s.get("items", [])
        maxw = int(self.st.w * 0.80)
        y = 40
        times = message_times(items)
        for i, it in enumerate(items):
            dots_t, pop_t = times[i]
            if dots_t is not None and dots_t <= bt < pop_t + 0.05:
                # typing indicator: three dots bouncing in a small bubble
                tk = ease_out((bt - dots_t) / 0.2) * alpha
                bx, by = 20, y
                d.rounded_rectangle([bx * SS, by * SS, (bx + 150) * SS, (by + 84) * SS], radius=36 * SS, fill=_rgba("#1A1A1A", 255 * tk))
                for j in range(3):
                    hop = abs(math.sin((bt - dots_t) * 9 - j * 0.9)) * 10
                    cx = bx + 40 + j * 35
                    d.ellipse([(cx - 9) * SS, (by + 42 - 9 - hop) * SS, (cx + 9) * SS, (by + 42 + 9 - hop) * SS], fill=_rgba(self.c["secondary"], 255 * tk))
            k = ease_out((bt - pop_t) / 0.3) * alpha
            if k <= 0:
                break
            # wrap
            words, lines, cur = it["text"].split(), [], ""
            for w in words:
                trial = (cur + " " + w).strip()
                if font.getlength(trial) / SS > maxw - 60:
                    lines.append(cur)
                    cur = w
                else:
                    cur = trial
            lines.append(cur)
            tw = max(font.getlength(l) for l in lines) / SS
            bw, bh = tw + 64, 62 * len(lines) + 40
            me = it["from"] == "me"
            x = self.st.w - 20 - bw if me else 20
            yy = y + (1 - _back((bt - pop_t) / 0.35)) * 40
            fill = _rgba("#1A1A1A", 255 * k) if not me else _rgba("#0F0F0F", 255 * k)
            outline = _rgba(self.accent, 255 * k) if me else None
            d.rounded_rectangle([x * SS, yy * SS, (x + bw) * SS, (yy + bh) * SS], radius=30 * SS, fill=fill, outline=outline, width=3 * SS)
            for li, l in enumerate(lines):
                d.text(((x + 32) * SS, (yy + 20 + li * 62) * SS), l, font=font, fill=_rgba(self.c["text"], 255 * k))
            self.label(d, x + (bw - 4 if me else 4), yy + bh + 22, "YOU" if me else "THEM", self.c["secondary"], size=20, anchor="rm" if me else "lm", alpha=170 * k, spacing=4)
            y += bh + 60

    def checklist(self, layer, s, alpha, bt):
        """Roll list (ref 3): items scroll up one by one; the active item is bright with a gold arrow and a check,
        the others sit above/below, dimmed and soft."""
        d = ImageDraw.Draw(layer)
        items = s.get("items", [])
        n = len(items)
        if not n:
            return
        pos = 0.0                                     # continuous index of the active item
        for i in range(1, n):
            pos += ease_out((bt - 0.3 - i * 0.9) / 0.35)
        cy0 = self.st.h * 0.42
        gap = 118
        for i, txt in enumerate(items):
            rel = i - pos
            if abs(rel) > 2.2:
                continue
            k = ease_out((bt - 0.15 - max(0, i - 1) * 0.9) / 0.35) * alpha if i > 0 else ease_out(bt / 0.35) * alpha
            if k <= 0:
                continue
            act = max(0.0, 1 - abs(rel))              # 1 = the active row
            size = int(54 + 16 * act)
            font = self.f.get("semi" if act < 0.5 else "bold", size * SS)
            y = cy0 + rel * gap
            col = self.c["text"]
            a = k * (0.28 + 0.72 * act)
            x = 110
            d.text((x * SS, y * SS), txt, font=font, fill=_rgba(col, 255 * a), anchor="lm")
            if act > 0.05:
                ax = 50 - (1 - act) * 20
                d.line([((ax - 18) * SS, y * SS), ((ax + 14) * SS, y * SS)], fill=_rgba(self.accent, 255 * act * k), width=5 * SS)
                d.polygon([((ax + 22) * SS, y * SS), ((ax + 8) * SS, (y - 12) * SS), ((ax + 8) * SS, (y + 12) * SS)], fill=_rgba(self.accent, 255 * act * k))
            ck = ease_out((bt - 0.5 - i * 0.9) / 0.35)
            if ck > 0:
                tw = font.getlength(txt) / SS
                cx, cyy = x + tw + 46, y
                p1, p2, p3 = (cx - 13, cyy + 1), (cx - 3, cyy + 11), (cx + 14, cyy - 10)
                q = min(1, ck)
                pts = [p1, (p1[0] + (p2[0] - p1[0]) * min(1, q * 2), p1[1] + (p2[1] - p1[1]) * min(1, q * 2))]
                if q > 0.5:
                    q2 = (q - 0.5) / 0.5
                    pts = [p1, p2, (p2[0] + (p3[0] - p2[0]) * q2, p2[1] + (p3[1] - p2[1]) * q2)]
                d.line([(px * SS, py * SS) for px, py in pts], fill=_rgba(self.accent, 255 * k * (0.35 + 0.65 * act)), width=5 * SS, joint="curve")
        # soft focus on the rows that aren't active: blur bands above and below the active row
        band = int(gap * 0.55 * SS)
        top = int((cy0 - band / SS) * SS)
        for (y0, y1) in ((0, max(0, top)), (int((cy0 + band / SS) * SS), layer.height)):
            if y1 - y0 > 4:
                reg = layer.crop((0, y0, layer.width, y1)).filter(ImageFilter.GaussianBlur(5 * SS))
                layer.paste(reg, (0, y0))

    def lens(self, layer, s, alpha, bt, cta):
        """Brand end card: the logo's interlocking rings with a lit centre."""
        d = ImageDraw.Draw(layer)
        cx, cy = self.st.cx, self.st.cy - 40
        r = 110
        spread = 1 - ease_out(bt / 1.0)  # rings slide together
        off = r * 0.72 + spread * 120
        k = alpha
        g = self.glow.resize((self.glow.width * SS, self.glow.height * SS))
        g.putalpha(g.getchannel("A").point(lambda v: v * 0.7 * k * (1 - spread)))
        layer.alpha_composite(g, (int(cx * SS - g.width / 2), int(cy * SS - g.height / 2)))
        for x in (cx - off / 2 * 1.0, cx + off / 2 * 1.0):
            d.ellipse([(x - r) * SS, (cy - r) * SS, (x + r) * SS, (cy + r) * SS], outline=_rgba(self.c["gold"], 255 * k), width=5 * SS)
        d.ellipse([(cx - 8) * SS, (cy - 8) * SS, (cx + 8) * SS, (cy + 8) * SS], fill=_rgba(self.c["goldGlow"], 255 * k * (1 - spread)))
        wk = ease_out((bt - 0.6) / 0.6) * k
        font = self.f.get("serif_caps", 50 * SS)
        a_txt, b_txt = "THE DATING ", "LENS"
        wa = font.getlength(a_txt) / SS
        wb = font.getlength(b_txt) / SS
        x0 = cx - (wa + wb) / 2
        y = cy + r + 80
        d.text((x0 * SS, y * SS), a_txt, font=font, fill=_rgba(self.c["text"], 255 * wk), anchor="lm")
        d.text(((x0 + wa) * SS, y * SS), b_txt, font=font, fill=_rgba(self.c["gold"], 255 * wk), anchor="lm")
        if cta:
            ck = ease_out((bt - 1.1) / 0.6) * k
            self.label(d, cx, y + 70, cta.upper(), self.c["secondary"], size=24, alpha=230 * ck, spacing=5)

    def draw(self, vis, state, t, bt, alpha, cta=None):
        layer = self.new_layer()
        typ = vis.get("type", "none")
        if typ == "circles":
            self.circles(layer, state, t, alpha)
        elif typ == "arrows":
            self.arrows(layer, vis, t, alpha, bt)
        elif typ == "messages":
            self.messages(layer, vis, alpha, bt)
        elif typ == "checklist":
            self.checklist(layer, vis, alpha, bt)
        elif typ == "lens":
            self.lens(layer, vis, alpha, bt, cta)
        tag = vis.get("tag")
        if tag and typ != "lens":
            d = ImageDraw.Draw(layer)
            k = ease_out((bt - 0.2) / 0.4) * alpha
            if typ in ("circles", "arrows"):
                self.label(d, self.st.cx, 14, tag, self.accent, size=24, anchor="mm", alpha=255 * k, spacing=5)
            else:
                self.label(d, self.st.w - 4, 8, tag, self.accent, size=24, anchor="rm", alpha=255 * k, spacing=5)
        return self.finish(layer)
