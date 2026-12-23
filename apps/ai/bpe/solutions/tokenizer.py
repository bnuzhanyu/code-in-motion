"""CS336 Assignment 1 — Byte-Level BPE Tokenizer (encode / decode)."""

from __future__ import annotations

import heapq
import re
from collections.abc import Iterable, Iterator

from .pretokenize import GPT2_PAT


class BPETokenizer:
    """Byte-level BPE tokenizer matching the CS336 Assignment 1 interface."""

    def __init__(
        self,
        vocab: dict[int, bytes],
        merges: list[tuple[bytes, bytes]],
        special_tokens: list[str] | None = None,
    ) -> None:
        self.vocab: dict[int, bytes] = dict(vocab)
        self.merges: list[tuple[bytes, bytes]] = list(merges)
        self.special_tokens: list[str] = list(special_tokens or [])

        self.bytes_to_id: dict[bytes, int] = {v: k for k, v in self.vocab.items()}
        for tok in self.special_tokens:
            tb = tok.encode("utf-8")
            if tb not in self.bytes_to_id:
                new_id = max(self.vocab, default=-1) + 1
                self.vocab[new_id] = tb
                self.bytes_to_id[tb] = new_id

        self.merge_ranks: dict[tuple[bytes, bytes], int] = {
            pair: rank for rank, pair in enumerate(self.merges)
        }
        if self.special_tokens:
            escaped = [
                re.escape(tok)
                for tok in sorted(self.special_tokens, key=len, reverse=True)
            ]
            self._special_pat: re.Pattern[str] | None = re.compile(
                "(" + "|".join(escaped) + ")"
            )
        else:
            self._special_pat = None
        self._cache: dict[bytes, list[int]] = {}

    def _encode_pretoken(self, raw: bytes) -> list[int]:
        cached = self._cache.get(raw)
        if cached is not None:
            return cached

        n = len(raw)
        if n == 0:
            return []
        if n == 1:
            ids = [self.bytes_to_id[raw]]
            self._cache[raw] = ids
            return ids

        # Fast O(L log L) doubly-linked-list + min-heap merge (by merge rank, left-to-right tie-break)
        tokens: list[bytes] = [bytes([b]) for b in raw]
        prev_idx = list(range(-1, n - 1))
        next_idx = list(range(1, n)) + [-1]
        alive = [True] * n
        ver = [0] * n

        heap: list[tuple[int, int, int, int]] = []
        for i in range(n - 1):
            rank = self.merge_ranks.get((tokens[i], tokens[i + 1]))
            if rank is not None:
                heapq.heappush(heap, (rank, i, 0, 0))

        while heap:
            rank, i, vi, vj = heapq.heappop(heap)
            j = next_idx[i]
            if j == -1 or not alive[i] or not alive[j]:
                continue
            if ver[i] != vi or ver[j] != vj:
                continue
            if self.merge_ranks.get((tokens[i], tokens[j])) != rank:
                continue

            # Merge node j into node i in O(1)
            tokens[i] = tokens[i] + tokens[j]
            alive[j] = False
            ver[i] += 1
            nxt = next_idx[j]
            next_idx[i] = nxt
            if nxt != -1:
                prev_idx[nxt] = i

            # Re-check left and right neighbors
            prv = prev_idx[i]
            if prv != -1:
                r = self.merge_ranks.get((tokens[prv], tokens[i]))
                if r is not None:
                    heapq.heappush(heap, (r, prv, ver[prv], ver[i]))
            if nxt != -1:
                r = self.merge_ranks.get((tokens[i], tokens[nxt]))
                if r is not None:
                    heapq.heappush(heap, (r, i, ver[i], ver[nxt]))

        ids: list[int] = []
        cur = 0
        while cur != -1:
            ids.append(self.bytes_to_id[tokens[cur]])
            cur = next_idx[cur]

        self._cache[raw] = ids
        return ids

    def encode(self, text: str) -> list[int]:
        if not text:
            return []
        parts = self._special_pat.split(text) if self._special_pat else [text]
        out: list[int] = []
        special_set = set(self.special_tokens)
        for part in parts:
            if not part:
                continue
            if part in special_set:
                out.append(self.bytes_to_id[part.encode("utf-8")])
            else:
                for match in GPT2_PAT.finditer(part):
                    out.extend(self._encode_pretoken(match.group(0).encode("utf-8")))
        return out

    def encode_iterable(self, iterable: Iterable[str]) -> Iterator[int]:
        for chunk in iterable:
            yield from self.encode(chunk)

    def decode(self, ids: list[int]) -> str:
        raw = b"".join(self.vocab[i] for i in ids)
        return raw.decode("utf-8", errors="replace")
