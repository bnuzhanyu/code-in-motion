"""MNIST 条件生成与 CFG 引导采样。"""

import argparse
import math
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
from examples import ASSETS, animate
from dataset import load_train

N_CLS = 10
NULL = N_CLS  # 空类别 ∅ 的索引，CFG 用
P_DROP = 0.1  # 训练时丢弃标签的概率


# ------------------------------------------------------------------ 网络
class TimeEmbed(nn.Module):
    """正弦时间编码 + MLP。"""

    def __init__(self, dim: int):
        super().__init__()
        self.dim = dim
        half = dim // 2
        self.register_buffer(
            "freqs", torch.exp(torch.linspace(0, math.log(1000), half))
        )
        self.mlp = nn.Sequential(nn.Linear(dim, dim), nn.SiLU(), nn.Linear(dim, dim))

    def forward(self, t: torch.Tensor) -> torch.Tensor:
        ang = t[:, None] * self.freqs[None, :]
        return self.mlp(torch.cat([ang.sin(), ang.cos()], dim=1))


class Block(nn.Module):
    """残差块，条件通过 FiLM 式的逐通道偏移注入（图像扩散模型的标准做法）。"""

    def __init__(self, cin: int, cout: int, emb: int):
        super().__init__()
        self.norm1 = nn.GroupNorm(8, cin)
        self.conv1 = nn.Conv2d(cin, cout, 3, padding=1)
        self.emb = nn.Linear(emb, cout)
        self.norm2 = nn.GroupNorm(8, cout)
        self.conv2 = nn.Conv2d(cout, cout, 3, padding=1)
        self.skip = nn.Conv2d(cin, cout, 1) if cin != cout else nn.Identity()

    def forward(self, x: torch.Tensor, h: torch.Tensor) -> torch.Tensor:
        y = self.conv1(F.silu(self.norm1(x)))
        y = y + self.emb(h)[:, :, None, None]  # 注入 t 与 c
        y = self.conv2(F.silu(self.norm2(y)))
        return y + self.skip(x)


class CondUNet(nn.Module):
    """三层分辨率的小 UNet: 28 → 14 → 7。"""

    def __init__(self, base: int = 64, emb: int = 128):
        super().__init__()
        self.temb = TimeEmbed(emb)
        self.cemb = nn.Embedding(N_CLS + 1, emb)  # 最后一行是空类别 ∅
        nn.init.normal_(self.cemb.weight, std=0.02)

        c1, c2, c3 = base, base * 2, base * 2
        self.inp = nn.Conv2d(1, c1, 3, padding=1)
        self.d1 = Block(c1, c1, emb)
        self.down1 = nn.Conv2d(c1, c1, 3, stride=2, padding=1)  # 28→14
        self.d2 = Block(c1, c2, emb)
        self.down2 = nn.Conv2d(c2, c2, 3, stride=2, padding=1)  # 14→7
        self.mid = Block(c2, c3, emb)
        self.u2 = Block(c3 + c2, c2, emb)
        self.u1 = Block(c2 + c1, c1, emb)
        self.out_norm = nn.GroupNorm(8, c1)
        self.out = nn.Conv2d(c1, 1, 3, padding=1)
        nn.init.zeros_(self.out.weight)  # 零初始化输出层，训练更稳
        nn.init.zeros_(self.out.bias)

    def forward(
        self, x: torch.Tensor, t: torch.Tensor, c: torch.Tensor
    ) -> torch.Tensor:
        h = self.temb(t) + self.cemb(c)  # 时间与类别相加后注入
        x0 = self.inp(x)
        s1 = self.d1(x0, h)  # 28
        s2 = self.d2(self.down1(s1), h)  # 14
        m = self.mid(self.down2(s2), h)  # 7
        y = F.interpolate(m, size=s2.shape[-2:], mode="nearest")
        y = self.u2(torch.cat([y, s2], 1), h)  # 14
        y = F.interpolate(y, size=s1.shape[-2:], mode="nearest")
        y = self.u1(torch.cat([y, s1], 1), h)  # 28
        return self.out(F.silu(self.out_norm(y)))


def train(steps, batch, base):
    images, labels = load_train()
    train_x = torch.tensor(images, dtype=torch.float32) / 127.5 - 1
    train_y = torch.tensor(labels, dtype=torch.long)
    model = CondUNet(base)
    lr = 2e-3
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    sched = (
        torch.optim.lr_scheduler.OneCycleLR(
            opt, max_lr=lr, total_steps=steps, pct_start=0.1
        )
        if steps > 10
        else None
    )
    ema = {k: v.detach().clone() for k, v in model.state_dict().items()}
    for step in range(1, steps + 1):
        idx = torch.randint(0, len(train_x), (batch,))
        x1, c = train_x[idx], train_y[idx]
        x0 = torch.randn_like(x1)
        t = torch.sigmoid(torch.randn(batch))

        # 条件路径与条件速度
        xt = (1 - t[:, None, None, None]) * x0 + t[:, None, None, None] * x1
        ut = x1 - x0

        # CFG：随机把标签换成空类别
        c_in = torch.where(torch.rand(batch) < P_DROP, torch.full_like(c, NULL), c)

        loss = (model(xt, t, c_in) - ut).pow(2).mean()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if sched:
            sched.step()

        with torch.no_grad():
            # 预热期用更小的 decay，避免 EMA 长期偏向随机初始权重。
            # 固定 0.999 时，3000 步后初值仍残留 0.999^3000 ≈ 5%，生成会偏模糊。
            d = min(0.999, (1 + step) / (10 + step))
            for k, v in model.state_dict().items():
                ema[k].mul_(d).add_(v.float(), alpha=1 - d)

        if step % 100 == 0 or step == steps:
            print(step, "loss", loss.item(), flush=True)
    return {"base": base, "ema": ema}


@torch.inference_mode()
def integrate(checkpoint, guidance):
    model = CondUNet(base=checkpoint["base"])
    model.load_state_dict(checkpoint["ema"])
    model.eval()
    torch.manual_seed(1218)
    c = torch.arange(10).repeat(3)
    blank = torch.full_like(c, 10)
    x = torch.randn(len(c), 1, 28, 28)
    states, velocities = [x[:, 0]], []
    for k in range(50):
        t = torch.full((len(c),), k / 50)
        uncond = model(x, t, blank)
        v = uncond + guidance * (model(x, t, c) - uncond)
        x = x + 0.02 * v
        states.append(x[:, 0])
        velocities.append(v[:, 0])
    states = torch.stack(states).numpy()
    np.savez_compressed(
        ASSETS / "digits.npz", x=states, v=torch.stack(velocities).numpy(), c=c.numpy()
    )
    return states


def draw(x):
    grid = x.reshape(3, 10, 28, 28).transpose(0, 2, 1, 3).reshape(84, 280)
    return Image.fromarray(np.clip((grid + 1) * 127.5, 0, 255).astype(np.uint8)).resize(
        (840, 252), Image.Resampling.NEAREST
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=3000)
    parser.add_argument("--batch", type=int, default=128)
    parser.add_argument("--base", type=int, choices=[32, 64], default=64)
    parser.add_argument("--guidance", type=float, default=3.0)
    parser.add_argument("--sample-only", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(3)
    torch.manual_seed(0)
    path = ASSETS / "mnist.pt"
    if args.sample_only:
        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    else:
        checkpoint = train(args.steps, args.batch, args.base)
        torch.save(checkpoint, path)
    animate("digits", integrate(checkpoint, args.guidance), draw)
