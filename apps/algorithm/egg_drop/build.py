"""在仓库根目录运行 .venv/bin/python apps/algorithm/egg_drop/build.py -j 4 --no-burn-subs"""
import os
import sys

from script import APP, CHAPTERS, OUTPUT, ROOT
from music import render as render_music

sys.path.insert(0, str(ROOT))
from tools.builder import build_cli

if __name__ == "__main__":
    os.environ.setdefault("MANIM_TTS_ENGINE", "volc")
    os.environ.setdefault("MANIM_TTS_VOICE", "zh_female_linjianvhai_uranus_bigtts")
    build_cli(name=APP.name, scenes=list(CHAPTERS), scene_file=APP / "scenes.py", artifact_dir=OUTPUT,
              app_dir=APP, chapters=CHAPTERS, embed_navigation=True, music=render_music)
