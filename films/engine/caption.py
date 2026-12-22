"""Caption standard for The Dating Lens films (founder, 2026-12-22), enforced before a film can be queued.

Instagram (2026): at most 5 hashtags per Reel, counted across caption and comments; search reads caption keywords;
hashtags belong in the caption. Only the first ~125 characters show before "more".

meta.json fields:
  hook      first line, <= 125 chars, says what the viewer gets and contains the main search phrase
  body      1-3 short lines, natural language with the words people search ("texting", "first date", ...)
  cta       one line inviting a save, a send or a follow (one action, not three)
  hashtags  3-5: #thedatinglens + the topic tag + 1-2 niche tags + at most 1 broad tag; lower case, no repeats
  keywords  2-4 search phrases that must appear in hook/body (checked, not printed)
The disclaimer "Educational content, not therapy." is added automatically.
(Older metas with a single "caption" string are still accepted if they pass the same checks.)
"""
import re

DISCLAIMER = "Educational content, not therapy."
BROAD = {"#love", "#relationships", "#dating", "#datingadvice", "#relationshipgoals", "#couple", "#viral", "#reels",
         "#explore", "#fyp", "#instagood"}
BANNED = re.compile(r"\b(guarantee|100 ?%|always works|never fails|manipulat|make (her|him|them) (chase|obsess|jealous)|alpha|"
                    r"sex(ual|y)?|hook ?up|nudes?)\b", re.I)


def compose(meta):
    if meta.get("hook"):
        parts = [meta["hook"].strip()] + [l.strip() for l in meta.get("body", []) if l.strip()] + [meta["cta"].strip(), DISCLAIMER]
        text = "\n\n".join(parts)
    else:
        text = meta["caption"].strip()
        if DISCLAIMER not in text:
            text += "\n\n" + DISCLAIMER
    tags = " ".join(meta.get("hashtags", []))
    return (text + ("\n\n" + tags if tags else "")).strip()


def lint(meta):
    """problems with the caption (empty list = passes)."""
    p = []
    cap = compose(meta)
    first = cap.split("\n", 1)[0]
    if len(first) > 125:
        p.append(f"first line is {len(first)} chars (max 125 before 'more')")
    if len(cap) > 2200:
        p.append(f"caption is {len(cap)} chars (Instagram max 2200)")
    if not 150 <= len(cap) <= 900:
        p.append(f"caption length {len(cap)} outside the house range 150-900")
    tags = meta.get("hashtags", [])
    if not 3 <= len(tags) <= 5:
        p.append(f"{len(tags)} hashtags (need 3-5; Instagram allows 5)")
    if "#thedatinglens" not in tags:
        p.append("missing #thedatinglens")
    if len(set(t.lower() for t in tags)) != len(tags):
        p.append("repeated hashtag")
    for t in tags:
        if not re.fullmatch(r"#[a-z0-9_]{3,30}", t):
            p.append(f"hashtag not lower-case/clean: {t}")
    if sum(t in BROAD for t in tags) > 1:
        p.append("more than one broad hashtag; use niche tags")
    body_tags = re.findall(r"#\w+", cap.rsplit("\n\n", 1)[0]) if tags else re.findall(r"#\w+", cap)
    if body_tags:
        p.append("hashtags inside the text; keep them only on the last line")
    if DISCLAIMER not in cap:
        p.append("missing disclaimer")
    if BANNED.search(cap):
        p.append(f"tone/claim not allowed: {BANNED.search(cap).group(0)!r}")
    if meta.get("hook"):
        if not meta.get("cta"):
            p.append("missing cta line")
        text = (meta["hook"] + " " + " ".join(meta.get("body", []))).lower()
        missing = [k for k in meta.get("keywords", []) if k.lower() not in text]
        if not 2 <= len(meta.get("keywords", [])) <= 4:
            p.append("need 2-4 search keywords")
        if missing:
            p.append(f"keywords not in hook/body: {missing}")
    return p
