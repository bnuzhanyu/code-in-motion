"""Method 3: Fast Byte-Level BPE Trainer (Inverted Index + Lazy-Deletion Max-Heap + Parallel Pre-tokenization).

Eliminates both bottlenecks of Naive BPE:
1. Inverted index `pair_to_words` restricts each merge to only the words containing
   `best_pair`, updating only changed pair counts.
2. A max-heap with lazy deletion finds the next best pair in amortized O(log P)
   instead of scanning all O(P) pairs on every step.
3. Exact CS336 tie-breaking (highest frequency, then lexicographically greatest
   `(bytes_a, bytes_b)`) is preserved inside Python's min-heap via `_RevBytes`.
4. Parallel boundary-aligned pre-tokenization accelerates corpus ingestion.
"""

from __future__ import annotations

import heapq
import os
from collections import Counter, defaultdict

from .pretokenize import init_vocab, merge_word, pretokenize_file, pretokenize_text


class _RevBytes:
    """Wrapper reversing bytes comparison so Python's min-heap breaks ties by max pair."""

    __slots__ = ("data",)

    def __init__(self, data: bytes) -> None:
        self.data = data

    def __lt__(self, other: _RevBytes) -> bool:
        return self.data > other.data

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _RevBytes) and self.data == other.data


def train_bpe_fast_from_counts(
    word_counts: Counter[tuple[bytes, ...]],
    vocab_size: int,
    special_tokens: list[str] | None = None,
) -> tuple[dict[int, bytes], list[tuple[bytes, bytes]]]:
    vocab = init_vocab(special_tokens)
    merges: list[tuple[bytes, bytes]] = []

    words: list[tuple[bytes, ...]] = []
    freqs: list[int] = []
    pair_counts: dict[tuple[bytes, bytes], int] = defaultdict(int)
    pair_to_words: dict[tuple[bytes, bytes], set[int]] = defaultdict(set)

    for wid, (word, freq) in enumerate(word_counts.items()):
        words.append(word)
        freqs.append(freq)
        for i in range(len(word) - 1):
            pair = (word[i], word[i + 1])
            pair_counts[pair] += freq
            pair_to_words[pair].add(wid)

    # Build max-heap once in O(P) time.
    heap: list[tuple[int, _RevBytes, _RevBytes, tuple[bytes, bytes]]] = [
        (-cnt, _RevBytes(p[0]), _RevBytes(p[1]), p)
        for p, cnt in pair_counts.items()
        if cnt > 0
    ]
    heapq.heapify(heap)

    while len(vocab) < vocab_size and heap:
        # Lazy deletion: pop until the heap top matches the live pair_counts.
        best_pair: tuple[bytes, bytes] | None = None
        while heap:
            neg_cnt, _, _, pair = heapq.heappop(heap)
            live_cnt = pair_counts.get(pair, 0)
            if live_cnt > 0 and -neg_cnt == live_cnt:
                best_pair = pair
                break
        if best_pair is None:
            break

        merged = best_pair[0] + best_pair[1]
        merges.append(best_pair)
        vocab[len(vocab)] = merged

        affected = list(pair_to_words.pop(best_pair, ()))
        dirty_pairs: set[tuple[bytes, bytes]] = set()

        for wid in affected:
            old_word = words[wid]
            freq = freqs[wid]
            new_word = merge_word(old_word, best_pair, merged)
            if new_word == old_word:
                continue
            words[wid] = new_word

            for i in range(len(old_word) - 1):
                p = (old_word[i], old_word[i + 1])
                pair_counts[p] -= freq
                if p != best_pair:
                    pair_to_words[p].discard(wid)
                dirty_pairs.add(p)

            for i in range(len(new_word) - 1):
                p = (new_word[i], new_word[i + 1])
                pair_counts[p] += freq
                pair_to_words[p].add(wid)
                dirty_pairs.add(p)

        pair_counts.pop(best_pair, None)
        dirty_pairs.discard(best_pair)

        for p in dirty_pairs:
            cnt = pair_counts.get(p, 0)
            if cnt > 0:
                heapq.heappush(heap, (-cnt, _RevBytes(p[0]), _RevBytes(p[1]), p))
            else:
                pair_counts.pop(p, None)
                pair_to_words.pop(p, None)

    return vocab, merges


def train_bpe(
    input_path: str | os.PathLike,
    vocab_size: int,
    special_tokens: list[str] | None = None,
    num_workers: int | None = None,
) -> tuple[dict[int, bytes], list[tuple[bytes, bytes]]]:
    """CS336 Assignment 1 entry point: fast byte-level BPE training."""
    counts = pretokenize_file(input_path, special_tokens, num_workers=num_workers)
    return train_bpe_fast_from_counts(counts, vocab_size, special_tokens)


def train_bpe_fast_text(
    text: str,
    vocab_size: int,
    special_tokens: list[str] | None = None,
) -> tuple[dict[int, bytes], list[tuple[bytes, bytes]]]:
    counts = pretokenize_text(text, special_tokens)
    return train_bpe_fast_from_counts(counts, vocab_size, special_tokens)
