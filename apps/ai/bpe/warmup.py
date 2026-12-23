"""Reproducible synthetic CPU experiment. No checkpoints or network requests."""

import json
from collections import Counter
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

HERE = Path(__file__).resolve().parent
from add_tokens import (
    END,
    TOOL,
    BPETokenizer,
    WithWholeWord,
    extend_special,
    train_bpe_fast_from_counts,
)


def tokenizer_demo():
    counts = Counter(
        {
            tuple(bytes([x]) for x in w.encode()): n
            for w, n in [("low", 5), ("lower", 2), ("widest", 3), ("newest", 6)]
        }
    )
    v, m = train_bpe_fast_from_counts(counts, 263, [END])
    old = BPETokenizer(v, m, [END])
    special = extend_special(old, TOOL)
    added = WithWholeWord(special, "lowest")
    naive = extend_special(special, "lowest")
    bare = BPETokenizer({**v, 263: b"lowest"}, m, [END])
    assert bare.encode("lowest") == old.encode("lowest") == [260, 258]
    assert added.encode("lowest") == [264]
    assert added.encode(" lowest!") == [32, 264, 33]
    for x in ("slowest", "Lowest", "lowest2", "_lowest", "lowest_", "好lowest"):
        assert added.encode(x) == old.encode(x)
    assert naive.encode("slowest") == [115, 264]
    assert added.encode("slowest") == [115, 260, 258]
    assert len(old.encode(TOOL)) == 13 and added.encode(TOOL) == [263]
    assert added.encode("low" + TOOL + "est") == [260, 263, 258]
    assert extend_special(old, "<|tool", TOOL).encode(TOOL) == [264]
    assert old.merges == added.merges and all(added.vocab[k] == v[k] for k in v)
    rows = {}
    for s in [
        "lowest",
        "slowest",
        "Lowest",
        "lowest2",
        "_lowest",
        " lowest!",
        TOOL,
        "low" + TOOL + "est",
    ]:
        ids = added.encode(s)
        assert added.decode(ids) == s
        rows[s] = [old.encode(s), ids]
    return old, added, rows


class TinyLM(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb = nn.Embedding(263, 32)
        nn.init.normal_(self.emb.weight, std=0.10)
        self.pos = nn.Embedding(48, 32)
        nn.init.normal_(self.pos.weight, std=0.05)
        self.layer = nn.TransformerEncoderLayer(
            32, 4, 64, dropout=0.0, batch_first=True
        )
        self.norm = nn.LayerNorm(32)

    def forward(self, ids, table):
        n = ids.size(1)
        x = F.embedding(ids, table) + self.pos(torch.arange(n))
        mask = torch.ones(n, n, dtype=torch.bool).triu(1)
        return F.linear(self.norm(self.layer(x, src_mask=mask)), table)


def batch(tokenizer, prefixes):
    records = [
        f"{key}|{tail}"
        for key in prefixes
        for tail in ["min:lowest!", "max:highest.", "avg:middle."]
    ]
    seq = [torch.tensor(tokenizer.encode(s) + [256]) for s in records]
    padded = nn.utils.rnn.pad_sequence(seq, batch_first=True, padding_value=-100)
    return padded[:, :-1].clamp_min(0), padded[:, 1:]


def ce(logits, y):
    return F.cross_entropy(logits.flatten(0, 1), y.flatten(0))


def experiment():
    torch.set_num_threads(1)
    torch.manual_seed(336)
    old, new, rows = tokenizer_demo()
    model = TinyLM()
    train = "ABCDEFGH"
    holdout = "IJ"
    x, y = batch(old, train)
    opt = torch.optim.AdamW(model.parameters(), lr=0.007)
    for _ in range(140):
        loss = ce(model(x, model.emb.weight), y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    model.eval().requires_grad_(False)
    frozen = {k: v.clone() for k, v in model.state_dict().items()}
    with torch.no_grad():
        original = model.emb.weight.detach()
        marker = original[old.encode("call a tool")].mean(0, keepdim=True)
        base = torch.cat([original, marker])
        ids = old.encode("lowest")
        init = original[ids].mean(0, keepdim=True)
    # A separate parameter isolates the new row even with AdamW weight decay.
    # Keep the untrained marker fixed, and use the same table for the output.
    row = nn.Parameter(init.clone())
    opt = torch.optim.AdamW([row], lr=0.012, weight_decay=0.0)
    x, y = batch(new, train)
    vx, vy = batch(new, holdout)

    # Freeze one held-out prefix for the on-screen before/after comparison.
    prefix = f"{holdout[0]}|min:"
    old_prefix = torch.tensor([old.encode(prefix)])
    with torch.no_grad():
        p_low = model(old_prefix, original)[0, -1].softmax(0)[ids[0]].item()
    assert new.encode(prefix + "lowest!") == new.encode(prefix) + [264, 33]
    position = len(new.encode(prefix)) - 1
    assert vy[0, position : position + 2].tolist() == [264, 33]

    def gather_logits():
        return torch.cat((base, row))

    log = []
    for step in range(41):
        with torch.no_grad():
            scores = model(vx, gather_logits())
            focus = vy.eq(264)
            after = vx.eq(264)
            other = ~focus.any(dim=1)
            log.append(
                {
                    "step": step,
                    "p_lowest": scores[0, position].softmax(0)[264].item(),
                    "p_bang": scores[0, position + 1].softmax(0)[33].item(),
                    "p_low": scores[0, position].softmax(0)[ids[0]].item(),
                    "new_nll": F.cross_entropy(scores[focus], vy[focus]).item(),
                    "next_nll": F.cross_entropy(scores[after], vy[after]).item(),
                    "other_nll": ce(scores[other], vy[other]).item(),
                    "coords": row[0, :5].tolist(),
                }
            )
        if step == 40:
            break
        opt.zero_grad()
        loss = ce(model(x, gather_logits()), y)
        loss.backward()
        opt.step()
    assert all(torch.equal(frozen[k], v) for k, v in model.state_dict().items())
    assert torch.equal(gather_logits()[:264], base) and not torch.equal(row, init)
    result = {
        "prefix": prefix,
        "original_p_low": p_low,
        "seed": 336,
        "train": train,
        "holdout": holdout,
        "ids": rows,
        "source": original[ids, :5].tolist(),
        "log": log,
    }
    target = HERE.parents[2] / "output/bpe/warmup.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(rows)
    print(*log[::10], sep="\n")


if __name__ == "__main__":
    experiment()
