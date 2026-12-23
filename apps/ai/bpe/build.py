"""Local 1080p render. Use the local score and lossless voice stems."""

import sys
from concurrent.futures import ProcessPoolExecutor

from script import APP, BOOK, CHAPTERS, FPS, MEDIA, META, OUT, ROOT, SUBS

sys.path.insert(0, str(ROOT))
from tools import builder


def render(name):
    import av
    import numpy as np
    from scenes import draw

    MEDIA.mkdir(parents=True, exist_ok=True)
    path = MEDIA / (name + ".mp4")
    tmp = path.with_suffix(".tmp.mp4")
    with av.open(str(tmp), "w") as out:
        s = out.add_stream("libx264", rate=FPS)
        s.width, s.height, s.pix_fmt = 1920, 1080, "yuv420p"
        s.options = {
            "preset": "veryfast",
            "crf": "16",
            "tune": "animation",
            "threads": "4",
            "g": "60",
        }
        for k in range(META[name]["frames"]):
            page = draw(name, k)
            raw = np.frombuffer(page.s.get_data(), np.uint8).reshape(1080, 1920, 4)
            f = av.VideoFrame.from_ndarray(raw, format="bgra")
            f.pts = k
            for packet in s.encode(f):
                out.mux(packet)
        for packet in s.encode():
            out.mux(packet)
    tmp.replace(path)
    print("rendered", name, flush=True)


def mix():
    if any(not (MEDIA / f"{key}.wav").is_file() for key in BOOK):
        raise FileNotFoundError(
            "Missing local voice stems. Use render for silent chapter videos."
        )
    q = "1080p30"
    builder.QDIR[q] = q
    builder.build_video(
        name="bpe",
        scenes=BOOK,
        scene_file=APP / "scenes.py",
        app_dir=APP,
        artifact_dir=OUT,
        chapters=CHAPTERS,
        embed_navigation=True,
        q=q,
        skip_render=True,
        music=(lambda folder, _: folder / "background.wav")
        if (SUBS / "background.wav").is_file()
        else None,
    )


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    names = [BOOK[int(x) - 1] for x in sys.argv[2:]] or BOOK
    if mode in ["all", "render"]:
        with ProcessPoolExecutor(3) as pool:
            list(pool.map(render, names))
    if mode in ["all", "mix"]:
        mix()
