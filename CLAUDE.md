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

## Standard (founder, 2026-12-25): "Look, a bird." v7
- Every new Reel is made to the standard of **"Look, a bird." v7** (`films/reference/look-a-bird-v7/`: the reference video,
  its frames and source). Build films with the DUSK engine `films/engine/dusk.py` (the v7 code as a library) and
  `"style": "dusk"` in meta.json. `films/TDL-F016/` (Law 15) is the first law in this standard: start from it.
- The look: 2D editorial silhouettes at golden hour. A man and a woman as dark silhouettes seen from behind (allowed by
  the founder since 2026-12-25): no faces, no detailed hands, nothing realistic. Warm sky, atmospheric layers, a thin
  rim of sunlight on the figures, film grain, a gliding camera with a few deliberate shots (medium, close over the
  shoulder, wide, a crane up into the sky for the "why", back down for the close).
- Same style, varied scenes: pick the setting that fits each law (v7's lakeside bench, a rooftop over the city, a street
  at dusk, a café terrace...). Use `dusk.preset_for(id)` for the sky (golden -> rose -> dusk) so the grid alternates.
- Voice first: the narration (af_heart) is synthesised before the picture and every word's time drives the typography,
  captions, cuts and gestures (`dusk.timing()`; see "Voiceover" below). About 18-25 seconds.
- Type as in v7: the key line as a Crimson Text italic quote in the sky, words arriving as they are spoken; Inter
  captions for the rest in the lower third (`dusk.captions`); a closing line spoken word by word; one CTA; "THE DATING
  LENS" small at the end.
- Research only when a real, verified study fits the law: cite it on screen (author, year) with a plain caveat, and record
  the source in `meta.research`. Never invent a number or a study; otherwise the law stands as practical advice.
- Sound as in v7: a licensed Pixabay track from the encrypted library (`meta.music`, decrypted on GitHub with the
  `MUSIC_KEY` secret; never publish the files) under original foley on the word timings, music ducked under the voice.
- The films already queued in the older object style (Laws 7-14, TDL-F008..F015) post as planned (founder, 2026-12-25).
- A missed slot is better than a weak video.

## Follow conversion (founder, 2026-12-26: "good views but nobody follows")
Every law must give the viewer a reason to follow, not only to watch:
- Open: `dusk.series_tag(layer, t, law)` for the first 3 s ("LAW 15 · ONE LAW A DAY"): this is a series.
- Close: the last voiceover line is always `dusk.FOLLOW_LINE` ("Follow for a new law every day."), shown with
  `dusk.end_card(layer, t, start_of_that_line, law)` (the line, "Law N+1 is next.", the handle). Keep ~1.5 s after it.
- Caption `cta`: "Follow @thedatinglens_ for a new law of attraction every day." (or a close variant); never save/send.
- The hook must promise a specific, useful thing a man wants (what to text, what to say); the law must pay it off.
- Never claim a time we can't keep ("tomorrow") and never fake urgency.

## Content focus (founder, 2026-12-23)
- The channel is about **seduction and attraction for adult men**: the laws of attraction, what to reply to her message, what
  to say, how to ask her out, how to flirt, how to build attraction, and how to make her fall for you. Almost every film is
  on these topics. An emotional film like The Usual is occasional and still about attraction (at most 1 in 10).
- Titles can follow the series form "Law N: <short law>", e.g. "Law 4: Never answer a question with a paragraph".
  Number the laws in order of publication (see `ops/topics.md`). Each law is a short scene between the two silhouettes:
  the weak version, then the strong one, and why it works.
- Every law is practical and specific: show the weak message or line, then the stronger one, and why it works.
- Attraction, not manipulation. The laws build real attraction: confidence, playfulness, intent, a full life, good
  listening, clear plans, leading, tension through humour and honesty. Never teach deception, negging, jealousy games,
  deliberately making her anxious or insecure, guilt, love-bombing, ignoring a no, or pressure. These hurt the women on the
  other end, and Instagram removes or limits content that pushes them. `caption.py` blocks the obvious ones.
- Topic bank and the log of laws already used: `ops/topics.md`. Don't repeat a topic within 14 days.

## Size, type and cover standard (founder, 2026-12-22)
- Reels are 1080x1920 (9:16), H.264, Rec.709, 30 fps. QC checks this.
- Text sits only inside the Reels text-safe area: y 280-1240, x 100-980 (`A.TEXT_SAFE`). Centred lines are at most 820 px
  wide; use `A.fit()` so long lines shrink rather than crowd the margins.
- Type is calm, never shouting. Use the engine scale `A.TYPE`: lead 56, emphasis 82, CTA 50/66, label 24, and hero 112
  for one short phrase only. Show at most two sizes at once. No text larger than hero.
- Covers for DUSK films (founder, 2026-12-25) come from `films/engine/cover_dusk.py`, generated by render.py: the film's
  own golden-hour frame, full bleed (the film's `COVER_T`, a close shot where the couple is large and well lit), with
  "THE DATING LENS · LAW N", the law as a Crimson Text italic quote, `meta.cover_line`, and "FOLLOW FOR THE NEXT LAW" on
  the dark ground. Everything inside the centre 3:4 band the profile grid shows (y 240-1680). Check it before approving.
  Older films keep their v2 covers (`films/engine/cover.py`).
- Every film.py must support `SHOW_TEXT` (False = no typography, no captions).

## Voiceover (founder, 2026-12-23; voice-first since 2026-12-25)
- DUSK films: `meta.voiceover` is a list of `{"text": "...", "pause": 0.3}` lines spoken one after another (an optional
  `"t"` holds a line until that second). `films/engine/voice_timed.py` synthesises them with Kokoro (af_heart, speed 1.0)
  before any frame, writes `timing.json` (every word's start and end) and mixes the voice over the music with ducking.
  film.py reads the timings with `dusk.timing()` and derives DUR, cuts and text from them. QC fails if the voice runs
  past the end. `timing.json` is on the media branch with the render.
- Kokoro isn't installed in Claude's sessions: `dusk.timing()` estimates timings from the text for local stills (about
  3 words a second), close enough to compose; the final review is always of the GitHub render (media branch).
- The text and voice are part of the approved hash. Older films use `films/engine/voice.py` unchanged.

## Instagram music (founder, 2026-12-30)
- When a Reel is published, `publish.py` attaches a trending song from Instagram's own library through Meta's Audio API.
  `trending_audio.py` picks it (trend, relevance, mood, past results, variety); settings are in `ops/music.json`. Full
  guide: `ops/MUSIC.md`.
- Two songs never play together: the song goes on `<ID>_nobed.mp4` (same picture, voice and foley, no music bed), made by
  `films/engine/nobed.py` in films.yml. It needs `audio.py` to end as in TDL-F022 with the names `mus`, `g` and `sfx`
  (x = mus * g + sfx). Keep that ending in every new film, and keep making films with their licensed bed: it is the fallback.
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
