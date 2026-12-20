"""双月条件速度网络与欧拉采样。"""

import argparse
from examples import ASSETS as OUTPUT, animate
import math

import numpy as np
import torch
from torch import nn

STEPS = 10
N = 500


def moons(labels):
    angle = torch.rand(len(labels)) * math.pi
    arc = torch.stack([angle.cos(), angle.sin()], -1)
    reflected = torch.tensor([1.0, 0.4]) - arc
    points = torch.where(labels[:, None] == 0, arc, reflected)
    return (points + 0.06 * torch.randn_like(points) - torch.tensor([0.5, 0.2])) / 0.7


class Velocity(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer("freq", torch.logspace(0.0, 3.0, 32))
        self.time = nn.Sequential(nn.Linear(64, 64), nn.SiLU(), nn.Linear(64, 64))
        self.label = nn.Embedding(4, 64)
        nn.init.normal_(self.label.weight, std=0.02)
        layers = []
        for width in [66, 128, 128]:
            layers.extend([nn.Linear(width, 128), nn.SiLU()])
        self.net = nn.Sequential(*layers, nn.Linear(128, 2))

    def forward(self, x, t, label):
        a = t * self.freq
        h = self.time(torch.cat((a.sin(), a.cos()), dim=-1)) + self.label(label)
        return self.net(torch.cat((x, h), dim=-1))


def train(count=5000, batch=512):
    model = Velocity()
    opt = torch.optim.Adam(model.parameters(), lr=0.001)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(opt, count)
    for i in range(count):
        c = torch.randint(2, (batch,))
        end = moons(c)
        c[torch.rand(batch) < 0.1] = 2  # Drop condition on 10% of examples.
        t = torch.rand(batch, 1)
        start = torch.randn_like(end)
        position = (1 - t) * start + t * end
        loss = (model(position, t, c) - (end - start)).square().mean()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        scheduler.step()
        if (i + 1) % 1000 == 0:
            print(i + 1, "loss", round(loss.item(), 4), flush=True)
    return model.eval()


@torch.no_grad()
def sample(model):
    # Pure class conditioning, independent Gaussian starts, batched across both classes.
    c = torch.arange(2).repeat_interleave(N)
    x = torch.randn(2 * N, 2)
    positions = [x]
    speeds = []
    for k in range(STEPS):
        v = model(x, torch.full((2 * N, 1), k / STEPS), c)
        x = x + v / STEPS
        positions.append(x)
        speeds.append(v)
    return torch.stack(positions), torch.stack(speeds)


def record(model):
    torch.manual_seed(88)
    path, v = sample(model)
    # A separate set of illustrations, independent of the generated trajectories.
    torch.manual_seed(12)
    start = torch.randn(2 * N, 2)
    end = moons(torch.arange(2).repeat_interleave(N))
    # Use a round-number example on the upper crescent for the arithmetic.
    start[0] = torch.tensor([-2.0, -1.0])
    end[0] = torch.tensor([0.0, 1.0])
    start[1] = torch.tensor([0.0, -0.4])
    end[1] = torch.tensor([-2.0, 0.4])
    # Query the actual field for the upper class for every display time.
    grid = torch.cartesian_prod(
        torch.arange(-3.0, 3.01, 0.6), torch.arange(-2.4, 2.41, 0.6)
    )
    with torch.no_grad():
        label = torch.zeros(len(grid), dtype=torch.long)
        midpoint_v = model((start[:1] + end[:1]) / 2, torch.tensor([[0.5]]), label[:1])
        field = torch.stack(
            [
                model(grid, torch.full((len(grid), 1), k / 100), label)
                for k in range(101)
            ]
        )
    np.savez_compressed(
        OUTPUT / "samples.npz",
        path=path.numpy(),
        v=v.numpy(),
        grid=grid.numpy(),
        field=field.numpy(),
        midpoint=midpoint_v[0].numpy(),
        start=start.numpy(),
        end=end.numpy(),
    )
    print("Bounds", path.abs().max(), start.abs().max(), end.abs().max())


@torch.inference_mode()
def fields(model):
    # 渲染器按最近时刻查找速度，包含所有欧拉步的起点。
    all_t = np.linspace(0, 1, 501)
    grid = torch.cartesian_prod(
        torch.arange(-2.5, 2.51, 0.5), torch.arange(-2.0, 2.01, 0.5)
    )
    labels = torch.arange(2).repeat_interleave(len(grid))
    vectors = []
    for t in all_t:
        z = model(grid.repeat(2, 1), torch.full((len(labels), 1), float(t)), labels)
        vectors.append(z.view(2, -1, 2))
    vectors = torch.stack(vectors).numpy()
    data = np.load(OUTPUT / "samples.npz")
    c = torch.arange(2).repeat_interleave(N)
    paths = {}
    for steps in (2, 10, 100):
        x = torch.from_numpy(data["path"][0])
        states = [x]
        for k in range(steps):
            speed = model(x, torch.full((len(c), 1), k / steps), c)
            if steps == 10:
                assert np.max(np.abs(data["v"][k] - speed.numpy())) < 1e-5
            x = x + speed / steps
            states.append(x)
        seq = torch.stack(states).numpy()
        paths[f"path{steps}"] = seq
    assert np.max(abs(paths["path10"] - data["path"])) < 1e-5
    np.savez_compressed(
        OUTPUT / "fields.npz", t=all_t, grid=grid.numpy(), field=vectors, **paths
    )


def draw(points):
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (640, 480), "#080f1d")
    pen = ImageDraw.Draw(image)
    for i, (u, v) in enumerate(points):
        x, y = 320 + 87 * u, 240 - 87 * v
        pen.ellipse(
            (x - 2, y - 2, x + 2, y + 2), fill="#58aeff" if i < N else "#4bf3b0"
        )
    return image


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=5000)
    parser.add_argument("--sample-only", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(2)
    torch.manual_seed(612)
    checkpoint = OUTPUT / "velocity.pt"
    if args.sample_only:
        model = Velocity()
        model.load_state_dict(
            torch.load(checkpoint, map_location="cpu", weights_only=True)
        )
        model.eval()
    else:
        model = train(args.steps)
        torch.save(model.state_dict(), checkpoint)
    record(model)
    fields(model)
    from simulation import alternate

    alternate(model)
    animate("moons", np.load(OUTPUT / "samples.npz")["path"], draw)
