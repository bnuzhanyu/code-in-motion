"""Verify exact equivalence across all 3 BPE trainers and benchmark training speed."""

from __future__ import annotations

import random
import tempfile
import time
from pathlib import Path

from solutions import (
    BPETokenizer,
    pretokenize_text,
    train_bpe,
    train_bpe_fast_from_counts,
    train_bpe_fast_text,
    train_bpe_incremental_from_counts,
    train_bpe_incremental_text,
    train_bpe_naive_from_counts,
    train_bpe_naive_text,
)


def verify_correctness() -> None:
    # 1. Classic CS336 / Sennrich toy corpus (tests frequency + lexicographic tie-breaking)
    toy = (
        "low low low low low "
        "lower lower "
        "widest widest widest "
        "newest newest newest newest newest newest"
    )
    v1, m1 = train_bpe_naive_text(toy, vocab_size=263, special_tokens=["<|endoftext|>"])
    v2, m2 = train_bpe_incremental_text(
        toy, vocab_size=263, special_tokens=["<|endoftext|>"]
    )
    v3, m3 = train_bpe_fast_text(toy, vocab_size=263, special_tokens=["<|endoftext|>"])
    assert v1 == v2 == v3, "Vocab mismatch on toy corpus!"
    assert m1 == m2 == m3, f"Merges mismatch!\nnaive={m1}\ninc={m2}\nfast={m3}"
    print("[OK] Toy corpus exact match. First 6 merges:")
    for idx, (a, b) in enumerate(m3, 1):
        print(f"     Merge {idx}: {a!r} + {b!r} -> {(a + b)!r}")

    # 2. Overlapping repeated bytes + Unicode + Emoji + Special tokens
    tricky = (
        "aaaa aaaaa aaaaaa <|endoftext|> "
        "你好世界，人工智能大模型！🚀🔥✨ "
        "don't won't can't 12345 <|endoftext|> "
        "bbbbbb abababab aaaa"
    ) * 5
    for vs in (262, 275, 290):
        va, ma = train_bpe_naive_text(
            tricky, vocab_size=vs, special_tokens=["<|endoftext|>"]
        )
        vb, mb = train_bpe_incremental_text(
            tricky, vocab_size=vs, special_tokens=["<|endoftext|>"]
        )
        vc, mc = train_bpe_fast_text(
            tricky, vocab_size=vs, special_tokens=["<|endoftext|>"]
        )
        assert va == vb == vc and ma == mb == mc, f"Mismatch at vocab_size={vs}"

    # 3. Round-trip encode/decode check
    tok = BPETokenizer(vc, mc, special_tokens=["<|endoftext|>"])
    sample = "aaaa <|endoftext|> 你好世界🚀 don't!"
    ids = tok.encode(sample)
    decoded = tok.decode(ids)
    assert decoded == sample, f"Roundtrip failed: {decoded!r} != {sample!r}"
    assert tok.bytes_to_id[b"<|endoftext|>"] in ids
    print(
        f"[OK] Edge cases & roundtrip passed ({len(sample.encode())} bytes -> {len(ids)} tokens)."
    )

    # 4. File-based parallel pre-tokenization check
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "corpus.txt"
        p.write_text((tricky + "\n") * 200, encoding="utf-8")
        vf, mf = train_bpe(
            p, vocab_size=285, special_tokens=["<|endoftext|>"], num_workers=4
        )
        vs1, ms1 = train_bpe(
            p, vocab_size=285, special_tokens=["<|endoftext|>"], num_workers=1
        )
        assert vf == vs1 and mf == ms1, "Parallel vs single-process mismatch!"
    print("[OK] Parallel chunked pre-tokenization matches single-process exactly.")


def run_benchmark() -> None:
    rng = random.Random(336)
    syllables = [
        "trans",
        "form",
        "er",
        "att",
        "ent",
        "ion",
        "tok",
        "en",
        "iz",
        "pre",
        "train",
        "ing",
        "mod",
        "el",
        "lay",
        "norm",
        "grad",
        "opt",
        "im",
        "loss",
        "byte",
        "pair",
        "enc",
        "ode",
        "dec",
        "heap",
        "ind",
        "ex",
        "fast",
        "slow",
        "the",
        "and",
        "for",
        "with",
        "that",
        "this",
        "from",
        "into",
        "over",
        "under",
        "data",
        "text",
        "word",
        "char",
        "code",
        "math",
        "algo",
        "step",
        "time",
        "mem",
    ]
    # Build a synthetic corpus with ~6000 unique pre-tokens and Zipf-like frequencies
    vocab_words = []
    for _ in range(7000):
        k = rng.choices([2, 3, 4], weights=[3, 5, 3])[0]
        w = "".join(rng.choices(syllables, k=k))
        vocab_words.append(w)
    vocab_words = list(dict.fromkeys(vocab_words))

    chunks = list(vocab_words)  # ensure every unique word appears at least once
    n_vocab = len(vocab_words)
    for _ in range(60000):
        idx = min(n_vocab - 1, int(rng.paretovariate(1.1) * 15) % n_vocab)
        chunks.append(vocab_words[idx])
    corpus = " ".join(chunks)
    counts = pretokenize_text(corpus, ["<|endoftext|>"])
    print(
        f"\nBenchmark corpus: {len(corpus):,} chars, {len(counts):,} unique pre-tokens"
    )

    for num_merges in (200, 500, 1000):
        vs = 257 + num_merges

        t0 = time.perf_counter()
        v1, m1 = train_bpe_naive_from_counts(counts, vs, ["<|endoftext|>"])
        t_naive = time.perf_counter() - t0

        t0 = time.perf_counter()
        v2, m2 = train_bpe_incremental_from_counts(counts, vs, ["<|endoftext|>"])
        t_inc = time.perf_counter() - t0

        t0 = time.perf_counter()
        v3, m3 = train_bpe_fast_from_counts(counts, vs, ["<|endoftext|>"])
        t_fast = time.perf_counter() - t0

        assert m1 == m2 == m3 and v1 == v2 == v3
        print(
            f"  merges={num_merges:4d} | "
            f"Naive: {t_naive:6.3f}s | "
            f"Inc: {t_inc:6.3f}s ({t_naive / t_inc:5.1f}x) | "
            f"Fast(Heap): {t_fast:6.3f}s ({t_naive / t_fast:5.1f}x)"
        )


if __name__ == "__main__":
    verify_correctness()
    run_benchmark()
