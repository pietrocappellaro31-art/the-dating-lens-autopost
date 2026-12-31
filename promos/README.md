# Product carousels and stories

Asked for by the founder on 2026-12-31: 7 carousels a week, plus stories, to promote our products. One carousel a day at 10:00
and its story at 17:00, New York time. They have their own caps in `publish.py` and never use a Reel's slot.

## The switch
Nothing is queued or posted until `ops/products.json` has all of these. If one goes away, waiting promos leave the queue.
- `enabled: true`: the founder said to start.
- `on_sale: true` and `url`: the page where people really pay.
- `bio_link_checked`: the date somebody opened the link in the Instagram bio and reached the payment page.

Price, name and facts are read from that file. Never type a price in a promo: changing it there re-renders every promo and
takes queued ones out until they are approved again.

## Making one
1. Copy a `promos/TDL-P*/promo.json`. It is only text; slide kinds are `hook`, `say`, `chat`, `study`, `list` and `offer`.
2. `python promos/engine/promo.py promos/<ID> --out /tmp/<ID>` draws it and runs QC. Look at every picture.
3. To approve: `"status": "approved"` and `"approved_src_sha"` from `promo.py <folder> --sha-only`.

## Rules
- The first slides must help even if he never buys. The offer is the last slide only.
- Say only what the product page says. No invented reviews, results, discounts, deadlines or studies.
- A study needs its source and what it doesn't show. The caption follows `films/engine/caption.py`.
- Same tone as the laws: no games, no pressure, no promise of an outcome.

## What Instagram doesn't allow
- Apps can't add a link sticker to a story, and links in captions can't be tapped. So everything says "link in bio".
- Pictures must be JPG, at most 10 in a carousel. A story lasts 24 hours.
