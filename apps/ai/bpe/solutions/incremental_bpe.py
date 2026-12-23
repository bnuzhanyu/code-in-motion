"""Method 2: Incremental Pair-Count Update + Inverted Index.

Instead of rescanning all W unique pre-tokens on every merge, we keep an
inverted index `pair_to_words` mapping each adjacent pair to the word IDs
that contain it, and only update the affected words.
Still finds the maximum pair by scanning `pair_counts` (O(P) per merge).
"""

from __future__ import annotations

import os
from collections import Counter, defaultdict

from .pretokenize import init_vocab, merge_word, pretokenize_file, pretokenize_text


def train_bpe_incremental_from_counts(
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

    while len(vocab) < vocab_size and pair_counts:
        best_pair = max(pair_counts, key=lambda p: (pair_counts[p], p))
        if pair_counts[best_pair] <= 0:
            break

        merged = best_pair[0] + best_pair[1]
        merges.append(best_pair)
        vocab[len(vocab)] = merged

        affected = list(pair_to_words.pop(best_pair, ()))
        for wid in affected:
            old_word = words[wid]
            freq = freqs[wid]
            new_word = merge_word(old_word, best_pair, merged)
            if new_word == old_word:
                continue
            words[wid] = new_word

            # Subtract old pairs of this word
            for i in range(len(old_word) - 1):
                p = (old_word[i], old_word[i + 1])
                pair_counts[p] -= freq
                if pair_counts[p] <= 0:
                    pair_counts.pop(p, None)
                    pair_to_words.pop(p, None)
                elif p in pair_to_words:
                    pair_to_words[p].discard(wid)

            # Add new pairs of this word
            for i in range(len(new_word) - 1):
                p = (new_word[i], new_word[i + 1])
                pair_counts[p] += freq
                pair_to_words[p].add(wid)

        pair_counts.pop(best_pair, None)

    return vocab, merges


def train_bpe_incremental(
    input_path: str | os.PathLike,
    vocab_size: int,
    special_tokens: list[str] | None = None,
) -> tuple[dict[int, bytes], list[tuple[bytes, bytes]]]:
    counts = pretokenize_file(input_path, special_tokens, num_workers=1)
    return train_bpe_incremental_from_counts(counts, vocab_size, special_tokens)


def train_bpe_incremental_text(
    text: str,
    vocab_size: int,
    special_tokens: list[str] | None = None,
) -> tuple[dict[int, bytes], list[tuple[bytes, bytes]]]:
    counts = pretokenize_text(text, special_tokens)
    return train_bpe_incremental_from_counts(counts, vocab_size, special_tokens)
