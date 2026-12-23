"""Extend the lesson's six-merge tokenizer without retraining it.

From the repo root:
uv run --no-sync --with regex python apps/ai/bpe/add_tokens.py
"""

import re
from collections import Counter

if __package__:
    from .solutions import BPETokenizer, train_bpe_fast_from_counts
else:
    from solutions import BPETokenizer, train_bpe_fast_from_counts

END = "<|endoftext|>"
TOOL = "<|tool_call|>"


def extend_special(old: BPETokenizer, *markers: str) -> BPETokenizer:
    """Keep old byte IDs, including sparse ones. Recognize longest specials first."""
    vocab = old.vocab.copy()
    names = list(dict.fromkeys([*old.special_tokens, *markers]))
    next_id = max(vocab, default=-1) + 1
    for name in names:
        if not name:
            raise ValueError("A marker cannot be empty")
        raw = name.encode()
        if raw not in old.bytes_to_id:
            vocab[next_id] = raw
            next_id += 1
    return BPETokenizer(vocab, old.merges, names)


class WithWholeWord(BPETokenizer):
    """A single ordinary English word, matched case-sensitively before BPE."""

    def __init__(self, old: BPETokenizer, word: str):
        if not re.fullmatch("[a-zA-Z]+", word):
            raise ValueError("This example takes one English word")
        vocab = old.vocab.copy()
        raw = word.encode()
        if raw not in old.bytes_to_id:
            vocab[max(vocab) + 1] = raw
        super().__init__(vocab, old.merges, old.special_tokens)
        self.word = word
        self.match_word = re.compile(rf"(?<!\w)({re.escape(word)})(?!\w)")

    def encode(self, text):
        out = []
        # Keep a marker intact even if it contains the new word.
        chunks = self._special_pat.split(text) if self._special_pat else [text]
        for chunk in chunks:
            if chunk in self.special_tokens:
                out.append(self.bytes_to_id[chunk.encode()])
                continue
            for part in self.match_word.split(chunk):
                if part == self.word:
                    out.append(self.bytes_to_id[part.encode()])
                elif part:
                    out.extend(super().encode(part))
        return out


def demo():
    counts = Counter(
        {
            tuple(bytes([b]) for b in s.encode()): n
            for s, n in [("low", 5), ("lower", 2), ("widest", 3), ("newest", 6)]
        }
    )
    vocab, rules = train_bpe_fast_from_counts(counts, 263, [END])
    base = BPETokenizer(vocab, rules, [END])
    # A table entry alone is unreachable without a merge or explicit matcher.
    table_only = BPETokenizer({**vocab, 263: TOOL.encode()}, rules, [END])
    special = extend_special(base, TOOL)
    normal = WithWholeWord(special, "lowest")
    assert table_only.encode(TOOL) == base.encode(TOOL)
    assert special.encode(TOOL) == [263] and special.encode(END) == [256]
    assert special.encode("lowest") == base.encode("lowest") == [260, 258]
    assert special.encode("lowest" + TOOL + "世") == [260, 258, 263, 228, 184, 150]
    assert extend_special(special, TOOL).vocab == special.vocab
    assert normal.encode("lowest") == [264]
    assert normal.encode("slowest") == base.encode("slowest")
    assert (
        all(normal.vocab[k] == v for k, v in vocab.items()) and normal.merges == rules
    )
    for model in (base, table_only, special, normal):
        for text in (
            TOOL,
            "lowest" + TOOL + "世",
            END + TOOL + TOOL,
            "lowest",
            "slowest",
            "The lowest!",
        ):
            assert model.decode(model.encode(text)) == text
    for label, model in [
        ("原模型", base),
        ("只加词表", table_only),
        ("注册特殊标记", special),
        ("再加独立词", normal),
    ]:
        print(
            label,
            "标记",
            model.encode(TOOL),
            "lowest",
            model.encode("lowest"),
            "slowest",
            model.encode("slowest"),
        )
    print("含特殊标记", special.encode("lowest" + TOOL + "世"))


if __name__ == "__main__":
    demo()
