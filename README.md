# the-dating-lens-autopost

Instagram Reels publishing pipeline for **@thedatinglens_**.

This repository is **public on purpose**: Meta fetches each video from its `raw.githubusercontent.com` URL, and GitHub Actions minutes are free on public repos. Only sanitised code and **final, founder-approved** MP4s and covers live here. Scripts, drafts, narration, research and anything personal stay in the private production workspace on the Mac. `build/verify_public.py` enforces this on every push.

## How it works
Ported from the founder's proven **italian-before-italy-autopost** publisher.

| Piece | Where |
|---|---|
| Publisher | `publish.py` (Python standard library only, Instagram API with **Facebook Login**, graph.facebook.com) |
| Schedule | `posts.json`: one entry per Reel, UTC slot, sha256 of video, cover and caption |
| Captions | `build/captions/<ID>.txt` (hashed; any edit after approval blocks publishing) |
| Queueing | `build/schedule.py` runs on the Mac and copies only approved, narrated, QC-passed videos |
| Scheduler | `.github/workflows/publish.yml`: every 20 min, at most **one** Reel per run |
| Checks | `.github/workflows/check.yml`: safety scan, offline tests, dry run |

**Cadence:** Eastern test slots (07:00 … 23:00 ET). `--per-day 3` gives 07:00, 17:00 and 21:00; 6/day adds 11:00, 15:00 and 19:00; 9/day uses all of them.
**Hard caps:** 4 Reels per Eastern day (07:00, 11:00, 17:00, 21:00 ET) and 28 per week. A slot more than 8 h late, or from an earlier Eastern day, becomes `missed` and is never dumped later.

## Safety switches
- Paused unless repo variable **`PUBLISH_ENABLED=true`**. Paused runs touch no network and never need the token.
- Every non-idle run verifies the token reaches exactly **@thedatinglens_**; otherwise it stops.
- Before publishing, the public video bytes are re-downloaded and must match the approved hash.
- State machine `approved → container_created → publish_pending → published`. State is pushed to git **before** `media_publish`, so an interrupted run becomes `needs_reconciliation` and freezes publishing instead of double-posting.
- Every Reel is sent with `is_ai_generated=true` (the narration is synthetic).
- Rate-limit, block and auth errors stop the run (`StopRun`), and the token is redacted from all output.

## Secrets and variables (Settings → Secrets and variables → Actions)
| Name | Kind | Value |
|---|---|---|
| `IG_ACCESS_TOKEN` | secret | system-user token from **The Dating Lens** business portfolio (pasted by the owner) |
| `PUBLISH_ENABLED` | variable | `true` only after `selftest` passes and the founder approves launch |
| `META_API_VERSION` | variable | pinned Graph API version (`v26.0`) |
| `EXPECTED_USERNAME` | variable | `thedatinglens_` |
| `IG_USER_ID` | variable (optional) | the Instagram account id, if discovery via the Page is ambiguous |

## Day-to-day (on the Mac)
```bash
cd ~/Documents/the-dating-lens-autopost
python build/schedule.py --workspace ~/Documents/"The Dating Lens" --per-day 3   # queue approved videos
python build/verify_public.py && python -m unittest discover -s tests            # must pass
git add -A && git commit -m "queue" && git push
```

## Run locally
```bash
python -m unittest discover -s tests -v
python build/verify_public.py
python publish.py --dryrun
python publish.py --selftest   # needs IG_ACCESS_TOKEN in the environment
```

## Full automation (since 2026-12-09)

The founder delegated script approval to Claude. Nobody needs to touch anything day to day:

1. **Scripts.** Claude writes new scripts from the verified research library (`02_Research/…/research_db.json`) and commits them as drafts in `03_Content/Scripts/`.
2. **Approval gate** (`build/approve.py`, gate v1). A draft is approved only if it passes every check: length, on-screen text limits, every cited study in the verified library, no research claim without a study, no diagnostic labels, manipulation tactics, overclaims, sexual content, minors, clinical topics or gender generalisations, and the disclaimer is in the caption. `produce.py` re-runs the gate before rendering.
3. **Production** (`.github/workflows/produce.yml`, twice a day). Kokoro narration (am_michael @ 1.00) → render → QC → media pushed to the `media` branch → Reels queued in `posts.json` so 3 days (12 Reels) are always ahead. Each Reel's YouTube Shorts package is in `youtube/<ID>/` on the `media` branch.
4. **Publishing** (`.github/workflows/publish.yml`, every 20 min). 4 Reels a day at 07:00, 11:00, 17:00 and 21:00 Eastern.

**Emergency stop:** set the repo variable `PUBLISH_ENABLED` to `false` (Settings → Secrets and variables → Actions → Variables).
