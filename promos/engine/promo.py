"""Draws one promo: a carousel (1080x1350 JPEGs) and its story (1080x1920 JPEG), in the LENS look, with no paid tools.

    python promos/engine/promo.py promos/TDL-P001 --out DIR      render + qc.json
    python promos/engine/promo.py promos/TDL-P001 --sha-only     hash of everything that shapes the pictures and caption

A promo is only promo.json. Price, name and link facts come from ops/products.json, so they are never typed twice.
In any text, *word* is gold.
"""
import argparse, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILMS = ROOT / "films" / "engine"
sys.path.insert(0, str(FILMS))
from caption import lint                                             # noqa: E402

W, H, SH, M = 1080, 1350, 1920, 90                                   # carousel 4:5; story 9:16; side margin
STATE = ("status", "history", "approved_src_sha")                    # fields that don't change a pixel or a word
OVERFLOW = []                                                        # text that didn't fit; QC fails on any


def load(d):
    return json.loads((Path(d) / "promo.json").read_text(encoding="utf-8"))


def product(meta):
    return json.loads((ROOT / "ops" / "products.json").read_text(encoding="utf-8"))["products"][meta["product"]]


def src_sha(d):
    h, meta = hashlib.sha256(), load(d)
    p = {k: v for k, v in product(meta).items() if k not in ("on_sale", "url", "bio_link_checked")}
    h.update(json.dumps([{k: v for k, v in meta.items() if k not in STATE}, p], sort_keys=True, ensure_ascii=False).encode())
    for f in (Path(__file__), FILMS / "lens.py", FILMS / "fonts" / "NunitoSans-Black.ttf", FILMS / "fonts" / "NunitoSans-Bold.ttf"):
        h.update(f.read_bytes())
    return h.hexdigest()


# ------------------------------------------------------------------ text
def rows(L, s, size, maxw, kind):
    out = []
    for para in s.split("\n"):
        cur, gold = [], False
        for raw in para.split():
            g = gold or raw.startswith("*"); gold = g and not raw.rstrip(".,?!:;”").endswith("*")
            w = raw.replace("*", "")
            if cur and L.tw(" ".join([x for x, _ in cur] + [w]), size, kind) > maxw:
                out.append(cur); cur = []
            cur.append((w, g))
        out.append(cur)
    return out


def block(L, c, s, y, sizes, color, kind="black", lead=1.12, maxw=W - 2 * M, maxh=600, x=M, align="l", draw=True):
    """Wrapped text whose first line has its top at y. Takes the first size that fits. Returns the y below it."""
    for size in sizes:
        r = rows(L, s, size, maxw, kind)
        fits = len(r) * size * lead <= maxh and all(L.tw(" ".join(w for w, _ in q), size, kind) <= maxw for q in r)
        if fits:
            break
    else:
        OVERFLOW.append(s)
    if draw:
        for i, q in enumerate(r):
            xx = x if align == "l" else x - L.tw(" ".join(w for w, _ in q), size, kind) / 2
            for w, g in q:
                L.text(c, w, xx, y + size * .8 + i * size * lead, size, L.GOLD if g else color, kind, "l")
                xx += L.tw(w + " ", size, kind)
    return y + len(r) * size * lead


# ------------------------------------------------------------------ pictures
def book(L, c, x, y, s=1.0, rot=-5):
    """the book, drawn: dark cloth, two gold ring sets meeting, as on its real cover. (x, y) = centre, 400x560"""
    with L.at(c, x, y, s, rot):
        c.drawCircle(0, 0, 460, L.radial(0, 0, 460, "#C7793A", .22))
        L.rr(c, -186, -266, 400, 560, 14, L.F("#D8CDB8")); L.rr(c, -200, -280, 400, 560, 14, L.F("#17100D")); L.rr(c, -200, -280, 400, 560, 14, L.S(L.GOLD, 4))
        L.line(c, -168, -278, -168, 278, L.S(L.GOLD, 2, .45))
        for cx in (-34, 62):
            for r in range(12, 101, 11): c.drawCircle(cx, -110, r, L.S(L.GOLD, 2.6, .95))
        L.text(c, "The Dating", -138, 92, 56, L.GOLD, align="l"); L.text(c, "Lens", -138, 150, 56, L.GOLD, align="l")
        L.text(c, "The Science of Attraction,", -138, 206, 21, L.GOLD, "bold", "l"); L.text(c, "Connection and Choosing Well", -138, 234, 21, L.GOLD, "bold", "l")


def bubble(L, c, s, y, side, hot=False, weak=False, size=50):
    maxw = 640; r = rows(L, s, size, maxw, "bold"); w = max(L.tw(" ".join(q for q, _ in k), size, "bold") for k in r) + 80; h = len(r) * size * 1.22 + 56
    x = M if side == "l" else W - M - w
    L.rr(c, x, y, w, h, 34, L.F(L.WINE if hot else L.G1)); L.rr(c, x, y, w, h, 34, L.S(L.GOLD if hot else L.G3, 4))
    for i, q in enumerate(r): L.text(c, " ".join(k for k, _ in q), x + 40, y + 28 + size * .88 + i * size * 1.22, size, L.G4 if weak else L.IVORY, "bold", "l")
    if weak: L.cross(c, x - 52, y + h / 2, 24, 9, 0, 11)
    return y + h


def figures(L, c, who, base):
    n = len(who)
    for i, f in enumerate(who):
        f = dict(f); x = f.pop("x", W * (i + 1) / (n + 1)); s = f.pop("s", 1.25); prop = f.pop("prop", None)
        if prop == "phone":
            def hold(c, q, hx, hy):
                if q == 1: L.rr(c, hx - 26, hy - 62, 44, 78, 8, L.F(L.IVORY)); L.rr(c, hx - 26, hy - 62, 44, 78, 8, L.S(L.G3, 5))
            f["hold"] = hold
        elif prop == "lens":
            f["hold"] = lambda c, q, hx, hy: L.lens(c, hx + 42, hy - 72, 46, 135) if q == 1 else None
        elif prop:
            raise ValueError(f"unknown prop {prop}")
        L.fig(c, f.pop("who"), x, base, s, .8, look=tuple(f.pop("look", (0, 0))), **f)


def ground(L, c, h):
    c.clear(L.col(L.BG0)); c.drawRect(L.skia.Rect.MakeWH(W, h), L.radial(W / 2, h * .78, h * .62, L.BG2, .95, 0))


def slide(L, c, meta, s, i, n, prod):
    ground(L, c, H); k = s["kind"]
    L.text(c, "THE DATING LENS", M, 112, 28, L.G4, track=5, align="l"); L.text(c, f"{i + 1}/{n}", W - M, 112, 28, L.G4, align="r")
    if k == "hook":
        block(L, c, s["text"], 190, (124, 112, 100, 90), L.IVORY, lead=1.04, maxh=420); figures(L, c, s["figures"], 1395)
    elif k == "say":
        end = block(L, c, s["text"], 330, (92, 82, 74, 66), L.IVORY, maxh=560)
        if s.get("note"): block(L, c, s["note"], end + 48, (48, 44, 40), L.G5, "bold", 1.34, maxh=1230 - end - 48)
        if s.get("figures"): figures(L, c, s["figures"], 1395)
    elif k == "chat":
        y = block(L, c, s["title"], 210, (64, 58), L.IVORY, maxh=160) + 60
        y = bubble(L, c, s["her"], y, "l") + 34; y = bubble(L, c, s["weak"], y, "r", weak=True) + 34; y = bubble(L, c, s["strong"], y, "r", hot=True) + 64
        block(L, c, s["why"], y, (46, 42, 38), L.G5, "bold", 1.34, maxh=1250 - y)
    elif k == "study":
        L.text(c, "WHAT THE STUDY FOUND", M, 262, 32, L.GOLD, track=3, align="l")
        y = block(L, c, s["found"], 300, (70, 62, 56), L.IVORY, maxh=400) + 70
        L.line(c, M, y, W - M, y, L.S(L.G2, 3)); L.text(c, "WHAT IT DOESN’T SHOW", M, y + 74, 32, L.G5, track=3, align="l")
        block(L, c, s["limit"], y + 108, (48, 44, 40), L.G5, "bold", 1.34, maxh=1130 - y - 108); block(L, c, s["source"], 1170, (32, 29), L.G4, "bold", 1.3, maxh=90)
    elif k == "list":
        y = block(L, c, s["title"], 230, (76, 68, 60), L.IVORY, maxh=260) + 56; gap = (1250 - y) / len(s["items"])
        for j, t in enumerate(s["items"]):
            yy = y + gap * j; L.text(c, str(j + 1), M, yy + 50, 60, L.GOLD, align="l"); block(L, c, t, yy, (48, 44, 40), L.IVORY, "bold", 1.26, maxw=W - 2 * M - 90, maxh=gap - 20, x=M + 90)
    elif k == "offer":
        y = block(L, c, s["text"], 190, (84, 74, 66), L.IVORY, lead=1.06, maxh=280)
        book(L, c, 296, 810, .92); yy = 640
        for t in prod["facts"] + [prod["what"]]: yy = block(L, c, t, yy, (44, 40), L.IVORY, "bold", 1.2, maxw=430, maxh=120, x=560) + 24
        L.text(c, prod["price"], 560, yy + 76, 96, L.GOLD, align="l"); cta(L, c, 1170); block(L, c, prod["refund"], 1284, (32,), L.G5, "bold", maxh=50, x=W / 2, align="c")
    else:
        raise ValueError(f"unknown slide kind {k}")
    if i < n - 1 and k != "hook":
        L.line(c, W - M - 58, 1284, W - M, 1284, L.S(L.GOLD, 6)); L.line(c, W - M - 20, 1264, W - M, 1284, L.S(L.GOLD, 6)); L.line(c, W - M - 20, 1304, W - M, 1284, L.S(L.GOLD, 6))


def cta(L, c, y):
    t = "LINK IN BIO"; w = L.tw(t, 42, track=4) + 120
    L.rr(c, W / 2 - w / 2, y, w, 92, 46, L.F(L.WINE)); L.rr(c, W / 2 - w / 2, y, w, 92, 46, L.S(L.GOLD, 4)); L.text(c, t, W / 2, y + 61, 42, L.IVORY, track=4)


def story(L, c, meta, prod):
    """Instagram covers about 250 px at the top and 340 px at the bottom; nothing that matters goes there."""
    ground(L, c, SH); s = meta["story"]
    L.text(c, "THE DATING LENS", W / 2, 310, 32, L.G4, track=6)
    y = block(L, c, s["text"], 350, (108, 98, 88, 78), L.IVORY, lead=1.05, maxh=350, x=W / 2, align="c")
    if s.get("note"): block(L, c, s["note"], y + 30, (48, 44, 40), L.G5, "bold", 1.3, maxh=825 - y - 30, x=W / 2, align="c")
    book(L, c, W / 2, 1115, .92); L.text(c, f"{prod['what']}  ·  {prod['price']}", W / 2, 1456, 44, L.GOLD); cta(L, c, 1486)


# ------------------------------------------------------------------ render
def finish(L, surface):
    import cv2, numpy as np
    a = L.rgb(surface).astype(np.float32); b = np.clip((a.max(2, keepdims=True) - 150) / 105, 0, 1) * a
    a = a + cv2.GaussianBlur(b, (0, 0), 16) * .16 * (1 - a / 290)     # a faint glow, much lighter than in the films
    return np.clip(a, 0, 255).astype(np.uint8)


def render(d, out):
    import cv2
    import lens as L
    meta, prod, out = load(d), product(load(d)), Path(out); out.mkdir(parents=True, exist_ok=True); OVERFLOW.clear(); pid = meta["id"]
    for old in out.glob(f"{pid}_*.jpg"): old.unlink()
    names, n = [], len(meta["slides"])
    for i, s in enumerate(meta["slides"]):
        f = L.skia.Surface(W, H); slide(L, f.getCanvas(), meta, s, i, n, prod); names.append((f"{pid}_{i + 1}.jpg", f, (W, H)))
    f = L.skia.Surface(W, SH); story(L, f.getCanvas(), meta, prod); names.append((f"{pid}_story.jpg", f, (W, SH)))
    files, checks = {}, {}
    for name, f, size in names:
        cv2.imwrite(str(out / name), finish(L, f)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94]); b = (out / name).read_bytes(); g = cv2.imread(str(out / name))
        files[name] = hashlib.sha256(b).hexdigest(); checks[name] = b[:3] == b"\xff\xd8\xff" and len(b) < 8_000_000 and (g.shape[1], g.shape[0]) == size
    checks["all text fits"] = not OVERFLOW; checks["2-10 slides"] = 2 <= n <= 10; checks["ends on the offer"] = meta["slides"][-1]["kind"] == "offer"
    problems = lint(meta); checks["caption"] = not problems
    qc = {"id": pid, "src_sha": src_sha(d), "pass": all(checks.values()), "checks": checks, "caption_problems": problems, "overflow": list(OVERFLOW),
          "slides": [x for x, _, _ in names[:-1]], "story": names[-1][0], "files": files}
    (out / "qc.json").write_text(json.dumps(qc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return qc


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("promo"); ap.add_argument("--out"); ap.add_argument("--sha-only", action="store_true"); a = ap.parse_args()
    if a.sha_only: print(src_sha(a.promo)); sys.exit(0)
    q = render(a.promo, a.out); print(q["id"], "PASS" if q["pass"] else f"FAIL {[k for k, v in q['checks'].items() if not v]} {q['overflow']} {q['caption_problems']}"); sys.exit(0 if q["pass"] else 1)
