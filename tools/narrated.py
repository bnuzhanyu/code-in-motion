"""通用配音 + 字幕 Manim Scene 基类。

特性：
- NarratedScene.voice(spoken, sub=None): 上下文管理器
    * 自动合成并把音频加入场景音轨（绕过 Manim CE 局部动画缓存导致 add_sound 被静默跳过的 bug）
    * 底部显示自动折行字幕（可通过 MANIM_NO_BURN_SUBS=1 关闭画面烧录，仅导出 SRT）
    * 退出时若动画比语音短，自动 wait 补齐
    * 场景结束时将字幕时间轴写入 <SUBS_DIR>/<SceneName>.json
- NarratedScene.say(spoken, *anims, sub=None): 一句话 + 同步动画的快捷封装
"""
from __future__ import annotations

import json
import os
from contextlib import contextmanager
from pathlib import Path

from manim import (
    BLACK,
    DOWN,
    WHITE,
    FadeOut,
    Scene,
    SurroundingRectangle,
    Text,
    VGroup,
    config,
)

from tools.tts import REPO_ROOT, register_tts_fixes, tts  # noqa: F401

GAP = 0.35  # 每句话之后的默认停顿（秒）
FONT = "PingFang SC"


def configure_output(output: Path) -> None:
    """让单独渲染与完整构建共用选题目录，保留显式指定的路径。"""
    if Path(config.media_dir) == Path("media"):
        config.media_dir = str(output / "media")
    os.environ.setdefault("MANIM_TTS_DIR", str(output / "assets/tts"))
    os.environ.setdefault("MANIM_SUBS_DIR", str(output / "build/subs"))


def _get_subs_dir() -> Path:
    val = os.environ.get("MANIM_SUBS_DIR")
    return Path(val) if val else (REPO_ROOT / "build" / "subs")


def _no_burn_subs() -> bool:
    return os.environ.get("MANIM_NO_BURN_SUBS") == "1"


def wrap_sub(text: str, width: int = 34) -> str:
    """按标点优先把长字幕折成最多两行。"""
    if len(text) <= width:
        return text
    mid = len(text) // 2
    best = None
    for i, ch in enumerate(text):
        if ch in "，,；;：:、 " and 4 < i < len(text) - 4:
            if best is None or abs(i - mid) < abs(best - mid):
                best = i
    cut = (best + 1) if best is not None else mid
    return text[:cut].rstrip() + "\n" + text[cut:].lstrip()


class NarratedScene(Scene):
    sub_font_size = 28
    speech_tempo = 1.0

    def setup(self):
        super().setup()
        self._sub = None
        self._cues: list[dict] = []

    # ---------- 字幕 ----------
    def _make_sub(self, text: str):
        t = Text(
            wrap_sub(text),
            font=FONT,
            font_size=self.sub_font_size,
            color=WHITE,
            line_spacing=0.8,
        )
        bg = SurroundingRectangle(
            t,
            buff=0.12,
            corner_radius=0.08,
            fill_color=BLACK,
            fill_opacity=0.6,
            stroke_width=0,
        )
        g = VGroup(bg, t).to_edge(DOWN, buff=0.18)
        g.set_z_index(100)
        return g

    def _set_sub(self, text: str | None):
        if self._sub is not None:
            self.remove(self._sub)
            self._sub = None
        if text and not _no_burn_subs():
            self._sub = self._make_sub(text)
            self.add(self._sub)

    # ---------- 配音 ----------
    @contextmanager
    def voice(self, spoken: str, sub: str | None = None, gap: float = GAP):
        path, dur = tts(spoken, tempo=self.speech_tempo)
        start = self.renderer.time
        # Manim CE 的 CairoRenderer.play() 命中局部动画缓存后会把 skip_animations 留为 True，
        # 导致紧跟其后的 self.add_sound() 被静默跳过；改为仅按 _original_skipping_status 判断。
        if not getattr(self.renderer, "_original_skipping_status", False):
            self.renderer.file_writer.add_sound(str(path), time=start)
        sub_text = sub if sub is not None else spoken
        self._set_sub(sub_text)
        try:
            yield dur
        finally:
            elapsed = self.renderer.time - start
            if elapsed < dur + gap:
                self.wait(dur + gap - elapsed)
            end = start + dur
            self._cues.append({"start": start, "end": end, "text": sub_text})
            self._set_sub(None)

    def say(
        self,
        spoken: str,
        *anims,
        sub: str | None = None,
        run_time: float | None = None,
        **kw,
    ):
        """一句话 + 一组同步动画（动画默认铺满语音时长的 70%）。"""
        with self.voice(spoken, sub=sub) as dur:
            if anims:
                rt = run_time if run_time is not None else max(0.6, min(dur * 0.7, 3.0))
                self.play(*anims, run_time=rt, **kw)

    def clear_stage(self, run_time: float = 0.6):
        """淡出除字幕外的全部画面元素。"""
        mobs = [m for m in self.mobjects if m is not self._sub]
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=run_time)

    def tear_down(self):
        super().tear_down()
        subs_dir = _get_subs_dir()
        subs_dir.mkdir(parents=True, exist_ok=True)
        (subs_dir / f"{type(self).__name__}.json").write_text(
            json.dumps({"duration": self.renderer.time, "cues": self._cues},
                       ensure_ascii=False, indent=1),
            encoding="utf-8",
        )
