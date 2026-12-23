"""The Dating Lens Reel cover, v2 (founder, 2026-12-23): minimal, easy on the eye, and built to make people follow.

1080x1920 (9:16) JPEG. Everything sits inside the centre 3:4 band the profile grid shows (y 240-1680):
  * a calm colour field that rotates ivory -> burgundy -> midnight with the film number, so the grid reads as a
    gentle repeating pattern instead of one colour;
  * "THE DATING LENS", then "LAW" and the law's number: a numbered series people want to collect;
  * the film's illustration (meta["cover_t"], no running text) inside the brand's arch, cropped around
    meta["cover_focus"] = [cx, cy, width] in frame pixels;
  * the law's title in Crimson Text italic, and a quiet "FOLLOW FOR THE NEXT LAW" at the foot of the grid band.
"""
import math, re, numpy as np, skia
import art as A

GOLD = (214, 172, 108); GOLD_L = (246, 214, 150); IVORY = (243, 235, 221); BURG = (104, 26, 38)
TONES = [   # background top, background bottom, main text, accent, arch line
    dict(name="ivory", bg0=(244, 236, 222), bg1=(228, 216, 196), text=(92, 24, 36), accent=(168, 120, 56), line=(176, 130, 64)),
    dict(name="burgundy", bg0=(110, 30, 44), bg1=(60, 14, 24), text=IVORY, accent=GOLD_L, line=GOLD),
    dict(name="midnight", bg0=(34, 48, 86), bg1=(14, 20, 42), text=IVORY, accent=GOLD_L, line=GOLD),
]
ARCH_X0, ARCH_X1, ARCH_TOP, ARCH_BOT = 300.0, 780.0, 640.0, 1220.0


def tone_for(meta):
    m = re.search(r"(\d+)$", meta["id"])
    return TONES[(int(m.group(1)) if m else 0) % 3]


def law_and_title(meta):
    title = meta.get("cover_title") or meta["title"]
    m = re.match(r"\s*Law\s+(\d+)\s*[:\-\u2013\u2014]\s*(.+)$", title, re.I)
    if m: return int(m.group(1)), m.group(2).strip()
    return meta.get("law"), title


def arch(x0, x1, top, bot):
    r = (x1 - x0) / 2; p = skia.Path(); p.moveTo(x0, bot); p.lineTo(x0, top + r)
    p.arcTo(skia.Rect(x0, top, x1, top + 2 * r), 180, 180, False); p.lineTo(x1, bot); p.close(); return p


def illustration(film, meta):
    t = float(meta.get("cover_t", film.DUR * 0.7))
    was = getattr(film, "SHOW_TEXT", True); film.SHOW_TEXT = False
    try: art = film.frame(t)
    finally: film.SHOW_TEXT = was
    return skia.Image.fromarray(np.ascontiguousarray(np.dstack([art, np.full(art.shape[:2], 255, np.uint8)])), colorType=skia.kRGBA_8888_ColorType)


def make_cover(film, meta):
    T = tone_for(meta); law, title = law_and_title(meta)
    s = A.surface(); cv = s.getCanvas()
    cv.drawPaint(skia.Paint(Shader=A.radial(540, 820, 1500, [(*T["bg0"], 1), (*T["bg1"], 1)], [0, 1])))
    # label, then the law's number
    A.text_line(cv, "THE DATING LENS", 540, 330, 22, T["accent"], 0.95, face="Inter", track=6)
    if law is not None:
        A.text_line(cv, "LAW", 540, 420, 22, T["accent"], 0.9, face="Inter", track=10)
        A.text_line(cv, f"{int(law):02d}", 540, 566, 128, T["text"], 1.0, face="SemiBold")
    else:
        cv.drawRect(skia.Rect(510, 470, 570, 471.6), skia.Paint(AntiAlias=True, Color=A.C(T["accent"], 0.8)))
    # the film inside the brand's arch
    cx, cy, w = (meta.get("cover_focus") or [540, 1000, 760])
    aw, ah = ARCH_X1 - ARCH_X0, ARCH_BOT - ARCH_TOP; h = w * ah / aw
    ap = arch(ARCH_X0, ARCH_X1, ARCH_TOP, ARCH_BOT)
    A.fill(cv, A.rrect(ARCH_X0 + 6, ARCH_TOP + 24, aw, ah, 40), (10, 4, 8), 0.28 if T["name"] == "ivory" else 0.45, 28)
    cv.save(); cv.clipPath(ap, doAntiAlias=True)
    cv.drawImageRect(illustration(film, meta), skia.Rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2),
                     skia.Rect(ARCH_X0, ARCH_TOP, ARCH_X1, ARCH_BOT), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(AntiAlias=True))
    cv.restore()
    A.stroke(cv, ap, T["line"], 2.4, 0.9)
    A.stroke(cv, arch(ARCH_X0 - 14, ARCH_X1 + 14, ARCH_TOP - 14, ARCH_BOT + 14), T["line"], 1.0, 0.45)
    # title and the follow line
    A.text_line(cv, title, 540, 1336, A.fit(title, 62, "SemiBoldItalic"), T["text"], 1.0, face="SemiBoldItalic")
    cv.drawRect(skia.Rect(510, 1476, 570, 1477.6), skia.Paint(AntiAlias=True, Color=A.C(T["accent"], 0.8)))
    A.text_line(cv, "FOLLOW FOR THE NEXT LAW", 540, 1540, 20, T["accent"], 0.9, face="Inter", track=5)
    return A.finish(A.to_rgb(s), 0.6, 0.0)
