"""Automated quality control. Writes a JSON + Markdown report per video."""
import difflib
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

from .common import ROOT, load_brand, load_schema


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def loudness(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    summ = err[err.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summ).group(1))
    return i, tp


def long_silences(path, min_len=1.2):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", f"silencedetect=n=-45dB:d={min_len}",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", err)]


def safe_zone_violations(path, brand, samples=12, until=None):
    """Counts bright pixels outside the safe zone in sampled frames (excludes background glow).
    `until`: ignore frames from this time on (the full-screen Follow outro is meant to fill the frame)."""
    sz = brand["safeZone"]
    W, H = brand["video"]["width"], brand["video"]["height"]
    dur = float(probe(path)["format"]["duration"])
    if until:
        dur = min(dur, until)
    bad = 0
    for k in range(samples):
        t = dur * (k + 0.5) / samples
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1", "-f", "rawvideo",
                              "-pix_fmt", "gray", "-"], capture_output=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(H, W)
        mask = np.ones_like(a, bool)
        mask[sz["top"] - 30:H - sz["bottom"], sz["left"] - 10:W - sz["right"] + 10] = False
        bad += int((a[mask] > 90).sum())
    return bad


def check(record, mp4, meta):
    brand = load_brand()
    res = []

    def add(name, ok, detail="", severity="error"):
        res.append({"check": name, "pass": bool(ok), "detail": detail, "severity": severity if not ok else "ok"})

    # --- metadata
    import jsonschema
    try:
        jsonschema.validate(record, load_schema())
        add("schema", True)
    except jsonschema.ValidationError as e:
        add("schema", False, e.message)
    add("sources verified", all(s.get("verified") for s in record["sources"]) and record["sources"],
        f"{sum(bool(s.get('verified')) for s in record['sources'])}/{len(record['sources'])} verified")
    add("caption present", len(record["caption"]) > 40)
    add("no production notes in narration", not any(re.search(r"[\[\]{}<>]|\bTODO\b|\bSFX\b", b["say"]) for b in record["beats"]))
    # duplicate scripts
    mine = " ".join(b["say"] for b in record["beats"])
    worst = ("", 0.0)
    for p in (ROOT / "03_Content" / "Scripts").glob("TDL-*.json"):
        other = json.loads(p.read_text())
        if other["id"] == record["id"]:
            continue
        r = difflib.SequenceMatcher(None, mine, " ".join(b["say"] for b in other["beats"])).ratio()
        if r > worst[1]:
            worst = (other["id"], r)
    add("not a duplicate script", worst[1] < 0.6, f"most similar: {worst[0]} ({worst[1]:.2f})")
    banned = re.compile(r"\b(narcissis\w*|psychopath\w*|always works|guaranteed|make her|make him)\b", re.I)
    hits = [m.group(0) for b in record["beats"] for m in banned.finditer(b["say"])]
    add("editorial red-flag words", not hits, ", ".join(hits) or "none", severity="review")

    # --- technical
    p = probe(mp4)
    vs = next(s for s in p["streams"] if s["codec_type"] == "video")
    aus = [s for s in p["streams"] if s["codec_type"] == "audio"]
    add("resolution 1080x1920", (vs["width"], vs["height"]) == (1080, 1920), f"{vs['width']}x{vs['height']}")
    add("30 fps", vs["r_frame_rate"] == "30/1", vs["r_frame_rate"])
    add("H.264 yuv420p", vs["codec_name"] == "h264" and vs["pix_fmt"] == "yuv420p", f"{vs['codec_name']} {vs['pix_fmt']}")
    add("AAC audio present", bool(aus) and aus[0]["codec_name"] == "aac", aus[0]["codec_name"] if aus else "none")
    d = float(p["format"]["duration"])
    mbps = mp4.stat().st_size * 8 / d / 1e6
    add("bitrate <= 15 Mb/s (upload-friendly)", mbps <= 15, f"{mbps:.1f} Mb/s, {mp4.stat().st_size / 1e6:.0f} MB")
    lo, hi = (15, 90)
    add("duration in range", lo <= d <= hi, f"{d:.1f}s (target {record['targetDurationSeconds']}s)")
    add("duration near target", abs(d - record["targetDurationSeconds"]) <= 12, f"{d:.1f}s vs {record['targetDurationSeconds']}s", severity="review")
    i, tp = loudness(mp4)
    tgt = meta["audioTargetLUFS"]
    add("integrated loudness", abs(i - tgt) <= 1.0, f"{i:.1f} LUFS (target {tgt})")
    add("true peak <= -0.5 dBFS", tp <= -0.5, f"{tp:.1f} dBFS")
    add("narration present", meta["narration"], "music-only timing preview" if not meta["narration"] else "kokoro", severity="blocker")
    if meta["narration"]:
        sil = long_silences(mp4)
        add("no long silences", not sil, f"{len(sil)} gaps > 1.2s")
    tlp = mp4.parent / "timeline.json"
    outro_t = (json.loads(tlp.read_text()).get("outro") or {}).get("start") if tlp.exists() else None
    v = safe_zone_violations(mp4, brand, until=outro_t)
    add("safe-zone compliance", v < 500, f"{v} bright px outside safe zone across 12 frames")
    add("caption file (SRT)", (mp4.parent / f"{record['id']}.srt").exists())
    add("cover image", (mp4.parent / f"{record['id']}_cover.jpg").exists())

    status = "PASS"
    if any(not r["pass"] and r["severity"] == "error" for r in res):
        status = "FAIL"
    elif any(not r["pass"] for r in res):
        status = "NEEDS REVIEW"
    report = {"id": record["id"], "status": status, "checks": res, "measured": {"lufs": i, "truePeak": tp, "duration": d}}
    out = mp4.parent / "qc_report.json"
    out.write_text(json.dumps(report, indent=2))
    md = [f"# QC — {record['id']} {record['title']}", "", f"**Status: {status}**", "", "| Check | Result | Detail |", "|---|---|---|"]
    md += [f"| {r['check']} | {'✅' if r['pass'] else ('⛔' if r['severity'] in ('error', 'blocker') else '⚠️')} | {r['detail']} |" for r in res]
    md += ["", "Not automated yet (manual in review): spelling of on-screen text, mobile legibility, factual framing."]
    (mp4.parent / "qc_report.md").write_text("\n".join(md))
    return report
