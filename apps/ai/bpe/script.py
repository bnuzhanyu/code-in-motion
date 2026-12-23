"""Timeline and chapter assets for the new cut."""

import json
from pathlib import Path

APP = Path(__file__).resolve().parent
ROOT = APP.parents[2]
OUT = ROOT / "output" / APP.name
BUILD = OUT / "build"
ASSETS = OUT / "assets"
SUBS = BUILD / "subs"
MEDIA = OUT / "media/videos/scenes/1080p30"
FPS = 30
SR = 24000
END = "<|endoftext|>"
CHAPTERS = {}
LINES = {}
for group in (APP / "narration.txt").read_text().strip().split("\n\n"):
    h, *lines = group.splitlines()
    key, title = h[2:].split(" ", 1)
    CHAPTERS[key] = title
    LINES[key] = [line.split("｜") for line in lines]
BOOK = list(CHAPTERS)
META = {}
offset = 0
for name, timing in json.loads((APP / "timing.json").read_text()).items():
    cues = [
        {"start": a / SR, "end": b / SR, "text": line[0]}
        for (a, b), line in zip(timing["samples"], LINES[name], strict=True)
    ]
    META[name] = {"start": offset, "frames": timing["frames"], "cues": cues}
    offset += timing["frames"]
assert list(META) == BOOK
