"""Original ambient bed (generated here, so no licence issues) and FFmpeg mixing/normalisation."""
import json
import subprocess
import wave

import numpy as np


def generate_pad(path, duration, sr=48000, seed=7):
    """Soft, slowly breathing pad: D - A - E - F# voicing with detuned partials.
    Entirely synthesised from sine waves in this function: original, royalty-free."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(duration * sr)) / sr
    freqs = [73.42, 146.83, 220.0, 329.63, 369.99]
    amps = [0.35, 0.30, 0.22, 0.12, 0.09]
    out = np.zeros_like(t)
    for f, a in zip(freqs, amps):
        for det in (-0.12, 0.0, 0.13):
            ph = rng.uniform(0, 2 * np.pi)
            lfo = 0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(0.03, 0.08) * t + rng.uniform(0, 6.28))
            out += a * lfo * np.sin(2 * np.pi * (f * (1 + det / 100)) * t + ph)
    # gentle one-pole low-pass for warmth
    alpha = np.exp(-2 * np.pi * 1800 / sr)
    y = np.empty_like(out)
    acc = 0.0
    for i in range(0, len(out), 4096):  # vectorised blocks with carried state
        blk = out[i:i + 4096]
        from scipy.signal import lfilter
        blk_y, zf = lfilter([1 - alpha], [1, -alpha], blk, zi=[acc])
        y[i:i + 4096] = blk_y
        acc = zf[0]
    fade = np.ones_like(y)
    n_in, n_out = int(2.5 * sr), int(2.0 * sr)
    fade[:n_in] = np.linspace(0, 1, n_in) ** 2
    fade[-n_out:] = np.linspace(1, 0, n_out) ** 2
    y = y * fade
    y = y / (np.abs(y).max() + 1e-9) * 0.5
    y = y * 0.55 + _melody(t, sr, rng) * fade      # audible on phone speakers, which can't reproduce the low drone
    y = y / (np.abs(y).max() + 1e-9) * 0.6
    stereo = np.stack([y, np.roll(y, int(0.011 * sr))], axis=1)
    data = (stereo * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data.tobytes())


def _melody(t, sr, rng):
    """Slow, soft electric-piano arpeggio in D major pentatonic (original; synthesised here)."""
    notes = [293.66, 369.99, 440.0, 493.88, 587.33, 659.25, 739.99]   # D4 F#4 A4 B4 D5 E5 F#5
    pattern = [0, 2, 4, 2, 1, 3, 5, 3, 0, 2, 4, 6, 5, 3, 2, 1]
    step = 0.48                                                        # ~125 bpm eighths, unhurried
    out = np.zeros_like(t)
    n = int(len(t) / sr / step)
    L = int(2.4 * sr)
    tt = np.arange(L) / sr
    env = (1 - np.exp(-tt * 180)) * np.exp(-tt * 2.6)
    for k in range(n):
        f = notes[pattern[k % len(pattern)]]
        tone = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 4)
                + 0.12 * np.sin(2 * np.pi * 3 * f * tt) * np.exp(-tt * 7))
        vel = 0.7 + 0.3 * rng.random() if k % 4 else 1.0
        i0 = int(k * step * sr)
        seg = tone * env * vel
        out[i0:i0 + L] += seg[:max(0, min(L, len(out) - i0))]
    return out / (np.abs(out).max() + 1e-9)


def loudnorm_filter(src_args, filt_prefix, target, tp):
    """Two-pass EBU R128 loudness normalisation. Returns the second-pass filter string."""
    cmd = ["ffmpeg", "-hide_banner", "-nostats", *src_args, "-filter_complex",
           f"{filt_prefix}loudnorm=I={target}:TP={tp}:LRA=7:print_format=json", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    j = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    return (f"{filt_prefix}loudnorm=I={target}:TP={tp}:LRA=7:measured_I={j['input_i']}:measured_TP={j['input_tp']}"
            f":measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")


def build_mix(narration, pad, out_wav, brand, duration, sfx=None):
    a = brand["audio"]
    sr = a["sampleRate"]
    if narration:
        src = ["-i", str(narration), "-i", str(pad)] + (["-i", str(sfx)] if sfx else [])
        pre = (f"[0:a]aresample={sr},apad,atrim=0:{duration},asplit=2[v][sc];"
               f"[1:a]aresample={sr},volume={a['musicGainDb']}dB,atrim=0:{duration}[m];"
               f"[m][sc]sidechaincompress=threshold=0.06:ratio=2.5:attack=30:release=400[md];")
        if sfx:
            pre += (f"[2:a]aresample={sr},volume={a.get('sfxGainDb', -6)}dB,apad,atrim=0:{duration}[fx];"
                    f"[v][md][fx]amix=inputs=3:normalize=0,")
        else:
            pre += "[v][md]amix=inputs=2:normalize=0,"
        target = a["targetLUFS"]
    else:
        # music-only preview: keep it quiet so nobody mistakes it for a finished mix
        src = ["-i", str(pad)]
        pre = f"[0:a]aresample={sr},atrim=0:{duration},"
        target = -24.0
    filt = loudnorm_filter(src, pre, target, a["truePeak"])
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *src, "-filter_complex", filt + f",aresample={sr}",
           "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)]
    subprocess.run(cmd, check=True)
    return target
