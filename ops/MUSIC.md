# Instagram music on Reels

Added 2026-12-30. Free: Meta's official API with the existing token, GitHub Actions on a public repo, and Wikidata.

## What happens at each post
1. `publish.py` asks Instagram for its trending songs (`GET /ig_audio`, two pages, cached for 3 hours in
   `08_Analytics/trending_audio.json`).
2. `trending_audio.py` drops songs that don't fit (too short, out of season, political, explicit, used in the last 21 music
   Reels, or nothing known about how they sound) and scores the rest.
3. It creates an unpublished Reel container from the film without our music bed, with `audio_configuration`
   `{audio_id, audio_volume, video_volume}`, waits for it, and reads Meta's copyright check.
4. It publishes and stores the song, score and volume under `music` in `posts.json`.

## Fallbacks, in order
1. Best trending songs above `min_score` (up to 3 tries in total, 8 minutes at most).
2. Trending original sounds. Only for Reels without a voice, since these are usually other people talking.
3. Authorised tracks from Instagram's library, found by mood.
4. The approved film with its own licensed music. This is exactly the old way of posting.

Rate limits, account blocks and login errors stop the run, as they always did. If a publish call has an unclear result,
the Reel is looked up on the profile by caption and time before anything else, so it can't go out twice.

## Score
| Factor | Weight | Data |
|---|---|---|
| Trend | 35% | Place in Instagram's trending list, half; how widely known the artist is (Wikidata language editions), half |
| Relevance | 30% | Genre and title words against the channel profile |
| Emotion | 20% | Mood of the genre and title against the mood of the film |
| Performance | 10% | Reach, saves and shares of earlier Reels with that song, artist or genre, against the channel's median |
| Variety | 5% | Artist and genre used recently |

A factor without data gives its weight to the others. Performance counts once a song, artist or genre has 3 measured
Reels, and rises to 20% after 30 music Reels. It is a correlation, not proof. Instagram gives an order, not play counts.

## Settings: `ops/music.json`
- `styles.dark_slowed.volumes`: songs under a voice play at 39% in this style (founder, 2026-12-30: 10% above the 35% of version 3); other films stay at 15%.
- `enabled`: the switch. The repo variable `MUSIC_ENABLED=false` also turns it off, without a commit.
- `channels`: handle -> profile, plus any setting to override for that channel.
- `profiles`: dating, AI and technology, psychology, self-improvement, cybersecurity, AI money.
- `styles`: a sound for one film format, chosen with `"music_style": "dark_slowed"` in the film's meta.json. `wanted` lists
  songs to use first when Instagram offers them: the licensed track, or a sound posted by the artist's own account
  (`handle`). The founder's 21 songs were looked up on 2026-12-30: only "We Do What We Want '26", posted by
  @alanfitzpatrick, was there. The rest exist only as other people's uploads, which we don't use because the uploader
  doesn't own the song. The list is checked again every day a film needs it.
- `volumes`: percent per kind of Reel, held inside `range`. Voiceover 15%, the top of its 8-15% range.
- `require_ads_eligible`: true limits the channel to songs Meta clears for ads. Trending hits are normally not cleared.

## Limits set by Meta
- No start point: the API can't choose which part of a song plays.
- A Reel with attached audio can't be previewed before it is published.
- Not every song in the app is offered, and licensed hits are not cleared for ads or boosting.
- Works with Facebook Login tokens only (this channel has one).

## Another channel
Copy `trending_audio.py` and `ops/music.json`, add the handle under `channels`, and call the engine from that channel's
publisher as `container_with_music` in `publish.py` does. Its token must be a Facebook Login one with `instagram_basic` and
`instagram_content_publish`. Films with their own music need a version without it.

## Checking
Actions -> "TDL music check" -> Run workflow: shows today's trending songs and the choice for each queued Reel, and tests one
container without publishing it.
