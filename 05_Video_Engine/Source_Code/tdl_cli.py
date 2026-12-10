#!/usr/bin/env python3
"""The Dating Lens production CLI.

  python tdl_cli.py doctor                    check every production dependency
  python tdl_cli.py validate [ID|all]         validate content records against the schema
  python tdl_cli.py auditions                 generate the 15 Kokoro narrator auditions + page
  python tdl_cli.py narrate ID [--voice V --speed S]
  python tdl_cli.py render ID                 render MP4 + SRT + cover (uses narration if present)
  python tdl_cli.py qc ID                     run quality control on the rendered MP4
  python tdl_cli.py make ID [--voice V]       narrate (if Kokoro available) -> render -> qc -> YouTube package
  python tdl_cli.py youtube ID [--date D]     (re)build the YouTube Shorts hand-off folder for one video
  python tdl_cli.py batch [IDs...|--status approved] [--force]
                                          resumable batch; skips finished, up-to-date videos
  python tdl_cli.py pause | resume            global pause switch for scheduled jobs
"""
import argparse
import datetime as dt
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tdl.common import ROOT, load_brand, load_schema, script_path, video_dir  # noqa: E402

PAUSE = ROOT / "10_Automation" / "PAUSED"
LOGS = ROOT / "10_Automation" / "Logs"


def log(msg):
    LOGS.mkdir(parents=True, exist_ok=True)
    line = f"{dt.datetime.now().isoformat(timespec='seconds')} {msg}"
    print(line, flush=True)
    with open(LOGS / "production.log", "a") as f:
        f.write(line + "\n")


OUTRO = "Follow for more."


def load(vid):
    """Loads a script; every Reel's narration ends with the spoken outro "Follow for more." (founder, 2026-12-09)."""
    rec = json.loads(script_path(vid).read_text())
    last = rec["beats"][-1]
    if "follow for more" not in last["say"].lower():
        last["say"] = last["say"].rstrip() + " " + OUTRO
    return rec


def all_ids():
    return sorted(p.stem for p in (ROOT / "03_Content" / "Scripts").glob("TDL-*.json"))


def cmd_doctor(_):
    ok = True

    def row(name, good, detail=""):
        nonlocal ok
        ok &= bool(good) or name.startswith("(optional)")
        print(f"  {'OK ' if good else '-- '} {name:34s} {detail}")
    print(f"The Dating Lens doctor — {platform.platform()} / Python {platform.python_version()}")
    for tool in ("ffmpeg", "ffprobe", "git"):
        p = shutil.which(tool)
        v = subprocess.run([tool, "-version"], capture_output=True, text=True).stdout.split("\n")[0][:60] if p and tool != "git" else (subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip() if p else "")
        row(tool, p, v)
    for mod in ("numpy", "PIL", "scipy", "jsonschema"):
        row(f"python: {mod}", importlib.util.find_spec(mod) is not None)
    row("(optional) python: kokoro", importlib.util.find_spec("kokoro") is not None, "needed for narration")
    row("(optional) espeak-ng", shutil.which("espeak-ng"), "Kokoro fallback phonemiser")
    try:
        from tdl.render import Fonts
        f = Fonts(load_brand())
        row("brand fonts", True, ", ".join(Path(p).name for p in f.paths.values()))
    except Exception as e:
        row("brand fonts", False, str(e))
    try:
        load_schema(); load_brand()
        row("configuration", True)
    except Exception as e:
        row("configuration", False, str(e))
    du = shutil.disk_usage(ROOT)
    row("free disk > 20 GB", du.free > 20e9, f"{du.free / 1e9:.0f} GB free")
    row("not paused", not PAUSE.exists(), "PAUSED flag present" if PAUSE.exists() else "")
    print("READY" if ok else "NOT READY — see rows marked --")
    return 0 if ok else 1


def cmd_validate(a):
    import jsonschema
    schema = load_schema()
    ids = all_ids() if a.id in (None, "all") else [a.id]
    bad = 0
    for vid in ids:
        try:
            jsonschema.validate(load(vid), schema)
            print(f"  OK  {vid}")
        except jsonschema.ValidationError as e:
            bad += 1
            print(f"  BAD {vid}: {e.message}")
    return 1 if bad else 0


def cmd_auditions(_):
    from tdl import auditions
    rows = auditions.run(log)
    log(f"auditions done: {sum(1 for r in rows if r.get('file'))}/{len(rows)} -> 04_Audio/Voice_Samples/auditions.html")


def cmd_narrate(a):
    from tdl.narrate import narrate
    narrate(load(a.id), a.voice, a.speed, log)


def cmd_render(a):
    from tdl.render import render
    rec = load(a.id)
    log(f"render {a.id} v{rec['version']}")
    mp4, meta = render(rec, log=log)
    log(f"rendered {mp4.name} {meta['duration']}s in {meta['renderSeconds']}s (timing: {meta['timingSource']})")
    return mp4, meta


def cmd_qc(a):
    from tdl.qc import check
    rec = load(a.id)
    vdir = video_dir(a.id)
    meta = json.loads((vdir / "render_meta.json").read_text())
    rep = check(rec, vdir / f"{a.id}.mp4", meta)
    log(f"qc {a.id}: {rep['status']}")
    for r in rep["checks"]:
        if not r["pass"]:
            log(f"    {r['severity']}: {r['check']} — {r['detail']}")
    return rep


def cmd_youtube(a):
    from tdl.youtube import package
    package(load(a.id), getattr(a, "date", None), log)


def cmd_make(a):
    rec = load(a.id)
    if importlib.util.find_spec("kokoro") and (a.voice or rec.get("voiceId") or load_brand()["narrator"]["voiceId"]):
        cmd_narrate(a)
    else:
        log(f"{a.id}: Kokoro or approved voice unavailable — rendering a music-only timing preview")
    cmd_render(a)
    rep = cmd_qc(a)
    if rep["status"] != "FAIL":
        cmd_youtube(a)
    return rep


def cmd_batch(a):
    if PAUSE.exists():
        log("batch refused: production is PAUSED (python tdl_cli.py resume)")
        return 2
    ids = a.ids or [i for i in all_ids() if a.status is None or load(i)["approvalStatus"] == a.status]
    t0 = time.time()
    summary = []
    for vid in ids:
        if PAUSE.exists():
            log("pause detected mid-batch; stopping after current item")
            break
        vdir = video_dir(vid)
        meta_p = vdir / "render_meta.json"
        qc_p = vdir / "qc_report.json"
        rec = load(vid)
        if not a.force and meta_p.exists() and qc_p.exists():
            meta = json.loads(meta_p.read_text())
            if meta["version"] == rec["version"] and json.loads(qc_p.read_text())["status"] != "FAIL":
                log(f"{vid}: up to date, skipping")
                summary.append((vid, "skipped"))
                continue
        for attempt in (1, 2):
            try:
                a.id = vid
                rep = cmd_make(a)
                summary.append((vid, rep["status"]))
                break
            except Exception as e:
                log(f"{vid}: attempt {attempt} failed: {e}")
                if attempt == 2:
                    fail = ROOT / "06_Production" / "Failed" / f"{vid}.json"
                    fail.write_text(json.dumps({"id": vid, "error": str(e), "trace": traceback.format_exc(), "at": dt.datetime.now().isoformat()}, indent=2))
                    summary.append((vid, "FAILED"))
    log(f"batch finished in {time.time() - t0:.0f}s: " + ", ".join(f"{v}={s}" for v, s in summary))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor")
    p = sub.add_parser("validate"); p.add_argument("id", nargs="?")
    sub.add_parser("auditions")
    for name in ("narrate", "render", "qc", "make"):
        p = sub.add_parser(name); p.add_argument("id"); p.add_argument("--voice"); p.add_argument("--speed", type=float)
    p = sub.add_parser("youtube"); p.add_argument("id"); p.add_argument("--date")
    p = sub.add_parser("batch"); p.add_argument("ids", nargs="*"); p.add_argument("--status"); p.add_argument("--force", action="store_true")
    p.add_argument("--voice"); p.add_argument("--speed", type=float)
    sub.add_parser("pause"); sub.add_parser("resume")
    a = ap.parse_args()
    if a.cmd == "pause":
        PAUSE.write_text(dt.datetime.now().isoformat()); log("PAUSED"); return
    if a.cmd == "resume":
        PAUSE.unlink(missing_ok=True); log("RESUMED"); return
    rc = {"doctor": cmd_doctor, "validate": cmd_validate, "auditions": cmd_auditions, "narrate": cmd_narrate,
          "render": cmd_render, "qc": cmd_qc, "make": cmd_make, "youtube": cmd_youtube, "batch": cmd_batch}[a.cmd](a)
    sys.exit(rc if isinstance(rc, int) else 0)


if __name__ == "__main__":
    main()
