"""Cover of the LENS standard (founder, 2026-12-30): upright 1080x1920 for the profile grid, drawn, not cropped from the 16:9 film.

The film's cover_art(c) paints the scene in 1080x1920 coordinates, with the narrator in burgundy big and clear, below y 800.
On top: "THE DATING LENS · LAW 31", the law in Nunito Black with its *key* words in gold (meta.cover_title), an optional
meta.cover_line, and "FOLLOW FOR THE NEXT LAW". Everything that matters sits in the 3:4 band the grid shows (y 240-1680).
"""
import re, numpy as np, cv2, skia
import lens as L
from voice_lens import parse

CW, CH = 1080, 1920


def law_and_title(meta):
    title = meta.get("cover_title") or meta["title"]; m = re.match(r"\s*Law\s+(\d+)\s*:\s*(.+)$", title, re.I)
    return (int(m.group(1)), m.group(2).strip()) if m else (meta.get("law"), title)


def _lines(words, size, maxw):
    rows, cur, sp = [], [], size * .27
    for w in words:
        if cur and sum(L.tw(x[0], size) + sp for x in cur + [w]) - sp > maxw: rows.append(cur); cur = []
        cur.append(w)
    return rows + [cur]


def make_cover(film, meta):
    s = skia.Surface(CW, CH); c = s.getCanvas(); c.clear(L.col(L.BG0)); film.cover_art(c); a = L.rgb(s).astype(np.float32)
    b = np.clip((a.max(2, keepdims=True) - 105) / 120, 0, 1) * a; a = a + (cv2.GaussianBlur(b, (0, 0), 12) * .4 + cv2.GaussianBlur(b, (0, 0), 50) * .28) * (1 - a / 290)
    y = np.arange(CH, dtype=np.float32)[:, None, None]; a = a * (1 - .82 * np.clip((800 - y) / 200, 0, 1)) * (1 - .75 * np.clip((y - 1500) / 260, 0, 1)) + np.random.default_rng(1).normal(0, 3, (CH, CW, 1))
    o = skia.Surface(CW, CH); c = o.getCanvas(); c.clear(0); law, title = law_and_title(meta); words = [(w, k) for _, w, k in parse(title)]
    L.text(c, "THE DATING LENS" + (f"  \u00b7  LAW {int(law)}" if law is not None else ""), CW / 2, 330, 30, L.G5, track=6)
    size = next((z for z in (132, 118, 104, 92, 80) if len(_lines(words, z, 860)) <= 3), 72); yy = 330 + 60 + size * .85
    for row in _lines(words, size, 860):
        sp = size * .27; x = CW / 2 - (sum(L.tw(w, size) + sp for w, _ in row) - sp) / 2
        for w, k in row: L.text(c, w, x, yy, size, L.GOLD if k else L.IVORY, align="l"); x += L.tw(w, size) + sp
        yy += size * 1.06
    if meta.get("cover_line"): L.text(c, meta["cover_line"], CW / 2, yy + 4, 42, L.G5, "bold")
    s_ = "FOLLOW FOR THE NEXT LAW"; ww = L.tw(s_, 32, track=3) + 90
    L.rr(c, CW / 2 - ww / 2, 1572, ww, 78, 39, L.F(L.WINE)); L.rr(c, CW / 2 - ww / 2, 1572, ww, 78, 39, L.S(L.GOLD, 4)); L.text(c, s_, CW / 2, 1622, 32, L.IVORY, track=3)
    z = o.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32); al = z[..., 3:] / 255
    return np.clip(a * (1 - al) + z[..., :3] * al, 0, 255).astype(np.uint8)
