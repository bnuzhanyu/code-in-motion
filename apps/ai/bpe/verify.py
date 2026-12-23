"""Check the finished MP4, compare every cue, and collect frames at chapter cuts."""

import json
import re
import subprocess
import wave

import av
import numpy as np
from PIL import Image
from script import BUILD, CHAPTERS, END, FPS, LINES, MEDIA, META, OUT, SR, SUBS


def pcm(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2")


movie = OUT / "bpe.mp4"
probe = json.loads(
    subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-of",
            "json",
            "-show_streams",
            "-show_chapters",
            movie,
        ]
    )
)
assert not any(x["codec_type"] == "subtitle" for x in probe["streams"])
video, audio = probe["streams"][:2]
assert (
    video["width"] == 1920
    and video["height"] == 1080
    and video["r_frame_rate"] == "30/1"
)
assert audio["codec_name"] == "aac" and audio["channels"] == 2
assert abs(float(audio["duration"]) - float(video["duration"])) < 1 / FPS
assert len(probe["chapters"]) == len(CHAPTERS)
(BUILD / "probe.json").write_text(json.dumps(probe, ensure_ascii=False, indent=2))

srt = (OUT / "bpe.srt").read_text().strip().split("\n\n")


def seconds(timestamp):
    h, m, s, ms = map(int, re.split("[:,]", timestamp))
    return h * 3600 + m * 60 + s + ms / 1000


offset = n = 0
added = META["S7Custom"]
samples = [round(t * FPS) for t in [4, 197, 315, 475, 629, 1159]] + [
    added["start"] + round(FPS * (c["start"] + 0.81 * (c["end"] - c["start"])))
    for i, c in enumerate(added["cues"])
    if i in [6, 13, 25, 33, 37, 40, 43, 46, 48, 49, 55, 58]
]
samples.sort()

cuts = []
midpoints = set()
last = 0
for j, (name, title) in enumerate(CHAPTERS.items()):
    timing = json.loads((SUBS / (name + ".json")).read_text())
    chapter = probe["chapters"][j]
    assert chapter["tags"]["title"] == title
    assert abs(float(chapter["start_time"]) - offset / FPS) < 0.001
    if j:
        cuts.extend([offset - 1, offset])
    assert "".join(c["text"] for c in timing["cues"]).replace(" ", "") == "".join(
        line[0] for line in LINES[name]
    ).replace(" ", "")
    for i, cue in enumerate(timing["cues"]):
        ident, times, txt = srt[n].splitlines()
        start, end = map(seconds, times.split(" --> "))
        assert int(ident) == n + 1 and last <= start < end
        assert txt == cue["text"]
        assert (
            max(
                abs(start - offset / FPS - cue["start"]),
                abs(end - offset / FPS - cue["end"]),
            )
            < 0.001
        )
        last = end
        n += 1
        midpoints.add(round((start + end) * FPS / 2))
    offset += timing["frames"]
assert n == len(srt) and offset == int(video["nb_frames"])
sheet = Image.new("RGB", (1920, 2160))
transitions = Image.new("RGB", (960, 270 * (len(CHAPTERS) - 1)))
frames = 0
with av.open(str(movie)) as handle:
    for frame in handle.decode(video=0):
        assert abs(frame.time - frames / FPS) < 0.001
        assert (
            np.frombuffer(frame.planes[0], dtype=np.uint8)
            .reshape(-1, frame.planes[0].line_size)[945:1080, :1920]
            .max()
            < 110
        ), frames
        if frames in samples or frames in cuts or frames in midpoints:
            im = frame.to_image()
            if frames in samples:
                j = samples.index(frames)
                sheet.paste(im.resize((640, 360)), (640 * (j % 3), 360 * (j // 3)))
            if frames in cuts:
                j = cuts.index(frames)
                transitions.paste(
                    im.resize((480, 270)), (480 * (j % 2), 270 * (j // 2))
                )
            if frames in midpoints:
                assert (np.asarray(im)[950:1035, 160:1760, 0] > 200).sum() == 0
            assert (np.asarray(im)[200:889, 90:1820, 1] > 148).sum() > 1500
        frames += 1
assert frames == offset
sheet.save(OUT / "keyframes.jpg", quality=94)
transitions.save(BUILD / "cuts.jpg", quality=90)
print(frames, n, video["duration"], audio["duration"], len(cuts), "cut frames")
assert "\n".join(srt).count(END) == 2
mix = np.frombuffer(
    subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            movie,
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(SR),
            "-f",
            "f32le",
            "-",
        ]
    ),
    "<f4",
)
corr = []
for name, timing in META.items():
    start = timing["start"] * SR // FPS
    new = pcm(MEDIA / (name + ".wav"))
    for c in timing["cues"]:
        a, b = [round(c[k] * SR) for k in ("start", "end")]
        corr.append(np.corrcoef(new[a:b], mix[start + a : start + b])[0, 1])
print("voice clips", len(corr), "mix correlation", min(corr), np.median(corr))
assert min(corr) > 0.85
for title in ["bpe", "custom_tokens", "warmup"]:
    scan = (BUILD / (title + ".scan")).read_text()
    assert "black_start" not in scan and "silence_start" not in scan
    print(
        title,
        scan.split("Integrated loudness:")[-1][:43],
        scan.split("True peak:")[-1][:42],
    )
for title in ["custom_tokens", "warmup"]:
    preview = OUT / (title + ".mp4")
    segments = json.loads((BUILD / (title + ".json")).read_text())
    with av.open(str(preview)) as c:
        assert not c.streams.subtitles
        v = c.streams.video[0]
        a = c.streams.audio[0]
        assert v.frames == sum(end - start for start, end in segments)
        assert abs(float(a.duration * a.time_base) - v.frames / FPS) < 1 / FPS
        print(title, v.frames, v.frames / FPS)
        for frame in c.decode(video=0):
            assert (
                np.frombuffer(frame.planes[0], dtype=np.uint8)
                .reshape(-1, frame.planes[0].line_size)[945:1080, :1920]
                .max()
                < 110
            )
    short = np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                preview,
                "-vn",
                "-ac",
                "1",
                "-ar",
                str(SR),
                "-f",
                "f32le",
                "-",
            ]
        ),
        "<f4",
    )
    expected = []
    offset = 0
    for a, b in segments:
        u, v = a * 800, b * 800
        r = np.corrcoef(short[offset : offset + v - u], mix[u:v])[0, 1]
        print(a / FPS, b / FPS, "preview correlation", r)
        assert r > 0.95
        # Compare half-open intervals at SRT precision. Frame 30703 is
        # 1023.433333... s, recorded as 1023.433 s in the next chapter.
        clip_start, clip_end = round(a / FPS, 3), round(b / FPS, 3)
        for entry in srt:
            _, times, txt = entry.splitlines()
            t1, t2 = map(seconds, times.split(" --> "))
            if t1 < clip_end and t2 > clip_start:
                expected.append(
                    (
                        max(t1 - clip_start, 0) + offset / SR,
                        min(t2, clip_end) - clip_start + offset / SR,
                        txt,
                    )
                )
        offset += v - u
    sidecar = preview.with_suffix(".srt").read_text().strip().split("\n\n")
    for idx, (entry, (t1, t2, script)) in enumerate(
        zip(sidecar, expected, strict=True), 1
    ):
        ident, times, txt = entry.splitlines()
        start, end = map(seconds, times.split(" --> "))
        assert (
            ident == str(idx)
            and txt == script
            and max(abs(start - t1), abs(end - t2)) < 0.0011
        )
    print("sidecar", len(sidecar))
