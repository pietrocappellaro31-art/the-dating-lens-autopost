"""Generates the 12 narrator auditions (4 shortlisted voices x 3 speeds) and a local comparison page."""
import html
import json
import subprocess
import time

from .common import ROOT
from .narrate import SR, _pipeline, synth, trim, write_wav

SCRIPT = ("Attraction and compatibility are not the same thing. You can feel an immediate connection with someone and "
          "still discover that your values, communication styles, or expectations are fundamentally different. Instead "
          "of asking only whether someone likes you, ask whether the connection brings out a healthier, more authentic "
          "version of yourself. Chemistry may begin a relationship, but mutual respect, communication, and shared "
          "intentions help determine whether it can grow.")
VOICES = [("am_michael", "American"), ("am_fenrir", "American"), ("bm_george", "British"), ("bm_fable", "British")]
SPEEDS = [0.90, 1.00, 1.10]


def run(log=print):
    out = ROOT / "04_Audio" / "Voice_Samples"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    pipes = {}
    for vid, accent in VOICES:
        lang = vid[0]
        if lang not in pipes:
            pipes[lang] = _pipeline(vid)
        for sp in SPEEDS:
            name = f"{vid}_speed{sp:.2f}"
            raw = out / f"{name}_raw.wav"
            fin = out / f"{name}.wav"
            t0 = time.time()
            try:
                a, _ = synth(pipes[lang], SCRIPT, vid, sp)
            except Exception as e:  # voice missing in this Kokoro version
                log(f"  {name}: FAILED ({e})")
                rows.append({"file": None, "voice": vid, "accent": accent, "speed": sp, "error": str(e)})
                continue
            a, _ = trim(a)
            write_wav(raw, a)
            # identical processing for every sample: high-pass, loudness -16 LUFS, -1 dBTP
            subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw), "-af",
                            "highpass=f=70,loudnorm=I=-16:TP=-1:LRA=7", "-ar", "48000", str(fin)], check=True)
            raw.unlink()
            secs = time.time() - t0
            dur = len(a) / SR
            rows.append({"file": fin.name, "voice": vid, "accent": accent, "speed": sp, "duration": round(dur, 2),
                         "wpm": round(len(SCRIPT.split()) / dur * 60), "genSeconds": round(secs, 2)})
            log(f"  {name}: {dur:.1f}s audio in {secs:.1f}s")
    (out / "auditions.json").write_text(json.dumps(rows, indent=2))
    build_page(rows, out)
    return rows


def build_page(rows, out):
    cards = []
    for r in rows:
        if not r.get("file"):
            cards.append(f"<div class='card err'><b>{r['voice']}</b> @ {r['speed']:.2f}<br>Not available: {html.escape(r['error'])}</div>")
            continue
        cards.append(f"""<div class='card' data-voice='{r['voice']}'>
  <div class='top'><b>{r['voice']}</b><span>{r['accent']}</span></div>
  <div class='meta'>speed {r['speed']:.2f} · {r['duration']}s · ~{r['wpm']} wpm</div>
  <audio controls preload='none' src='{r['file']}'></audio>
  <label><input type='radio' name='pick' value='{r['voice']}|{r['speed']}'> My pick</label>
</div>""")
    page = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><title>The Dating Lens — Narrator auditions</title>
<style>
body{{background:#080808;color:#fff;font-family:Inter,-apple-system,Helvetica,sans-serif;margin:0;padding:40px}}
h1{{font-weight:600;letter-spacing:.02em}} h1 span{{color:#E0AE5E}}
p{{color:#A0A0A0;max-width:760px;line-height:1.5}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;margin-top:24px}}
.card{{border:1px solid #2a2a2a;border-radius:14px;padding:18px;background:#0f0f0f}}
.card.sel{{border-color:#E0AE5E;box-shadow:0 0 0 1px #E0AE5E}}
.top{{display:flex;justify-content:space-between}} .top span{{color:#A0A0A0;font-size:13px}}
.meta{{color:#A0A0A0;font-size:13px;margin:6px 0 12px}} audio{{width:100%}}
label{{display:block;margin-top:10px;color:#E0AE5E;font-size:14px;cursor:pointer}}
#out{{margin-top:28px;padding:16px;border:1px dashed #E0AE5E;border-radius:12px;color:#F2CD86}}
.err{{color:#E45A5E}}
</style></head><body>
<h1>The Dating <span>Lens</span> — narrator auditions</h1>
<p>Same script, same processing (high-pass 70&nbsp;Hz, −16&nbsp;LUFS, −1&nbsp;dBTP) for every sample. Listen on headphones and on your phone speaker. Pick one, then tell Claude the line shown below.</p>
<div class='grid'>{''.join(cards)}</div>
<div id='out'>No pick yet.</div>
<script>
document.querySelectorAll('input[name=pick]').forEach(r=>r.addEventListener('change',e=>{{
 document.querySelectorAll('.card').forEach(c=>c.classList.remove('sel'));
 e.target.closest('.card').classList.add('sel');
 const [v,s]=e.target.value.split('|');
 document.getElementById('out').textContent='Approved narrator: voiceId='+v+', speed='+s;
}}));
document.querySelectorAll('audio').forEach(a=>a.addEventListener('play',()=>document.querySelectorAll('audio').forEach(b=>{{if(b!==a)b.pause()}})));
</script></body></html>"""
    (out / "auditions.html").write_text(page)
