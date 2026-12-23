"""Reuse the original vector art, with an eight-section navigation strip."""

import chapters as original
import segmentation
from art import BLUE, GREEN, INK, LINE, Page, paper
from script import BOOK, FPS, META


def draw(name, k):
    j = BOOK.index(name)
    data = META[name]
    speed = j == 4 and k >= data["cues"][-1]["start"] * FPS
    if j < 6 and not speed:
        g = (segmentation if j == 1 else original).draw(name, k)
        g.c.set_source_surface(paper(), 0, 0)
        g.c.rectangle(1304, 54, 602, 56)
        g.c.fill()
    else:
        t = k / FPS
        cues = data["cues"]
        i = max(n for n, c in enumerate(cues) if c["start"] <= t)
        p = min(1, (t - cues[i]["start"]) / (cues[i]["end"] - cues[i]["start"]))
        g = Page()
        g.pill(133, 84, f"{j + 1:02}", 105, 74, BLUE, 46, mono=True)
        g.txt(
            222,
            84,
            {
                4: original.TITLES[4],
                6: "自定义词元与向量预热",
                7: "从文本到词元，再回到文本",
            }[j],
            56,
            INK,
            1060,
            align=0,
        )
        g.line(80, 153, 1840, 153, LINE, 2)
        if j == 6:
            from lesson import lesson

            lesson(g, i, p)
        elif speed:
            original.quick_comparison(g, p)
        else:
            original.conclusion(g, i, p)
    for z in range(8):
        x = 1316 + 68 * z
        g.line(x, 83, x + 48, 83, LINE, 10)
        f = 1 if z < j else k / data["frames"] if z == j else 0
        if f:
            g.line(x, 83, x + 48 * f, 83, GREEN if z < j else BLUE, 10)
    return g
