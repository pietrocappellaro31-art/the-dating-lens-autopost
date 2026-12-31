# The Dating Lens — operating page

This repository is the whole of The Dating Lens (@thedatinglens_) automation. Its films, publishing queue, Instagram
token, Actions workflows and analytics live here and nowhere else.

## Scope: this channel only
- Work only in `pietrocappellaro31-art/the-dating-lens-autopost`. Never read from, push to, open issues on, or run
  workflows in any other repository, including the founder's other channels (`ib-autopost`,
  `italian-before-italy-autopost`, `two-tomorrows-*`, `nomadique` and others), even though the same GitHub account can reach them.
- Never copy secrets, tokens, posts, captions, films or settings between channels.
- Each channel has its own repo, its own `IG_ACCESS_TOKEN` secret and its own scheduled task. The Dating Lens's task is
  "TDL film studio" (the older "TDL daily film studio" was turned off on 2026-12-23).

## Standard (founder, 2026-12-30): LENS, the 16:9 cartoon
- Every new Reel is made to the standard of **`films/TDL-F032/`** (Law 31, "I wouldn't chase her"), which the founder approved:
  "make this the standard - music 10% louder than v3". Start each film from it. `"style": "lens"` in meta.json, engine
  `films/engine/lens.py`. The format comes from two example videos he chose ("exactly in this format").
- The look: 16:9 (1920x1080), 30 fps, flat cartoon in a graphite world with light outlines. The narrator is the only figure
  in colour (burgundy, gold rim, `fig(c, "him", ...)`); she is ivory; everybody else is grey. Simple cartoon faces that react.
  Gold is for key words, numbers and labels only.
- The story: first person, one voice, 35-45 seconds, 10-14 short scenes of 2-4 s. "If I wanted X, I wouldn't Y. I'd Z." The
  weak way fails in a funny, physical image; then the strong way, step by step, with the exact text or line to use; then the
  proof; then the law in one sentence; then the end card. Jokes are on the narrator, never on her.
- Every scene has one clear picture that acts out its words (not an illustration beside them), something moving all the time,
  and one or two of: pill label, typed speech bubble, chat, counter, cross, burst. One running meter at the top (`meter()`, e.g.
  HER CURIOSITY) moves only when something earns it. New films need new scenes, props and jokes, not F032's again.
- Cuts vary: `into="whip" | "up" | "zoom" | "lens" | "flash"`; "lens" (our magnifying glass) at least twice a film. The camera
  always moves a little and leans in on each key word.
- Captions: word by word, 2-4 words a page (`|`), grey until spoken, key words gold (`*word*`). Nothing else sits on them
  (y 900-1000) or under the meter (x 630-1290, y 0-100).
- Every time in film.py comes from the voice: `w(line, word)`, `e(line)`. Never a fixed second.
- Research only when a real, verified study fits the law: cite it on screen (author, year) with a plain caveat, and record
  the source in `meta.research`. Never invent a number or a study; counters show story numbers, never fake statistics.
- Films already queued in the older DUSK style (up to Law 30, TDL-F031) post as planned (founder, 2026-12-30). Make no new
  ones. Their engine files (`dusk.py`, `voice_timed.py`, `cover_dusk.py`, `enc.py`, `art.py`, `cover.py`, `voice.py`) must
  not change: they are part of the approved hashes.
- `lens.py`, `voice_lens.py`, `lens_audio.py` and `cover_lens.py` are in every LENS film's hash: changing one re-renders all of them
  and takes queued ones out until they are approved again. Put new props in the film's own film.py.
- A missed slot is better than a weak video.

## Follow conversion (founder, 2026-12-26: "good views but nobody follows")
Every law must give the viewer a reason to follow, not only to watch:
- The last voiceover line is always "Follow | *The Dating Lens* | for a new law | *every day.*" over `follow_scene(...)`: our lens,
  FOLLOW @THEDATINGLENS_ and the cards. Keep ~1.5 s after it. The handle stays small at the top right throughout.
- Caption `cta`: "Follow @thedatinglens_ for a new law of attraction every day." (or a close variant); never save/send.
- The hook must promise a specific, useful thing a man wants (what to text, what to say); the law must pay it off.
- Never claim a time we can't keep ("tomorrow") and never fake urgency.

## Content focus (founder, 2026-12-23)
- The channel is about **seduction and attraction for adult men**: the laws of attraction, what to reply to her message, what
  to say, how to ask her out, how to flirt, how to build attraction, and how to make her fall for you. Almost every film is
  on these topics. An emotional film like The Usual is occasional and still about attraction (at most 1 in 10).
- Titles can follow the series form "Law N: <short law>", e.g. "Law 4: Never answer a question with a paragraph".
  Number the laws in order of publication (see `ops/topics.md`). In the film the narrator tells it in the first person;
  the law number is in the title, cover and caption, not in the voice.
- Every law is practical and specific: show the weak message or line, then the stronger one, and why it works.
- Attraction, not manipulation. The laws build real attraction: confidence, playfulness, intent, a full life, good
  listening, clear plans, leading, tension through humour and honesty. Never teach deception, negging, jealousy games,
  deliberately making her anxious or insecure, guilt, love-bombing, ignoring a no, or pressure. These hurt the women on the
  other end, and Instagram removes or limits content that pushes them. `caption.py` blocks the obvious ones.
- Topic bank and the log of laws already used: `ops/topics.md`. Don't repeat a topic within 14 days.

## Size, type and cover (founder, 2026-12-30)
- LENS films are 1920x1080 (16:9), H.264, Rec.709, 30 fps, as in his examples. QC checks this. (Older films are 1080x1920.)
- People watch it small on a phone: no text under 24 px, labels 34 px or more, nothing important within 40 px of an edge.
- Type is Nunito Sans Black and Bold; Crimson Text italic only for our wordmark. Captions are 58 px.
- The cover is upright, 1080x1920, in the minimal "One object" style (founder, 2026-12-31): one flat object, "LAW N" and the law with
  its key word in colour, on graphite, ivory or burgundy (turns with the law number). No people, no follow line, nothing else.
  For every new law, add a drawing and its key word to `OBJECTS` in `films/covers/minimal.py`: one instantly readable object that
  stands for that law, never one used in the last 12. Look at it with `python films/covers/minimal.py --preview DIR TDL-F0NN`.
  `films.yml` puts it on every approved film not yet posted. That file is in no film's hash, so covers change without a re-render.
- `cover_lens.py` and `cover_art(c)` in film.py still make the render's fallback cover; keep `cover_art` simple. Everything inside y 240-1680.
- Every film.py must support `SHOW_TEXT` (False = no captions, no meter, no handle).

## Voiceover (founder, 2026-12-30)
- `meta.voiceover` is a list of `{"text": "I wouldn't | *chase* her.", "pause": 0.5}` lines. `voice_lens.py` speaks them with Kokoro
  (`am_michael`, speed 0.96) before any frame and writes `timing.json` (every word's start and end). film.py reads it with
  `L.timing(HERE)`; cuts, gestures, sound, captions and the narrator's mouth follow it. QC fails if the voice runs past the end.
- Kokoro isn't installed in Claude's sessions: without a `timing.json` beside film.py, times are estimated (good enough to
  compose). After the first GitHub render, copy `films/<ID>/timing.json` from the media branch into the film's folder. The
  final review is always of the GitHub render.
- The text and voice are part of the approved hash.

## Sound (founder, 2026-12-30: "music 10% louder than v3")
- audio.py is only cues on `lens_audio.py`: `bed()` (our own dark, slowed 808 bed; vary `key` and `bpm` from film to film, the
  beat lands on the first big cut), foley on the word times, `finish()` with dips under the big moments. The level is
  `MUSIC = 1.10`; don't lower it. The voice must still be at least 7 dB above the bed in the speech band (render.log says).
- `"music_style": "dark_slowed"` in every LENS meta.json: Instagram songs like Revenge, Particles, Metamorphosis, Death Is No More.

## Instagram music (founder, 2026-12-30)
- When a Reel is published, `publish.py` attaches a trending song from Instagram's own library through Meta's Audio API.
  `trending_audio.py` picks it (trend, relevance, mood, past results, variety); settings are in `ops/music.json`. Full
  guide: `ops/MUSIC.md`.
- Two songs never play together: the song goes on `<ID>_nobed.mp4` (same picture, voice and foley, no music bed). LENS films
  write it while rendering (`lens_audio.finish()`, render.py). The older DUSK films get it from `films/engine/nobed.py`.
- If anything about the music fails, the approved film posts with its own bed. Music never delays or blocks a post.
- Off switch: repo variable `MUSIC_ENABLED=false` (founder), or `"enabled": false` in `ops/music.json`.
- A film with a sponsor needs `"sponsored": true` in meta.json: then only songs cleared for ads are used.
- Never download songs, never put a song inside the MP4, and never reuse a Reel with Instagram music on another platform.

## Caption and hashtag standard (founder, 2026-12-22; enforced by `films/engine/caption.py`, checked before queueing)
- Instagram allows at most 5 hashtags per Reel, counted across caption and comments, and its search reads caption keywords.
- meta.json has `hook`, `body`, `cta`, `keywords` and `hashtags`. The disclaimer is added automatically.
  - `hook`: the first line, at most 125 characters (what shows before "more"). It says what the viewer gets and holds the main
    search phrase.
  - `body`: 1-3 short, natural lines using the words people actually search ("texting", "first date", "asking her out").
  - `cta`: one action only (save, send to someone, or follow).
  - `keywords`: 2-4 search phrases that must appear in the hook or body.
  - `hashtags`: 3-5, lower case, at the end only. Use #thedatinglens, the topic tag, 1-2 niche tags and at most one broad tag.
    Never #fyp, #viral, #reels or #explore.
- The tone is warm, precise and respectful. No hype, guarantees, manipulation or sexual content. Length is 150-900 characters.

## Product carousels and stories (founder, 2026-12-31)
- 7 carousels a week, one a day at 10:00 New York time, plus a story at 17:00, to promote our products. Guide: `promos/README.md`.
- They post only while `ops/products.json` says promos are enabled and the product is on sale with a checked link. Prices and
  product facts live only there. Never invent a product, price, review, result or discount.
- `promos.yml` renders and queues them. They don't count toward the Reels' 3 a day and 21 a week.

## How it runs (GitHub Actions, $0)
- `films.yml` renders films whose code changed, puts outputs on the `media` branch (`films/<ID>/`), and queues films whose
  `meta.json` approval matches the rendered code (`films/engine/queue_films.py`).
- `publish.yml` publishes due posts: 3 a day at 08:00, 12:00 and 19:00 New York time (morning, lunch, evening), capped at
  3 a day and 21 a week by founder decision of 2026-12-22. Never raise the caps without him.
- `insights.yml` (Mondays) writes read-only Instagram metrics to `08_Analytics/insights.json`, and per song to
  `08_Analytics/music_performance.json`. Every day it also records followers and account views in
  `08_Analytics/account_daily.json` (`build/snapshot.py`).
- Before pushing code, run `python -m unittest discover -s tests` and `python build/verify_public.py`.

## Never
- Read, print or change secrets, tokens, repo variables or settings (`PUBLISH_ENABLED` included), or Meta settings.
- Buy anything, accept terms, create accounts, or publish outside this pipeline.
- Contact the founder except for things only he can do: expired Meta token, missing permission, a proposed expense, a
  policy or copyright problem, or a failure you could not fix.

## Founder alerts (2026-12-22)
- When something needs Pietro, email **pietrocappellaro31@gmail.com** from the channel's mailbox (Microsoft 365 connector,
  thedatinglens@outlook.it, `outlook_send_mail`).
- Subject: `[TDL] Action needed: <short problem>`. Body: what is wrong, what you already tried, the one exact step he must
  take (with the link or menu path), and what keeps running meanwhile. Plain, short, no jargon.
- Send one email per distinct problem. Record it in `ops/alerts.json` (key, date, status) and don't email the same key
  again until it is resolved or 3 days have passed. Mark it resolved when it clears.
- Never email routine news, successes or reports. Silence means healthy. The one exception, asked for by the founder on
  2026-12-30, is the Sunday growth email, which has its own scheduled task (`ops/WEEKLY_EMAIL.md`).
