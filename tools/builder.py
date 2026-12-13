"""通用视频构建与合成脚本：并行渲染全部场景 → 拼接视频轨 / 精确对齐音轨 / 导出 SRT / 合成成片。

每个选题的 build.py 只需几行即可复用：
    from tools.builder import build_cli
    build_cli(
        name="my_topic",
        scenes=["S1Intro", ...],
        scene_file=Path(__file__).parent / "scenes.py",
        app_dir=Path(__file__).parent,
    )
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable, Sequence

from tools.tts import REPO_ROOT

MusicRenderer = Callable[[Path, dict[str, float]], Path]
QDIR = {"l": "480p15", "m": "720p30", "h": "1080p60", "k": "2160p60"}


def _run(cmd, **kw):
    print("$", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True, **kw)


def _stream_duration(p: Path, kind: str = "v:0") -> float:
    return float(
        subprocess.run(
            [
                "ffprobe", "-v", "error", "-select_streams", kind,
                "-show_entries", "stream=duration",
                "-of", "default=nw=1:nk=1", str(p),
            ],
            capture_output=True, text=True, check=True,
        ).stdout
    )


def _srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _chapter_time(t: float) -> str:
    sec = int(round(t))
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def _render_scene(
    scene: str,
    scene_file: Path,
    app_dir: Path,
    q: str,
    no_burn_subs: bool = False,
    extra_env: dict[str, str] | None = None,
) -> None:
    log = app_dir / "build" / "logs" / f"{scene}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    # 确保子进程中可直接 import tools.*
    prev_py = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = f"{REPO_ROOT}{os.pathsep}{prev_py}" if prev_py else str(REPO_ROOT)
    if no_burn_subs:
        env["MANIM_NO_BURN_SUBS"] = "1"
    if extra_env:
        env.update(extra_env)
    with log.open("w", encoding="utf-8") as f:
        subprocess.run(
            [sys.executable, "-m", "manim", f"-q{q}", str(scene_file), scene],
            cwd=app_dir, env=env, stdout=f, stderr=subprocess.STDOUT, check=True,
        )
    print("rendered", scene)


def build_video(
    *,
    name: str,
    scenes: Sequence[str],
    scene_file: Path,
    app_dir: Path,
    q: str = "m",
    skip_render: bool = False,
    no_burn_subs: bool = False,
    jobs: int = 3,
    out_dir: Path | None = None,
    artifact_dir: Path | None = None,
    tts_engine: str | None = None,
    tts_voice: str | None = None,
    volc_resource: str | None = None,
    chapters: dict[str, str] | None = None,
    embed_navigation: bool = False,
    music: MusicRenderer | None = None,
) -> None:
    app_dir = app_dir.resolve()
    scene_file = scene_file.resolve()
    # 指定统一产物目录时，Manim 分段、构建缓存和成片均放在该目录下。
    work_dir = artifact_dir.resolve() if artifact_dir is not None else app_dir
    default_out = work_dir if artifact_dir is not None else app_dir / "output"
    target_out = out_dir if out_dir is not None else default_out
    if not target_out.is_absolute():
        target_out = app_dir / target_out

    build_dir = work_dir / "build"
    subs_dir = build_dir / ("subs" if target_out == default_out else f"subs_{target_out.name}")
    extra_env: dict[str, str] = {"MANIM_SUBS_DIR": str(subs_dir)}
    if tts_engine:
        extra_env["MANIM_TTS_ENGINE"] = tts_engine
    if tts_voice:
        extra_env["MANIM_TTS_VOICE"] = tts_voice
    if volc_resource:
        extra_env["MANIM_VOLC_RESOURCE"] = volc_resource

    if not skip_render:
        with ThreadPoolExecutor(jobs) as ex:
            list(
                ex.map(
                    lambda s: _render_scene(s, scene_file, work_dir, q, no_burn_subs, extra_env),
                    scenes,
                )
            )

    stem = scene_file.stem
    media_dir = work_dir / "media" / "videos" / stem / QDIR[q]
    vids = [media_dir / f"{s}.mp4" for s in scenes]
    wavs = [media_dir / f"{s}.wav" for s in scenes]
    vdurs = [_stream_duration(v, "v:0") for v in vids]
    target_out.mkdir(parents=True, exist_ok=True)
    build_dir.mkdir(parents=True, exist_ok=True)

    # 1) 独立纯视频轨（无损流拷贝拼接）
    lst = build_dir / "concat.txt"
    lst.write_text("".join(f"file '{v}'\n" for v in vids), encoding="utf-8")
    video_only = target_out / f"{name}_video.mp4"
    _run([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
        "-an", "-c:v", "copy", video_only,
    ])

    # 2) 独立纯音轨：每段音频按对应视频精确时长补齐静音后无缝拼接，避免多段累加漂移
    inputs: list[str] = []
    flt: list[str] = []
    for idx, (w, v, d) in enumerate(zip(wavs, vids, vdurs)):
        src = w if w.exists() else v
        inputs += ["-i", str(src)]
        flt.append(
            f"[{idx}:a]aresample=48000,apad=whole_dur={d:.6f},atrim=0:{d:.6f},asetpts=PTS-STARTPTS[a{idx}]"
        )
    concat_in = "".join(f"[a{idx}]" for idx in range(len(scenes)))
    flt.append(f"{concat_in}concat=n={len(scenes)}:v=0:a=1[voice]")
    output_audio = "[voice]"
    if music:
        backing = music(subs_dir, dict(zip(scenes, vdurs)))
        inputs += ["-i", str(backing)]
        flt += [
            "[voice]pan=stereo|c0=c0|c1=c0[narration]",
            f"[{len(scenes)}:a]aresample=48000[backing]",
            "[narration][backing]amix=inputs=2:duration=first:normalize=0[mix]",
        ]
        output_audio = "[mix]"
    filter_str = ";".join(flt)

    audio_m4a = target_out / f"{name}_audio.m4a"
    audio_mp3 = target_out / f"{name}_audio.mp3"
    _run([
        "ffmpeg", "-y", "-loglevel", "error", *inputs,
        "-filter_complex", filter_str, "-map", output_audio,
        "-c:a", "aac", "-b:a", "192k", audio_m4a,
    ])
    _run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", audio_m4a,
        "-c:a", "libmp3lame", "-q:a", "2", audio_mp3,
    ])

    # 3) 独立字幕文件 + 章节时间戳：用每段视频轨的精确时长做时间轴偏移
    lines, chap_lines, n, offset = [], [], 1, 0.0
    chapter_times = []
    for s, d in zip(scenes, vdurs):
        if chapters and s in chapters:
            chap_lines.append(f"{_chapter_time(offset)} {chapters[s]}")
            chapter_times.append((offset, chapters[s]))
        cues = json.loads((subs_dir / f"{s}.json").read_text(encoding="utf-8"))["cues"]
        for c in cues:
            lines.append(
                f"{n}\n{_srt_time(offset + c['start'])} --> {_srt_time(offset + c['end'])}\n{c['text']}\n"
            )
            n += 1
        offset += d
    srt_file = target_out / f"{name}.srt"
    srt_file.write_text("\n".join(lines), encoding="utf-8")
    if chap_lines:
        chap_file = target_out / f"{name}_chapters.txt"
        chap_file.write_text("\n".join(chap_lines) + "\n", encoding="utf-8")

    # 4) 合成完整成片（视频轨 + 对齐后的音轨）
    full = target_out / f"{name}.mp4"
    streams = ["-i", video_only, "-i", audio_m4a]
    mapping = ["-map", "0:v:0", "-map", "1:a:0", "-c", "copy"]
    if embed_navigation and chapter_times:
        metadata = [";FFMETADATA1"]
        ends = [start for start, _ in chapter_times[1:]] + [offset]
        for (start, title), end in zip(chapter_times, ends):
            for char in "\\=;#\n":
                title = title.replace(char, "\\" + char)
            metadata.extend(["[CHAPTER]", "TIMEBASE=1/1000", f"START={round(start*1000)}",
                             f"END={round(end*1000)}", f"title={title}"])
        meta_path = subs_dir / "chapters.ffmeta"
        meta_path.write_text("\n".join(metadata) + "\n", encoding="utf-8")
        streams.extend(["-i", meta_path])
        mapping.extend(["-map_chapters", "2"])
    if embed_navigation and no_burn_subs and lines:
        subtitle_index = len(streams) // 2
        streams.extend(["-i", srt_file])
        mapping.extend(["-map", f"{subtitle_index}:s:0", "-c:s", "mov_text",
                        "-metadata:s:s:0", "language=zho", "-disposition:s:0", "default"])
    _run([
        "ffmpeg", "-y", "-loglevel", "error",
        *streams, *mapping, full,
    ])
    print(f"done: {target_out}  total {offset:.1f}s, {n - 1} cues")


def build_cli(
    *,
    name: str,
    scenes: Sequence[str],
    scene_file: Path,
    app_dir: Path,
    artifact_dir: Path | None = None,
    chapters: dict[str, str] | None = None,
    embed_navigation: bool = False,
    music: MusicRenderer | None = None,
) -> None:
    ap = argparse.ArgumentParser(description=f"构建 {name} 讲解视频")
    ap.add_argument("-q", default="m", choices=list(QDIR), help="画质: l=480p15, m=720p30, h=1080p60, k=2160p60")
    ap.add_argument("--skip-render", action="store_true", help="跳过 Manim 渲染，直接拼接已有分段")
    ap.add_argument("--no-burn-subs", action="store_true", help="输出独立 SRT，字幕不烧录到画面中")
    ap.add_argument("-j", type=int, default=3, help="并行渲染场景数")
    ap.add_argument("--out-dir", default=None, help=f"输出目录（默认 {artifact_dir or app_dir / 'output'}）")
    ap.add_argument("--tts-engine", default=None, choices=["edge", "volc", "deepseek"], help="TTS 引擎")
    ap.add_argument("--tts-voice", default=None, help="TTS 音色 ID")
    ap.add_argument("--volc-resource", default=None, help="火山引擎 Resource ID（默认 seed-tts-2.0）")
    args = ap.parse_args()

    build_video(
        name=name,
        scenes=scenes,
        scene_file=scene_file,
        app_dir=app_dir,
        artifact_dir=artifact_dir,
        q=args.q,
        skip_render=args.skip_render,
        no_burn_subs=args.no_burn_subs,
        jobs=args.j,
        out_dir=Path(args.out_dir) if args.out_dir else None,
        tts_engine=args.tts_engine,
        tts_voice=args.tts_voice,
        volc_resource=args.volc_resource,
        chapters=chapters,
        embed_navigation=embed_navigation,
        music=music,
    )
