"""Shared paths, config loading and small helpers for The Dating Lens engine."""
import json
import math
import os
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[2]          # 05_Video_Engine
ROOT = ENGINE.parent                                   # The Dating Lens/
CONFIG = ENGINE / "Configuration"


def load_brand():
    with open(CONFIG / "brand.json") as f:
        return json.load(f)


def load_schema():
    with open(CONFIG / "video.schema.json") as f:
        return json.load(f)


def resolve_font(candidates):
    for c in candidates:
        p = Path(c)
        if not p.is_absolute():
            p = ROOT / p
        if p.exists():
            return str(p)
    raise FileNotFoundError(f"No font found among {candidates}. Run setup_mac.sh to download brand fonts.")


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def video_dir(vid):
    return ROOT / "06_Production" / "Drafts" / vid


def script_path(vid):
    return ROOT / "03_Content" / "Scripts" / f"{vid}.json"


def which(cmd):
    for d in os.environ.get("PATH", "").split(os.pathsep):
        p = Path(d) / cmd
        if p.exists() and os.access(p, os.X_OK):
            return str(p)
    return None
