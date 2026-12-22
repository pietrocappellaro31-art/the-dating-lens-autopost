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
