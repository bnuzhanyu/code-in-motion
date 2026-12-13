"""分章旁白。竖线右边可单独指定合成读法。"""
from pathlib import Path

APP = Path(__file__).resolve().parent
ROOT = APP.parents[2]
OUTPUT = ROOT / "output" / APP.name
ASSETS = OUTPUT / "assets"

TEMPO = 1.08
CHAPTERS = {}
LINES = {}
for group in (APP / "narration.txt").read_text().strip().split("\n\n"):
    header, *lines = group.splitlines()
    name, title = header.removeprefix("# ").split(" ", 1)
    CHAPTERS[name] = title
    LINES[name] = [(line.split("|")[-1], line.split("|")[0]) for line in lines]
