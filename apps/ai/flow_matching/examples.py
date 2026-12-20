"""独立示例和预览共用的输出目录。"""

import os

os.environ["FM_EXAMPLES"] = "1"
from script import OUT, ASSETS

ASSETS.mkdir(parents=True, exist_ok=True)


def animate(name, states, draw):
    frames = [draw(x) for x in states]
    frames[-1].save(OUT / f"{name}.png")
    frames[0].save(
        OUT / f"{name}.gif",
        save_all=True,
        append_images=frames[1:],
        duration=[4000 // (len(states) - 1)] * (len(states) - 1) + [1100],
        loop=0,
    )
    print(OUT / f"{name}.gif")
