# The founder's Sunday email

Asked for by the founder on 2026-12-30: every Sunday at about 8:00 New York time, an email to
pietrocappellaro31@gmail.com with last week's growth (followers and views), sales in $, and what is needed from him.
The Claude scheduled task "Weekly growth email" writes and sends it from the channel's mailbox.

- **Followers and views:** `python build/snapshot.py --report`. The readings are taken every day at 09:37 UTC by
  `insights.yml` into `08_Analytics/account_daily.json`. Views need `instagram_manage_insights` on the token (granted 2026-12-31).
- **Sales:** Payhip sale-notification emails in the channel's mailbox (store settings checked 2026-12-31: right address,
  notifications on). No sale email in the week means $0; if the mailbox can't be searched, "not available". Never commit sales figures here: this repository is public.
- **Needed from him (urgent only):** open entries in `ops/alerts.json`, and failed workflow runs nobody has fixed.
- A number that can't be read is "not available" with the reason. Never an estimate, never a zero.
- `followers_since` and `full_week` say what the growth is measured from: when it isn't a full week, the email says so.
- This is the one routine email. The founder-alert rules in CLAUDE.md are unchanged.
