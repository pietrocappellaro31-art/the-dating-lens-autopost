# the-dating-lens-autopost

Instagram Reels publishing pipeline for **@thedatinglens_**.

This repository is **public on purpose**: Meta fetches each video from its `raw.githubusercontent.com` URL, and GitHub Actions minutes are free on public repos. Only sanitised code and **final, founder-approved** MP4s and covers live here. Scripts, drafts, narration, research and anything personal stay in the private production workspace on the Mac. `build/verify_public.py` enforces this on every push.

## How it works
| Piece | Where |
|---|---|
| Publisher | `publish.py` (Python standard library only) |
| Schedule | `posts.json` (UTC slots, one entry per Reel, sha256 of every asset) |
| Queueing | `build/schedule.py` runs on the Mac and copies only approved, QC-passed, narrated videos |
| Scheduler | `.github/workflows/publish.yml` (every 30 min, at most **one** post per run) |
| Checks | `.github/workflows/check.yml` (safety scan, offline tests, dry run) |
| Token reminder | `.github/workflows/token-reminder.yml` (fails, and so emails you, from day 50 of a token's life) |

**Cadence:** slots come from the Eastern test schedule (07:00, 09:00 … 23:00 ET). With `--per-day 3` the slots are 07:00, 17:00 and 21:00. With 6/day, 11:00, 15:00 and 19:00 are added. With 9/day, all of them are used.

**Hard caps in code:** 9 per Eastern day and 63 per Monday–Sunday week. A slot missed by more than 2 hours is marked `missed` and never dumped later.

## Safety switches
- Repo variable **`PUBLISH_ENABLED`** must be `true` for anything to publish. It starts unset, which means paused.
- Manual runs offer three modes: `dryrun` (default, no network), `selftest` (checks the token and account, publishes nothing) and `publish`.
- Every run checks that the token belongs to exactly **@thedatinglens_**, and refuses otherwise.
- The state is committed **before** `media_publish`. An interrupted run becomes `unknown` and freezes publishing until a person checks the profile, so nothing is ever double-posted. Nothing is ever deleted automatically.
- Unapproved entries, missing files and checksum mismatches are never published.

## Secrets and variables (Settings → Secrets and variables → Actions)
| Name | Kind | Value |
|---|---|---|
| `IG_ACCESS_TOKEN` | secret | Instagram user token for @thedatinglens_, pasted by the owner |
| `PUBLISH_ENABLED` | variable | `true` only after `selftest` passes and the founder approves launch |
| `META_API_VERSION` | variable | pinned Graph API version (default `v26.0`) |
| `EXPECTED_USERNAME` | variable | `thedatinglens_` (default) |
| `TOKEN_SET_ON` | variable | date the token was pasted, e.g. `2026-12-09` |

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
```
