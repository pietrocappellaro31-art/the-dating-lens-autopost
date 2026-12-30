"""Kokoro narration with exact word times, without torch (kokoro-onnx + misaki).

    python films/engine/voice_onnx.py script.json out_dir --model kokoro-with-durations.onnx --voices voices-v1.0.bin

The model is the public kokoro-v1.0.onnx with its predicted phoneme durations (/encoder/Clip_output_0) added as an output.
Writes voice.wav (24 kHz mono) and timing.json: lines -> caption pages -> words (start, end, key).
"""
import argparse, json, re
from pathlib import Path
import numpy as np, onnxruntime as ort, soundfile as sf
from kokoro_onnx.tokenizer import Tokenizer
from misaki import en

SR = 24000; LEAD = 0.12; FR = 600                       # one duration unit is 600 samples

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("out"); ap.add_argument("--model"); ap.add_argument("--voices")
    a = ap.parse_args(); S = json.loads(Path(a.script).read_text()); g2p = en.G2P(trf=False, british=False, fallback=None)
    sess = ort.InferenceSession(a.model); style = np.load(a.voices)[S["voice"]]; tk = Tokenizer()
    parts, cur, lines = [np.zeros(int(LEAD * SR), np.float32)], LEAD, []
    for ln in S["lines"]:
        pages = [[(w.strip("*"),) for w in p.split()] for p in ln["t"].split("|")]
        # key words: everything between asterisks
        flat, key, on = [], [], False
        for pi, p in enumerate(ln["t"].split("|")):
            for w in p.split():
                if w.startswith("*"): on = True
                flat.append((pi, w.replace("*", ""))); key.append(on)
                if w.endswith("*"): on = False
        text = " ".join(w for _, w in flat); _, toks = g2p(text)
        ph, owner, wi = "", [], -1; nxt = True
        for tok in toks:                                 # which written word each phoneme belongs to
            if nxt: wi += 1
            s = (tok.phonemes or ""); ph += s; owner += [wi] * len(s); nxt = bool(tok.whitespace)
            if tok.whitespace: ph += " "; owner.append(-1)
        assert wi + 1 == len(flat), (text, wi + 1, len(flat))
        keep = [(c, o) for c, o in zip(ph, owner) if c in tk.vocab]; ids = [tk.vocab[c] for c, _ in keep]
        au, du = sess.run(None, {"tokens": np.array([[0, *ids, 0]], np.int64), "style": style[len(ids)].astype(np.float32),
                                 "speed": np.array([S["speed"]], np.float32)})
        au = np.asarray(au).ravel(); du = np.asarray(du).ravel(); ed = np.concatenate([[0], np.cumsum(du)]) * (len(au) / du.sum())
        hot = np.where(np.abs(au) > 0.006)[0]; s0 = max(0, hot[0] - 700); s1 = min(len(au), hot[-1] + 1800); au = au[s0:s1]
        words = []
        for k, (pi, w) in enumerate(flat):
            ix = [i + 1 for i, (_, o) in enumerate(keep) if o == k and keep[i][0] not in ",.?!"]
            words.append({"w": w, "page": pi, "key": key[k], "start": round(cur + max(0, ed[ix[0]] - s0) / SR, 3), "end": round(cur + min(len(au), ed[ix[-1] + 1] - s0) / SR, 3)})
        lines.append({"text": text, "start": round(cur, 3), "end": round(cur + len(au) / SR, 3), "words": words})
        parts += [au.astype(np.float32), np.zeros(int(ln["pause"] * SR), np.float32)]; cur += len(au) / SR + ln["pause"]
    v = np.concatenate(parts); Path(a.out).mkdir(parents=True, exist_ok=True)
    sf.write(str(Path(a.out) / "voice.wav"), v / np.abs(v).max() * 0.9, SR)
    (Path(a.out) / "timing.json").write_text(json.dumps({"voice": S["voice"], "end": round(cur, 3), "lines": lines}, indent=1) + "\n")
    for l in lines: print(l["start"], l["end"], l["text"], [w["start"] for w in l["words"]])

if __name__ == "__main__": main()
