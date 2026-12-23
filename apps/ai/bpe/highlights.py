"""Create the new chapter excerpt with matching sidecars."""

import json
import subprocess
import sys
from math import ceil

from script import BOOK, BUILD, FPS, META, OUT, ROOT, SUBS

sys.path.insert(0, str(ROOT))
from tools.builder import _srt_time

last = len(META[BOOK[6]]["cues"]) - 1
CLIPS = {"warmup": [(7, 28, last)], "custom_tokens": [(7, 0, last)]}


def make(title, clips):
    film = OUT / "bpe.mp4"
    args = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    filters, order, segments, lines = [], [], [], []
    offset = 0
    for n, (j, a, b) in enumerate(clips):
        name = BOOK[j - 1]
        data = META[name]
        start = data["start"] + ceil(data["cues"][a]["start"] * FPS)
        end = min(
            data["start"] + data["frames"],
            data["start"] + data["frames"]
            if b == len(data["cues"]) - 1
            else data["start"] + round(data["cues"][b]["end"] * FPS) + 3,
        )
        length = (end - start) / FPS
        segments.append([start, end])
        args += ["-ss", str(start / FPS), "-t", str(length), "-i", str(film)]
        filters += [
            f"[{n}:v]setpts=PTS-STARTPTS[v{n}]",
            f"[{n}:a]aresample=48000,atrim=end_sample={(end - start) * 1600},afade=t=in:d=0.008,afade=t=out:st={length - 0.07}:d=0.06,asetpts=PTS-STARTPTS[a{n}]",
        ]
        order.append(f"[v{n}][a{n}]")
        for c in json.loads((SUBS / (name + ".json")).read_text())["cues"]:
            u = max(0, c["start"] + (data["start"] - start) / FPS)
            v = min(length, c["end"] + (data["start"] - start) / FPS)
            if v > u:
                assert v - u > 0.85
                lines.append(
                    f"{len(lines) + 1}\n{_srt_time(offset / FPS + u)} --> {_srt_time(offset / FPS + v)}\n{c['text']}\n"
                )
        offset += end - start
    filters += ["".join(order) + f"concat=n={len(clips)}:v=1:a=1[v][a]"]
    subprocess.run(
        args
        + [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-map_chapters",
            "-1",
            "-c:v",
            "libx264",
            "-r",
            "30",
            "-preset",
            "veryfast",
            "-crf",
            "16",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(OUT / (title + ".mp4")),
        ],
        check=True,
    )
    (OUT / (title + ".srt")).write_text("\n".join(lines))
    (BUILD / (title + ".json")).write_text(json.dumps(segments))
    print(title, offset, offset / FPS, len(lines))


if __name__ == "__main__":
    for title, clips in CLIPS.items():
        make(title, clips)
