"""The version of a film that Instagram's own music goes on: the same picture, voice and foley, without our music bed.

    python films/engine/nobed.py --media-dir _media            every approved, queued-or-waiting DUSK film that lacks one

Two songs must never play at once, so Instagram music is only ever attached to this version. The original MP4, with its
licensed bed, stays untouched and is what gets posted whenever Instagram music isn't available.

The picture is copied bit for bit. The voice is synthesised again with the approved text and must land on the approved
render's word timings (timing.json). The foley keeps the exact level it has in the approved mix: audio.py is run as it is
and its music is subtracted before the voice goes on. Output: <ID>_nobed.mp4 and nobed.json (hashes and checks).
A film that can't be converted is reported and simply keeps its normal version. Versions of posted films are removed.
"""
import argparse, hashlib, json, os, runpy, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np

ENGINE = Path(__file__).resolve().parent
ROOT = ENGINE.parents[1]
SR = 48000
MAX_DRIFT = 0.03                 # seconds a word may move against the approved render


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_wav(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def foley_only(scope):
    """audio.py mixes x = music * gain + foley, then scales the peak to 0.7. Same scale, foley alone."""
    full = scope["mus"] * scope["g"][:, None] + scope["sfx"][:, None]
    foley = np.repeat(scope["sfx"][:, None], 2, axis=1)
    return foley / (np.max(np.abs(full)) + 1e-9) * 0.7


def drift(a, b):
    """largest difference between two timing files; infinite when the words differ"""
    wa = [w for ln in a["lines"] for w in ln["words"]]; wb = [w for ln in b["lines"] for w in ln["words"]]
    if [w["word"] for w in wa] != [w["word"] for w in wb]: return float("inf")
    return max((max(abs(x["start"] - y["start"]), abs(x["end"] - y["end"])) for x, y in zip(wa, wb)), default=0.0)


def video_md5(path):
    return subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v", "-c", "copy", "-f", "md5", "-"], capture_output=True, text=True, check=True).stdout


def make(film_dir, out):
    import render as R, voice_timed as VT
    film_dir, out = Path(film_dir).resolve(), Path(out).resolve()
    meta = json.loads((film_dir / "meta.json").read_text()); fid = meta["id"]
    src = out / f"{fid}.mp4"; dst = out / f"{fid}_nobed.mp4"
    with tempfile.TemporaryDirectory() as tmp_:
        tmp = Path(tmp_)
        approved = json.loads((out / "timing.json").read_text())
        fresh = VT.synth(meta, tmp); moved = drift(approved, fresh)
        if moved > MAX_DRIFT: raise RuntimeError(f"voice moved {moved:.3f} s against the approved render")
        os.environ["FILM_TIMING"] = str(out / "timing.json"); os.environ["FILM_RAW_WAV"] = str(tmp / "with_bed.wav")
        cwd = os.getcwd(); os.chdir(film_dir); sys.path.insert(0, str(film_dir))
        for name in ("film", "audio"): sys.modules.pop(name, None)      # every film has its own film.py
        try: scope = runpy.run_path("audio.py")
        finally: os.chdir(cwd); sys.path.remove(str(film_dir))
        write_wav(tmp / "foley.wav", foley_only(scope))
        VT.mix(tmp / "foley.wav", tmp / "voice.wav", approved, tmp / "raw.wav")
        f = "loudnorm=I=-15:TP=-3:LRA=11"
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp / "raw.wav"), "-af", f + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True)
        j = R.loudnorm_json(r.stderr)
        f += (f":measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}"
              f":offset={j['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-i", str(tmp / "raw.wav"), "-map", "0:v:0", "-map", "1:a:0", "-af", f,
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(tmp / "out.mp4")], check=True)
        d0, d1 = (float(R.probe(p)["format"]["duration"]) for p in (src, tmp / "out.mp4")); li, tp = R.loudness(tmp / "out.mp4")
        checks = {"same picture": video_md5(src) == video_md5(tmp / "out.mp4"), "same length": abs(d0 - d1) < 0.1,
                  "loudness -16.5..-13.5 LUFS": -16.5 <= li <= -13.5, "true peak <= -1 dBTP": tp <= -1.0}
        dst.write_bytes((tmp / "out.mp4").read_bytes())
    res = {"id": fid, "of_mp4_sha": sha(src), "mp4_sha": sha(dst), "duration": d1, "lufs": li, "true_peak": tp, "voice_drift": round(moved, 4),
           "checks": checks, "pass": all(checks.values())}
    (out / "nobed.json").write_text(json.dumps(res, indent=2) + "\n")
    return res


def wanted(media, posts):
    """approved dusk films that are still to be posted and whose version is missing or belongs to an older render"""
    status = {p["content_id"]: p.get("status") for p in posts}; todo, old = [], []
    for meta_f in sorted((ROOT / "films").glob("TDL-F*/meta.json")):
        meta = json.loads(meta_f.read_text()); fid = meta["id"]; out = media / "films" / fid; qc_f = out / "qc.json"
        if status.get(fid) in ("published", "blocked", "missed"):
            old += [p for p in (out / f"{fid}_nobed.mp4", out / "nobed.json") if p.exists()]; continue
        if meta.get("style") != "dusk" or meta.get("status") != "approved" or not qc_f.exists(): continue
        qc = json.loads(qc_f.read_text())
        if not qc.get("pass") or meta.get("approved_src_sha") != qc["src_sha"]: continue
        have = json.loads((out / "nobed.json").read_text()) if (out / "nobed.json").exists() else {}
        if have.get("of_mp4_sha") == qc["mp4_sha"]: continue                  # done, or already tried and failed its checks
        todo.append((ROOT / "films" / fid, out))
    return todo, old


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--media-dir", required=True); ap.add_argument("--only"); a = ap.parse_args()
    sys.path.insert(0, str(ENGINE)); media = Path(a.media_dir)
    todo, old = wanted(media, json.loads((ROOT / "posts.json").read_text())["posts"])
    for p in old: p.unlink(); print(f"removed {p.name} (already posted)")
    changed = bool(old)
    for film_dir, out in todo:
        if a.only and film_dir.name not in a.only.split(","): continue
        try:
            r = make(film_dir, out); changed = True
            print(f"{r['id']}: {'ready' if r['pass'] else 'FAILED CHECKS'} {r['lufs']} LUFS, peak {r['true_peak']}, voice drift {r['voice_drift']} s")
        except Exception as error:
            print(f"::warning::{film_dir.name}: no version without the music bed ({type(error).__name__}: {str(error)[:200]}); it posts with its own music")
    print(f"changed={int(changed)}")
    if changed and os.environ.get("GITHUB_ENV"):
        with open(os.environ["GITHUB_ENV"], "a") as f: f.write("changed=1\n")


if __name__ == "__main__":
    main()

