"""Trending Audio Engine: picks the music Instagram attaches to a Reel, through Meta's official Audio API.

Portable: one file plus a config (ops/music.json). It never imports the publisher; the publisher passes in its own
Graph caller, so another channel can reuse both files unchanged and only name its handle and profile in the config.

    plan = Engine(call_graph, handle, config).plan(ig_user_id, reel, history)
        -> ordered list of choices {"audio_id", "title", ..., "audio_volume", "video_volume"} (may be empty; never raises)

What the scores are built from (nothing is invented; a factor without data hands its weight to the others):
* trend        position in Instagram's own trending list, blended with how widely known the artist is
               (number of Wikipedia/Wikimedia language editions covering them, from Wikidata: free, CC0, no key).
               Instagram's API gives an order, not play counts, so no play count is ever recorded.
* relevance    genre of the song/artist (Wikidata) and title words against the channel's profile
* emotion      moods implied by the genre and title against the moods of the film
* performance  how this channel's earlier Reels with the same song, artist or genre did against its median Reel
               (a correlation, not proof that the music caused it)
* variety      how recently the artist and genre were used
"""
import json
import os
import re
import statistics
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "ops", "music.json")
CACHE = os.path.join(HERE, "08_Analytics", "trending_audio.json")
WIKIDATA = "https://query.wikidata.org/sparql"
AGENT = "trending-audio-engine/1.0 (python-urllib)"
FACTS_SECONDS = 45
KEEP_FACTS = 600

# genre words -> moods; first match in a genre name counts, most specific first
GENRE_MOODS = (
    ("phonk", ("dark", "tense", "confident")), ("horrorcore", ("dark", "tense")), ("dark wave", ("dark", "dreamy")),
    ("trip hop", ("dark", "dreamy")), ("dream pop", ("dreamy", "romantic")), ("indie pop", ("dreamy", "playful", "uplifting")),
    ("synthwave", ("energetic", "dreamy")), ("synth-pop", ("energetic", "dreamy")), ("synthpop", ("energetic", "dreamy")),
    ("baroque pop", ("dreamy", "melancholic", "romantic")), ("alternative rock", ("uplifting", "confident", "melancholic")),
    ("pop rock", ("uplifting", "romantic", "energetic")), ("soft rock", ("romantic", "calm")), ("singer-songwriter", ("calm", "romantic")),
    ("rhythm and blues", ("romantic", "confident")), ("r&b", ("romantic", "confident")), ("soul", ("romantic", "calm")),
    ("bossa", ("romantic", "calm", "playful")), ("jazz", ("romantic", "calm", "playful")), ("swing", ("playful", "romantic")),
    ("blues", ("melancholic", "confident")), ("folk", ("calm", "romantic")), ("funk", ("playful", "confident")),
    ("disco", ("playful", "energetic", "confident")), ("reggaeton", ("playful", "energetic")), ("latin", ("playful", "romantic")),
    ("house", ("energetic", "confident")), ("dance", ("energetic", "playful")), ("techno", ("energetic", "tense")),
    ("trance", ("energetic", "uplifting")), ("ambient", ("calm", "dreamy")), ("electronic", ("energetic", "confident")),
    ("industrial", ("dark", "tense")), ("hip hop", ("confident", "energetic")), ("rap", ("confident", "energetic")),
    ("trap", ("confident", "dark")), ("metal", ("tense", "energetic")), ("punk", ("energetic", "tense")),
    ("film score", ("dreamy", "tense")), ("soundtrack", ("dreamy", "tense")), ("classical", ("calm", "melancholic")),
    ("indie", ("dreamy", "uplifting")), ("rock", ("energetic", "confident")), ("pop", ("uplifting", "playful")),
)
GENRE_ALIASES = {"rhythm and blues": "r&b", "contemporary r&b": "r&b", "hip-hop": "hip hop", "rap": "hip hop", "trap": "hip hop",
                 "synthpop": "synth-pop", "electropop": "synth-pop", "film music": "film score", "jazz music": "jazz",
                 "electronic dance": "dance", "edm": "dance", "reggaeton": "latin", "soft rock": "pop rock", "britpop": "pop rock"}
WORD_MOODS = {
    "romantic": "love lover heart kiss romantic romance date darling her passion beautiful moment compliment".split(),
    "playful": "play playful tease teasing laugh joke wink fun funny flirt flirting dumpling dance party happy".split(),
    "confident": "lead confident confidence bold time plan ask asking power unstoppable boss own rules strong direct".split(),
    "calm": "calm calmly silence quiet slow peace peaceful listen listening lightly easy soft gentle lofi".split(),
    "dreamy": "dream dreams dreaming dreamy night moon moondust stars sky angel sunset golden".split(),
    "uplifting": "wonderful sun summer light rise hope smile good alive life free warm".split(),
    "energetic": "run fast energy fire electric wild jump".split(),
    "melancholic": "sad alone goodbye cry tears lonely rain missing without".split(),
    "dark": "dark shadow ghost secret black phonk drift midnight psycho slowed".split(),
    "tense": "danger war fight fear trap suspense phonk drift psycho".split(),
}
BED_MOODS = {"piano": ("calm", "romantic"), "lofi": ("calm", "playful"), "warm": ("romantic", "uplifting"), "jazz": ("romantic", "playful"),
             "ambient": ("dreamy", "calm"), "house": ("energetic", "confident"), "tension": ("tense", "dark")}
FOREIGN = {"it": "che della degli sono perché questa anno amore il gli una non mai come stato fosse".split(), "es": "que los las una siempre está mi corazón el para".split(),
           "fr": "les des une est dans mon ma amour avec je".split(), "de": "der die das und ich nicht mein".split(),
           "pt": "não uma você meu minha com".split()}


# ---------------------------------------------------------------- config
def load_config(handle, path=CONFIG, style=None):
    """The channel's settings: defaults <- profile <- channel overrides <- the film's own style (meta.music_style). None when music is off for this channel."""
    switch = os.environ.get("MUSIC_ENABLED", "").strip().lower()
    if switch in ("false", "0", "off", "no"):
        return None
    with open(path, encoding="utf-8") as handle_:
        raw = json.load(handle_)
    channel = raw.get("channels", {}).get(handle)
    if raw.get("enabled") is not True or not channel or channel.get("enabled") is False:
        return None
    config = json.loads(json.dumps(raw["defaults"]))
    config.update(json.loads(json.dumps(raw["profiles"][channel["profile"]])))
    config["profile"] = channel["profile"]
    for key, value in channel.items():
        if isinstance(value, dict) and isinstance(config.get(key), dict):
            config[key].update(value)
        else:
            config[key] = value
    config["style"] = style if style in raw.get("styles", {}) else None
    if config["style"]:
        config.update(json.loads(json.dumps(raw["styles"][style])))      # a style replaces genres, moods and searches as a whole
    return config


# ---------------------------------------------------------------- text helpers
def plain(text):
    return unicodedata.normalize("NFKC", str(text or "")).casefold().replace("’", "'")


def words(text):
    return re.findall(r"[^\W_]+(?:'[^\W_]+)?", plain(text))


def has_term(text, terms):
    joined = " " + " ".join(words(text)) + " "
    return next((t for t in terms if " " + " ".join(words(t)) + " " in joined), None)


def primary_artist(name):
    return re.split(r"\s*(?:,|&| feat\.? | ft\.? | x | with )\s*", str(name or ""), maxsplit=1, flags=re.I)[0].strip()


def bare_title(title):
    return re.sub(r"\s*[\(\[].*?[\)\]]|\s+-\s+.*$", "", str(title or "")).strip()


def genre_key(genre):
    """'British pop rock music' -> the most specific profile word it contains."""
    g = plain(genre)
    for alias, target in GENRE_ALIASES.items():
        if alias in g:
            return target
    return g


def genre_match(genre, table):
    g = genre_key(genre)
    hits = [(len(k), v) for k, v in table.items() if re.search(rf"(?<![a-z]){re.escape(k)}(?![a-z])", g)]
    return max(hits)[1] if hits else None


def text_moods(text):
    found = {}
    tokens = words(text)
    for mood, vocab in WORD_MOODS.items():
        n = sum(1 for w in tokens if w in vocab)
        if n:
            found[mood] = n
    return found


def genre_moods(genres):
    out = set()
    for genre in genres:
        for key, moods in GENRE_MOODS:
            if key in plain(genre):
                out.update(moods)
                break
    return out


def looks_foreign(title, languages):
    tokens = set(words(title))
    return any(lang not in languages and len(tokens & set(vocab)) >= (1 if len(tokens) <= 3 else 2) for lang, vocab in FOREIGN.items())


def in_window(window, now):
    """'12-28..01-01' holds the date, across New Year too"""
    start, end = window.split("..")
    today = now.strftime("%m-%d")
    return start <= today <= end if start <= end else today >= start or today <= end


# ---------------------------------------------------------------- the film
def describe_reel(post, meta=None):
    """What the engine needs to know about a Reel: its text, moods and kind of sound."""
    meta = meta or {}
    lines = [line.get("text", "") for line in meta.get("voiceover") or []]
    text = " ".join([post.get("title") or "", meta.get("hook") or "", " ".join(meta.get("keywords") or []), " ".join(lines)])
    moods = {m: 1.0 for m in BED_MOODS.get(str(meta.get("music") or "").split("-")[0], ())}
    counts = text_moods(text)
    top = max(counts.values(), default=1)
    for mood, n in counts.items():
        moods[mood] = max(moods.get(mood, 0), 0.4 + 0.6 * n / top)
    if post.get("audio_kind") == "synthetic_narration" or meta.get("voiceover"):
        kind = "tutorial" if "tutorial" in plain(meta.get("kind")) else "voiceover"
    else:
        kind = meta.get("audio_profile") if meta.get("audio_profile") in ("text_only", "cinematic") else "cinematic"
    return {"id": post.get("id"), "text": text, "moods": moods, "kind": kind,
            "sponsored": bool(meta.get("sponsored") or post.get("sponsored"))}


def is_wanted(track, wanted):
    """The licensed track itself (song and artist both match), or a sound the artist posted from their own account
    (`handle`). A namesake or somebody else's re-upload never passes."""
    if has_term(track["title"], [wanted["title"]]) is None:
        return False
    if track["audio_type"] == "original_sound":
        return bool(wanted.get("handle")) and plain(track["artist"]) == plain(wanted["handle"])
    return has_term(track["artist"], [wanted["artist"]]) is not None


def volumes(config, kind):
    setting = config["volumes"][kind]
    low, high = setting["range"]
    return {"audio_volume": int(max(1, min(100, max(low, min(high, setting["music"]))))),
            "video_volume": int(max(0, min(100, setting["video"])))}


# ---------------------------------------------------------------- performance
def reel_strength(row):
    """One observed number per Reel: reach (else views), plus weight for saves and shares. None without insights."""
    m = row.get("metrics") or {}
    base = m.get("reach") if m.get("reach") is not None else m.get("views")
    return None if base is None else base + 5 * (m.get("saved") or 0) + 5 * (m.get("shares") or 0)


def performance_index(history, insights, minimum):
    """{('song'|'artist'|'genre', key): 0..1} against this channel's median; only keys with enough Reels."""
    strength = {r.get("media_id"): reel_strength(r) for r in insights}
    values = [v for v in strength.values() if v is not None]
    if len(values) < minimum:
        return {}, 0
    median = statistics.median(values) or 1
    groups, used = {}, 0
    for h in history:
        value = strength.get(h.get("published_id"))
        if value is None or not h.get("audio_id"):
            continue
        used += 1
        keys = [("song", h["audio_id"]), ("artist", plain(primary_artist(h.get("artist"))))] + [("genre", genre_key(g)) for g in h.get("genres") or []]
        for key in set(keys):
            groups.setdefault(key, []).append(value / median)
    return {k: min(1.0, statistics.median(v) / 2) for k, v in groups.items() if len(v) >= minimum}, used


# ---------------------------------------------------------------- Wikidata (free, open data)
def _sparql(query, timeout):
    request = urllib.request.Request(WIKIDATA, data=urllib.parse.urlencode({"query": query, "format": "json"}).encode(),
                                     headers={"User-Agent": AGENT, "Accept": "application/sparql-results+json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read())["results"]["bindings"]
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"HTTP {error.code}: {error.read()[:120]!r}") from None


def lookup_facts(tracks, timeout=FACTS_SECONDS):
    """{artist key: {"known": sitelinks, "genres": [...]}}, with ONE polite request for all new artists together.
    An artist Wikidata does not list gets known=0 and no genres."""
    artists = [a for a in dict.fromkeys(primary_artist(t["artist"]) for t in tracks) if a][:80]
    if not artists:
        return {}
    quoted = [json.dumps(a, ensure_ascii=False) for a in artists]
    names = " ".join(f"{q}@en {q}@mul" for q in quoted)
    rows = _sparql(f"""SELECT ?name ?a ?n (GROUP_CONCAT(DISTINCT ?gl; separator="|") AS ?genres) WHERE {{
      VALUES ?name {{ {names} }}
      ?a rdfs:label ?name ; wdt:P136 ?g ; wikibase:sitelinks ?n .
      ?g rdfs:label ?gl . FILTER(LANG(?gl) = "en")
      FILTER NOT EXISTS {{ ?a wdt:P175 [] }}
    }} GROUP BY ?name ?a ?n""", timeout)
    facts = {plain(a): {"known": 0, "genres": []} for a in artists}
    for row in rows:                                         # namesakes: the most widely known one
        key, known = plain(row["name"]["value"]), int(row["n"]["value"])
        if key in facts and known > facts[key]["known"]:
            facts[key] = {"known": known, "genres": sorted(row["genres"]["value"].split("|"))[:12]}
    return facts


# ---------------------------------------------------------------- the engine
class Engine:
    def __init__(self, call_graph, handle, config, cache_path=CACHE, facts_fn=lookup_facts, log=print, now=None):
        self.call, self.handle, self.c, self.cache_path = call_graph, handle, config, cache_path
        self.facts_fn, self.log, self.facts_down = facts_fn, log, False
        self.now = now or datetime.now(timezone.utc)
        self.cache = self._load_cache()

    # -- cache: trending list for a few hours, artist facts for good, first/last seen per song
    def _load_cache(self):
        try:
            with open(self.cache_path, encoding="utf-8") as handle:
                data = json.load(handle)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def save_cache(self):
        os.makedirs(os.path.dirname(self.cache_path), exist_ok=True)
        facts = self.cache.get("artists", {})
        self.cache["artists"] = dict(list(facts.items())[-KEEP_FACTS:])
        tmp = self.cache_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as handle:
            json.dump(self.cache, handle, indent=1, ensure_ascii=False, sort_keys=False)
            handle.write("\n")
        os.replace(tmp, self.cache_path)

    # -- discovery
    @staticmethod
    def _row(raw, rank, source):
        return {"audio_id": str(raw["audio_id"]), "title": raw.get("title") or "", "artist": raw.get("display_artist") or raw.get("ig_username") or "",
                "audio_type": raw.get("audio_type") or "", "duration": round((raw.get("duration_in_ms") or 0) / 1000, 1),
                "is_ads_eligible": raw.get("is_ads_eligible"), "rank": rank, "source": source}

    def _fetch(self, ig_user_id, audio_type, query=None, pages=1):
        rows, after = [], None
        source = f"search:{query}" if query else "trending"
        for _ in range(pages):
            params = {"user_id": ig_user_id, "audio_type": audio_type}
            if query:
                params["search_query"] = query
            if after:
                params["after"] = after
            try:
                result = self.call("ig_audio", params)
            except Exception:
                if rows:
                    break                                    # keep the page we have
                raise
            batch = [r for r in result.get("audio") or result.get("data") or [] if r.get("audio_id")]
            rows += [self._row(r, len(rows) + i, source) for i, r in enumerate(batch, 1)]
            nxt = ((result.get("paging") or {}).get("cursors") or {}).get("after")
            if not batch or not nxt or nxt == after:
                break
            after = nxt
        unique = {}
        for r in rows:
            unique.setdefault(r["audio_id"], r)
        return list(unique.values())

    def trending(self, ig_user_id, audio_type="music"):
        lists = self.cache.setdefault("trending", {})
        entry = lists.get(audio_type) or {}
        try:
            age = self.now - datetime.fromisoformat(entry["fetched_utc"])
            if entry.get("account") == self.handle and timedelta(0) <= age < timedelta(hours=self.c["cache_hours"]) and entry.get("tracks"):
                return entry["tracks"]
        except (KeyError, ValueError):
            pass
        tracks = self._fetch(ig_user_id, audio_type, pages=self.c["trending_pages"])
        lists[audio_type] = {"account": self.handle, "fetched_utc": self.now.isoformat(timespec="seconds"), "tracks": tracks}
        return tracks

    def wanted(self, ig_user_id):
        """The founder's songs that Instagram offers this account; the whole list is looked up at most once a day."""
        entry = (self.cache.get("wanted") or {}).get(self.c["style"]) or {}
        try:
            fresh = timedelta(0) <= self.now - datetime.fromisoformat(entry["checked_utc"]) < timedelta(hours=20)
        except (KeyError, ValueError):
            fresh = False
        if fresh and entry.get("account") == self.handle and entry.get("list") == self.c["wanted"]:
            return entry["tracks"]
        tracks = []
        for w in self.c["wanted"]:
            found = {}
            looks = [("music", f"{w['title']} {w['artist']}")]
            if w.get("handle"):
                looks += [("original_sound", w["title"]), ("original_sound", w["artist"])]
            for kind, query in looks:
                for t in self._fetch(ig_user_id, kind, query=query):
                    if is_wanted({**t, "audio_type": t["audio_type"] or kind}, w):
                        found.setdefault(t["audio_id"], t)
            if found:                                        # one version per song, the longest
                tracks.append(max(found.values(), key=lambda t: t["duration"]))
        self.cache.setdefault("wanted", {})[self.c["style"]] = {"account": self.handle, "checked_utc": self.now.isoformat(timespec="seconds"),
                                                                "list": self.c["wanted"], "tracks": tracks}
        return tracks

    # -- eligibility
    def reject(self, t, reel, history):
        c = self.c
        label = f"{t['title']} {t['artist']}"
        if t["duration"] and t["duration"] < c["min_duration_seconds"]:
            return "shorter than the Reel"
        if (c["require_ads_eligible"] or reel["sponsored"]) and t["is_ads_eligible"] is not True:
            return "not cleared for ads"
        term = has_term(label, c["avoid_words"])
        if term:
            return f"avoided word: {term}"
        for window, terms in c["seasonal"].items():
            term = has_term(label, terms)
            if term and not in_window(window, self.now):
                return f"out of season: {term}"
        genre = next((g for g in t.get("genres") or [] for a in c["avoid_genres"] if a in plain(g)), None)
        if genre:
            return f"avoided genre: {genre}"
        if t["source"] == "trending" and not t.get("genres") and not has_term(t["title"], c["title_words"]):
            return "nothing known about how it sounds"       # never a blind pick; the mood searches come next
        if t["audio_id"] in [h.get("audio_id") for h in history[-c["repeat_after_posts"]:]]:
            if (t.get("performance") or 0) < c["repeat_if_performance_at_least"]:
                return "used recently"
        return None

    # -- scoring
    def score(self, t, reel, history, total, index):
        c = self.c
        parts = {}
        rank_part = 1 - (t["rank"] - 1) / max(total, 1)
        known = t.get("known")
        fame = None if known is None else min(1.0, known / 60)
        if t["source"] == "trending":
            parts["trend"] = rank_part if fame is None else 0.5 * rank_part + 0.5 * fame
        genres = t.get("genres") or []
        in_title = has_term(t["title"], c["title_words"]) is not None
        matches = [m for m in (genre_match(g, c["genres"]) for g in genres) if m is not None]
        if t["source"].startswith("search:"):                # Instagram itself matched the track to this search
            matches.append(0.7)
        genre_score = max(matches) if matches else 0.25
        relevance = min(1.0, genre_score * 0.85 + (0.25 if in_title else 0))
        if looks_foreign(t["title"], c["languages"]):
            relevance *= 0.5
        if known is not None or matches or in_title:
            parts["relevance"] = relevance
        moods = genre_moods(genres) | set(text_moods(t["title"])) | (set(text_moods(t["source"][7:])) if t["source"].startswith("search:") else set())
        if moods:
            wanted = {m: max(reel["moods"].get(m, 0), 0.6 * c["moods"].get(m, 0)) for m in set(reel["moods"]) | set(c["moods"])}
            top = sorted(wanted.values(), reverse=True)[:2]
            hit = sorted((wanted.get(m, 0) for m in moods), reverse=True)[:2]
            parts["emotion"] = min(1.0, sum(hit) / (sum(top) or 1))
        elif known is not None:
            parts["emotion"] = 0.25
        if t.get("performance") is not None:
            parts["performance"] = t["performance"]
        recent = history[-c["artist_repeat_after_posts"]:]
        artist = plain(primary_artist(t["artist"]))
        if any(plain(primary_artist(h.get("artist"))) == artist for h in recent):
            parts["variety"] = 0.0
        else:
            used = [genre_key(g) for h in recent for g in (h.get("genres") or [])[:1]]
            same = sum(1 for g in used if genres and g == genre_key(genres[0]))
            parts["variety"] = 1 - same / max(len(recent), 1)
        weights = dict(c["weights"])
        if index[1] >= c["min_reels_to_raise_performance_weight"]:
            extra = max(0.0, c["raised_performance_weight"] - weights["performance"])
            rest = 1 - weights["performance"]
            weights = {k: (v if k == "performance" else v * (rest - extra) / rest) for k, v in weights.items()}
            weights["performance"] += extra
        live = sum(weights[k] for k in parts)
        total_score = sum(weights[k] * v for k, v in parts.items()) / live
        return round(total_score, 4), {k: round(v, 3) for k, v in parts.items()}

    def _measure(self, tracks, index):
        """adds what is known about each song: genres and reach of the artist, and past performance here"""
        known = self.cache.setdefault("artists", {})
        missing = [t for t in tracks if t["audio_type"] != "original_sound" and plain(primary_artist(t["artist"])) not in known]
        if missing:
            try:
                if not self.facts_down:
                    known.update(self.facts_fn(missing))
            except Exception as error:
                self.facts_down = True                       # one failure is enough: don't ask again in this run
                self.log(f"  music: artist facts unavailable ({str(error)[:200]}); scoring without them")
        out = []
        for t in tracks:
            fact = known.get(plain(primary_artist(t["artist"]))) if t["audio_type"] != "original_sound" else None
            t = {**t, "known": fact["known"] if fact else None, "genres": fact["genres"] if fact else []}
            keys = [("song", t["audio_id"]), ("artist", plain(primary_artist(t["artist"])))] + [("genre", genre_key(g)) for g in t["genres"]]
            t["performance"] = next((index[0][k] for k in keys if k in index[0]), None)
            out.append(t)
        return out

    def rank(self, tracks, reel, history, index, tier):
        picked = []
        for t in self._measure(tracks, index):
            why = self.reject(t, reel, history)
            if why:
                continue
            score, parts = self.score(t, reel, history, len(tracks), index)
            picked.append({**t, "score": score, "parts": parts, "tier": tier})
        return sorted(picked, key=lambda t: -t["score"])

    def plan(self, ig_user_id, reel, history=(), insights=()):
        """Best choices first, across the tiers. Any problem shortens the list; it never raises."""
        c, limit, choices = self.c, self.c["max_attempts"], []
        history = [h for h in history if h.get("audio_id")]
        if c.get("style"):
            reel = {**reel, "moods": dict(c["moods"])}         # the founder's sound for this format outranks the script's mood
        index = performance_index(history, insights, c["min_reels_for_performance"])
        voice = reel["kind"] in ("voiceover", "tutorial")

        def tier(name, fetch, floor):
            if len(choices) >= limit:
                return
            try:
                ranked = self.rank(fetch(), reel, history, index, name)
            except Exception as error:
                self.log(f"  music: {name} unavailable: {str(error)[:200]}")
                return
            fresh = [t for t in ranked if t["score"] >= floor and t["audio_id"] not in {x["audio_id"] for x in choices}]
            choices.extend(fresh[:limit - len(choices)])

        def library():
            best = sorted(c["searches"], key=lambda q: -sum(reel["moods"].get(m, 0) for m in text_moods(q)))
            rows = []
            for q in best[:2]:
                rows += self._fetch(ig_user_id, "music", query=q)
            seen = set()                                      # two searches can share a track; keep Instagram's order
            return [r for r in rows if not (r["audio_id"] in seen or seen.add(r["audio_id"]))]

        def wanted():
            return self.wanted(ig_user_id)

        if c.get("wanted"):                                   # songs named by the founder, the day Instagram licenses them
            tier("wanted", wanted, 0.0)
        tier("trending", lambda: self.trending(ig_user_id, "music"), c["min_score"])
        if not voice or c["original_sounds_under_voice"]:     # creators' sounds usually contain talking
            tier("original_sound", lambda: [t for t in self.trending(ig_user_id, "original_sound")
                                            if not re.match(r"(original audio|audio original)", plain(t["title"]))], c["min_score"])
        if len(choices) < limit:
            tier("library", library, 0.0)
        level = volumes(c, reel["kind"])
        return [{**t, **level} for t in choices]


def audio_configuration(choice):
    return json.dumps({"audio_id": choice["audio_id"], "audio_volume": choice["audio_volume"], "video_volume": choice["video_volume"]})


def record(choice, config):
    """What is stored with the post: facts the API gave, how it was chosen, and how loud it is."""
    keys = ("audio_id", "title", "artist", "audio_type", "duration", "is_ads_eligible", "source", "rank", "genres", "known",
            "tier", "score", "parts", "audio_volume", "video_volume")
    return {"attached": True, "profile": config["profile"], "style": config.get("style"), **{k: choice.get(k) for k in keys}}
