# 字节级 BPE 训练器

配套视频《从 low 到 lowest，动画看懂字节级 BPE｜CS336 作业一》。

| 想复现的内容 | 入口 |
| --- | --- |
| 训练自己的词表，保存与加载模型 | [trainer.py](trainer.py) |
| 从朴素重算到局部更新、惰性堆 | [三种实现](solutions/) · [对照测速](benchmark.py) |
| 用合并规则编解码 | [tokenizer.py](solutions/tokenizer.py) |
| 给旧词表加工具标记和完整单词 | [add_tokens.py](add_tokens.py) |
| 只预热新增的向量 | [warmup.py](warmup.py) |
| 重放动画 | [scenes.py](scenes.py) · [讲稿](narration.txt) |

## 快速开始

在仓库根目录运行以下命令即可核对自定义词元的匹配规则。这个例子使用内置词频表，无需下载语料。

```sh
uv run --no-project --with regex python apps/ai/bpe/add_tokens.py
```

输出中，单独的 `lowest` 由两个编号变成一个，`slowest` 的编码保持不变。单词边界和大小写是本例明确选择的匹配条件。

## 作业接口

对齐 [Stanford CS336 assignment1-basics · train_bpe](https://github.com/stanford-cs336/assignment1-basics/blob/a158843b20107949f1a8d7df1b05cd33b9166712/tests/test_train_bpe.py)。以下命令在 code-in-motion 根目录运行。训练只需 Python 3.12 和 regex，uv 临时补依赖，不修改项目锁文件。

```sh
# 获取固定 Git 版本的测试材料并跑三项官方测试
bash apps/ai/bpe/official.sh
# 对照、基准、保存两套模型，生成 trainer_trace.json 和 bench.json
uv run --no-project --with regex==2026.12.19 python apps/ai/bpe/check.py
# CLI，可重复传 --special。保存后自动读回，逐项断言
uv run --no-project --with regex==2026.12.19 python apps/ai/bpe/trainer.py \
  output/bpe/build/official/tests/fixtures/corpus.en output/bpe/corpus.json \
  --vocab-size 500 --special '<|endoftext|>'
```

```python
from apps.ai.bpe.trainer import run_train_bpe, save, load

vocab, merges = run_train_bpe("input.txt", 500, ["<|endoftext|>"])
save("model.json", vocab, merges)
assert load("model.json") == (vocab, merges)
```

课程工程中可将 trainer.py 放入 cs336_basics，在 tests/adapters.py 的 run_train_bpe 函数体中写入以下两行，保留原签名并装好 regex。

```python
from cs336_basics.trainer import run_train_bpe as train

return train(input_path, vocab_size, special_tokens, **kwargs)
```

JSON 的 vocab 按 ID 排列，merges 按训练顺序排列，每个字节串单独转十六进制。初始 ID 0–255 对应单字节，特殊词按首次出现顺序追加，之后每轮追加一个词项。最低预算为 256 加去重后的特殊词数，不能传空串。若没有相邻对，会提前结束。特殊词应选用保留标记，避免用单个 ASCII 字符造成字节值重复。check.py 的编码回放只演示一个预分词片段。

输入按 UTF-8 严格解码，保留原始换行。chunk_size 默认 1048576 个字符，跨块保留未完成片段及正则前瞻，并为最长特殊词留空间。特殊词按最左、同起点最长匹配。遇到超长单一片段时会扩大读取窗口。内存取决于最长片段、去重片段总长度、倒排表和堆，未提供磁盘外排。trace 仅供小示例。

按频次加权建索引。每次只扫描命中片段的唯一副本，用合并前后相邻对的多重集之差更新频次和索引。堆按 (次数, 左字节串, 右字节串) 降序，取出时对照当前计数，过期则丢弃。堆过大时偶尔重建。极长且频繁命中的片段仍会被重复扫描。

## 影片配套代码

[solutions/](solutions/) 包含预分词、朴素重算、倒排增量、倒排加堆及编解码。benchmark.py 用同一份预分词频次表对比三种实现。trainer.py 是独立的 CS336 接口和命令行训练器。两组测速口径不同。并行预分词适用于至少 256 KiB、使用单一文档分隔标记的语料。其他情况走单进程，以保留空白与特殊词元边界。

```sh
uv run --no-project --with regex==2026.12.19 python apps/ai/bpe/benchmark.py
uv run --no-project --with regex==2026.12.19 python apps/ai/bpe/add_tokens.py
uv run --no-project --with regex==2026.12.19 python apps/ai/bpe/evidence.py
uv run --isolated --no-project --python 3.12 --with torch==2.2.2 --with regex==2026.12.19 python apps/ai/bpe/warmup.py
```

evidence.py 生成预分词示例和六轮合并记录。warmup.py 在合成数据上训练一个单层因果 Transformer，演示仅更新新词向量，并写入 41 个测量点。以上程序无需原片或外部模型。

预热实验使用 A 到 H 作为训练前缀，I 和 J 用于验证。先用旧词表完成训练，再以 low 和 est 的向量均值初始化新行，用新分词器重新编码训练样本。输入输出共享权重，优化器只更新第 264 行。记录中的 p_lowest 和 p_bang 是单个留出样本上两个不同位置的条件概率，损失统计覆盖两个验证前缀。40 步只用于演示，实际应用还需检查原有文本和新任务的表现。

## 动画制作

从项目根目录运行。先执行 `uv sync`，再运行 evidence.py 和 warmup.py。动画入口为 scenes.py，narration.txt 与 timing.json 对应八章台词和镜头时间。依赖项目 uv 环境、macOS 苹方和 Menlo 字体及 FFmpeg。

```sh
# 仅生成第七章无声动画，省略 7 可生成全部章节
uv run --no-sync python apps/ai/bpe/build.py render 7
```

成片目录为 output/bpe/。本地合成依赖 media/videos/scenes/1080p30/ 下的分章视频与同名旁白 WAV，以及 build/subs/ 下的分章字幕 JSON。背景音乐取自 build/subs/background.wav。素材、音视频和缓存仅留本地。具备这些素材后可执行以下命令。

```sh
uv run --no-sync python apps/ai/bpe/build.py mix
uv run --no-sync python apps/ai/bpe/highlights.py
bash apps/ai/bpe/quality.sh
```
