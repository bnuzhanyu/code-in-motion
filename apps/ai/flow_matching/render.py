"""按成片字幕帧号渲染无声动画。"""

import argparse
import json
import av
import numpy as np
from examples import OUT, ASSETS
from script import APP, LINES, FPS
from simulation import toy, sevens


def render(chapter, start, seconds):
    timing = json.loads((APP / "timing.json").read_text())[chapter]
    cues = [
        dict(start=a / FPS, end=b / FPS, text=text)
        for (a, b), (text, _) in zip(timing["cues"], LINES[chapter], strict=True)
    ]
    first = round(start * FPS)
    last = (
        min(timing["frames"], first + round(seconds * FPS))
        if seconds
        else timing["frames"]
    )
    if not 0 <= first < last:
        raise ValueError("请检查章节内的开始时间和时长")
    if not all(
        (ASSETS / name).exists()
        for name in ("samples.npz", "switch.npy", "fields.npz", "digits.npz")
    ):
        raise SystemExit("请先运行 moons.py 和 digits.py")
    opening = OUT / "media/manim/videos/cover/1080p30/Opening.mp4"
    if (
        chapter == "E01"
        and first < 4 * FPS
        and (
            not opening.exists()
            or opening.stat().st_mtime < (ASSETS / "digits.npz").stat().st_mtime
        )
    ):
        import os, sys, subprocess

        env = dict(os.environ, PYTHONPATH=str(APP))
        subprocess.run(
            [
                sys.executable,
                "-m",
                "manim",
                "-r",
                "1920,1080",
                "--fps",
                "30",
                "--disable_caching",
                "--media_dir",
                str(OUT / "media/manim"),
                str(APP / "cover.py"),
                "Opening",
            ],
            cwd=OUT,
            env=env,
            check=True,
        )
    if chapter not in ("E01", "E02", "E09", "E12"):
        from cover import EQUATIONS, formulas

        if any(not (ASSETS / "math" / (key + ".png")).exists() for key in EQUATIONS):
            formulas()
    if not (ASSETS / "toy.npz").exists():
        toy()
    if chapter == "E12":
        sevens()
    from scenes import draw

    path = OUT / f"{chapter}_{first}_{last}.mp4"
    with av.open(str(path), "w") as video:
        stream = video.add_stream("libx264", rate=FPS)
        stream.width, stream.height, stream.pix_fmt = 1920, 1080, "yuv420p"
        for k in range(first, last):
            surface = draw(chapter, k, cues)
            pixels = np.frombuffer(surface.get_data(), np.uint8).reshape(1080, 1920, 4)
            frame = av.VideoFrame.from_ndarray(pixels, format="bgra")
            video.mux(stream.encode(frame))
        video.mux(stream.encode())
    print(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter", choices=LINES, nargs="?", default="E09")
    parser.add_argument("--start", type=float, default=0)
    parser.add_argument("--seconds", type=float, default=5, help="0 表示直到章节末尾")
    args = parser.parse_args()
    render(args.chapter, args.start, args.seconds)
