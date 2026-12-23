"""Byte BPE for CS336. Only external dependency: regex."""

import argparse
import heapq
import json
import os
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

import regex

PAT = regex.compile(
    r"""'(?:[sdmt]|ll|ve|re)| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+"""
)
BYTE = tuple(bytes([i]) for i in range(256))
Pair = tuple[bytes, bytes]


def pieces(path, specials, chunk_size):
    """Yield UTF-8 pretokens. Resolve leftmost-longest specials before PAT."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be positive")
    longest = max(map(len, specials), default=0)
    split = (
        regex.compile(
            "|".join(map(regex.escape, sorted(specials, key=len, reverse=True)))
        )
        if specials
        else None
    )
    with open(path, encoding="utf8", newline="") as f:
        buf = ""
        while True:
            part = f.read(
                max(chunk_size, len(buf))
            )  # TextIOWrapper buffers partial UTF-8 sequences
            buf += part
            safe = len(buf) - longest
            pos = 0
            if split:
                for marker in split.finditer(buf):
                    if part and marker.start() > safe:
                        break
                    for m in PAT.finditer(buf, pos, marker.start()):
                        yield m[0].encode()
                    pos = marker.end()
            # Leave the unfinished pretoken plus lookahead for contractions
            # and whitespace before a possible partial marker.
            for m in PAT.finditer(buf, pos):
                if part and m.end() >= safe - 3:
                    break
                yield m[0].encode()
                pos = m.end()
            if not part:
                return
            buf = buf[pos:]


def replace(word, pair):
    a, b = pair
    result = []
    i = 0
    while i < len(word):
        if word[i] == a and i + 1 < len(word) and word[i + 1] == b:
            result.append(a + b)
            i += 2
        else:
            result.append(word[i])
            i += 1
    return result


class Candidate(tuple):
    """Reverse tuple ordering for a max heap on Python 3.12."""

    def __lt__(self, other):
        return tuple.__gt__(self, other)


def run_train_bpe(
    input_path: str | os.PathLike, vocab_size: int, special_tokens: list[str], **kwargs
) -> tuple[dict[int, bytes], list[Pair]]:
    specials = list(dict.fromkeys(special_tokens))
    if "" in specials or vocab_size < 256 + len(specials):
        raise ValueError(
            "Need nonempty special tokens and enough room for bytes + specials"
        )
    vocab = dict(enumerate((*BYTE, *(s.encode() for s in specials))))
    freq = Counter(pieces(input_path, specials, kwargs.get("chunk_size", 1 << 20)))
    words, weights = [], []
    counts = Counter()
    index = defaultdict(set)
    for i, (raw, weight) in enumerate(freq.items()):
        word = [BYTE[x] for x in raw]
        words.append(word)
        weights.append(weight)
        for p in pairwise(word):
            counts[p] += weight
            index[p].add(i)
    del freq

    def rebuild():
        h = [Candidate((n, p)) for p, n in counts.items()]
        heapq.heapify(h)
        return h

    heap = rebuild()
    merges = []
    trace = kwargs.get("trace")
    while heap and len(vocab) < vocab_size:
        n, pair = heapq.heappop(heap)
        if counts[pair] != n:
            continue
        if trace is not None:
            trace.append((len(vocab), pair, n, list(zip(words, weights)), dict(counts)))
        vocab[len(vocab)] = b"".join(pair)
        merges.append(pair)
        dirty = set()
        for i in tuple(index[pair]):
            old = words[i]
            new = words[i] = replace(old, pair)
            # Difference of multisets also handles overlapping self-pairs.
            before, after = Counter(pairwise(old)), Counter(pairwise(new))
            for p in before.keys() | after.keys():
                delta = after[p] - before[p]
                if delta:
                    counts[p] += weights[i] * delta
                    dirty.add(p)
                    if not after[p]:
                        index[p].remove(i)
                    elif not before[p]:
                        index[p].add(i)
        for p in dirty:
            if counts[p]:
                heapq.heappush(heap, Candidate((counts[p], p)))
            else:
                del counts[p], index[p]
        if len(heap) > 4 * len(counts) + 1024:
            heap = rebuild()
    return vocab, merges


def save(path, vocab, merges):
    data = {
        "vocab": [vocab[i].hex() for i in range(len(vocab))],
        "merges": [[a.hex(), b.hex()] for a, b in merges],
    }
    Path(path).write_text(json.dumps(data), encoding="ascii")


def load(path):
    data = json.loads(Path(path).read_text(encoding="ascii"))
    return (
        dict(enumerate(map(bytes.fromhex, data["vocab"]))),
        [(bytes.fromhex(a), bytes.fromhex(b)) for a, b in data["merges"]],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_path")
    parser.add_argument("output")
    parser.add_argument("--vocab-size", required=True, type=int)
    parser.add_argument("--special", action="append", default=[])
    parser.add_argument("--chunk-size", type=int, default=1 << 20)
    args = parser.parse_args()
    model = run_train_bpe(
        args.input_path, args.vocab_size, args.special, chunk_size=args.chunk_size
    )
    save(args.output, *model)
    assert load(args.output) == model
    print(len(model[0]), "tokens,", len(model[1]), "merges")
