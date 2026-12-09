"""YouTube Shorts hand-off package: video + thumbnails + title/description/tags, ready for manual upload.

Output: 07_Distribution/YouTube/<YYYY-MM-DD>/<ID>/ plus an index.html for that day.
"""
import datetime as dt
import html
import json
import re
import shutil

from PIL import Image, ImageDraw, ImageFilter

from .common import ROOT, hex_rgb, load_brand, video_dir
from .render import Fonts

TITLE_MAX = 100          # YouTube title limit
DESC_MAX = 5000          # YouTube description limit


def _plain(show):
    return re.sub(r"\s+", " ", show.replace("*", "").replace("|", " ")).strip()


def make_title(rec):
    base = rec["title"]
    t = f"{base} #Shorts"
    return t if len(t) <= TITLE_MAX else base[:TITLE_MAX - 8].rstrip() + "… #Shorts"


def make_description(rec, brand):
    takeaway = next((b for b in rec["beats"] if b.get("role") == "takeaway"), rec["beats"][-1])
    lines = [
        rec["caption"].split("\n\nSources")[0].strip(),
        "",
        f"Takeaway: {_plain(takeaway['show'])}",
        "",
        f"Series: {rec['series']}" + (f" · Nº {rec['seriesNumber']:02d}" if rec.get("seriesNumber") else ""),
        "",
        "Sources:",
    ]
    for s in rec["sources"]:
        lines.append(f"• {s['citation']}" + (f" https://doi.org/{s['doi']}" if s.get("doi") else ""))
    lines += [
        "",
        "The Dating Lens explains the psychology of attraction, communication and compatibility. "
        "Educational content, not therapy or individual advice.",
        f"Instagram: {brand.get('instagramHandle', '')}",
        "",
        " ".join(rec["hashtags"][:3] + ["#Shorts"]),
    ]
    return "\n".join(lines)[:DESC_MAX]


def make_tags(rec):
    base = [h.lstrip("#") for h in rec["hashtags"]]
    extra = ["dating psychology", "relationship advice", "the dating lens", rec["series"].lower()]
    out, total = [], 0
    for t in base + extra:
        if t not in out and total + len(t) < 450:   # YouTube caps tags at ~500 chars
            out.append(t)
            total += len(t) + 1
    return out


def _thumb(rec, brand, fonts, size, out):
    W, H = size
    c = brand["colors"]
    im = Image.new("RGB", (W, H), hex_rgb(c["background"]))
    # warm halo
    halo = Image.new("L", (W, H), 0)
    hd = ImageDraw.Draw(halo)
    r = int(min(W, H) * 0.55)
    cx, cy = int(W * (0.79 if W > H else 0.5)), int(H * (0.52 if W > H else 0.68))
    hd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=70)
    halo = halo.filter(ImageFilter.GaussianBlur(r // 2))
    im = Image.composite(Image.new("RGB", (W, H), hex_rgb(c["gold"])), im, halo.point(lambda v: v // 3))
    d = ImageDraw.Draw(im)
    gold, white = hex_rgb(c["gold"]), hex_rgb(c["text"])
    # rings
    rr = int(min(W, H) * (0.17 if W > H else 0.16))
    for dx in (-0.36 * rr, 0.36 * rr):
        d.ellipse([cx + dx - rr, cy - rr, cx + dx + rr, cy + rr], outline=gold if dx > 0 else white, width=max(4, rr // 28))
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=hex_rgb(c["goldGlow"]))
    # headline = hook, emphasis word(s) in serif gold
    hook = rec["beats"][0]["show"]
    toks = []
    for m in re.finditer(r"\*([^*]+)\*|(\S+)", hook.replace("|", " ")):
        for w in (m.group(1) or m.group(2)).split():
            toks.append((w, bool(m.group(1))))
    maxw = int(W * (0.52 if W > H else 0.84))
    x0, y = int(W * 0.06), int(H * (0.2 if W > H else 0.14))
    size_px = int(H * (0.105 if W > H else 0.062))
    while True:
        fb, fe = fonts.get("bold", size_px), fonts.get("serif", int(size_px * 1.12))
        lines, cur, cw = [], [], 0
        sp = fb.getlength(" ")
        for w, em in toks:
            ww = (fe if em else fb).getlength(w)
            if cur and cw + ww > maxw:
                lines.append(cur)
                cur, cw = [], 0
            cur.append((w, em, ww))
            cw += ww + sp
        lines.append(cur)
        if len(lines) <= 4 or size_px < 30:
            break
        size_px = int(size_px * 0.9)
    lh = int(size_px * 1.15)
    for ln in lines:
        x = x0
        for w, em, ww in ln:
            d.text((x, y + lh), w, font=fe if em else fb, fill=gold if em else white, anchor="ls")
            x += ww + sp
        y += lh
    # series label
    lab = rec["series"].upper()
    f = fonts.get("semi", max(18, int(H * 0.028 if W > H else H * 0.016)))
    d.text((x0, int(H * (0.1 if W > H else 0.09))), lab, font=f, fill=gold)
    im.save(out, quality=92)


def package(rec, publish_date=None, log=print):
    brand = load_brand()
    vdir = video_dir(rec["id"])
    mp4 = vdir / f"{rec['id']}.mp4"
    if not mp4.exists():
        raise FileNotFoundError(f"{mp4} not rendered yet")
    day = publish_date or dt.date.today().isoformat()
    out = ROOT / "07_Distribution" / "YouTube" / day / rec["id"]
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(mp4, out / f"{rec['id']}_short.mp4")
    srt = vdir / f"{rec['id']}.srt"
    if srt.exists():
        shutil.copy2(srt, out / f"{rec['id']}_captions_en.srt")
    fonts = Fonts(brand)
    _thumb(rec, brand, fonts, (1080, 1920), out / f"{rec['id']}_thumb_vertical.jpg")
    _thumb(rec, brand, fonts, (1280, 720), out / f"{rec['id']}_thumb_1280x720.jpg")
    meta = {"id": rec["id"], "title": make_title(rec), "description": make_description(rec, brand), "tags": make_tags(rec),
            "category": "Education", "madeForKids": False,
            "alteredOrSyntheticContent": "Narration is AI-generated (Kokoro TTS). Tick YouTube's altered/synthetic content box if your upload flow asks.",
            "suggestedPublish": day}
    (out / "youtube.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    (out / "UPLOAD_ME.txt").write_text(
        f"TITLE\n{meta['title']}\n\nDESCRIPTION\n{meta['description']}\n\nTAGS\n{', '.join(meta['tags'])}\n\n"
        f"SETTINGS\nAudience: Not made for kids · Category: Education · Captions: upload {rec['id']}_captions_en.srt\n")
    build_index(out.parent)
    log(f"youtube package {rec['id']} -> {out.relative_to(ROOT)}")
    return out


def build_index(day_dir):
    cards = []
    for p in sorted(day_dir.glob("TDL-*/youtube.json")):
        m = json.loads(p.read_text())
        i = m["id"]
        cards.append(f"""<section class="c">
<video src="{i}/{i}_short.mp4" controls playsinline preload="metadata" poster="{i}/{i}_thumb_vertical.jpg"></video>
<div class="b"><h2>{html.escape(m['title'])}</h2>
<p class="row"><a href="{i}/{i}_short.mp4" download>Video</a> · <a href="{i}/{i}_thumb_vertical.jpg" download>Thumbnail (vertical)</a> · <a href="{i}/{i}_thumb_1280x720.jpg" download>Thumbnail (16:9)</a> · <a href="{i}/{i}_captions_en.srt" download>Captions</a></p>
<label>Title</label><textarea rows="2">{html.escape(m['title'])}</textarea><button onclick="cp(this)">Copy title</button>
<label>Description</label><textarea rows="9">{html.escape(m['description'])}</textarea><button onclick="cp(this)">Copy description</button>
<label>Tags</label><textarea rows="2">{html.escape(', '.join(m['tags']))}</textarea><button onclick="cp(this)">Copy tags</button>
</div></section>""")
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>YouTube Shorts {day_dir.name}</title><style>
body{{background:#080808;color:#f4f1ea;font:16px/1.5 Inter,-apple-system,Helvetica,sans-serif;margin:0;padding:32px max(4vw,16px)}}
h1{{font-weight:600}} h1 span{{color:#E0AE5E}} .c{{display:grid;grid-template-columns:260px minmax(0,1fr);gap:24px;border-top:1px solid #262320;padding:24px 0}}
video{{width:260px;border-radius:12px;background:#000}} h2{{margin:0 0 6px;font-size:20px}} a{{color:#F2CD86}} .row{{color:#a0a0a0;font-size:14px}}
label{{display:block;color:#a0a0a0;font-size:13px;margin-top:10px}} textarea{{width:100%;background:#100f0d;color:#f4f1ea;border:1px solid #262320;border-radius:8px;padding:8px;font:14px/1.45 Inter,sans-serif}}
button{{margin-top:6px;min-height:40px;padding:0 14px;border-radius:20px;border:1px solid #E0AE5E;background:none;color:#F2CD86;cursor:pointer}}
@media(max-width:640px){{.c{{grid-template-columns:1fr}} video{{width:100%}}}}
</style></head><body><h1>YouTube Shorts · <span>{day_dir.name}</span></h1>
<p class="row">Upload in YouTube Studio or the YouTube app → Create → Short. Audience: not made for kids. Category: Education.</p>
{''.join(cards)}
<script>function cp(b){{const t=b.previousElementSibling;t.select();navigator.clipboard.writeText(t.value).then(()=>{{b.textContent='Copied';setTimeout(()=>b.textContent=b.textContent.replace('Copied','Copied ✓'),10)}}).catch(()=>{{document.execCommand('copy')}})}}</script>
</body></html>"""
    (day_dir / "index.html").write_text(page)
