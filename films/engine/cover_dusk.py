"""Series cover in the "Look, a bird." v7 look (founder, 2026-12-25): the film's own golden-hour frame, full bleed,
with the law in calm editorial type. Minimal, warm and made to invite a follow.

  * the picture is the film at meta["cover_t"] without running text (film.SHOW_TEXT = False); its sky follows the
    film number (dusk.preset_for: golden -> rose -> dusk), so the profile grid alternates gently;
  * top of the grid band: "THE DATING LENS  ·  LAW 15" (Inter, tracked), the law as a Crimson Text italic quote, and an
    optional meta["cover_line"];
  * bottom of the band, on the dark ground: "FOLLOW FOR THE NEXT LAW".
Everything sits inside the centre 3:4 band the profile grid shows (y 240-1680).
"""
import re, numpy as np, cv2
import dusk as D
from PIL import Image


def law_and_title(meta):
    title = meta.get("cover_title") or meta["title"]
    m = re.match(r"\s*Law\s+(\d+)\s*[:\-\u2013\u2014]\s*(.+)$", title, re.I)
    return (int(m.group(1)), m.group(2).strip()) if m else (meta.get("law"), title)


def _wrap(s, face, size, maxw):
    f = D.font(face, size); lines, cur = [], ""
    for w in s.split():
        tr = (cur + " " + w).strip()
        if f.getlength(tr) > maxw and cur: lines.append(cur); cur = w
        else: cur = tr
    return lines + [cur]


def make_cover(film, meta):
    t = float(getattr(film, "COVER_T", None) or meta.get("cover_t", film.DUR * 0.7))
    was = getattr(film, "SHOW_TEXT", True); film.SHOW_TEXT = False
    try: img = film.frame(t).astype(np.float32)
    finally: film.SHOW_TEXT = was
    # a soft wash of sky light behind the type so it always reads, never a hard box
    band = np.clip(1 - np.abs(np.arange(D.H) - 470) / 330.0, 0, 1).astype(np.float32)[:, None, None] ** 1.3
    top = img[300:640].reshape(-1, 3).mean(0); lum = float(top @ np.array([0.299, 0.587, 0.114]))
    dark = lum < 120
    wash = np.array([30, 22, 24] if dark else [246, 226, 196], np.float32)
    img = img * (1 - 0.45 * band) + wash * (0.45 * band)
    ink = D.CREAM if dark else D.INK; soft = (226, 206, 178) if dark else (92, 62, 42)
    law, title = law_and_title(meta)
    L = Image.new("RGBA", (D.W, D.H), (0, 0, 0, 0))
    label = "THE DATING LENS" + (f"  \u00b7  LAW {int(law)}" if law is not None else "")
    D.line(L, label, 318, 26, soft, 0.95, face=D.F_ISB, track=6)
    lines = _wrap(f"\u201c{title}\u201d", D.F_IT, 96, 820)
    size = 96 if len(lines) <= 2 else 80
    lines = _wrap(f"\u201c{title}\u201d", D.F_IT, size, 820)
    y = 372
    for ln in lines:
        D.line(L, ln, y, size, ink, 1.0); y += int(size * 1.08)
    if meta.get("cover_line"):
        D.line(L, meta["cover_line"], y + 18, 50, soft, 1.0)
    # the follow line sits low on the dark ground, inside the grid band
    gy = 1590
    D.line(L, "FOLLOW FOR THE NEXT LAW", gy, 24, (236, 214, 176), 0.92, face=D.F_ISB, track=6)
    Lr = np.asarray(L).astype(np.float32); a = Lr[..., 3:4] / 255
    out = img * (1 - a) + Lr[..., :3] * a
    return np.clip(out, 0, 255).astype(np.uint8)
