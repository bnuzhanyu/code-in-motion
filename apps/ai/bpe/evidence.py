"""Reproduce the lesson with the reference implementations; no corpus downloads."""

import json
from collections import Counter
from itertools import pairwise

from script import END, OUT
from solutions import (
    BPETokenizer,
    tokenizer,
    train_bpe_fast_from_counts,
    train_bpe_incremental_from_counts,
    train_bpe_naive_from_counts,
)
from solutions.pretokenize import merge_word
from trainer import PAT

OUT.mkdir(parents=True, exist_ok=True)
sample = "We're teaching 42 cats to code!!  你信吗？"
pieces = PAT.findall(sample)
assert "".join(pieces) == sample
(OUT / "example.json").write_text(
    json.dumps(
        {
            "sentence": sample,
            "pieces": pieces,
            "whitespace": sample.split(),
            "bert_cased_tail": ["code", "!", "!", "你", "信", "吗", "？"],
        },
        ensure_ascii=False,
        indent=1,
    )
)


def tokens(raw):
    return tuple(bytes([x]) for x in raw.encode())


counts = Counter(
    {tokens(w): n for w, n in zip(["low", "lower", "widest", "newest"], [5, 2, 3, 6])}
)
model = train_bpe_fast_from_counts(counts, 263, [END])
assert (
    model
    == train_bpe_naive_from_counts(counts, 263, [END])
    == train_bpe_incremental_from_counts(counts, 263, [END])
)
vocab, rules = model
assert (b"e", b"s") not in rules
rows = list(counts)
steps = []


def show(seq):
    return [b.decode() for b in seq]


for rank, pair in enumerate(rules):
    c = Counter()
    for row, n in zip(rows, counts.values()):
        for p in pairwise(row):
            c[p] += n
    assert pair == max(c, key=lambda p: (c[p], p))
    assert vocab[257 + rank] == b"".join(pair)
    steps.append(
        {
            "pair": show(pair),
            "value": c[pair],
            "rows": list(map(show, rows)),
            "id": 257 + rank,
            "counts": [
                [show(p), val]
                for p, val in sorted(
                    c.items(), key=lambda item: item[::-1], reverse=True
                )
            ],
        }
    )
    rows = [merge_word(row, pair, b"".join(pair)) for row in rows]
    print(rank, pair, c[pair])
tok = BPETokenizer(vocab, rules, [END])
logs = {}
pop = tokenizer.heapq.heappop
for word in ["lowest", "nest"]:
    log = []

    def record(heap, log=log):
        item = pop(heap)
        log.append(item)
        return item

    tokenizer.heapq.heappop = record
    try:
        ids = tok.encode(word)
    finally:
        tokenizer.heapq.heappop = pop
    assert tok.decode(ids) == word
    print(word, ids, log)
    logs[word] = {"ids": ids, "pops": log}
assert [x[0] for x in logs["lowest"]["pops"]] == [0, 1, 2, 3, 4]
assert [x[0] for x in logs["nest"]["pops"]] == [0, 1, 5]
assert logs["nest"]["ids"] == [110, 258]
sample = "lowest" + END + "世"
ids = tok.encode(sample)
assert ids == [260, 258, 256, 228, 184, 150] and tok.decode(ids) == sample
assert tok.decode(ids[:-1]) == sample[:-1] + "�"
(OUT / "trace.json").write_text(
    json.dumps(
        {"steps": steps, "last": list(map(show, rows)), "logs": logs, "ids": ids},
        indent=1,
    )
)
