"""Designed Reel cover (1080x1920) built for the profile grid.

Everything that matters sits inside the 4:5 feed crop (y 285-1635), which also covers the 3:4 profile-grid
crop, so the cover reads well on the grid, in the feed and full screen. Covers share one template so the
profile looks like a cohesive premium series: gold hairline frame, series kicker, big hook headline with the
emphasised words in the palette accent (Playfair italic), and the brand mark.
"""
import math
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .common import hex_rgb, load_brand

W, H = 1080, 1920
SAFE_TOP, SAFE_BOT = 300, 1620          # inside the 4:5 crop (285-1635) and the 3:4 grid crop (240-1680)
COVER_VERSION = 2


def _background(brand, accent):
    bg = np.zeros((H, W, 3), np.float32)
    bg[:] = hex_rgb(brand["colors"]["background"])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # warm halo behind the headline
    d = np.sqrt(((xx - W / 2) / 700) ** 2 + ((yy - 930) / 620) ** 2)
    glow = np.clip(1 - d, 0, 1) ** 2.2
    g = np.array(hex_rgb(brand["colors"]["gold"]), np.float32) * 0.16
    a = np.array(hex_rgb(accent), np.float32) * 0.06
    bg += glow[..., None] * (g + a)
    v = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.55)) ** 2)
    bg *= np.clip(1.1 - 0.45 * v, 0.45, 1)[..., None]
    rng = np.random.default_rng(7)
    bg += rng.normal(0, 2.6, (H, W, 1)).astype(np.float32)
    return Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")


def _tokens(show):
    lines = []
    for line in show.split("|"):
        toks = []
        for m in re.finditer(r"\*([^*]+)\*|(\S+)", line):
            if m.group(1):
                toks += [(w, True) for w in m.group(1).split()]
            else:
                toks.append((m.group(2), False))
        lines.append(toks)
    return lines


def _layout(lines, fonts, size, maxw):
    """Greedy re-wrap of the hook so it fills the cover; returns rows of (word, emph, font) and row widths."""
    fb, fe = fonts.get("bold", size), fonts.get("serif", size * 1.12)
    space = fb.getlength(" ") * 0.9
    rows = []
    for toks in lines:
        row, w = [], 0.0
        for word, emph in toks:
            f = fe if emph else fb
            ww = f.getlength(word)
            add = ww + (space if row else 0)
            if row and w + add > maxw:
                rows.append((row, w))
                row, w = [], 0.0
                add = ww
            row.append((word, emph, f))
            w += add
        if row:
            rows.append((row, w))
    return rows, space


def _rings(d, cx, cy, r, col, width=4):
    off = r * 0.55
    for dx in (-off, off):
        d.ellipse([cx + dx - r, cy - r, cx + dx + r, cy + r], outline=col, width=width)


def make_cover(record, fonts, out_path, brand=None):
    brand = brand or load_brand()
    C = brand["colors"]
    pal = brand["palettes"].get(record.get("brandPalette", "champagne"), brand["palettes"]["champagne"])
    accent = C.get(pal["accent"], C["gold"])
    if pal["accent"] == "text":           # monochrome series: gold emphasis keeps the grid cohesive
        accent = C["gold"]
    gold, champ, white = C["gold"], C["champagne"], C["text"]

    img = _background(brand, accent)
    d = ImageDraw.Draw(img)

    # gold hairline frame inside the feed/grid crop
    m = 64
    d.rectangle([m, SAFE_TOP, W - m, SAFE_BOT], outline=hex_rgb(gold) + (150,), width=2)
    d.rectangle([m + 14, SAFE_TOP + 14, W - m - 14, SAFE_BOT - 14], outline=hex_rgb(gold) + (55,), width=1)

    # kicker: SERIES · Nº 07
    series = (record.get("series") or "The Dating Lens").upper()
    num = record.get("seriesNumber")
    kick = f"{series}  ·  Nº {int(num):02d}" if num else series
    kf = fonts.get("semi", 30)
    spacing = 5
    kw = sum(kf.getlength(ch) + spacing for ch in kick) - spacing
    x = (W - kw) / 2
    ky = SAFE_TOP + 92
    for ch in kick:
        d.text((x, ky), ch, font=kf, fill=hex_rgb(gold), anchor="lm")
        x += kf.getlength(ch) + spacing
    d.line([(W / 2 - 60, ky + 48), (W / 2 + 60, ky + 48)], fill=hex_rgb(gold) + (170,), width=2)

    # headline: the hook's on-screen words, as big as fits
    lines = _tokens(record["beats"][0]["show"])
    maxw, top, bottom = W - 2 * (m + 70), ky + 110, SAFE_BOT - 300
    for size in range(150, 60, -4):
        rows, space = _layout(lines, fonts, size, maxw)
        lh = size * 1.14
        widest = max(rw for _, rw in rows)
        if len(rows) <= 5 and len(rows) * lh <= bottom - top and widest <= maxw:
            break
    total_h = len(rows) * lh
    y = top + (bottom - top - total_h) / 2 + lh / 2
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    text_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(text_layer)
    for row, rw in rows:
        x = (W - rw) / 2
        for i, (word, emph, f) in enumerate(row):
            if i:
                x += space
            col = hex_rgb(accent) if emph else hex_rgb(white)
            sd.text((x, y + 6), word, font=f, fill=(0, 0, 0, 170), anchor="lm")
            td.text((x, y), word, font=f, fill=col, anchor="lm")
            x += f.getlength(word)
        y += lh
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(text_layer)

    # divider with rings mark, then the brand
    by = SAFE_BOT - 190
    d.line([(W / 2 - 220, by), (W / 2 - 70, by)], fill=hex_rgb(gold) + (160,), width=2)
    d.line([(W / 2 + 70, by), (W / 2 + 220, by)], fill=hex_rgb(gold) + (160,), width=2)
    _rings(d, W / 2, by, 22, hex_rgb(gold), 3)
    bf = fonts.get("serif_caps", 40)
    brand_txt = "THE DATING LENS"
    sp = 9
    bw = sum(bf.getlength(ch) + sp for ch in brand_txt) - sp
    x = (W - bw) / 2
    for ch in brand_txt:
        d.text((x, by + 80), ch, font=bf, fill=hex_rgb(champ), anchor="lm")
        x += bf.getlength(ch) + sp

    img.convert("RGB").save(out_path, quality=94)
    return out_path
