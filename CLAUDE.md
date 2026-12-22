# The Dating Lens — operating page

This repository is the whole of The Dating Lens (@thedatinglens_) automation. Its films, publishing queue, Instagram
token, Actions workflows and analytics live here and nowhere else.

## Scope: this channel only
- Work only in `pietrocappellaro31-art/the-dating-lens-autopost`. Never read from, push to, open issues on, or run
  workflows in any other repository, including the founder's other channels (`ib-autopost`,
  `italian-before-italy-autopost`, `two-tomorrows-*`, `nomadique` and others), even though the same GitHub account can reach them.
- Never copy secrets, tokens, posts, captions, films or settings between channels.
- Each channel has its own repo, its own `IG_ACCESS_TOKEN` secret and its own scheduled task. The Dating Lens's task is
  "TDL daily film studio".

## Standard
- Every video must match **The Usual V20** (`films/TDL-F001/`), the premium animated film approved by the founder.
  The old narrated Reel format (`build/produce.py`, `produce.yml`) is retired. Never schedule it again or unblock its posts.
- No hands, people, faces, photos or realistic anatomy. No hearts or forced symbols. The palette is burgundy, midnight
  blue, ivory and gold, with Crimson Text typography. Audio is original procedural sound only.
- A missed slot is better than a weak video.

## Size, type and cover standard (founder, 2026-12-22)
- Reels are 1080x1920 (9:16), H.264, Rec.709, 30 fps. QC checks this.
- Text sits only inside the Reels text-safe area: y 280-1240, x 100-980 (`A.TEXT_SAFE`). Centred lines are at most 820 px
  wide; use `A.fit()` so long lines shrink rather than crowd the margins.
- Type is calm, never shouting. Use the engine scale `A.TYPE`: lead 56, emphasis 82, CTA 50/66, label 24, and hero 112
  for one short phrase only. Show at most two sizes at once. No text larger than hero.
- Covers come from the fixed series template `films/engine/cover.py`, generated automatically by render.py.
  - The cover is the film's illustration at `meta.cover_t` without its running text (`SHOW_TEXT = False` in film.py).
  - On top go the label "THE DATING LENS", a thin gold rule, the title (Crimson Text italic, at most 74 px) and an optional
    `meta.cover_line` (40 px).
  - Everything important stays in the centre 3:4 band the profile grid shows (y 240-1680), with the title in y 285-1250,
    so the profile reads as one calm, inviting series.
  - Pick a `cover_t` where the hero objects are large, centred and well lit. Every film.py must support `SHOW_TEXT`.

## How it runs (GitHub Actions, $0)
- `films.yml` renders films whose code changed, puts outputs on the `media` branch (`films/<ID>/`), and queues films whose
  `meta.json` approval matches the rendered code (`films/engine/queue_films.py`).
- `publish.yml` publishes due posts. The caps are 2 a day and 14 a week; never raise them.
- `insights.yml` (Mondays) writes read-only Instagram metrics to `08_Analytics/insights.json`.
- Before pushing code, run `python -m unittest discover -s tests` and `python build/verify_public.py`.

## Never
- Read, print or change secrets, tokens, repo variables or settings (`PUBLISH_ENABLED` included), or Meta settings.
- Buy anything, accept terms, create accounts, or publish outside this pipeline.
- Contact the founder except for things only he can do: expired Meta token, missing permission, a proposed expense, a
  policy or copyright problem, or a failure you could not fix.
