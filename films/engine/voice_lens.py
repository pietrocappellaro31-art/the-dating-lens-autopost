"""Voice-first narration for LENS films (the standard since 2026-12-30): the voice is made before any frame and every word's
time drives the captions, cuts, camera, gestures, sound and the narrator's mouth.

meta.json:
    "style": "lens", "voice": "am_michael", "voice_speed": 0.96,
    "voiceover": [{"text": "I wouldn't | *chase* her.", "pause": 0.53}, ...]
        *word* is a gold key word (the camera leans in on it), | starts a new caption page (2-4 words a page),
        pause is the silence after the line.

    timing = synth(meta, out_dir)      writes voice.wav (24 kHz mono) and timing.json with kokoro (on GitHub)
    estimate(meta)                     the same clock guessed from the text, for stills where kokoro isn't installed
"""
import json, re, wave
import numpy as np

KSR = 24000; LEAD = 0.12


def parse(s):
    """[(page, word, key)] of one marked-up line"""
    out, on = [], False
    for page, part in enumerate(s.split("|")):
        for w in part.split():
            if w.startswith("*"): on = True
            out.append((page, w.replace("*", ""), on))
            if "*" in w[1:]: on = False
    return out


def plain(s): return " ".join(w for _, w, _ in parse(s))


def spoken(pipe, text, voice, speed):
    """audio and one (start, end) per written word: tokens without a space between them are one word"""
    chunks, spans, off = [], [], 0.0
    for res in pipe(text, voice=voice, speed=speed):
        a = res.audio; a = a.detach().cpu().numpy() if hasattr(a, "detach") else np.asarray(a); cur = []
        for tok in list(res.tokens or []) + [None]:
            if tok is not None: cur.append(tok)
            if cur and (tok is None or tok.whitespace):
                ts = [x for x in cur if re.search(r"\w", x.text) and getattr(x, "start_ts", None) is not None]
                if any(re.search(r"\w", x.text) for x in cur): spans.append((off + ts[0].start_ts, off + (ts[-1].end_ts or ts[-1].start_ts + .2)) if ts else None)
                cur = []
        chunks.append(a.astype(np.float32).ravel()); off += len(chunks[-1]) / KSR
    return np.concatenate(chunks), spans


def synth(meta, out_dir):
    from kokoro import KPipeline
    voice = meta.get("voice", "am_michael"); speed = float(meta.get("voice_speed", 0.96))
    pipe = KPipeline(lang_code="b" if voice.startswith("b") else "a", repo_id="hexgrad/Kokoro-82M")
    parts, cur, lines = [np.zeros(int(LEAD * KSR), np.float32)], LEAD, []
    for ln in meta["voiceover"]:
        words = parse(ln["text"]); text = plain(ln["text"]); a, spans = spoken(pipe, text, voice, speed)
        if len(spans) != len(words) or None in spans: raise RuntimeError(f"word times don't match the text: {text!r}: {len(spans)} for {len(words)} words")
        hot = np.where(np.abs(a) > 0.006)[0]; s0 = max(0, hot[0] - 700); s1 = min(len(a), hot[-1] + 1800); a = a[s0:s1]; end = cur + len(a) / KSR
        at = lambda x: round(min(end, cur + max(0.0, x - s0 / KSR)), 3)
        lines.append({"text": text, "start": round(cur, 3), "end": round(end, 3),
                      "words": [{"w": w, "word": w, "page": p, "key": k, "start": at(s), "end": at(e)} for (p, w, k), (s, e) in zip(words, spans)]})
        pause = float(ln.get("pause", 0.4)); parts += [a, np.zeros(int(pause * KSR), np.float32)]; cur = end + pause
    v = np.concatenate(parts); v = v / np.abs(v).max() * 0.9
    with wave.open(str(out_dir / "voice.wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(KSR); f.writeframes((v * 32767).astype(np.int16).tobytes())
    tm = {"voice": voice, "speed": speed, "duration": round(cur, 3), "lines": lines}
    (out_dir / "timing.json").write_text(json.dumps(tm, indent=1) + "\n")
    return tm


def estimate(meta):
    cur, lines = LEAD, []
    for ln in meta["voiceover"]:
        t, ws = cur + .05, []
        for p, w, k in parse(ln["text"]):
            d = .11 + .043 * len(re.sub(r"\W", "", w)); ws.append({"w": w, "word": w, "page": p, "key": k, "start": round(t, 3), "end": round(t + d, 3)}); t += d + (.16 if w[-1] in ",.?!" else .035)
        lines.append({"text": plain(ln["text"]), "start": round(cur, 3), "end": round(t, 3), "words": ws}); cur = t + float(ln.get("pause", .4))
    return {"voice": meta.get("voice"), "estimated": True, "duration": round(cur, 3), "lines": lines}


def check(tm, dur):
    words = [w for ln in tm["lines"] for w in ln["words"]]
    return {"voice ends before the film": tm["lines"][-1]["end"] <= dur - 0.4, "word times in order": all(a["start"] <= b["start"] for a, b in zip(words, words[1:]))}
