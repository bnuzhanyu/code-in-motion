# 约瑟夫问题（The Josephus Problem）

本目录包含约瑟夫问题讲解动画（Manim CE）与 3 个核心场景对应的 OJ 算法题解；通用的 TTS 配音、字幕场景与视频合成逻辑已抽离到仓库根目录的 [`tools/`](../../../tools/)。

## 目录结构

```text
apps/algorithm/josephus/
├── README.md
├── video_intro.md                       # B 站视频标题、简介与精准分段时间戳
├── build.py                             # 构建入口（调用 tools.builder）
├── scenes.py                            # 全部 7 个 Manim 讲解场景
└── solutions/                           # 3 个核心场景对应的 C++ 题解
    ├── luogu_p8671_recurrence.cpp       # 场景一：通用递推 O(N)
    ├── hdu_3089_jump.cpp                # 场景二：跳步加速 O(k log N)
    └── luogu_p1996_fenwick.cpp          # 场景三：树状数组倍增求完整退出顺序 O(N log N)
```

## 内容与对应题目

| 场景 | 核心思路与公式 | 时间复杂度 | 对应题目 | 题解代码 |
| :--- | :--- | :--- | :--- | :--- |
| **一、最后留下的人** | $k=2$ 闭式 $J(2^m+l)=2l+1$（二进制最高位 `1` 循环移至最低位）；一般 $k$ 递推 $f_m=(f_{m-1}+k)\bmod m$ | $O(1)$ / $O(N)$ | [洛谷 P8671](https://www.luogu.com.cn/problem/P8671) / [LeetCode LCR 187](https://leetcode.cn/problems/yuan-quan-zhong-zui-hou-sheng-xia-de-shu-zi-lcof/) / [POJ 1781](http://poj.org/problem?id=1781) | [luogu_p8671_recurrence.cpp](./solutions/luogu_p8671_recurrence.cpp) |
| **二、$N$ 很大、$k$ 很小** | 不绕圈时一次跳 $\text{step}=\lfloor\frac{m-f}{k-1}\rfloor$ 步 | $\approx O(k\log N)$ | [HDU 3089](https://acm.hdu.edu.cn/showproblem.php?pid=3089) | [hdu_3089_jump.cpp](./solutions/hdu_3089_jump.cpp) |
| **三、完整退出顺序** | 逻辑下标 $c\leftarrow(c+k-1)\bmod R$ + 树状数组倍增 `find_kth(c+1)` | $O(N\log N)$ | [洛谷 P1996](https://www.luogu.com.cn/problem/P1996) / [CSES 2163](https://cses.fi/problemset/task/2163) | [luogu_p1996_fenwick.cpp](./solutions/luogu_p1996_fenwick.cpp) |

## 本地渲染

成片、配套字幕和章节表保存在仓库根目录的 `output/josephus/`。单独渲染的场景写入其中的 `media/`，字幕时间轴和构建日志写入 `build/`，配音缓存写入 `assets/tts/`。仓库原有的[旧版字幕](../../../output/josephus/assets/subtitles/josephus.srt)对应较早的配音版本。

在仓库根目录执行：

```bash
# 渲染全部 7 个场景并拼接输出到 output/josephus/（默认 720p30）
uv run python apps/algorithm/josephus/build.py -q m

# 渲染 1080p60 成片
uv run python apps/algorithm/josephus/build.py -q h

# 仅渲染单个场景预览（480p15）
uv run manim -ql apps/algorithm/josephus/scenes.py S1bCaseK2

# 使用火山引擎 TTS（需配置 VOLC_API_KEY）
uv run python apps/algorithm/josephus/build.py -q m --tts-engine volc --tts-voice <speaker_id> --out-dir "$PWD/output/josephus/volc"
```
