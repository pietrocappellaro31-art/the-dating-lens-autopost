# LENS format sample: "I wouldn't chase her."
A sample for the founder (2026-12-30), in the format of two example videos: 16:9 flat cartoon, graphite world, one glowing
narrator, word-by-word captions, labels, counters, a running meter, 13 scenes in 41 s. Not queued and not part of the pipeline:
films.yml only reads films/TDL-F*. The standard in CLAUDE.md is unchanged until he approves this one.
- `script.json` -> `films/engine/voice_onnx.py` -> `voice.wav` + `timing.json`; `film.py` (scenes), `audio.py` (original music, foley), `build.sh OUT`.
- Voice model: kokoro-v1.0.onnx with `/encoder/Clip_output_0` added to its outputs (exact word times).
To adopt it: 16:9 in render.py's checks, sheet and cover; a no-music version for Instagram songs; the standard in CLAUDE.md.
- Version 2: lip sync from the voice, foreground layer, key-word camera punches, original slowed 808 bed. `build.sh` writes `film.mp4`
  and `film_nobed.mp4` (voice and foley only) for an Instagram song; `meta.json` asks for `music_style: dark_slowed`.
