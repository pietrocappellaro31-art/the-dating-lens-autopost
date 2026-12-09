#!/usr/bin/env python3
"""Refuses to let private material into this PUBLIC repo. CI runs it on every push."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_MEDIA = re.compile(r"^(TDL-\d{4}(\.mp4|_cover\.jpg)|selftest\.jpg|README\.md)$")
SECRET = re.compile(r"(IGAA[A-Za-z0-9_-]{20,}|EAA[A-Za-z0-9]{40,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY)")
FORBIDDEN_EXT = {".wav", ".srt", ".env", ".key", ".pem", ".sqlite", ".db", ".docx", ".xlsx", ".csv"}
LOCAL_ONLY = {"06_Production", "07_Distribution", "_media", "04_Audio", ".venv", "10_Automation"}
problems = []
for f in ROOT.rglob("*"):
    if not f.is_file() or ".git" in f.parts:
        continue
    rel = f.relative_to(ROOT)
    if rel.parts[0] in LOCAL_ONLY or "__pycache__" in rel.parts or (rel.parts[0] == "01_Brand" and "fonts" in rel.parts):
        continue          # gitignored build/working dirs; the media branch is checked by produce.py
    if rel.parts[0] == "media" and f.name != ".gitkeep" and not ALLOWED_MEDIA.match(f.name):
        problems.append(f"unexpected media file: {rel}")
    if rel.parts[0] == "build" and len(rel.parts) > 2 and rel.parts[1] == "captions" and f.suffix != ".txt" and f.name != "README.md":
        problems.append(f"captions must be .txt: {rel}")
    if f.suffix.lower() in FORBIDDEN_EXT:
        problems.append(f"forbidden file type: {rel}")
    if f.stat().st_size > 50_000_000:
        problems.append(f"file too large (>50 MB): {rel}")
    if f.suffix in {".py", ".json", ".yml", ".yaml", ".md", ".txt"} and SECRET.search(f.read_text(errors="ignore")):
        problems.append(f"possible secret in {rel}")
if problems:
    print("NOT CLEAN:\n  " + "\n  ".join(problems)); sys.exit(1)
print("clean")
