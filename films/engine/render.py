"""Renders one premium film (The Usual engine) and checks it.

    python films/engine/render.py films/TDL-F001 --out _out/TDL-F001

A film folder holds film.py (DUR, frame(t) -> HxWx3 uint8 RGB), audio.py (writes a 48 kHz stereo WAV to $FILM_RAW_WAV)
and meta.json. Output: <ID>.mp4, <ID>_cover.jpg, <ID>_sheet.jpg (16 frames for review) and qc.json.
The source hash covers every .py in the film folder and in the engine, so an approval in meta.json is tied to exact code.
"""
import argparse, hashlib, json, multiprocessing as mp, os, re, subprocess, sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
FILM = None
TEMP = ("raw.wav", "mix.wav", "music.wav", "voice.wav", "raw_nobed.wav", "mix_nobed.wav")      # sound never stays on the public branch


DUSK_FILES = ["dusk.py", "voice_timed.py", "cover_dusk.py"]          # the "Look, a bird." v7 standard (founder 2026-12-25)


LENS_FILES = ["lens.py", "voice_lens.py", "lens_audio.py", "cover_lens.py"]   # the 16:9 cartoon standard (founder 2026-12-30)


def is_dusk(meta): return meta.get("style") == "dusk"


def is_lens(meta): return meta.get("style") == "lens"


def size(meta): return (1920, 1080) if is_lens(meta) else (1080, 1920)


def src_sha(film_dir):
    h = hashlib.sha256()
    meta0 = json.loads((Path(film_dir) / "meta.json").read_text())
    extra = [ENGINE / f for f in DUSK_FILES] if is_dusk(meta0) else [ENGINE / f for f in LENS_FILES] if is_lens(meta0) else []   # older films keep their hashes (and approvals)
    for p in sorted(list(Path(film_dir).glob("*.py")) + [ENGINE / "art.py", ENGINE / "enc.py", ENGINE / "cover.py", ENGINE / "voice.py"] + extra):   # the code that shapes pixels and sound
        h.update(p.name.encode()); h.update(p.read_bytes())
    meta = json.loads((Path(film_dir) / "meta.json").read_text())        # what is spoken, and what the cover shows, is approved too
    keys = ["voice", "voice_speed", "voiceover", "cover_t", "cover_focus", "cover_title", "title", "law"]
    if is_dusk(meta0): keys += ["style", "cover_line", "cover_tone"]
    if is_lens(meta0): keys += ["style", "cover_line"]
    for k in keys:
        if k in meta: h.update(k.encode()); h.update(json.dumps(meta[k], sort_keys=True).encode())
    return h.hexdigest()


def _init(film_dir):
    global FILM
    sys.path[:0] = [str(film_dir), str(ENGINE)]
    import film as F
    FILM = F


def _frame(i):
    return FILM.frame(i / 30)


def encode_wide(path, frames, audio, wh):
    """the lens standard's own encoder call (enc.py is part of every older film's hash and stays as it is)"""
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % wh, "-r", "30", "-i", "-", "-i", audio,
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                          "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for fr in frames: p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError("ffmpeg could not encode the film")


def level(raw, out):
    """two-pass loudness normalisation: -15 LUFS integrated, true peak headroom so AAC stays under -1 dBTP"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-15:TP=-3:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    j = loudnorm_json(r.stderr)
    f = (f"loudnorm=I=-15:TP=-3:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
         f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", f, "-ar", "48000", str(out)], check=True)


def song_version(out, fid, dur):
    """the same film without our bed, for an Instagram song (lens films write that mix themselves; dusk films use nobed.py)"""
    src, dst = out / f"{fid}.mp4", out / f"{fid}_nobed.mp4"; level(out / "raw_nobed.wav", out / "mix_nobed.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-i", str(out / "mix_nobed.wav"), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(dst)], check=True)
    d1 = float(probe(dst)["format"]["duration"]); li, tp = loudness(dst); sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    checks = {"same length": abs(dur - d1) < 0.1, "loudness -16.5..-13.5 LUFS": -16.5 <= li <= -13.5, "true peak <= -1 dBTP": tp <= -1.0}
    (out / "nobed.json").write_text(json.dumps({"id": fid, "of_mp4_sha": sha(src), "mp4_sha": sha(dst), "duration": d1, "lufs": li, "true_peak": tp,
                                                "checks": checks, "pass": all(checks.values())}, indent=2) + "\n")


def probe(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels,color_space",
                        "-show_entries", "format=duration", "-of", "json", str(mp4)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def loudnorm_json(stderr):
    """the loudnorm summary is the last {...} block that names input_i; ffmpeg may print more lines after it"""
    blocks = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr)
    if not blocks:
        raise RuntimeError("no loudnorm summary in ffmpeg output:\n" + stderr[-1500:])
    return json.loads(blocks[-1])


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    j = loudnorm_json(r.stderr)
    return float(j["input_i"]), float(j["input_tp"])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("film_dir"); ap.add_argument("--out"); ap.add_argument("--sha-only", action="store_true"); a = ap.parse_args()
    film_dir = Path(a.film_dir).resolve()
    if a.sha_only:
        print(src_sha(film_dir)); return 0
    out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    meta = json.loads((film_dir / "meta.json").read_text()); fid = meta["id"]
    env = dict(os.environ, FILM_RAW_WAV=str(out / "raw.wav"), PYTHONPATH=os.pathsep.join([str(film_dir), str(ENGINE)]))
    voice_lines = None; timing = None
    if is_dusk(meta):                                  # voice first: its word timings drive the picture and the sound
        sys.path.insert(0, str(ENGINE)); import voice_timed as VT
        timing = VT.synth(meta, out)
        os.environ["FILM_TIMING"] = env["FILM_TIMING"] = str(out / "timing.json")
    lens_ = is_lens(meta)
    if lens_:                                          # voice first here too; its audio.py mixes the voice in itself
        sys.path.insert(0, str(ENGINE)); import voice_lens as VT
        timing = VT.synth(meta, out)
        for k, p in (("FILM_TIMING", "timing.json"), ("FILM_VOICE", "voice.wav")): os.environ[k] = env[k] = str(out / p)
    subprocess.run([sys.executable, "audio.py"], cwd=film_dir, env=env, check=True)
    if lens_: pass
    elif timing is not None:
        (out / "raw.wav").rename(out / "music.wav")
        VT.mix(out / "music.wav", out / "voice.wav", timing, out / "raw.wav")
        (out / "music.wav").unlink(missing_ok=True); (out / "voice.wav").unlink(missing_ok=True)
    elif meta.get("voiceover"):                          # narration over the film's own music (Kokoro, founder 2026-12-23)
        sys.path.insert(0, str(ENGINE)); import voice as V

        dur_ = float(re.search(r"^DUR\s*=\s*([0-9.]+)", (film_dir / "film.py").read_text(), re.M).group(1))
        (out / "raw.wav").rename(out / "music.wav")
        voice_lines = V.mix(out / "music.wav", meta, dur_, out / "raw.wav")
        (out / "music.wav").unlink(missing_ok=True)
        (out / "voice.json").write_text(json.dumps(voice_lines, indent=2) + "\n")
    level(out / "raw.wav", out / "mix.wav")

    _init(film_dir)
    n = int(round(FILM.DUR * 30)); mp4 = out / f"{fid}.mp4"
    sys.path.insert(0, str(ENGINE)); from enc import encode
    with mp.Pool(os.cpu_count() or 2, initializer=_init, initargs=(film_dir,)) as pool:
        it = pool.imap(_frame, range(n), chunksize=4)
        if lens_: encode_wide(str(mp4), it, str(out / "mix.wav"), size(meta))
        else: encode(str(mp4), lambda i: next(it), n, audio=str(out / "mix.wav"))

    from PIL import Image
    if is_dusk(meta): from cover_dusk import make_cover    # v7-look series cover
    elif lens_: from cover_lens import make_cover          # drawn upright for the grid
    else: from cover import make_cover                 # the fixed series cover template (grid-safe 3:4 composition)
    Image.fromarray(make_cover(FILM, meta)).save(out / f"{fid}_cover.jpg", quality=92)
    many = 28 if lens_ else 16; cols, tw, th = (4, 480, 270) if lens_ else (8, 270, 480)
    ts = meta.get("check_times") or [round(FILM.DUR * k / (many - 1), 3) for k in range(many)]
    sheet = Image.new("RGB", (tw * cols, th * ((len(ts) + cols - 1) // cols)))
    for k, tt in enumerate(ts):
        fr = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(min(tt, (n - 3) / 30)), "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={tw}:{th}",
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        sheet.paste(Image.frombytes("RGB", (tw, th), fr), ((k % cols) * tw, (k // cols) * th))
    sheet.save(out / f"{fid}_sheet.jpg", quality=88)

    pr = probe(mp4); v = next(s for s in pr["streams"] if s["codec_type"] == "video"); au = [s for s in pr["streams"] if s["codec_type"] == "audio"]
    dur = float(pr["format"]["duration"]); li, tp = loudness(mp4)
    checks = {
        "%dx%d" % size(meta): (v["width"], v["height"]) == size(meta), "30 fps": v["r_frame_rate"] == "30/1",
        "H.264 yuv420p": v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p", "Rec.709": v.get("color_space") == "bt709",
        "AAC 48 kHz stereo": bool(au) and au[0]["codec_name"] == "aac" and au[0]["sample_rate"] == "48000" and au[0]["channels"] == 2,
        "duration 6-60 s": 6 <= dur <= 60, "loudness -16..-14 LUFS": -16.0 <= li <= -14.0, "true peak <= -1 dBTP": tp <= -1.0,
    }
    if voice_lines is not None:
        import voice as V; checks.update(V.check(voice_lines, meta, dur))
    if timing is not None:
        checks.update(VT.check(timing, dur)); voice_lines = timing["lines"]
    qc = {"id": fid, "src_sha": src_sha(film_dir), "duration": dur, "lufs": li, "true_peak": tp, "checks": checks,
          "pass": all(checks.values()), "voice": voice_lines, "mp4_sha": hashlib.sha256(mp4.read_bytes()).hexdigest(),
          "cover_sha": hashlib.sha256((out / f"{fid}_cover.jpg").read_bytes()).hexdigest()}
    (out / "qc.json").write_text(json.dumps(qc, indent=2) + "\n")
    if lens_: song_version(out, fid, dur)
    for p in TEMP:
        (out / p).unlink(missing_ok=True)
    print(json.dumps(qc, indent=2))
    return 0 if qc["pass"] else 1


if __name__ == "__main__":
    try:
        rc = main()
    finally:
        ap_ = argparse.ArgumentParser(); ap_.add_argument("film_dir"); ap_.add_argument("--out"); ap_.add_argument("--sha-only", action="store_true")
        o = ap_.parse_args().out
        for name in TEMP:
            if o:
                Path(o, name).unlink(missing_ok=True)
    sys.exit(rc)
