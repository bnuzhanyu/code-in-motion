"""Independent slow reference, differential checks, trace and wall-clock benchmark."""

import json
import platform
import random
import resource
import subprocess
import sys
import tempfile
from collections import Counter
from itertools import pairwise
from pathlib import Path
from statistics import median
from time import perf_counter

import regex
from trainer import BYTE, PAT, load, pieces, replace, run_train_bpe, save

OUT = Path(__file__).resolve().parents[3] / "output/bpe"
FIX = OUT / "build/official/tests/fixtures"
END = ["<|endoftext|>"]


def full(text, special):
    pat = "|".join(map(regex.escape, sorted(special, key=len, reverse=True)))
    parts = regex.split(pat, text) if pat else [text]
    return [m.encode() for part in parts for m in PAT.findall(part)]


def naive(path, size, special, independent=False):
    vocab = dict(enumerate((*BYTE, *(s.encode() for s in special))))
    source = (
        full(path.read_bytes().decode(), special)
        if independent
        else pieces(path, special, 1 << 20)
    )
    freq = Counter(source)
    words = [[BYTE[b] for b in w] for w in freq]
    merges = []
    while len(vocab) < size:
        counts = Counter()
        for word, weight in zip(words, freq.values()):
            for p in pairwise(word):
                counts[p] += weight
        if not counts:
            break
        pair = max(counts, key=lambda p: (counts[p], p))
        merges.append(pair)
        vocab[len(vocab)] = b"".join(pair)
        if independent:
            for word in words:
                for j in range(len(word)):
                    if tuple(word[j : j + 2]) == pair:
                        word[j : j + 2] = [vocab[len(vocab) - 1]]
        else:
            words = [replace(word, pair) for word in words]
    return vocab, merges


def check(path):
    rng = random.Random(336)
    texts = [
        "",
        "aaaa",
        "aaa",
        "ab ac",
        "中文 猫\r\n   \t !",
        "cat<E>dog<E>x<E><E>猫",
        "  she's we're I'd 1234!?\n   ",
        "a" * 1000,
    ]
    texts.extend(
        "".join(
            rng.choices(
                ["a", "b", " ", "猫", "⚡", "\n", "'re", "<E>", "<E>x", "!"], k=40
            )
        )
        for _ in range(60)
    )
    for text in texts:
        path.write_bytes(text.encode())
        special = ["<E>", "<E>x"]
        expected = naive(path, 275, special, True)
        for size in [1, 3, 7, 1024]:
            assert list(pieces(path, special, size)) == full(text, special), text
            assert run_train_bpe(path, 275, special, chunk_size=size) == expected, text
    print(len(texts) * 4, "checks passed")


def trace(path):
    path.write_bytes(b" bat bat cat cats dog")
    log = []
    vocab, merges = run_train_bpe(path, 260, END, trace=log)

    def show(seq):
        return [x.decode().replace(" ", "␠") for x in seq]

    result = [
        {
            "id": i,
            "pair": show(p),
            "n": n,
            "rows": [[show(w), k] for w, k in words],
            "counts": [
                [show(q), c]
                for q, c in sorted(
                    counts.items(), key=lambda item: item[::-1], reverse=True
                )
            ],
        }
        for i, p, n, words, counts in log
    ]
    word = [BYTE[x] for x in b" bats"]
    replay = [show(word)]
    for p in merges:
        word = replace(word, p)
        replay.append(show(word))
    assert b"".join(word) == b" bats" and word == [b" ", b"bat", b"s"]
    assert [vocab[i] for i in [32, 259, 115]] == word
    (OUT / "trainer_trace.json").write_text(
        json.dumps({"rounds": result, "replay": replay}, ensure_ascii=False, indent=2)
    )
    print(merges, replay)


def bench(name, filename, size):
    path = FIX / filename
    times = []
    fun = naive if name == "naive" else run_train_bpe
    for _ in range(3):
        start = perf_counter()
        model = fun(path, size, END)
        times.append(perf_counter() - start)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if name == "fast":
        save(OUT / (filename + ".json"), *model)
    assert load(OUT / (filename + ".json")) == model
    print(
        json.dumps(
            {
                "name": name,
                "file": filename,
                "bytes": path.stat().st_size,
                "size": size,
                "times": times,
                "median": median(times),
                "rssMiB": rss / (1048576 if sys.platform == "darwin" else 1024),
            }
        )
    )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        bench(sys.argv[1], sys.argv[2], int(sys.argv[3]))
    else:
        with tempfile.TemporaryDirectory() as d:
            check(Path(d) / "test")
            trace(Path(d) / "test")
        results = []
        print(
            platform.platform(),
            platform.machine(),
            platform.python_version(),
            regex.__version__,
            flush=True,
        )
        for f, size in [("corpus.en", 500), ("tinystories_sample_5M.txt", 1000)]:
            for name in ("fast", "naive"):
                r = json.loads(
                    subprocess.check_output(
                        [sys.executable, __file__, name, f, str(size)]
                    )
                )
                print(r, flush=True)
                results.append(r)
                (OUT / "bench.json").write_text(json.dumps(results, indent=2))
