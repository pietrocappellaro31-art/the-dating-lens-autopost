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

## Standard
- Every video must match **The Usual V20** (`films/TDL-F001/`), the premium animated film approved by the founder.
  The old narrated Reel format (`build/produce.py`, `produce.yml`) is retired. Never schedule it again or unblock its posts.
- No hands, people, faces, photos or realistic anatomy. No hearts or forced symbols. The palette is burgundy, midnight
  blue, ivory and gold, with Crimson Text typography. Audio is original procedural sound only.
- A missed slot is better than a weak video.

## Content focus (founder, 2026-12-23)
- The channel is about **seduction and attraction for adult men**: the laws of attraction, what to reply to her message, what
  to say, how to ask her out, how to flirt, how to build attraction, and how to make her fall for you. Almost every film is
  on these topics. An emotional film like The Usual is occasional and still about attraction (at most 1 in 10).
- Titles can follow the series form "Law N: <short law>", e.g. "Law 4: Never answer a question with a paragraph".
  Number the laws in order of publication (see `ops/topics.md`).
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
- Covers (v2, founder 2026-12-23) come from `films/engine/cover.py`, generated automatically by render.py. Minimal and
  easy on the eye, made to invite a follow:
  - the colour field rotates ivory -> burgundy -> midnight with the film number, so the grid forms a gentle pattern;
  - "THE DATING LENS", "LAW" and the law's number (from a "Law N: ..." title, or `meta.law`), the film's illustration
    inside the brand arch (`meta.cover_t` without running text, cropped around `meta.cover_focus` = [cx, cy, width]),
    the law's title in Crimson Text italic, and "FOLLOW FOR THE NEXT LAW";
  - everything inside the centre 3:4 band the profile grid shows (y 240-1680). Check the cover before approving.
  - Every film.py must support `SHOW_TEXT`.

## Voiceover (founder, 2026-12-23)
- Every new film has narration: `meta.voice` ("af_heart", the founder's narrator, speed 1.0) and `meta.voiceover`, a list of
  `{"t": seconds, "text": "..."}` lines that say the on-screen words, each starting when its text appears.
- `films/engine/voice.py` (Kokoro on GitHub Actions) places the lines, ducks the music under the voice and mixes; QC fails if a
  line starts more than 0.6 s after its cue or the voice runs past the end. Read `voice.json` on the media branch and keep
  the on-screen text in step with it; lengthen DUR if the words need it. The text and voice are part of the approved hash.
- Kokoro isn't installed in Claude's sessions, so voiced films are reviewed from the GitHub render (media branch), then approved.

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
- `insights.yml` (Mondays) writes read-only Instagram metrics to `08_Analytics/insights.json`.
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
- Never email routine news, successes or reports. Silence means healthy.
