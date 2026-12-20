# Flow Matching 极简入门

[双月训练与采样](moons.py) · [MNIST 训练与采样](digits.py) · [动画入口](render.py) · [场景分发](scenes.py) · [讲稿](narration.txt)

在仓库根目录运行以下命令。两个示例都能在 CPU 上独立运行，生成过程保存为 GIF，最后一帧另存为 PNG。输出统一在 `output/flow_matching_examples/`，模型和轨迹在其 `assets/` 下。再次训练会覆盖对应示例的权重。

## 训练与采样

使用 Python 3.12。下面用两个虚拟环境隔开旧版 PyTorch 与 Manim 对 NumPy 的版本要求。

```bash
cd apps/ai/flow_matching
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python moons.py
.venv/bin/python digits.py
```

- **双月**在线生成两类带噪圆弧。训练 5,000 步，种子 612。采样种子 88，每类 500 个点，欧拉法走 10 步。另存 2 步与 100 步的对照轨迹。训练示意点用种子 12，开头两对点为手算示例。
- **手写数字**首次运行从 [MNIST 镜像](https://ossci-datasets.s3.amazonaws.com/mnist/) 下载训练集并核对 SHA-256。离线时把 `train-images-idx3-ubyte.gz` 和 `train-labels-idx1-ubyte.gz` 放在输出目录的 `assets/mnist/`。训练种子 0，默认 U-Net 基础通道 64，批量 128，训练 3,000 步，CPU 耗时较长。仅检查流程可改用 `digits.py --steps 2 --batch 4 --base 32`，此时结果仍像噪声。
- 两个模型都在噪声和目标之间取直线插值，预测目标减噪声的速度。数字训练随机丢弃 10% 标签，采样固定种子 1218，每行按 0 到 9 排列，共三行。用 EMA 权重和 50 步欧拉法做引导采样，默认 CFG 强度为 3。

已有权重时可跳过训练，尝试把 CFG 改成 1，观察同一批噪声的结果。

```bash
.venv/bin/python moons.py --sample-only
.venv/bin/python digits.py --sample-only --guidance 1
```

## 预览视频中的动画

先运行两个示例。安装系统 Cairo 和 pkg-config，准备支持中文的字体。下例使用 Bash，字体路径换成自己电脑上的文件。

```bash
python3.12 -m venv .venv-animation
.venv-animation/bin/python -m pip install -r requirements-animation.txt
export FM_FONT="你的中文字体.otf"
.venv-animation/bin/python render.py E09 --seconds 5
```

上例将双月和手写数字并排演示，输出带字幕的无声 MP4。章节编号 E01 至 E12 见讲稿，`--start` 按章内秒数定位，`--seconds 0` 渲染到章末。E12 会用训练集里的 6,265 张手写 7 拟合 PCA，再投影三条生成轨迹。

E01 的前四秒由 Manim 生成，设置 `FM_FONT_NAME` 为已安装的中文字体族名。E03 至 E08、E10、E11 用 Manim 排版公式，另需系统 Pango、LaTeX 和 dvisvgm。装好这些依赖后运行以下命令。

```bash
.venv-animation/bin/python -m pip install manim==0.21.0
.venv-animation/bin/python render.py E03 --start 10 --seconds 5
```

第六版沿用了第五版的十章音画。这里按[原字幕帧号](timing.json)从头绘制，保留每秒 30 帧的节奏。旧视频、配音、配乐、字体、三连素材、数据集和原模型权重均未打包，缺少三连素材时保留致谢画面。数字部分按本地条件 U-Net 训练示例整理，沿用成片采样方法。重新训练的笔迹、速度和字体布局可能与原片不同，讲稿中对三种笔迹的描述对应原片。高清生图、语音和视频模型只做原理示意。
