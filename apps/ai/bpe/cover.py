"""Use the lesson's type and token tiles for the publication cover."""

from art import BLUE, DIM, GOLD, GREEN, INK, LINE, Page
from script import OUT


def cover():
    g = Page()
    g.pill(385, 151, "CS336   /   作业一", 482, 96, BLUE, 54)
    g.line(674, 151, 1760, 151, LINE, 5)
    g.txt(140, 400, "BPE", 320, GREEN, 650, True, align=0)
    g.txt(804, 400, "词表训练", 221, INK, 979, align=0)
    g.txt(147, 613, "从字节到词元", 90, DIM, 680, align=0)
    g.txt(1770, 613, "从  low  到  lowest", 82, BLUE, 885, align=1)
    for x, word, w, color in [
        (315, "low", 348, BLUE),
        (803, "est", 348, GOLD),
        (1476, "lowest", 606, GREEN),
    ]:
        g.token(x, 845, word, w, color, 1, 188, 122)
    g.txt(557, 845, "+", 107, INK, 145, True)
    g.arrow(1016, 845, 1132, 845, INK, 10)
    OUT.mkdir(parents=True, exist_ok=True)
    g.s.write_to_png(str(OUT / "cover.png"))


if __name__ == "__main__":
    cover()
