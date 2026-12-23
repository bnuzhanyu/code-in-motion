"""Method 1: Naive Byte-Level BPE Trainer (Baseline).

Every merge step rescans the entire word-frequency table to recount all
adjacent pairs and rescans again to apply the winning merge.
Time complexity: O(M * W * L_bar), where M is number of merges, W is number
of unique pre-tokens, and L_bar is average token length.
"""

from __future__ import annotations

import os
from collections import Counter

from .pretokenize import init_vocab, merge_word, pretokenize_file, pretokenize_text


def train_bpe_naive_from_counts(
    word_counts: Counter[tuple[bytes, ...]],
    vocab_size: int,
    special_tokens: list[str] | None = None,
) -> tuple[dict[int, bytes], list[tuple[bytes, bytes]]]:
    vocab = init_vocab(special_tokens)
    merges: list[tuple[bytes, bytes]] = []
    words: dict[tuple[bytes, ...], int] = dict(word_counts)

    while len(vocab) < vocab_size:
        pair_counts: Counter[tuple[bytes, bytes]] = Counter()
        for word, freq in words.items():
            for i in range(len(word) - 1):
                pair_counts[(word[i], word[i + 1])] += freq
        if not pair_counts:
            break

        # CS336 tie-breaking: highest frequency, then lexicographically greatest pair.
        best_pair = max(pair_counts, key=lambda p: (pair_counts[p], p))
        merged = best_pair[0] + best_pair[1]
        merges.append(best_pair)
        vocab[len(vocab)] = merged

        new_words: dict[tuple[bytes, ...], int] = {}
        for word, freq in words.items():
            new_word = merge_word(word, best_pair, merged)
            new_words[new_word] = new_words.get(new_word, 0) + freq
        words = new_words

    return vocab, merges


def train_bpe_naive(
    input_path: str | os.PathLike,
    vocab_size: int,
    special_tokens: list[str] | None = None,
) -> tuple[dict[int, bytes], list[tuple[bytes, bytes]]]:
    counts = pretokenize_file(input_path, special_tokens, num_workers=1)
    return train_bpe_naive_from_counts(counts, vocab_size, special_tokens)


def train_bpe_naive_text(
    text: str,
    vocab_size: int,
    special_tokens: list[str] | None = None,
) -> tuple[dict[int, bytes], list[tuple[bytes, bytes]]]:
    counts = pretokenize_text(text, special_tokens)
    return train_bpe_naive_from_counts(counts, vocab_size, special_tokens)
