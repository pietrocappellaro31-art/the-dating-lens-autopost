"""Minimal covers, one style for both formats: one flat object, "LAW N" and the law, on graphite, ivory or burgundy.

    python films/covers/minimal.py --media-dir _media            swaps the cover of every approved film not yet posted
    python films/covers/minimal.py --preview DIR [TDL-F032 ...]  only writes PNGs to look at

This file is outside films/engine on purpose: it is in no film's approved hash, so changing it never re-renders a film or
takes it out of the queue. The swap writes <ID>_cover.jpg and its cover_sha in qc.json (the film's src_sha and MP4 stay);
queue_films.py then puts the new hash into the queue entry. A law without a drawing in OBJECTS keeps its own cover.
Everything that matters is inside the 3:4 band the profile grid shows (y 240-1680).
"""
import argparse, hashlib, io, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "films" / "engine")]
import skia                                                            # noqa: E402
import lens as L                                                       # noqa: E402
from lens import F, S, GOLD, IVORY, WINE, at, heart, line, path, rr, text, tw   # noqa: E402
from cover_lens import law_and_title                                   # noqa: E402

CW, CH = 1080, 1920
INK, CREAM, BURGUNDY, GRAPHITE = "#17121A", "#F3EADB", "#7E1730", "#17131A"
GROUNDS = [(BURGUNDY, IVORY, GOLD), (CREAM, INK, WINE), (GRAPHITE, IVORY, GOLD)]        # ground, ink, key word; turns with the law number
R = skia.Rect.MakeLTRB


# each object is drawn around (0, 0) in about 580 x 600; g = ground, k = ink
def photo(c, g, k):
    with at(c, -30, -20, 1, -6): rr(c, -220, -250, 440, 500, 18, F(k)); c.drawRect(R(-185, -215, 185, 130), F(GOLD)); c.drawPath(path([(-185, 130), (-60, -20), (30, 70), (90, 10), (185, 130)]), F(WINE))
    c.drawCircle(130, 110, 112, F(IVORY)); c.drawPath(path([(75, 125), (185, 125), (160, 160), (100, 160)]), F(INK)); c.drawPath(path([(132, 40), (132, 112), (80, 112)]), F(WINE)); c.drawCircle(130, 110, 112, S(INK, 26)); line(c, 216, 196, 290, 270, S(INK, 46))


def spool(c, g, k):
    p = skia.Path(); p.moveTo(130, 120); p.cubicTo(330, 170, 300, 330, 60, 300); p.cubicTo(-120, 280, -200, 330, -285, 270); c.drawPath(p, S(GOLD, 18))
    rr(c, -140, -190, 280, 350, 20, F(GOLD))
    for y in range(-150, 150, 46): line(c, -136, y + 22, 136, y - 6, S(L.mix(GOLD, "#000000", .3), 9))
    for y in (-250, 150): rr(c, -195, y, 390, 74, 30, F(k))


def rosette(c, g, k):
    for q in (-1, 1): c.drawPath(path([(q * 20, 60), (q * 150, 30), (q * 190, 330), (q * 110, 285), (q * 50, 345)]), F(k))
    for i in range(16): a = i * math.pi / 8; c.drawCircle(165 * math.cos(a), -60 + 165 * math.sin(a), 46, F(GOLD))
    c.drawCircle(0, -60, 172, F(GOLD)); c.drawCircle(0, -60, 138, F(g))
    with at(c, 0, -48): c.drawPath(heart(1.75), F(k))


def wet_floor(c, g, k):
    c.drawPath(path([(70, -250), (130, -250), (265, 300), (175, 300)]), F(L.mix(GOLD, "#000000", .35)))
    p = path([(-95, -260), (95, -260), (215, 300), (-215, 300)]); c.drawPath(p, F(GOLD)); c.drawPath(p, S(GOLD, 30)); rr(c, -46, -236, 92, 26, 13, F(g))
    for q in (-1, 1): c.drawArc(R(q * 62 - 34, -30, q * 62 + 34, 46), 200, 140, False, S(INK, 17))
    p = skia.Path(); p.moveTo(-88, 100); p.lineTo(88, 100); p.cubicTo(76, 222, -76, 222, -88, 100); p.close(); c.drawPath(p, F(INK))


def wink(c, g, k):
    c.drawCircle(0, 0, 270, F(GOLD)); c.drawCircle(-95, -50, 34, F(INK)); c.drawArc(R(45, -88, 155, 22), 200, 140, False, S(INK, 24))
    p = skia.Path(); p.moveTo(-105, 95); p.quadTo(20, 185, 125, 62); c.drawPath(p, S(INK, 24))


def pizza(c, g, k):
    with at(c, rot=9):
        p = path([(-215, -160), (215, -160), (0, 310)]); c.drawPath(p, F(GOLD)); c.drawPath(p, S(GOLD, 26)); rr(c, -262, -250, 524, 108, 54, F(k))
        for x, y, r in ((-85, -55, 46), (78, -30, 46), (-8, 110, 42)): c.drawCircle(x, y, r, F(WINE))


def door(c, g, k):
    c.drawPath(path([(-150, 290), (110, 290), (330, 400), (-250, 400)]), F(GOLD, .3)); c.drawRect(R(-150, -290, 150, 290), F(GOLD))
    c.drawPath(path([(-150, -290), (20, -235), (20, 350), (-150, 290)]), F(k)); c.drawCircle(-14, 62, 15, F(g))
    for q in (-1, 1): line(c, q * 290, 290, q * 150, 290, S(k, 12))
    c.drawPath(path([(-150, 290), (-150, -290), (150, -290), (150, 290)], False), S(k, 18))


def one_line(c, g, k):
    rr(c, -290, -190, 580, 330, 90, F(k)); c.drawPath(path([(110, 100), (235, 100), (262, 262)]), F(k)); line(c, -165, -25, 165, -25, S(GOLD, 40))


def coffee(c, g, k):
    """a small paper cup: the order she told you once"""
    with at(c, 0, 40, 1.05):
        c.drawPath(path([(-150, -170), (150, -170), (115, 260), (-115, 260)]), F(k)); c.drawPath(path([(-140, -60), (140, -60), (128, 110), (-128, 110)]), F(GOLD))
        rr(c, -180, -236, 360, 78, 30, F(k)); rr(c, -120, -270, 240, 50, 20, F(k)); c.drawCircle(70, -256, 12, F(g))
        for q in (-1, 1):
            p = skia.Path(); x0 = q * 52; p.moveTo(x0, -300); p.cubicTo(x0 - 50, -350, x0 + 50, -400, x0, -450); c.drawPath(p, S(GOLD, 22))


def snail(c, g, k):
    """a snail: say it slower"""
    with at(c, 0, 60):
        p = skia.Path(); p.moveTo(-290, 200); p.lineTo(210, 200); p.cubicTo(270, 200, 300, 150, 290, 60); p.lineTo(250, -70); p.cubicTo(240, -110, 200, -110, 196, -70); p.lineTo(200, 60); p.cubicTo(200, 110, 160, 130, 120, 130); p.lineTo(-250, 130); p.cubicTo(-290, 130, -310, 200, -290, 200); p.close(); c.drawPath(p, F(k))
        for x0, y0 in ((218, -150), (262, -120)): line(c, x0 - 4, y0 + 60, x0, y0, S(k, 14)); c.drawCircle(x0, y0, 18, F(k))
        c.drawCircle(-20, -40, 190, F(GOLD)); p = skia.Path(); p.moveTo(-20, -40)
        for i in range(60): a = i * .22; r = 6 + i * 2.7; p.lineTo(-20 + r * math.cos(a), -40 + r * math.sin(a))
        c.drawPath(p, S(L.mix(GOLD, "#000000", .35), 16))


def two_pins(c, g, k):
    """two map pins and the dotted way between them: plan two stops"""
    def pin_(x, y, s, col):
        with at(c, x, y, s):
            p = skia.Path(); p.moveTo(0, 0); p.cubicTo(-40, -70, -80, -100, -80, -150); p.cubicTo(-80, -200, -44, -230, 0, -230); p.cubicTo(44, -230, 80, -200, 80, -150); p.cubicTo(80, -100, 40, -70, 0, 0); p.close(); c.drawPath(p, F(col)); c.drawCircle(0, -150, 32, F(g))
    for i in range(9): q = i / 8; c.drawCircle(-170 + 340 * q, 230 - 330 * q - 110 * math.sin(math.pi * q), 14, F(k))
    pin_(-170, 280, 1.15, k); pin_(170, -60, 1.15, GOLD)


def megaphone(c, g, k):
    """a megaphone and its sound getting bigger: agree and exaggerate"""
    with at(c, -40, 20, 1, -10):
        c.drawPath(path([(-150, -70), (130, -230), (130, 230), (-150, 70)]), F(GOLD)); c.drawOval(R(95, -232, 165, 232), F(L.mix(GOLD, "#000000", .35)))
        rr(c, -250, -80, 110, 160, 26, F(k)); rr(c, -215, 50, 58, 150, 18, F(k))
        for i, r in enumerate((90, 150, 210)):
            c.drawArc(R(150 + r - 80 - r, -r, 150 + r + r - 80, r), -40, 80, False, S(k if i % 2 else GOLD, 22))


def hand(c, g, k):
    """an open hand, offered: offer your hand"""
    with at(c, 0, 40, 1, -14):
        for i, (x, h) in enumerate(((-120, 250), (-42, 300), (38, 290), (114, 230))): rr(c, x - 34, -h, 68, h + 60, 34, F(GOLD))
        rr(c, -160, -40, 310, 300, 110, F(GOLD))
        with at(c, 150, 80, 1, 40): rr(c, -34, -200, 68, 240, 34, F(GOLD))
        for x in (-42, 38, 114): line(c, x - 40, -60, x - 40, 40, S(L.mix(GOLD, "#000000", .3), 8))
        rr(c, -150, 250, 290, 90, 30, F(k))


def scissors(c, g, k):
    """a pair of scissors, open: cut the haha"""
    with at(c, 20, 0, 1.3, -35):
        for q in (-1, 1):
            with at(c, 0, 0, 1, q * 13): c.drawPath(path([(0, -14 * q), (330, -6 * q), (330, 6 * q), (0, 30 * q)]), F(GOLD))
        for q in (-1, 1): c.drawOval(R(-250, -60 + q * 80, -60, 60 + q * 80), S(k, 34))
        line(c, -70, -30, -10, -8, S(k, 30)); line(c, -70, 30, -10, 8, S(k, 30)); c.drawCircle(0, 0, 20, F(k))


OBJECTS = {25: (photo, "detail"), 26: (spool, "thread"), 27: (rosette, "compliment"), 28: (wet_floor, "slip"), 29: (wink, "wink"),
           30: (pizza, "opinion"), 31: (door, "join"), 32: (one_line, "one"),
           33: (coffee, "small"), 34: (snail, "slower"), 35: (two_pins, "two"), 36: (megaphone, "exaggerate"), 37: (hand, "offer"), 38: (scissors, "haha")}               # law: (drawing, the word in colour)


def rows(ws, z, maxw):
    """the title on as few lines as fit, as even as possible (never one short word alone)"""
    width = lambda q: sum(tw(w, z) + z * .26 for w in q) - z * .26
    if width(ws) <= maxw: return [ws]
    two = [r for r in ([ws[:i], ws[i:]] for i in range(1, len(ws))) if max(map(width, r)) <= maxw]
    if two: return min(two, key=lambda r: max(map(width, r)))
    three = [r for r in ([ws[:i], ws[i:j], ws[j:]] for i in range(1, len(ws)) for j in range(i + 1, len(ws))) if max(map(width, r)) <= maxw]
    return min(three, key=lambda r: max(map(width, r))) if three else None


def make_cover(meta):
    """RGB array, or None when this law has no drawing yet"""
    law, title = law_and_title(meta)
    if law not in OBJECTS: return None
    draw, key = OBJECTS[law]; g, ink, hot = GROUNDS[law % 3]; ws = title.replace("*", "").split()
    s = skia.Surface(CW, CH); c = s.getCanvas(); c.clear(L.col(g))
    with at(c, 540, 760): draw(c, g, ink)
    text(c, f"LAW {law}", 540, 1230, 38, hot, track=8)
    z = next(z for z in (108, 96, 84, 72) if rows(ws, z, 900)); y = 1360
    for r in rows(ws, z, 900):
        x = 540 - (sum(tw(w, z) + z * .26 for w in r) - z * .26) / 2
        for w in r: text(c, w, x, y, z, hot if w.strip(".,!?").lower() == key else ink, align="l"); x += tw(w, z) + z * .26
        y += z * 1.08
    return L.rgb(s)


def swap(media, posts):
    """new covers for approved films that are not posted yet; returns how many changed"""
    from PIL import Image
    status = {p["content_id"]: p.get("status") for p in posts}; n = 0
    for f in sorted((ROOT / "films").glob("TDL-F*/meta.json")):
        meta = json.loads(f.read_text()); fid = meta["id"]; out = media / "films" / fid; qc_f = out / "qc.json"
        if meta.get("status") != "approved" or status.get(fid, "approved") != "approved" or not qc_f.exists(): continue
        img = make_cover(meta)
        if img is None: continue
        b = io.BytesIO(); Image.fromarray(img).save(b, "JPEG", quality=94, subsampling=0); sha = hashlib.sha256(b.getvalue()).hexdigest(); qc = json.loads(qc_f.read_text())
        if qc.get("cover_sha") == sha: continue
        (out / f"{fid}_cover.jpg").write_bytes(b.getvalue()); qc["cover_sha"] = sha; qc_f.write_text(json.dumps(qc, indent=2) + "\n")
        n += 1; print(f"{fid}: minimal cover")
    return n


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--media-dir"); ap.add_argument("--preview"); ap.add_argument("ids", nargs="*"); a = ap.parse_args()
    if a.preview:
        from PIL import Image
        Path(a.preview).mkdir(parents=True, exist_ok=True)
        for f in sorted((ROOT / "films").glob("TDL-F*/meta.json")):
            meta = json.loads(f.read_text()); img = make_cover(meta) if not a.ids or meta["id"] in a.ids else None
            if img is not None: Image.fromarray(img).save(Path(a.preview) / f"{meta['id']}.png")
        return
    n = swap(Path(a.media_dir), json.loads((ROOT / "posts.json").read_text())["posts"]); print(f"SUMMARY covers={n}")


if __name__ == "__main__":
    main()
