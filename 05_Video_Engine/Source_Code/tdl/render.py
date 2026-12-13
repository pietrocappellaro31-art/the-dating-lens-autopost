import math
"""Frame renderer: structured record -> 1080x1920 H.264/AAC MP4 + SRT + cover."""
import json
import subprocess
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import audio, timing
from .common import ease_in_out, ease_out, hex_rgb, lerp, load_brand, resolve_font, video_dir
from .scenes import Painter, Stage


class Fonts:
    def __init__(self, brand):
        f = brand["fonts"]
        self.paths = {"bold": resolve_font(f["sansBold"]), "semi": resolve_font(f["sansSemi"]),
                      "regular": resolve_font(f["sansRegular"]), "serif": resolve_font(f["serifItalic"]),
                      "serif_caps": resolve_font(f["serifCaps"])}
        self.cache = {}

    def get(self, kind, size):
        key = (kind, int(size))
        if key not in self.cache:
            self.cache[key] = ImageFont.truetype(self.paths[kind], int(size))
        return self.cache[key]


def make_background(brand, W, H, st):
    bg = np.zeros((H, W, 3), np.float32)
    bg[:] = hex_rgb(brand["colors"]["background"])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # faint warm light behind the stage, echoing the halo in the logo
    gx, gy = st.x0 + st.cx, st.y0 + st.cy
    d = np.sqrt(((xx - gx) / 620) ** 2 + ((yy - gy) / 760) ** 2)
    glow = np.clip(1 - d, 0, 1) ** 2
    bg += glow[..., None] * np.array([26, 18, 8], np.float32)
    # vignette
    v = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    bg *= np.clip(1.08 - 0.35 * v, 0.6, 1)[..., None]
    return bg


def grain_frames(W, H, n=1, amp=3.0, seed=3):
    # static grain: per-frame random noise is incompressible (~80 Mb/s); a fixed texture costs almost nothing
    rng = np.random.default_rng(seed)
    return [rng.normal(0, amp, (H, W, 1)).astype(np.float32) for _ in range(n)]


def layout_beat(beat, fonts, brand, accent, boost=1.0):
    """Pre-render each on-screen token to a sprite and place it."""
    sz = brand["safeZone"]
    W = brand["video"]["width"]
    x0, maxw = sz["left"], W - sz["left"] - sz["right"]
    toks = beat["tokens"]

    def wrap(scale, base, emsz):
        fb, fe = fonts.get("bold", base * scale), fonts.get("serif", emsz * scale)
        space = fb.getlength(" ") * 0.95
        line, x, prev_src = 0, 0.0, toks[0]["line"]
        for i, t in enumerate(toks):
            w = (fe if t["em"] else fb).getlength(t["text"])
            if i and (t["line"] != prev_src or x + w > maxw):
                line += 1
                x = 0.0
            prev_src = t["line"]
            t["wline"] = line
            x += w + space
        return line + 1, fb, fe, space

    scale = 1.0
    scale = boost                       # hook phrases are set bigger: type hierarchy (ref 3)
    for base, emsz in ((108, 124), (98, 112), (90, 104)):
        n, fb, fe, space = wrap(scale, base, emsz)
        if n <= {108: 2, 98: 3, 90: 4}[base]:
            break
    while n > 4 and scale > 0.6:
        scale *= 0.93
        n, fb, fe, space = wrap(scale, base, emsz)
    col_txt = hex_rgb(brand["colors"]["text"])
    col_em = hex_rgb(accent)
    y = 370
    line_h = (base * scale) * 1.14
    x = x0
    cur_line = 0
    placed = []
    for t in toks:
        if t["wline"] != cur_line:
            cur_line = t["wline"]
            x = x0
        f = fe if t["em"] else fb
        bb = f.getbbox(t["text"], anchor="ls")
        spr = Image.new("RGBA", (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), (0, 0, 0, 0))
        ImageDraw.Draw(spr).text((-bb[0] + 2, -bb[1] + 2), t["text"], font=f, fill=(*(col_em if t["em"] else col_txt), 255), anchor="ls")
        baseline = y + line_h * (t["wline"] + 0.8)
        placed.append({"spr": spr, "x": int(x + bb[0] - 2), "y": int(baseline + bb[1] - 2), "t": t["t"], "em": t["em"]})
        x += f.getlength(t["text"]) + space
    return placed


def with_alpha(spr, a):
    if a >= 0.999:
        return spr
    s = spr.copy()
    s.putalpha(spr.getchannel("A").point(lambda v: int(v * a)))
    return s


def header_sprite(record, fonts, brand, painter):
    W = brand["video"]["width"]
    sz = brand["safeZone"]
    im = Image.new("RGBA", (W, 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = fonts.get("semi", 26)
    txt = record["series"].upper()
    num = record.get("seriesNumber")
    if num:
        txt += f"   ·   Nº {num:02d}"
    x = sz["left"]
    for ch in txt:
        d.text((x, 40), ch, font=f, fill=(*hex_rgb(brand["colors"]["gold"]), 255), anchor="lm")
        x += f.getlength(ch) + 5
    # small interlocking-rings mark at the right edge of the safe area
    rx = W - sz["right"] - 40
    for dx in (-14, 14):
        d.ellipse([rx + dx - 22, 18, rx + dx + 22, 62], outline=(*hex_rgb(brand["colors"]["gold"]), 255), width=3)
    d.ellipse([rx - 3, 37, rx + 3, 43], fill=(*hex_rgb(brand["colors"]["goldGlow"]), 255))
    d.line([(sz["left"], 74), (W - sz["right"], 74)], fill=(*hex_rgb(brand["colors"]["gold"]), 70), width=1)
    return im


def visual_state(beats, i, t):
    """Return list of (visual, state, alpha, bt) to draw for beat i at time t."""
    b = beats[i]
    vis = b["visual"]
    bt = t - b["start"]
    if i == 0:
        return [(vis, dict(vis), min(1.0, ease_out(t / 0.5)), bt)]
    prev = beats[i - 1]["visual"]
    if vis["type"] == "circles" and prev["type"] == "circles":
        k = ease_in_out(bt / 0.9)
        st = dict(vis)
        st["gap"] = lerp(prev.get("gap", 3), vis.get("gap", 3), k)
        return [(vis, st, 1.0, bt)]
    if vis["type"] == "arrows" and prev["type"] == "arrows":
        # continue the running animation instead of restarting it
        j = i
        while j > 0 and beats[j - 1]["visual"]["type"] == "arrows" and beats[j - 1]["visual"].get("mode") == vis.get("mode"):
            j -= 1
        return [(vis, dict(vis), 1.0, t - beats[j]["start"])]
    k = ease_in_out(bt / 0.45)
    out = []
    if k < 1:
        pb = beats[i - 1]
        out.append((prev, dict(prev), 1 - k, t - pb["start"]))
    out.append((vis, dict(vis), k, bt))
    return out


def smooth01(t):
    return ease_in_out(max(0.0, min(1.0, t)))


def render(record, out_dir=None, preview_scale=1.0, log=print):
    brand = load_brand()
    W, H, FPS = brand["video"]["width"], brand["video"]["height"], brand["video"]["fps"]
    vdir = out_dir or video_dir(record["id"])
    vdir.mkdir(parents=True, exist_ok=True)
    tl = timing.build_timeline(record, brand)
    beats = tl["beats"]
    dur = tl["duration"]
    nframes = int(round(dur * FPS))
    fonts = Fonts(brand)
    painter = Painter(brand, fonts, record["brandPalette"])
    st = Stage(brand)
    from .motion import FollowOutro, LivingBackground, camera, caption_variants, paste_alpha, scaled, tilt, word_state
    living = LivingBackground(brand, painter.accent, W, H)
    outro = tl.get("outro")
    follow = FollowOutro(brand, fonts, W, H) if outro else None
    head = header_sprite(record, fonts, brand, painter)
    segs = tl["segments"]
    layouts = [layout_beat(sg, fonts, brand, painter.accent, boost=1.3 if sg["beat"] is beats[0] else 1.0) for sg in segs]
    for lay in layouts:
        for p in lay:
            p["var"], p["pad"] = caption_variants(p["spr"])
    (vdir / "timeline.json").write_text(json.dumps({"duration": dur, "source": tl["source"],
        "outro": tl.get("outro"), "beats": [{k: b[k] for k in ("start", "end", "say", "show")} for b in beats]}, indent=2))
    n_srt = timing.write_srt(tl, vdir / f"{record['id']}.srt")

    # ---- audio
    narration = vdir / "narration.wav"
    narration = narration if narration.exists() else None
    pad = vdir / "music_pad.wav"
    from .library import make_bed               # v5: Pixabay library track matched to the series mood
    track = make_bed(record, pad, dur)
    if not track:                                 # no library available: original composed bed
        from .music import generate_track
        generate_track(pad, dur + 0.5, record["id"])
    log(f"  music: {track['id'] + ' from ' + str(track['start']) + 's' if track else 'composed bed (no library)'}")
    mix = vdir / "mix.wav"
    from .sfx import build_sfx
    fx = vdir / "sfx.wav"
    build_sfx(fx, tl, segs, dur)
    target = audio.build_mix(narration, pad, mix, brand, dur, sfx=fx)

    # ---- video
    silent = vdir / "_video.mp4"
    v = brand["video"]
    enc = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", v["preset"],
                            "-crf", str(v["crf"]), "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(silent)],
                           stdin=subprocess.PIPE)
    cover_t = beats[0]["end"] + 0.2
    cover_saved = False
    t0 = time.time()
    bi = 0
    si = 0
    for fi in range(nframes):
        t = fi / FPS
        while bi + 1 < len(beats) and t >= beats[bi + 1]["start"]:
            bi += 1
        frame = Image.fromarray(living.frame(t)).convert("RGBA")
        frame.alpha_composite(with_alpha(head, ease_out(t / 0.6)), (0, 210))
        in_outro = outro is not None and t >= outro["start"]
        # graphics, with a slow push-in during each beat and a zoom-through between beats
        for vis, state, a, bt in visual_state(beats, bi, t):
            if a <= 0.01:
                continue
            g = painter.draw(vis, state, t, bt, a, cta=record.get("cta"))
            bdur = max(0.8, beats[bi]["end"] - beats[bi]["start"])
            entering = bt < 0.45 and bi > 0
            if vis is beats[bi]["visual"]:
                k = smooth01(bt / 0.5) if entering else 1.0
                sc = lerp(0.9, 1.0, k) * (1 + 0.045 * smooth01(bt / (bdur + 0.5)))
                g = camera(g, sc, blur=(1 - k) * 10 if entering else 0)
                if entering and vis.get("type") in ("messages", "checklist"):
                    g = tilt(g, 24 * (1 - k))           # cards swing in with depth
            else:                                   # the previous beat's visual flies past the camera
                o = 1 - a
                g = camera(g, 1 + 0.14 * o, blur=o * 12)
            frame.alpha_composite(g, (st.x0, st.y0))
        # text: the spoken phrase now (and the previous one leaving), word by word in sync with the voice
        while si + 1 < len(segs) and t >= segs[si + 1]["start"]:
            si += 1
        for j in (si - 1, si):
            if j < 0 or j >= len(segs):
                continue
            b = segs[j]
            t_out = b["next_start"] - 0.16 if j < len(segs) - 1 or outro else None
            beat_end = j + 1 >= len(segs) or segs[j + 1]["beat"] is not b["beat"]
            lay = layouts[j]
            zt = 0.0
            if beat_end and t_out is not None and t > t_out:      # scene change: the phrase zooms through the lens
                zt = smooth01((t - t_out) / 0.26)
            if zt > 0:
                bx = (min(p["x"] for p in lay) + max(p["x"] + p["spr"].width for p in lay)) / 2
                by = (min(p["y"] for p in lay) + max(p["y"] + p["spr"].height for p in lay)) / 2
                zsc = 1 + 0.7 * zt
                for p in lay:
                    v = scaled(p["var"][0 if zt > 0.35 else 1], zsc)
                    px = bx + (p["x"] - p["pad"] - bx) * zsc
                    py = by + (p["y"] - p["pad"] - by) * zsc
                    paste_alpha(frame, v, px, py, 1 - zt)
                continue
            for p in lay:
                a, dy, blur_i, _ = word_state(t, p["t"], t_out)
                if a <= 0.01:
                    continue
                spr = p["var"][blur_i]
                x, y = p["x"] - p["pad"], p["y"] - p["pad"] + dy
                if p.get("em"):                                     # emphasis words land with a pop
                    pk = (t - p["t"]) / 0.4
                    if 0 < pk < 1:
                        sc = 1 + 0.35 * math.sin(math.pi * min(1, pk)) * (1 - pk)
                        spr = scaled(spr, sc)
                        x -= (spr.width - p["var"][blur_i].width) / 2
                        y -= (spr.height - p["var"][blur_i].height) / 2
                paste_alpha(frame, spr, x, y, a)
        if in_outro:
            follow.draw(frame, t - outro["start"])
        rgb = frame.convert("RGB")
        enc.stdin.write(rgb.tobytes())
        if fi % 300 == 0:
            log(f"  frame {fi}/{nframes}")
    enc.stdin.close()
    enc.wait()
    render_s = time.time() - t0
    final = vdir / f"{record['id']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(silent), "-i", str(mix),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(final)], check=True)
    silent.unlink()
    from .cover import make_cover          # designed grid cover (replaces the old mid-animation frame grab)
    make_cover(record, fonts, vdir / f"{record['id']}_cover.jpg", brand)
    meta = {"id": record["id"], "version": record["version"], "duration": dur, "frames": nframes,
            "timingSource": tl["source"], "narration": bool(narration), "audioTargetLUFS": target,
            "renderSeconds": round(render_s, 1), "music": track["id"] if track else "composed", "srtCues": n_srt, "palette": record["brandPalette"]}
    (vdir / "render_meta.json").write_text(json.dumps(meta, indent=2))
    return final, meta
