"""CS336 Assignment 1 — Byte-Level BPE Pre-tokenization & Shared Utilities.

Supports exact GPT-2 pre-tokenization via the third-party `regex` library when
installed, with a clean stdlib `re` fallback so the module runs out-of-the-box
in minimal Python environments.
"""

from __future__ import annotations

import os
import re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from pathlib import Path
from typing import BinaryIO

try:
    import regex as _regex_mod  # type: ignore

    GPT2_PAT = _regex_mod.compile(
        r"""'(?:[sdmt]|ll|ve|re)| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+"""
    )
    HAS_REGEX = True
except ImportError:
    # Stdlib `re` fallback approximating GPT-2 pre-tokenization (Unicode letters/digits).
    GPT2_PAT = re.compile(
        r"""'(?:[sdmt]|ll|ve|re)| ?[^\W\d_]+| ?\d+| ?(?:[^\s\w]|_)+|\s+(?!\S)|\s+"""
    )
    HAS_REGEX = False


def find_chunk_boundaries(
    file: BinaryIO,
    desired_num_chunks: int,
    split_special_token: bytes,
) -> list[int]:
    """Split a binary file into byte ranges aligned to `split_special_token`.

    Matches the CS336 Assignment 1 parallel pre-tokenization boundary finder so
    no special token or document is ever cut in half across worker processes.
    """
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    if not split_special_token:
        raise ValueError("The document separator must be nonempty")
    if desired_num_chunks <= 1 or file_size == 0:
        return [0, file_size]

    chunk_size = file_size // desired_num_chunks
    chunk_boundaries = [i * chunk_size for i in range(desired_num_chunks + 1)]
    chunk_boundaries[-1] = file_size

    mini_chunk_size = 4096
    for bi in range(1, len(chunk_boundaries) - 1):
        initial_position = chunk_boundaries[bi]
        file.seek(initial_position)
        while True:
            mini_chunk = file.read(mini_chunk_size + len(split_special_token) - 1)
            if mini_chunk == b"":
                chunk_boundaries[bi] = file_size
                break
            found_at = mini_chunk.find(split_special_token)
            if found_at != -1:
                chunk_boundaries[bi] = initial_position + found_at
                break
            if file.tell() == file_size:
                chunk_boundaries[bi] = file_size
                break
            initial_position += mini_chunk_size
            file.seek(initial_position)

    return sorted(set(chunk_boundaries))


def pretokenize_text(
    text: str,
    special_tokens: list[str] | None = None,
) -> Counter[tuple[bytes, ...]]:
    """Split on special tokens, apply GPT-2 regex, and count byte-tuple pre-tokens."""
    counts: Counter[tuple[bytes, ...]] = Counter()
    if special_tokens:
        # Sort longest-first so overlapping special tokens match deterministically.
        escaped = [
            re.escape(tok) for tok in sorted(special_tokens, key=len, reverse=True)
        ]
        split_pat = re.compile("|".join(escaped))
        segments = split_pat.split(text)
    else:
        segments = [text]

    for seg in segments:
        if not seg:
            continue
        for match in GPT2_PAT.finditer(seg):
            raw = match.group(0).encode("utf-8")
            counts[tuple(bytes([b]) for b in raw)] += 1
    return counts


def _pretokenize_chunk_worker(
    args: tuple[str, int, int, list[str]],
) -> Counter[tuple[bytes, ...]]:
    path_str, start, end, special_tokens = args
    with open(path_str, "rb") as f:
        f.seek(start)
        raw = f.read(end - start)
    text = raw.decode("utf-8")
    return pretokenize_text(text, special_tokens)


def pretokenize_file(
    input_path: str | os.PathLike,
    special_tokens: list[str] | None = None,
    num_workers: int | None = None,
) -> Counter[tuple[bytes, ...]]:
    """Pre-tokenize a corpus file, using parallel chunking for larger files."""
    path = Path(input_path)
    special_tokens = list(special_tokens or [])
    file_size = path.stat().st_size

    if num_workers is None:
        num_workers = min(os.cpu_count() or 1, 8)

    # Avoid multiprocessing overhead on small files (< 256 KB).
    # Arbitrary whitespace is not a safe split point for GPT-2. With multiple
    # markers a separator may be embedded in a longer, higher-priority match.
    if num_workers <= 1 or file_size < 256 * 1024 or len(special_tokens) != 1:
        text = path.read_bytes().decode("utf-8")
        return pretokenize_text(text, special_tokens)

    split_tok = special_tokens[0].encode("utf-8")
    with open(path, "rb") as f:
        boundaries = find_chunk_boundaries(f, num_workers, split_tok)

    tasks = [
        (str(path), start, end, special_tokens)
        for start, end in pairwise(boundaries)
        if end > start
    ]
    if len(tasks) <= 1:
        text = path.read_bytes().decode("utf-8")
        return pretokenize_text(text, special_tokens)

    total: Counter[tuple[bytes, ...]] = Counter()
    with ProcessPoolExecutor(max_workers=len(tasks)) as pool:
        for partial in pool.map(_pretokenize_chunk_worker, tasks):
            total.update(partial)
    return total


def init_vocab(special_tokens: list[str] | None = None) -> dict[int, bytes]:
    """Initialize byte-level vocabulary: 256 single bytes + special tokens."""
    vocab: dict[int, bytes] = {i: bytes([i]) for i in range(256)}
    next_id = 256
    for tok in special_tokens or []:
        tok_bytes = tok.encode("utf-8")
        if tok_bytes not in vocab.values():
            vocab[next_id] = tok_bytes
            next_id += 1
    return vocab


def merge_word(
    word: tuple[bytes, ...],
    pair: tuple[bytes, bytes],
    merged: bytes,
) -> tuple[bytes, ...]:
    """Replace all non-overlapping left-to-right occurrences of `pair` in `word`."""
    a, b = pair
    out: list[bytes] = []
    i = 0
    n = len(word)
    while i < n:
        if i + 1 < n and word[i] == a and word[i + 1] == b:
            out.append(merged)
            i += 2
        else:
            out.append(word[i])
            i += 1
    return tuple(out)
