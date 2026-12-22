"""The Dating Lens Reel cover: one fixed template for every film, so the profile grid reads as one calm series.

1080x1920 (9:16) JPEG, as the Reel itself. Everything that matters sits inside the centre 3:4 band that the
profile grid shows (y 240-1680), and the title inside the 4:5 feed preview (y 285-1635):
  * the film's own illustration at meta["cover_t"], rendered without its running text (film.SHOW_TEXT = False);
  * a soft burgundy veil behind the title for legibility;
  * a small tracked label "THE DATING LENS", a thin gold rule, and the title in Crimson Text italic;
  * an optional short second line (meta["cover_line"]).
Type is deliberately modest: the label is 24 px, the title at most 74 px, and the second line 40 px.
"""
import numpy as np, skia
import art as A

IVORY = (243, 235, 221); GOLD = (214, 172, 108); GOLD_L = (246, 214, 150); BURG_D = (50, 12, 20)
LABEL_Y, RULE_Y, TITLE_Y, LINE_Y = 352, 384, 470, 532
TITLE_MAX = 74


def make_cover(film, meta):
    t = float(meta.get("cover_t", film.DUR * 0.7))
    was = getattr(film, "SHOW_TEXT", True)
    film.SHOW_TEXT = False
    try:
        art = film.frame(t)
    finally:
        film.SHOW_TEXT = was
    s = A.surface(); cv = s.getCanvas()
    img = skia.Image.fromarray(np.ascontiguousarray(np.dstack([art, np.full(art.shape[:2], 255, np.uint8)])), colorType=skia.kRGBA_8888_ColorType)
    cv.drawImage(img, 0, 0)
    # a soft veil over the upper band only, so the title reads without a visible box
    cv.drawRect(skia.Rect(0, 0, 1080, 760), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(0, 240), (0, 760)], [A.C(BURG_D, 0.55), A.C(BURG_D, 0.0)])))
    A.text_line(cv, "THE DATING LENS", 540, LABEL_Y, 24, GOLD, 0.95, face="Inter", track=6)
    cv.drawRect(skia.Rect(540 - 60, RULE_Y, 540 + 60, RULE_Y + 1.6), skia.Paint(AntiAlias=True, Color=A.C(GOLD, 0.8)))
    title = meta.get("cover_title") or meta["title"]
    A.text_line(cv, title, 540, TITLE_Y, A.fit(title, TITLE_MAX, "SemiBoldItalic"), IVORY, 1.0, face="SemiBoldItalic", shadow=0.6)
    if meta.get("cover_line"):
        A.text_line(cv, meta["cover_line"], 540, LINE_Y, A.fit(meta["cover_line"], 40, "Italic"), GOLD_L, 0.95, face="Italic", shadow=0.5)
    return A.to_rgb(s)
