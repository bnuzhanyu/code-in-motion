# code-in-motion

用 **Manim CE** 制作算法与计算机科学动画讲解视频的工作坊：包含可复用的多引擎配音 / 字幕 / 视频合成工具链，以及按主题分类的动画源码、B 站投稿文案、字幕与配套 OJ 题解代码。

## 目录结构

```text
code-in-motion/
├── tools/                           # 通用工具库（跨所有选题复用）
│   ├── tts.py                       # 多引擎 TTS（edge-tts / 火山引擎 / DeepSeek）与哈希缓存
│   ├── narrated.py                  # NarratedScene 基类（配音、自动折行字幕、防缓存丢音修复）
│   └── builder.py                   # 并行渲染、无损拼接视频轨、精确对齐音轨、导出 SRT 与章节时间戳
└── apps/                            # 按分类组织的具体视频选题
    └── algorithm/
        └── josephus/                # 约瑟夫问题（动画脚本 + B 站简介/分段时间轴 + 字幕 + C++ 题解）
```

## 选题目录

| 分类 | 选题 | 内容简介 |
| :--- | :--- | :--- |
| Algorithm | [约瑟夫问题（Josephus Problem）](./apps/algorithm/josephus/) | $k=2$ 二进制循环移位、通用 $O(N)$ 递推、$O(k \log N)$ 跳步加速、$O(N \log N)$ 树状数组倍增求完整退出顺序 |

## 快速开始

环境要求：Python 3.12+、[uv](https://docs.astral.sh/uv/)、`ffmpeg` / `ffprobe`、LaTeX（供 Manim `MathTex` 使用）。

```bash
# 安装依赖
uv sync

# 构建某个选题的完整视频（默认 720p30）
uv run python apps/algorithm/josephus/build.py -q m

# 渲染单个场景预览（480p15）
uv run manim -ql apps/algorithm/josephus/scenes.py S1bCaseK2
```
