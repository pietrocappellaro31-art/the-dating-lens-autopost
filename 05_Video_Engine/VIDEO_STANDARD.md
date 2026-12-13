# The Dating Lens: video standard (approved by the founder, 2026-12-13)

Every Reel the engine makes must meet this standard. It is enforced in code (engine v8: `tdl/render.py`, `tdl/motion.py`, `tdl/scenes.py`, `tdl/sfx.py`, `tdl/library.py`, `tdl/cover.py`) and checked by `tdl/qc.py`. Don't lower it. Changes need the founder.

## Voice and words
- Narrator: Kokoro **af_heart ("Heart") @ 1.00**, always.
- On-screen text = the spoken words, in phrases of at most 7 words, each word appearing exactly when it is said (Kokoro word timestamps).
- Words marked *in stars* in the script's `show` line are emphasis: gold serif italic, landing with a small pop.
- The hook (first beat) is set about 30% larger: type hierarchy.
- Every Reel ends with the spoken line "Follow for more."

## Motion
- Living background: near-black, with soft gold/accent light fields drifting slowly, plus fine grain.
- Captions: each word rises in from blur to sharp. Between phrases the old phrase lifts and blurs away. At a scene change, the phrase zooms through the camera (scales up, blurs, fades).
- Graphics: each scene enters with a zoom-in from soft focus, then a slow push-in (+4.5%) while it plays. The previous scene flies past the camera with blur. Chat and list scenes swing in with a 3D tilt.
- Chat: incoming messages show a typing indicator (three bouncing dots) before the bubble pops in with overshoot.
- Lists: roll list. Items scroll up one by one; the active row is bright, larger, with a gold arrow and a check; other rows are dimmed and in soft focus.
- Outro ("Follow Masterclass" pattern), timed so the tap lands on the spoken "Follow":
  1. the profile card (@thedatinglens_, name, bio, Follow / Message) pops in with overshoot;
  2. a finger taps Follow (ripple) and it becomes "Following ✓";
  3. the camera pushes in on the button and the avatar jumps onto it;
  4. the button becomes a pill with the handle;
  5. the pill fills the screen in gold: "FOLLOW FOR MORE · @thedatinglens_".

## Sound
- Music: the founder's Pixabay library (encrypted in `04_Audio/encrypted`, key = `MUSIC_KEY` secret). Matched to the series mood, never the same track twice in a row, a fresh section each time, sitting clearly under the voice (−12 dB bed, side-chained). The composed bed is used only if the library is unavailable.
- Sound effects are tied to what's on screen, never one generic sound:
  - opening hit;
  - message ding (incoming);
  - "sent" swoop (outgoing);
  - pen tick (list checks);
  - zip (arrows);
  - swell (circles);
  - ring lock (end card);
  - outro: tap click, followed ding, swoop, whoosh, chime.

## Covers and profile
- Cover: designed gold-frame template with the series and number, plus the hook as the headline. Everything sits inside the 4:5 / 3:4 crops so the profile grid reads as one premium series.
- Series identity: the series name and number on every Reel. Highlight covers per series are in `01_Brand/Instagram_Highlights`.

## Technical
- 1080×1920, 30 fps, H.264, AAC 48 kHz, −14 LUFS, true peak ≤ −1 dBTP.
- Text stays inside the safe zone (top 220, bottom 480, left 90, right 170). Only the full-screen outro is exempt.
- QC must pass: loudness, narration present, no long silences, safe zone, captions file, bitrate.
