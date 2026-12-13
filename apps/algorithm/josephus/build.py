"""约瑟夫问题讲解视频构建入口。

用法（在仓库根目录或本目录均可）：
    uv run python apps/algorithm/josephus/build.py            # 默认 720p30 (-q m)
    uv run python apps/algorithm/josephus/build.py -q h       # 1080p60
    uv run python apps/algorithm/josephus/build.py --skip-render
"""
from __future__ import annotations

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
REPO_ROOT = APP_DIR.parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.builder import build_cli  # noqa: E402

SCENES = [
    "S1Intro",
    "S1bCaseK2",
    "S2Recurrence",
    "S3Jump",
    "S4Order",
    "S5Fenwick",
    "S6Summary",
]

CHAPTERS = {
    "S1Intro": "问题引入与演示",
    "S1bCaseK2": "特例 k=2：直接公式与二进制移位",
    "S2Recurrence": "通用递推公式 O(N)",
    "S3Jump": "N 很大 k 很小：跳步加速 O(k log N)",
    "S4Order": "完整退出顺序：逻辑下标与前缀和",
    "S5Fenwick": "树状数组结构与倍增查找 O(N log N)",
    "S6Summary": "全片总结",
}

if __name__ == "__main__":
    build_cli(
        name=APP_DIR.name,
        scenes=SCENES,
        scene_file=APP_DIR / "scenes.py",
        app_dir=APP_DIR,
        artifact_dir=REPO_ROOT / "output" / APP_DIR.name,
        chapters=CHAPTERS,
    )
