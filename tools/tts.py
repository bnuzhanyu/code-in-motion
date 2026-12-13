"""通用多引擎 TTS 合成与缓存（支持 edge-tts / 火山引擎 / DeepSeek）。

环境变量：
    MANIM_TTS_ENGINE     : edge（默认）| volc | deepseek
    MANIM_TTS_VOICE      : 音色 ID（默认 zh-CN-XiaoxiaoNeural）
    MANIM_VOLC_RESOURCE  : 火山引擎 Resource ID（默认 seed-tts-2.0）
    MANIM_TTS_DIR        : TTS 缓存目录（未指定选题时使用 <repo>/output/_shared/assets/tts）
    VOLC_API_KEY         : 火山引擎 API Key（也可放 .env 或 ~/.env/keys）
    DEEPSEEK_API_KEY     : DeepSeek API Key（也可放 .env 或 ~/.env/keys）
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
import subprocess
import time
import urllib.request
import wave
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent
RATE = "+0%"

# 按引擎维护的发音修正表，各选题可通过 register_tts_fixes() 追加多音字修正
_TTS_FIXES: dict[str, list[tuple[str, str]]] = {
    "edge": [],
    "volc": [],
    "deepseek": [],
}


def register_tts_fixes(engine: str, pairs: Iterable[tuple[str, str]]) -> None:
    """为指定 TTS 引擎注册发音替换规则（如多音字修正），不影响字幕文本。"""
    bucket = _TTS_FIXES.setdefault(engine.lower(), [])
    for pair in pairs:
        if pair not in bucket:
            bucket.append(pair)


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name) or default


def get_tts_dir() -> Path:
    return Path(_env("MANIM_TTS_DIR", default=str(REPO_ROOT / "output" / "_shared" / "assets" / "tts")))


def _load_key(name: str) -> str:
    val = os.environ.get(name)
    if val:
        return val
    for env_path in (REPO_ROOT / ".env", Path.cwd() / ".env", Path.home() / ".env" / "keys"):
        if env_path.is_file():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line.startswith(f"{name}="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError(f"Missing API key: {name}")


def audio_duration(path: Path) -> float:
    out = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1", str(path),
        ],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def _normalize_tts(text: str, engine: str) -> str:
    for src, dst in _TTS_FIXES.get(engine, ()):
        text = text.replace(src, dst)
    return text


def _synth_edge(text: str, out_path: Path, voice: str) -> None:
    import edge_tts

    async def _run():
        await edge_tts.Communicate(text, voice, rate=RATE).save(str(out_path))

    asyncio.run(_run())


def _synth_volc(text: str, out_path: Path, voice: str, resource_id: str) -> None:
    api_key = _load_key("VOLC_API_KEY")
    req = urllib.request.Request(
        "https://openspeech.bytedance.com/api/v3/tts/unidirectional",
        data=json.dumps({
            "user": {"uid": "manimlearn"},
            "req_params": {
                "text": text,
                "speaker": voice,
                "audio_params": {"format": "mp3", "sample_rate": 24000},
            },
        }).encode("utf-8"),
        headers={
            "x-api-key": api_key,
            "X-Api-Resource-Id": resource_id,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        raw = resp.read().decode("utf-8", "replace")
    chunks = []
    last_msg = None
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line)
        if obj.get("data"):
            chunks.append(base64.b64decode(obj["data"]))
        else:
            last_msg = obj
    if not chunks:
        raise RuntimeError(f"Volcengine TTS returned no audio: {last_msg}")
    out_path.write_bytes(b"".join(chunks))


def _synth_deepseek(text: str, out_path: Path, voice: str) -> None:
    api_key = _load_key("DEEPSEEK_API_KEY")
    req = urllib.request.Request(
        "https://api.deepseek.com/v1/tools/tts",
        data=json.dumps({"text": text, "voice_id": voice, "format": "wav"}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    if len(data) < 100:
        raise RuntimeError(f"DeepSeek TTS returned invalid audio ({len(data)} bytes)")
    out_path.write_bytes(data)


def tts(text: str, *, tempo: float = 1.0) -> tuple[Path, float]:
    """合成语音并按内容哈希缓存，返回 (音频路径, 时长秒)。"""
    tts_dir = get_tts_dir()
    tts_dir.mkdir(parents=True, exist_ok=True)

    engine = _env("MANIM_TTS_ENGINE", "edge").lower()
    voice = _env("MANIM_TTS_VOICE", "zh-CN-XiaoxiaoNeural")
    volc_resource = _env("MANIM_VOLC_RESOURCE", "seed-tts-2.0")

    spoken_tts = _normalize_tts(text, engine)
    if engine == "edge":
        cache_sig = f"{voice}|{RATE}|{spoken_tts}"
        ext = ".mp3"
    elif engine == "volc":
        cache_sig = f"volc|{volc_resource}|{voice}|{spoken_tts}"
        ext = ".mp3"
    elif engine == "deepseek":
        cache_sig = f"deepseek|{voice}|{spoken_tts}"
        ext = ".wav"
    else:
        raise ValueError(f"Unknown TTS engine: {engine}")

    key = hashlib.md5(cache_sig.encode()).hexdigest()[:16]
    audio = tts_dir / f"{key}{ext}"
    meta = tts_dir / f"{key}.json"
    if not (audio.exists() and meta.exists()):
        tmp = tts_dir / f"{key}.{os.getpid()}.tmp{ext}"
        for attempt in range(4):
            try:
                if engine == "edge":
                    _synth_edge(spoken_tts, tmp, voice)
                elif engine == "volc":
                    _synth_volc(spoken_tts, tmp, voice, volc_resource)
                elif engine == "deepseek":
                    _synth_deepseek(spoken_tts, tmp, voice)
                break
            except Exception:  # 网络抖动重试
                if tmp.exists():
                    tmp.unlink()
                if attempt == 3:
                    raise
                time.sleep(1.0 * (attempt + 1))
        dur = audio_duration(tmp)
        tmp.replace(audio)
        meta.write_text(
            json.dumps({"engine": engine, "voice": voice, "text": spoken_tts, "duration": dur},
                       ensure_ascii=False),
            encoding="utf-8",
        )
    if tempo == 1.0:
        return audio, json.loads(meta.read_text(encoding="utf-8"))["duration"]
    # 在排动画和字幕时间轴前调速，保留原音高和原始合成缓存。
    paced = audio.with_suffix(f".{tempo:g}x.wav")
    if not paced.exists():
        tmp = paced.with_suffix(f".{os.getpid()}.tmp.wav")
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", str(audio),
            "-af", f"atempo={tempo}", str(tmp),
        ], check=True)
        tmp.replace(paced)
    with wave.open(str(paced), "rb") as f:
        return paced, f.getnframes() / f.getframerate()
