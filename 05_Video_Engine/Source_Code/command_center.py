#!/usr/bin/env python3
"""The Dating Lens Command Center: local dashboard (Python standard library only).

  cd ~/Documents/"The Dating Lens/05_Video_Engine/Source_Code"
  python command_center.py            # then open http://127.0.0.1:8765

Binds to 127.0.0.1 only, so it is never exposed to the network. All data stays in the workspace files.
"""
import csv
import datetime as dt
import html
import json
import mimetypes
import shutil
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "03_Content" / "Scripts"
DRAFTS = ROOT / "06_Production" / "Drafts"
FAILED = ROOT / "06_Production" / "Failed"
PAUSE = ROOT / "10_Automation" / "PAUSED"
LOG = ROOT / "10_Automation" / "Logs" / "production.log"
CAL = ROOT / "03_Content" / "Content_Calendar" / "calendar_30_days.csv"
POSTS = ROOT / "10_Automation" / "Publishing" / "the-dating-lens-autopost" / "posts.json"
DECISIONS = ROOT / "00_Executive" / "Decision_Log" / "DECISIONS.md"
PORT = 8765
E = html.escape


def records():
    out = []
    for p in sorted(SCRIPTS.glob("TDL-*.json")):
        try:
            r = json.loads(p.read_text())
        except Exception as e:  # keep the dashboard alive on a bad file
            out.append({"id": p.stem, "title": f"(unreadable: {e})", "approvalStatus": "error"})
            continue
        vd = DRAFTS / r["id"]
        qc = {}
        if (vd / "qc_report.json").exists():
            qc = json.loads((vd / "qc_report.json").read_text())
        meta = json.loads((vd / "render_meta.json").read_text()) if (vd / "render_meta.json").exists() else {}
        r["_qc"], r["_meta"], r["_mp4"] = qc, meta, (vd / f"{r['id']}.mp4").exists()
        out.append(r)
    return out


def set_status(vid, status, note=""):
    p = SCRIPTS / f"{vid}.json"
    r = json.loads(p.read_text())
    r["approvalStatus"] = status
    r.setdefault("history", []).append({"version": r.get("version", 1), "date": dt.datetime.now().isoformat(timespec="seconds"),
                                        "note": f"{status} via Command Center" + (f": {note}" if note else "")})
    p.write_text(json.dumps(r, indent=2, ensure_ascii=False))


def page(body, title="Command Center"):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · The Dating Lens</title><style>
:root{{--bg:#080808;--card:#100f0d;--line:#262320;--ink:#f4f1ea;--mut:#a0a0a0;--gold:#E0AE5E;--gl:#F2CD86;--red:#E45A5E;--grn:#55C995;--blu:#789EFF}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Inter,-apple-system,Helvetica,sans-serif}}
header{{display:flex;gap:18px;align-items:center;padding:16px 28px;border-bottom:1px solid var(--line);position:sticky;top:0;background:#080808ee;backdrop-filter:blur(6px);z-index:2}}
header b{{font-weight:600;letter-spacing:.04em}} header b span{{color:var(--gold)}} nav a{{color:var(--mut);margin-right:14px;text-decoration:none}} nav a:hover{{color:var(--gl)}}
main{{padding:24px 28px;max-width:1300px}} h1{{font-weight:600;font-size:26px;margin:0 0 14px}} h2{{font-size:18px;margin:26px 0 10px;color:var(--gl)}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}}.kpi{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px}}
.kpi i{{display:block;font-style:normal;color:var(--mut);font-size:13px}}.kpi b{{font-size:28px;font-weight:600}}
table{{width:100%;border-collapse:collapse}}td,th{{padding:9px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;font-size:14px}}th{{color:var(--mut);font-weight:500}}
a{{color:var(--gl)}} .tag{{display:inline-block;padding:1px 9px;border-radius:12px;font-size:12px;border:1px solid var(--line)}}
.approved{{color:var(--grn);border-color:#2c5a43}}.rejected,.FAIL,.error{{color:var(--red);border-color:#5a2c2e}}.draft,.in_review{{color:var(--gl)}}.PASS{{color:var(--grn)}}.NEEDS{{color:var(--gl)}}
.grid{{display:grid;grid-template-columns:300px minmax(0,1fr);gap:26px}} video{{width:300px;border-radius:14px;background:#000}}
.beat{{border-left:2px solid var(--line);padding:6px 12px;margin:8px 0}} .beat small{{color:var(--mut);text-transform:uppercase;letter-spacing:.08em;font-size:11px}}
button{{font:inherit;min-height:40px;padding:0 16px;border-radius:20px;border:1px solid var(--gold);background:none;color:var(--gl);cursor:pointer;margin:4px 6px 4px 0}}
button.ok{{border-color:var(--grn);color:var(--grn)}} button.no{{border-color:var(--red);color:var(--red)}} input[type=text]{{background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:8px;width:100%}}
pre{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;overflow:auto;max-height:520px;font-size:12px}}
.banner{{padding:10px 14px;border-radius:10px;margin-bottom:14px}} .paused{{background:#3a1d1e;color:#f5b3b5}} .live{{background:#14281f;color:#a8e6c6}}
</style></head><body><header><b>THE DATING <span>LENS</span> · Command Center</b><nav>
<a href="/">Overview</a><a href="/queue">Review queue</a><a href="/calendar">Calendar</a><a href="/publishing">Publishing</a><a href="/logs">Logs</a></nav></header><main>{body}</main></body></html>"""


def overview():
    rs = records()
    c = lambda s: sum(1 for r in rs if r.get("approvalStatus") == s)
    rendered = sum(1 for r in rs if r.get("_mp4"))
    failed = len(list(FAILED.glob("*.json"))) if FAILED.exists() else 0
    posts = json.loads(POSTS.read_text())["posts"] if POSTS.exists() else []
    pub = sum(1 for p in posts if p.get("state") == "published")
    queued = sum(1 for p in posts if p.get("state") == "queued")
    paused = PAUSE.exists()
    du = shutil.disk_usage(ROOT)
    b = [f"<div class='banner {'paused' if paused else 'live'}'>Local production is <b>{'PAUSED' if paused else 'RUNNING'}</b>. "
         f"<form method='post' action='/{'resume' if paused else 'pause'}' style='display:inline'><button>{'Resume' if paused else 'Pause all production'}</button></form></div>",
         "<h1>Overview</h1><div class='kpis'>"]
    for k, v in [("Scripts", len(rs)), ("Drafts", c("draft")), ("In review", c("in_review")), ("Approved", c("approved")),
                 ("Rejected", c("rejected")), ("Rendered", rendered), ("Queued to post", queued), ("Published", pub),
                 ("Failed jobs", failed), ("Disk free", f"{du.free / 1e9:.0f} GB")]:
        b.append(f"<div class='kpi'><i>{k}</i><b>{v}</b></div>")
    b.append("</div><h2>Performance analytics</h2><p style='color:var(--mut)'>Unavailable. No posts published yet. "
             "Real Instagram metrics will appear here once publishing starts (no demo numbers are shown).</p>")
    b.append("<h2>Operating expenses</h2><table><tr><th>Item</th><th>Monthly</th></tr><tr><td>Claude Pro</td><td>$20 + tax</td></tr>"
             "<tr><td>Everything else (Kokoro, FFmpeg, GitHub Actions, Meta API)</td><td>$0</td></tr></table>")
    b.append("<h2>Outstanding founder decisions</h2><ul>")
    for line in (ROOT / "PROJECT_STATE.md").read_text().split("## Founder actions waiting")[1].split("##")[0].strip().splitlines():
        t = line.strip().lstrip("0123456789. ").replace("**", "").replace("`", "")
        if t and not t.startswith("("):
            b.append(f"<li>{E(t)}</li>")
    b.append("</ul>")
    return page("".join(b))


def queue():
    rows = []
    for r in records():
        qc = r.get("_qc", {}).get("status", "—")
        rows.append(f"<tr><td><a href='/v/{E(r['id'])}'>{E(r['id'])}</a></td><td>{E(r.get('title', ''))}</td><td>{E(r.get('series', ''))}</td>"
                    f"<td>{E(str(r.get('scheduledFor', '')))}</td><td>{'🎬' if r.get('_mp4') else '—'}</td>"
                    f"<td><span class='tag {E(qc.split()[0])}'>{E(qc)}</span></td><td><span class='tag {E(r.get('approvalStatus', ''))}'>{E(r.get('approvalStatus', ''))}</span></td></tr>")
    return page("<h1>Review queue</h1><table><tr><th>ID</th><th>Title</th><th>Series</th><th>Slot</th><th>Video</th><th>QC</th><th>Status</th></tr>"
                + "".join(rows) + "</table>", "Review queue")


def video(vid):
    r = json.loads((SCRIPTS / f"{vid}.json").read_text())
    vd = DRAFTS / vid
    qc = json.loads((vd / "qc_report.json").read_text()) if (vd / "qc_report.json").exists() else None
    left = (f"<video src='/media/{vid}/{vid}.mp4' controls playsinline></video>" if (vd / f"{vid}.mp4").exists()
            else "<p style='color:var(--mut)'>Not rendered yet.<br><code>python tdl_cli.py make " + E(vid) + "</code></p>")
    beats = "".join(f"<div class='beat'><small>{E(b.get('role', ''))} · {E(b['visual']['type'])}</small><div>{E(b['say'])}</div>"
                    f"<div style='color:var(--mut)'>on screen: {E(b['show'])}</div></div>" for b in r["beats"])
    src = "".join(f"<li>{E(s['citation'])}{' ✓' if s.get('verified') else ' (unverified)'}</li>" for s in r.get("sources", []))
    qct = ""
    if qc:
        qct = "<h2>Quality control: " + E(qc["status"]) + "</h2><table>" + "".join(
            f"<tr><td>{'✅' if c['pass'] else ('⛔' if c['severity'] in ('error', 'blocker') else '⚠️')}</td><td>{E(c['check'])}</td><td>{E(str(c['detail']))}</td></tr>"
            for c in qc["checks"]) + "</table>"
    form = (f"<form method='post' action='/status/{vid}'><input type='text' name='note' placeholder='Optional note (e.g. change the hook)'>"
            "<div><button class='ok' name='s' value='approved'>Approve</button><button name='s' value='in_review'>Mark in review</button>"
            "<button class='no' name='s' value='rejected'>Reject</button><button name='s' value='draft'>Back to draft</button></div></form>")
    body = (f"<h1>{E(vid)} · {E(r['title'])}</h1><p><span class='tag {E(r['approvalStatus'])}'>{E(r['approvalStatus'])}</span> "
            f"{E(r['series'])} · palette {E(r['brandPalette'])} · target {r['targetDurationSeconds']} s</p>{form}"
            f"<div class='grid'><div>{left}</div><div><h2>Script</h2>{beats}<h2>Caption</h2><pre>{E(r['caption'])}</pre>"
            f"<h2>Sources</h2><ul>{src}</ul>{qct}</div></div>")
    return page(body, vid)


def calendar():
    if not CAL.exists():
        return page("<h1>Calendar</h1><p>No calendar file.</p>")
    rows = list(csv.DictReader(CAL.open()))
    body = ["<h1>30-day calendar</h1><table><tr><th>Day</th><th>Date</th><th>Time ET</th><th>ID</th><th>Title</th><th>Pillar</th><th>Palette</th><th>Experiment</th></tr>"]
    for x in rows:
        body.append(f"<tr><td>{x['day']}</td><td>{x['date']}</td><td>{x['timeET']}</td><td>{E(x['contentId'])}</td><td>{E(x['title'])}</td>"
                    f"<td>{E(x['pillar'])}</td><td>{E(x['palette'])}</td><td>{E(x['experimentGroup'])}</td></tr>")
    return page("".join(body) + "</table>", "Calendar")


def publishing():
    if not POSTS.exists():
        return page("<h1>Publishing</h1><p>Autopost repo not found in 10_Automation/Publishing.</p>")
    posts = json.loads(POSTS.read_text())["posts"]
    rows = "".join(f"<tr><td>{E(p['id'])}</td><td>{E(p['slot_utc'])}</td><td>{E(p.get('state', ''))}</td><td>{E(p.get('media_id', '') or p.get('note', ''))}</td></tr>" for p in posts)
    return page("<h1>Publishing queue (Instagram)</h1><p style='color:var(--mut)'>Mirror of posts.json. GitHub Actions publishes only when PUBLISH_ENABLED=true.</p>"
                f"<table><tr><th>ID</th><th>Slot (UTC)</th><th>State</th><th>Media / note</th></tr>{rows or '<tr><td colspan=4>Queue empty</td></tr>'}</table>", "Publishing")


def logs():
    txt = LOG.read_text()[-20000:] if LOG.exists() else "No log yet."
    fails = "".join(f"<li>{E(p.name)}: {E(json.loads(p.read_text()).get('error', ''))}</li>" for p in FAILED.glob("*.json")) if FAILED.exists() else ""
    return page(f"<h1>Logs</h1><h2>Failed jobs</h2><ul>{fails or '<li>None</li>'}</ul><h2>Production log (latest)</h2><pre>{E(txt)}</pre>", "Logs")


class H(BaseHTTPRequestHandler):
    def send(self, body, ctype="text/html; charset=utf-8", code=200):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, to):
        self.send_response(303)
        self.send_header("Location", to)
        self.end_headers()

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        try:
            if path == "/":
                return self.send(overview())
            if path == "/queue":
                return self.send(queue())
            if path == "/calendar":
                return self.send(calendar())
            if path == "/publishing":
                return self.send(publishing())
            if path == "/logs":
                return self.send(logs())
            if path.startswith("/v/"):
                vid = path[3:]
                if (SCRIPTS / f"{vid}.json").exists() and vid.startswith("TDL-"):
                    return self.send(video(vid))
            if path.startswith("/media/"):
                rel = Path(urllib.parse.unquote(path[7:]))
                f = (DRAFTS / rel).resolve()
                if DRAFTS.resolve() in f.parents and f.is_file():
                    return self.send(f.read_bytes(), mimetypes.guess_type(f.name)[0] or "application/octet-stream")
            self.send(page("<h1>Not found</h1>"), code=404)
        except Exception as e:
            self.send(page(f"<h1>Error</h1><pre>{E(repr(e))}</pre>"), code=500)

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        n = int(self.headers.get("Content-Length", 0))
        form = urllib.parse.parse_qs(self.rfile.read(n).decode())
        if path == "/pause":
            PAUSE.write_text(dt.datetime.now().isoformat())
            return self.redirect("/")
        if path == "/resume":
            PAUSE.unlink(missing_ok=True)
            return self.redirect("/")
        if path.startswith("/status/"):
            vid = path[8:]
            s = form.get("s", [""])[0]
            if s in ("approved", "in_review", "rejected", "draft") and (SCRIPTS / f"{vid}.json").exists():
                set_status(vid, s, form.get("note", [""])[0][:300])
            return self.redirect(f"/v/{vid}")
        self.send(page("<h1>Not found</h1>"), code=404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"The Dating Lens Command Center → http://127.0.0.1:{PORT}  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
