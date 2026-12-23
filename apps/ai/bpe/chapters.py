"""A cue-driven vector film. Frame numbers are local to each chapter."""

import itertools
import json
from math import pi, sin

from art import (
    BLUE,
    DARK,
    DIM,
    GOLD,
    GREEN,
    INK,
    LINE,
    RED,
    SOFT,
    VIOLET,
    Page,
    mix,
    ramp,
)
from script import BOOK, END, FPS, META, OUT

TRACE = json.loads((OUT / "trace.json").read_text())
STEPS = TRACE["steps"]
WORDS = ["low", "lower", "widest", "newest"]
WEIGHTS = [5, 2, 3, 6]
TITLES = [
    "文字怎样变成整数",
    "先划分边界，再压缩语料",
    "六轮合并，学出一张词表",
    "时间都花在了哪里",
    "让更新只发生在局部",
    "用学到的规则读懂新词",
]


def draw(name, k):
    t = k / FPS
    j = BOOK.index(name)
    cues = META[name]["cues"]
    i = max(q for q, c in enumerate(cues) if c["start"] <= t)
    c = cues[i]
    p = min(1, (t - c["start"]) / (c["end"] - c["start"]))
    g = Page()
    g.pill(133, 84, f"0{j + 1}", 105, 74, BLUE, 46, mono=True)
    g.txt(222, 84, TITLES[j], 56, INK, 1060, align=0)
    for z in range(7):
        x = 1365 + 69 * z
        g.line(x, 83, x + 49, 83, LINE, 10)
        f = 1 if z < j else k / META[name]["frames"] if z == j else 0
        if f:
            g.line(x, 83, x + 49 * f, 83, GREEN if z < j else BLUE, 10)
    g.line(80, 153, 1840, 153, LINE, 2)
    [intro, pre, toy, slow, fast, encode][j](g, i, p)
    # Follow the clause being narrated through the anchored diagram.
    if j == 0 and i == 4:
        g.line(
            930,
            443 + 157 * min(2, int(p * 4)),
            1384,
            443 + 157 * min(2, int(p * 4)),
            RED if p > 0.56 else BLUE,
            5,
        )
    if j == 0 and i == 6:
        g.line(883, 751, 883 + 276 * ramp(p, 0.52, 0.85), 751, GREEN, 5)
    if j == 1 and i == 5:
        for X in (412, 1508):
            q = ramp(p, 0.14, 0.63)
            g.line(X - 104, 758, X - 104 + q * 106, 758, GREEN, 6)
            g.dot(X + 165, 600 + 159 * ramp(p, 0.55, 0.88), 8, RED)
    if j == 3 and i == 8:
        for n in [7, 21, 38]:
            g.dot(
                224 + 134 * (n % 12),
                408 + 119 * (n // 12),
                7 + 4 * sin(p * 4 * pi),
                GREEN,
            )
    return g


def wordrows(g, rows, pair=(), p=0, dim=False, x=234, unit=112, show=True):
    for j, (seq, n) in enumerate(zip(rows, WEIGHTS)):
        y = 323 + 139 * j
        hit = any(list(seq[k : k + 2]) == list(pair) for k in range(len(seq) - 1))
        a = 0.43 if dim and not hit else 1
        g.txt(x - 98, y, "×" + str(n), 47, BLUE if a == 1 else DIM, 120, True, a)
        g.tape(x, y, seq, unit, pair, p, a, GOLD if show else SOFT)


def rule(g, x, y, k, a=1, active=False):
    s = STEPS[k]
    if active:
        g.box(x - 286, y - 37, 572, 74, SOFT, 16, a)
    g.txt(x - 220, y, k, 39, DIM, 66, True, a)
    g.txt(x - 64, y, " + ".join(s["pair"]), 43, GOLD if active else INK, 204, True, a)
    g.txt(x + 105, y, "".join(s["pair"]), 46, GREEN, 143, True, a)
    g.txt(x + 228, y, s["id"], 38, BLUE, 100, True, a)


def toy(g, i, p):
    rows = STEPS[0]["rows"]
    g.line(1018, 198, 1018, 805, LINE, 3)
    g.txt(136, 222, "词频", 38, DIM)
    g.txt(562, 222, "语料中的词元", 40, BLUE)
    if i < 2:
        for j, (w, n) in enumerate(zip(WORDS, WEIGHTS)):
            a = ramp(p, 0.14 + j * 0.19, 0.28 + j * 0.19) if not i and j else 1
            y = 323 + 139 * j
            g.txt(136, y, "×" + str(n), 47, BLUE, a=a)
            z = ramp(p, 0.02 + j * 0.05, 0.29 + j * 0.05) if i else 0
            if z < 1:
                g.token(234 + len(w) * 56, y, w, len(w) * 112 - 12, SOFT, a * (1 - z))
            if z:
                g.tape(234, y, w, 112, a=z)
        g.txt(1420, 269, "初始词表" if i else "四种预分词", 51, INK)
        if i:
            for j, (txt, n) in enumerate(
                [("单字节", 256), ("特殊词元", 1), ("起始大小", 257)]
            ):
                y = 422 + j * 142
                a = ramp(p, 0.24 + j * 0.23, 0.41 + j * 0.23)
                g.txt(1280, y, txt, 47, DIM, a=a)
                g.txt(1610, y, n, 65, GREEN if j == 2 else INK, a=a)
            g.note("ID  0 – 255   单字节             ID  256   文档结束标记")
        else:
            g.txt(
                1420,
                511,
                sum(n for j, n in enumerate(WEIGHTS) if j == 0 or p > 0.23 + j * 0.19),
                125,
                GREEN,
            )
            g.txt(1420, 677, "次出现", 47, DIM)
            g.note("直接从词频表开始    ·    四个片段均不含前导空格")
        return
    if i <= 6:
        pair = () if i == 2 else ["e", "s"] if i == 3 else ["s", "t"]
        wordrows(g, rows, pair)
        if i == 2:
            z = min(6, int(p * 7))
            j = 0 if z < 2 else 1
            u = z if j == 0 else min(z - 2, 3)
            x = 290 + 112 * u
            g.edge(x, x + 112, 380 + j * 139)
            g.txt(1420, 273, "相邻出现一次", 49, DIM)
            g.txt(1420, 453, " + ".join(rows[j][u : u + 2]), 76, GOLD)
            g.txt(1420, 619, f"计入  {WEIGHTS[j]}  次", 56, GREEN)
            g.note("每个相邻位置的贡献  =  这个片段的出现次数")
            return
        g.txt(1245, 224, "相邻对", 41, DIM)
        g.txt(1630, 224, "加权次数", 41, DIM)
        for j, q in enumerate(["e + s", "s + t", "w + e", "o + w", "l + o"]):
            y = 326 + j * 103
            if j == 1 and i < 4:
                continue
            active = (j == i - 3 and i <= 4) or j == 1 and i >= 5 or j == 0 and i == 5
            if active:
                g.box(1082, y - 42, 694, 84, SOFT, 15)
            g.txt(1245, y, q, 47, GOLD if active else INK, 252, True)
            total = [9, 9, 8, 7, 7][j]
            if i == 3 + j and j < 2:
                total = (3 if p > 0.48 else 0) + (6 if p > 0.78 else 0)
                for z in range(2):
                    g.arc(
                        626 + 112 * j,
                        548 + 139 * z,
                        1625,
                        y - 49,
                        (p - 0.15 - 0.30 * z) / 0.33,
                        GOLD,
                        ["+3", "+6"][z],
                        83,
                    )
            g.txt(1630, y, total, 54, GREEN if j < 2 else DIM)
        if i == 5:
            g.note("同频时，取字典序更大的字节对", GOLD)
        elif i == 6:
            g.note(
                "s  =  115     >     e  =  101          →          s + t   胜出", GOLD
            )
            g.line(1180, 463, 1214, 463, GOLD, 6, ramp(p, 0.1, 0.5))
            g.pill(
                1430,
                797,
                "st     ID 257",
                402,
                60,
                GREEN,
                43,
                ramp(p, 0.69, 0.91),
                True,
            )
        else:
            g.note(("e + s" if i == 3 else "s + t") + "       3  +  6  =  9", GREEN)
        return
    k, r = 0, p
    if i == 8:
        k = 1
    if i in (9, 10):
        k = (2 if i == 9 else 4) + int(p >= 0.51)
        r = p / 0.51 if p < 0.51 else (p - 0.51) / 0.49
    if i >= 11:
        k = 5
        r = 1
    step = STEPS[k]
    z = ramp(r, 0.12 if i == 7 else 0.34, 0.65)
    wordrows(g, step["rows"], step["pair"], z)
    for x, s in [(1210, "序"), (1366, "相邻对"), (1535, "新词元"), (1658, "ID")]:
        g.txt(x, 225, s, 35, DIM)
    for j in range(k + 1):
        rule(g, 1430, 316 + 85 * j, j, 1 if j < k else ramp(r, 0.48, 0.78), j == k)
    if i < 11:
        g.arc(
            780,
            599 if k < 2 else 325 if k < 4 else 736,
            1535,
            316 + 85 * k,
            (r - 0.48) / 0.35,
            GREEN,
            "".join(step["pair"]),
        )
        g.note(
            f"第 {k + 1} 轮       {' + '.join(step['pair'])}     →     {''.join(step['pair'])}         频次  {step['value']}",
            GOLD,
        )
    elif i == 11:
        g.note("6 条合并规则    ·    按先后顺序保存    ·    词表大小 263", GREEN)
        g.dot(1110, 316 + 85 * min(5, int(p * 6)), 10, GREEN)
    else:
        g.note("如果要连续合并 10,000 次呢？", GOLD)
        g.line(105, 809, 105 + 818 * p, 809, RED, 5)


def fast(g, i, p):
    if i == 0 or i == 17:
        items = (
            ["查倒排表", "局部更新", "堆中选优"]
            if not i
            else ["弹出赢家", "查倒排表", "局部更新", "新对入堆"]
        )
        if not i:
            items = ["倒排与增量", "惰性最大堆", "多进程切分"]
        g.title("三处可以省下时间" if not i else "一次合并，只动需要改变的部分")
        for j, s in enumerate(items):
            x = 960 + (j - (len(items) - 1) * 0.5) * 434
            a = ramp(p, j * 0.18, j * 0.18 + 0.19) if j else 1
            g.pill(x, 486, s, 354, 116, [BLUE, GOLD, GREEN, VIOLET][j], 48, a)
            if j:
                g.arrow(x - 234, 486, x - 194, 486, DIM, 5, a)
            if i:
                g.txt(
                    x, 650, ["s + t", "2、3 号词", "e + st", "频次 9"][j], 45, DIM, a=a
                )
        if i:
            g.note(
                "词频表  +  目标大小     →     词表  +  有序规则",
                GREEN,
                ramp(p, 0.7, 0.89),
            )
        return
    if i <= 6:
        rows = STEPS[0]["rows"]
        g.txt(548, 220, "去重片段与权重", 42, BLUE)
        g.line(1000, 209, 1000, 802, LINE, 3)
        z = ramp(p, 0.31, 0.58) if i == 4 else float(i > 4)
        wordrows(g, rows, ["s", "t"] if i >= 3 else (), z, i >= 3)
        for j in range(4):
            y = 323 + j * 139
            if i >= 3 and j < 2:
                g.txt(870, y, "跳过", 39, DIM)
        if i < 4 or i == 6:
            g.txt(1240, 224, "频次表", 42, BLUE)
            g.txt(1609, 224, "倒排表", 42, GREEN)
            data = STEPS[1 if i == 6 else 0]["counts"][:5]
            for j, (pair, n) in enumerate(data):
                y = 321 + 104 * j
                a = ramp(p, 0.02 + j * 0.065, 0.2 + j * 0.065) if i == 2 else 1
                b = ramp(p, 0.55 + j * 0.054, 0.74 + j * 0.054) if i == 2 else 1
                if (i == 3 and j == 0) or i == 6 and int(p * 9) % 5 == j:
                    g.box(1045, y - 41, 760, 82, SOFT, 14)
                g.txt(
                    1174,
                    y,
                    " + ".join(pair),
                    41,
                    GOLD if i == 3 and j == 0 else INK,
                    225,
                    True,
                    a,
                )
                g.txt(1356, y, n, 47, BLUE, a=a)
                ids = [
                    q
                    for q, row in enumerate(STEPS[1 if i == 6 else 0]["rows"])
                    if any(row[z : z + 2] == pair for z in range(len(row) - 1))
                ]
                g.txt(1609, y, "  ".join("#" + str(q) for q in ids), 44, GREEN, a=b)
            if i == 3:
                for j in range(2):
                    g.arc(
                        1610,
                        321,
                        930,
                        601 + 139 * j,
                        (p - 0.24 - j * 0.18) * 3,
                        BLUE,
                        "#" + str(j + 2),
                    )
            g.note(
                [
                    "",
                    "相邻对   →   包含它的片段编号",
                    "按从上到下的顺序编号    #0、#1、#2、#3",
                    "s + t   →   #2  widest     #3  newest",
                    "",
                    "",
                    "每次选赢家，仍然要遍历 P 个候选",
                ][i],
                GOLD,
            )
        else:
            g.txt(1415, 222, "变化的相邻对", 46, BLUE)
            for j, (s, col, old, new) in enumerate(
                [("s + t", RED, 9, 0), ("e + s", RED, 9, 0), ("e + st", GREEN, 0, 9)]
            ):
                y = 365 + j * 153
                q = ramp(p, 0.12 + j * 0.18, 0.47 + j * 0.18) if i == 4 else 1
                g.txt(1195, y, s, 46, col, 263, True)
                g.txt(1460, y, old, 55, DIM)
                g.arrow(1530, y, 1620, y, col, 5, q)
                g.txt(1710, y, new, 60, col, a=q)
                for h, n in enumerate([3, 6]):
                    if i == 4:
                        g.arc(
                            898,
                            601 + 139 * h,
                            1702,
                            y - 58,
                            (p - 0.06 - j * 0.18 - 0.12 * h) / 0.29,
                            col,
                            "",
                            83,
                        )
                g.txt(1374, y + 58, ("+3 +6" if j == 2 else "−3 −6"), 37, col, a=q)
            g.note(
                "只改两行    ·    每个变化位置按词频 3 和 6 加权"
                if i == 4
                else "更新代价取决于命中片段的总长度",
                GREEN,
            )
        return
    if i <= 12:
        g.txt(493, 218, "训练最大堆   /   弹出顺序", 45, BLUE)
        g.txt(1427, 218, "实时频次表", 45, GREEN)
        g.line(953, 225, 953, 780, LINE)
        data = [("s + t", 9), ("e + s", 9), ("w + e", 8), ("o + w", 7)]
        if i >= 9:
            data = [("e + st", 9), ("e + s", 9), ("w + e", 8), ("o + w", 7)]
        if i >= 10:
            data = [("e + s", 9), ("w + e", 8), ("o + w", 7), ("l + o", 7)]
        phase = (
            0 if i < 11 else ramp(p, 0.08, 0.31) + ramp(p, 0.36, 0.6) if i == 11 else 2
        )
        for j, (q, n) in enumerate(data):
            y = 339 + 118 * j
            yy = y - phase * 118
            a = ramp(yy, 255, 333)
            now = [0, 2, 7, 7][j] if i >= 10 else [9, 0, 8, 7][j] if i == 9 else n
            col = RED if n != now else GREEN
            if i == 9 and j == 0:
                a *= ramp(p, 0.37, 0.71)
            g.pill(
                466, yy, q, 627, 88, GOLD if abs(yy - 339) < 36 else SOFT, 47, a, True
            )
            g.txt(
                719,
                yy,
                ("−" if i == 8 and p > 0.48 else "") + str(n),
                40,
                DARK if abs(yy - 339) < 36 else BLUE,
                94,
                True,
                a,
            )
            g.txt(1304, y, q, 47, INK, 330, True)
            g.txt(1620, y, now, 52, col)
            if abs(yy - 339) < 38:
                g.arrow(822, yy, 1093, y, col, 5, a)
            if i >= 10 and j < 2 and phase > j + 0.35:
                g.line(1162, y, 1441, y, RED, 5)
        if i == 9:
            g.arc(1615, 339, 481, 339, (p - 0.15) / 0.53, GREEN, "9", 65)
        msg = [
            "堆顶给出当前优先级最高的记录",
            "频次越高越优先"
            if p < 0.48
            else "Python 最小堆    ·    频次取负，字节对反向比较",
            "第一轮后    ·    e + st 入堆，旧记录暂时保留",
            "第二轮后    ·    e + s 已消失，w + e 仅剩 lower 中的 2 次",
            "旧值 9 ≠ 0"
            if p < 0.28
            else "旧值 8 ≠ 2"
            if p < 0.59
            else "7 = 7    ·    o + w 胜出",
            "堆中有 H 条记录    ·    单次弹出 O(log H)",
        ][i - 7]
        g.note(msg, GOLD)
        return
    g.title("并行预分词   /   先找完整文档的边界")
    centers = [226, 591, 962, 1331, 1696]
    for j, s in enumerate(["文档 A", END, "文档 B", END, "文档 C"]):
        x = centers[j]
        g.pill(
            x,
            399,
            s,
            368 if j % 2 else 302,
            98,
            VIOLET if j % 2 else SOFT,
            39 if j % 2 else 48,
            mono=bool(j % 2),
        )
    for j, x in enumerate([255, 1030]):
        u = [394, 1134][j]
        z = 0 if i < 15 else ramp(p, 0.25 + j * 0.18, 0.64 + j * 0.18) if i == 15 else 1
        col = RED if z < 0.96 else GREEN
        X = mix(x, u, z)
        if i >= 14:
            g.line(X, 311, X, 491, col, 6)
            g.dot(X, 311, 10, col)
            if i == 15:
                g.arrow(x, 525, u, 525, GREEN, 4)
    if i < 16:
        if i in (14, 15):
            for j, s in enumerate(["E4", "B8", "96"]):
                g.token(768 + j * 192, 672, s, 157, SOFT)
            if i == 14 or p < 0.45:
                g.line(864, 582, 864, 751, RED, 6)
        else:
            for j, s in enumerate(["找到边界", "分进程统计", "相加"]):
                g.txt(
                    452 + j * 513, 659, s, 50, BLUE, a=ramp(p, j * 0.2, j * 0.2 + 0.23)
                )
        g.note(
            [
                "同一份文件，分给多个进程",
                "粗切可能切断一个汉字    ·    世 = E4 B8 96",
                "切点向后移到完整标记的起点",
            ][i - 13],
            GREEN if i == 15 else GOLD,
        )
    else:
        for j, x in enumerate([266, 774, 1512]):
            a = ramp(p, 0.02 + j * 0.07, 0.18 + j * 0.07)
            g.arrow(x, 481, x, 575, BLUE, 4, a)
            g.txt(x, 638, f"进程 {j + 1}    low × {[2, 1, 2][j]}", 43, BLUE, a=a)
            g.arc(
                x,
                671,
                960,
                812,
                (p - 0.4 - j * 0.075) * 3,
                GREEN,
                "+" + str([2, 1, 2][j]),
                -14,
            )
        g.note("low    2 + 1 + 2 = 5", GREEN, ramp(p, 0.65, 0.87))


def chain(g, i, p):
    # A retained node keeps its original address. Only neighboring pointers move.
    states = [
        [("l", 0), ("o", 1), ("w", 2), ("e", 3), ("s", 4), ("t", 5)],
        [("l", 0), ("o", 1), ("w", 2), ("e", 3), ("st", 4)],
        [("l", 0), ("o", 1), ("w", 2), ("est", 3)],
        [("l", 0), ("ow", 1), ("est", 3)],
        [("low", 0), ("est", 3)],
    ]
    heaps = [[0, 2], [1, 2], [2, 4], [3, 4], [4], []]
    if i == 10:
        k = 0
        r = p
    elif i == 11:
        k = 1 if p < 0.31 else 2 if p < 0.56 else 3
        r = (
            p / 0.31
            if k == 1
            else (p - 0.31) / 0.25
            if k == 2
            else min(1, (p - 0.56) / 0.26)
        )
    else:
        k = 4
        r = p
    z = ramp(r, 0.35, 0.63) if k < 4 else 0
    pop = ramp(r, 0.17, 0.33) if k < 4 else ramp(r, 0.39, 0.59)
    push = ramp(r, 0.66, 0.91)
    current = states[k]
    nxt = states[min(k + 1, 4)]

    def positions(row):
        x = 117
        out = {}
        for s, j in row:
            w = 120 + 46 * (len(s) - 1)
            out[j] = (x + w / 2, w, s)
            x += w + 75
        return out

    old = positions(current)
    new = positions(nxt)
    left = [4, 3, 1, 0, 2][k]
    right = [5, 4, 2, 1, 3][k]
    g.txt(642, 225, "双向链表    /    节点编号保持不变", 44, BLUE)
    g.txt(1550, 225, "最小堆    /    rank", 44, GREEN)
    g.line(1256, 200, 1256, 796, LINE, 3)
    pos = {}
    for j, (x, w, s) in old.items():
        u, v, newtext = new.get(j, new.get(left, (x, w, s)))
        X = mix(x, u, z)
        W = mix(w, v, z)
        pos[j] = (X, W)
        a = 1 - ramp(z, 0.15, 0.61) if j == right and k < 4 else 1
        col = GOLD if j in (left, right) and k < 4 else BLUE if len(s) > 1 else SOFT
        if j == left and z > 0.49:
            col = GREEN
        g.token(X, 456, newtext if z > 0.49 else s, W, col, a)
        g.txt(X, 349, "#" + str(j), 36, DIM, 106, True, a)
    for (_, j), (_, l) in itertools.pairwise(current):
        if k < 4 and z > 0.45 and j == right:
            continue
        if k < 4 and z > 0.45 and l == right:
            if j == nxt[-1][1]:
                continue
            l = nxt[[v[1] for v in nxt].index(j) + 1][1]
        x, w = pos[j]
        u, v = pos[l]
        if u - x - (w + v) / 2 < 31:
            continue
        g.arrow(x + w / 2 + 6, 440, u - v / 2 - 6, 440, GREEN if j == left else DIM, 4)
        g.arrow(u - v / 2 - 6, 472, x + w / 2 + 6, 472, DIM, 4)
    # The heap contains only adjacent pairs with a learned rule.
    after = heaps[k + 1]
    for rank in sorted(set(heaps[k] + after)):
        j = heaps[k].index(rank) if rank in heaps[k] else -1
        q = after.index(rank) if rank in after else -1
        if q < 0:
            a = 1 - pop
            y = 365 - 51 * pop
        elif j < 0:
            a = push
            y = 365 + 144 * q + 64 * (1 - push)
        else:
            a = 1
            y = 365 + 144 * mix(j, q, push if q == j else pop)
        col = (
            RED
            if rank == 4 and k >= 3 and (k == 4 or z > 0.5)
            else GOLD
            if rank == k
            else SOFT
        )
        g.pill(
            1555,
            y,
            f"{rank}    {' + '.join(STEPS[rank]['pair'])}",
            491,
            98,
            col,
            45,
            a,
            True,
        )
    if k < 4:
        if r < 0.38:
            g.arc(1430, 363, old[left][0], 400, (r - 0.06) / 0.32, GOLD, str(k), 102)
        if k < 3:
            g.arc(
                new[[3, 2, 0][k]][0],
                526,
                1444,
                365 + 144 * after.index([1, 4, 3][k]),
                (r - 0.52) / 0.35,
                GREEN,
                "+" + str([1, 4, 3][k]),
                -109,
            )
        a, b = STEPS[k]["pair"]
        g.txt(626, 642, f"rank {k}      {a} + {b}   →   {a + b}", 53, GOLD, 1100, True)
        g.txt(
            626,
            752,
            f"保留 #{left}，移除 #{right}，重连相邻指针",
            43,
            DIM,
            a=ramp(r, 0.28, 0.52),
        )
        g.note(
            [
                "新左边界    e + st    →    rank 1",
                "新左边界    w + est    →    rank 4",
                "新左边界    l + ow    →    rank 3",
                "low + est 没有合并规则",
            ][k],
            GREEN,
            ramp(r, 0.56, 0.82),
        )
    else:
        g.txt(625, 635, "#2  w  已并入  #1  ow", 54, RED)
        g.txt(625, 752, "#2  已失效    ·    不重新连接", 43, DIM, a=ramp(p, 0.25, 0.43))
        g.txt(1550, 580, "丢弃旧记录", 47, RED, a=pop)
        g.note(
            "共 5 次出堆    ·    4 次合并    ·    1 次丢弃"
            if p < 0.67
            else "L 个初始字节    ·    链表与堆操作 O(L log L)",
            GREEN,
        )


def encode(g, i, p):
    if i in (10, 11, 12):
        chain(g, i, p)
        return
    if i in (0, 1, 2, 3, 13, 14):
        if i == 0:
            g.title("训练学规则，编码按顺序使用规则")
            for j, s in enumerate(["文本", "整数序列", "文本"]):
                x = 403 + j * 558
                a = ramp(p, 0.1 + j * 0.23, 0.24 + j * 0.23) if j else 1
                g.pill(x, 506, s, 372, 122, [BLUE, GOLD, GREEN][j], 59, a)
                if j:
                    g.arrow(x - 339, 506, x - 221, 506, DIM, 5, a)
                    g.txt(x - 280, 414, ["编码", "解码"][j - 1], 41, DIM, a=a)
            g.note("vocab   记录字节         merges   记录顺序")
            return
        g.title("把整数还原成字节，再解码" if i >= 13 else "一条没见过的输入")
        for j, (x, w, s) in enumerate(
            [(447, 345, "lowest"), (960, 575, END), (1470, 341, "世")]
        ):
            a = ramp(p, 0.03 + j * 0.22, 0.24 + j * 0.22) if i == 1 else 1
            g.pill(x, 405, s, w, 112, VIOLET if j == 1 else SOFT, 57, a, j != 2)
            if i == 2 and j == 1:
                for u in (632, 1288):
                    g.line(u, 295, u, 516, VIOLET, 6, ramp(p, 0.05, 0.4))
        if i > 1:
            for j, (x, s) in enumerate(
                [(447, "l o w e s t"), (960, "256"), (1470, "E4 B8 96")]
            ):
                a = (
                    ramp(p, 0.28, 0.63)
                    if (i == 2 and j == 1 or i == 3 and j != 1)
                    else float(i > 2)
                )
                if i >= 13:
                    s = ["260   258", "256", "228   184   150"][j]
                    if i == 14 and j == 2 and p > 0.3:
                        s = "228   184"
                if i >= 13:
                    g.arrow(
                        x,
                        578,
                        x,
                        504,
                        GREEN,
                        5,
                        ramp(p, 0.15 + j * 0.13, 0.37 + j * 0.13) if i == 13 else 1,
                    )
                else:
                    g.arrow(x, 515, x, 578, DIM, 5, a)
                g.txt(x, 656, s, 49, VIOLET if j == 1 else BLUE, 512, True, a)
        if i == 14:
            if p > 0.3:
                g.line(1341, 354, 1600, 456, RED, 7)
                g.txt(1435, 762, "E4 B8   →   U+FFFD", 42, RED, 470, True)
                g.c.move_to(1700, 721)
                for pt in [(1741, 762), (1700, 803), (1659, 762)]:
                    g.c.line_to(*pt)
                g.c.close_path()
                g.color(RED)
                g.c.fill()
                g.txt(1700, 762, "?", 43, DARK, 65, True)
            g.note('截断时    errors = "replace"    用替代字符占位', GOLD)
        else:
            g.note(
                {
                    1: "新词    +    特殊标记    +    汉字",
                    2: "同一起点优先匹配最长标记，直接查 ID",
                    3: "普通片段    →    GPT-2 预分词    →    UTF-8 字节",
                    13: "按顺序拼接全部字节，最后一次性解码 UTF-8",
                }[i],
                GREEN,
            )
        return
    if i <= 7:
        g.line(1115, 215, 1115, 814, LINE)
        g.txt(570, 238, "编码新词   lowest", 54, BLUE)
        for x, s in [(1260, "序"), (1416, "相邻对"), (1585, "新词元"), (1708, "ID")]:
            g.txt(x, 226, s, 36, DIM)
        k = 0
        r = 0
        if i == 5:
            r = ramp(p, 0.57, 0.9)
        if i == 6:
            k = 1 if p < 0.32 else 2 if p < 0.5 else 3
            r = ramp(p, [0, 0.1, 0.32, 0.5][k], [0, 0.3, 0.48, 0.68][k])
        if i == 7:
            k = 3
            r = 1
        for j in range(6):
            rule(
                g, 1480, 319 + 84 * j, j, 1, j == (min(5, int(p * 6)) if i == 4 else k)
            )
        row = [
            list("lowest"),
            ["l", "o", "w", "e", "st"],
            ["l", "o", "w", "est"],
            ["l", "ow", "est"],
        ][k]
        g.tape(148, 467, row, 147, STEPS[k]["pair"] if i > 4 else (), r, h=118)
        if i == 4:
            g.txt(579, 699, "先看 rank，越小越优先", 48, GOLD)
        elif k == 3 and r > 0.9:
            g.txt(570, 688, "low  →  260       est  →  258", 53, GREEN)
        else:
            g.txt(565, 687, f"rank {k}      {' + '.join(STEPS[k]['pair'])}", 52, GOLD)
        g.note(
            "不重新统计输入中的频率"
            if i == 4
            else "low + est 没有规则，编码结束"
            if i == 7
            else "只合并既相邻、又在规则表中的一对"
        )
        return
    if i == 8:
        g.title("数组扫描    ·    L 是当前片段的初始字节数")
        n = 6 if p < 0.56 else 23
        for j in range(n):
            x = 960 + (j - (n - 1) / 2) * (151 if n == 6 else 71)
            g.token(
                x,
                457,
                "lowest"[j] if n == 6 else str(j + 1),
                133 if n == 6 else 63,
                GOLD if int((p * 4 % 1) * n) == j else SOFT,
                size=51 if n == 6 else 38,
            )
        g.txt(
            960,
            661,
            "短片段连续存放，扫描开销小"
            if n == 6
            else "反复遍历长片段，最坏要做二次量级的工作",
            52,
            BLUE,
        )
        g.note("每次寻找最小 rank     ·     最坏 O(L²)", GOLD)
    else:
        g.title("缓存预分词的编码结果")
        for j, s in enumerate(["the", "world", "the"]):
            x = 470 + j * 488
            g.token(
                x,
                405,
                s,
                362,
                GREEN if j == 2 and p > 0.32 else SOFT,
                ramp(p, 0.05 + j * 0.09, 0.17 + j * 0.09),
            )
        if p < 0.6:
            g.arc(1446, 486, 470, 486, (p - 0.24) / 0.31, GREEN, "命中", -173)
            g.txt(960, 714, "重复的片段直接复用", 50, GREEN)
        else:
            g.tape(624, 670, "lowest", 112)
            for j in range(5):
                g.dot(
                    736 + 112 * j,
                    751,
                    9,
                    GOLD,
                    ramp(p, 0.61 + j * 0.05, 0.73 + j * 0.05),
                )
        g.note("缓存单位是单个预分词" if p < 0.6 else "未命中时，用链表和最小堆处理")


def face(g, x, y, a=1):
    g.dot(x, y, 48, GOLD, a)
    for dx in (-17, 17):
        g.dot(x + dx, y - 10, 5, DARK, a)
    for j in range(17):
        u = (j - 8) * 2.6
        g.dot(x + u, y + 22 - 0.022 * u * u, 3, DARK, a)


def intro(g, i, p):
    if i < 3:
        if i == 0:
            g.title("同一段文字，怎样变成整数？")
            for j, (x, w, s, t) in enumerate(
                [
                    (415, 323, "low", "260"),
                    (928, 368, "世", "228 184 150"),
                    (1463, 444, "", "240 159 153 130"),
                ]
            ):
                a = ramp(p, 0.02 + j * 0.115, 0.18 + j * 0.115)
                if j == 2:
                    face(g, x, 425, a)
                else:
                    g.pill(x, 425, s, w, 110, SOFT, 65, a)
                q = ramp(p, 0.5 + j * 0.08, 0.72 + j * 0.08)
                g.arrow(x, 507, x, 511 + 90 * q, BLUE, 5, q)
                g.pill(x, 689, t, w + 32, 97, [GREEN, BLUE, GOLD][j], 46, q, True)
            g.note("示例词表    ·    数字是词元编号", DIM, ramp(p, 0.73, 0.95))
        else:
            g.txt(960, 299, "字节级 BPE", 107, INK)
            g.txt(
                960,
                427,
                "Stanford CS336    /    作业一    ·    从训练到编解码",
                46,
                BLUE,
            )
            if i == 1:
                q = ramp(p, 0.15, 0.42)
                if p < 0.46:
                    g.tape(620, 634, "lowest", 114, ["s", "t"], q)
                elif p < 0.65:
                    g.tape(
                        620,
                        634,
                        ["l", "o", "w", "e", "st"],
                        114,
                        ["e", "st"],
                        ramp(p, 0.46, 0.64),
                    )
                elif p < 0.8:
                    g.tape(
                        620,
                        634,
                        ["l", "o", "w", "est"],
                        114,
                        ["o", "w"],
                        ramp(p, 0.65, 0.8),
                    )
                else:
                    g.tape(
                        620,
                        634,
                        ["l", "ow", "est"],
                        114,
                        ["l", "ow"],
                        ramp(p, 0.8, 0.97),
                    )
                g.note("Byte Pair Encoding", DIM)
            else:
                for j, (s, col) in enumerate(
                    zip(["点赞", "投币", "收藏"], [BLUE, GOLD, GREEN])
                ):
                    q = ramp(p, 0.11 + j * 0.095, 0.24 + j * 0.095)
                    x = 590 + j * 370
                    y = 630 - 31 * sin(pi * q)
                    g.pill(x, y, s, 270, 111, col, 54, q)
                    for k in range(8):
                        u = k * pi / 4
                        g.dot(
                            x + (134 + q * 38) * sin(u),
                            y + (55 + q * 51) * sin(u + pi / 2),
                            6,
                            col,
                            sin(pi * q),
                        )
                g.note("你在实现分词器时遇到了什么问题？", BLUE, ramp(p, 0.5, 0.76))
        return
    if i <= 6:
        g.title(
            [
                "按词、按字符，还是按子词？",
                "按词切分    /    每个整词独立编号",
                "按字符切分    /    每个字母一个位置",
                "子词    /    复用常见片段",
            ][i - 3]
        )
        for j, s in enumerate(["low", "lower", "lowest"]):
            y = 366 + 157 * j
            a = ramp(p, j * 0.17, 0.23 + j * 0.17) if i == 3 else 1
            g.txt(400, y, s, 64, INK, 395, True, a)
            g.arrow(646, y, 790, y, DIM, 5, a)
            if i == 3:
                g.txt(1188, y, "？", 63, BLUE, a=a)
            if i == 4:
                miss = j == 2 and p > 0.52
                g.token(1162, y, "<unk>" if miss else s, 471, RED if miss else SOFT)
                g.txt(1580, y, "词表外" if miss else "整词", 40, RED if miss else DIM)
            if i == 5:
                for k, z in enumerate(s):
                    g.token(
                        938 + 134 * k,
                        y,
                        z,
                        119,
                        SOFT,
                        ramp(p, 0.04 + 0.065 * k, 0.24 + 0.065 * k),
                    )
            if i == 6:
                g.token(1025, y, "low", 299, BLUE, ramp(p, 0.04, 0.26))
                if j:
                    g.token(
                        1354,
                        y,
                        s[3:],
                        289,
                        GREEN,
                        ramp(p, 0.24 + j * 0.09, 0.42 + j * 0.09),
                    )
        g.note(
            [
                "既要控制词表大小，也要控制序列长度",
                "固定整词词表    ·    没收录 lowest 时只能回退",
                "Unicode 字符超过十万    ·    序列更长",
                "示意切分    ·    BPE 根据频率学习，不保证是词根",
            ][i - 3],
            GOLD if i < 6 else GREEN,
        )
        return
    if i == 7:
        g.title("UTF-8    /    任意文本都有字节表示")
        for j, (s, raw) in enumerate(
            [("A", [65]), ("世", [228, 184, 150]), ("", [240, 159, 153, 130])]
        ):
            y = 363 + j * 161
            if s:
                g.txt(436, y, s, 74, INK)
            else:
                face(g, 436, y)
            g.arrow(586, y, 752, y, DIM)
            for k, b in enumerate(raw):
                g.token(
                    943 + k * 197,
                    y,
                    str(b),
                    166,
                    BLUE,
                    ramp(p, 0.14 + j * 0.12 + k * 0.04, 0.27 + j * 0.12 + k * 0.04),
                )
        g.note(
            "0 至 255    ·    256 个单字节就能覆盖全部字节值",
            GREEN,
            ramp(p, 0.61, 0.86),
        )
    elif i == 8:
        g.title("反复寻找最常出现的相邻对")
        for j, w in enumerate(["widest", "newest"]):
            g.tape(396, 383 + j * 185, w, 150, ["s", "t"], ramp(p, 0.47, 0.73))
            g.txt(
                1500,
                383 + j * 185,
                ["+3", "+6"][j],
                54,
                GOLD,
                a=ramp(p, 0.16 + j * 0.11, 0.35 + j * 0.11),
            )
        g.txt(
            960, 739, "s + t     →     st       9 次", 51, GREEN, a=ramp(p, 0.42, 0.62)
        )
        g.note("词表达到目标大小，或没有可合并的相邻对时停止", DIM, ramp(p, 0.69, 0.91))
    else:
        g.title("训练器的输入与输出")
        for j, (s, t) in enumerate(
            [
                ("训练语料", "input_path"),
                ("目标词表大小", "vocab_size"),
                ("特殊词元列表", "special_tokens"),
            ]
        ):
            y = 369 + j * 161
            a = ramp(p, 0.1 + j * 0.11, 0.25 + j * 0.11)
            g.txt(419, y, s, 46, INK, a=a)
            g.txt(419, y + 63, t, 36, BLUE, 510, True, a)
        g.pill(952, 554, "训练", 284, 118, GOLD, 59, ramp(p, 0.23, 0.43))
        for j, (s, t) in enumerate(
            [("编号  →  字节串", "vocab"), ("按顺序保存合并规则", "merges")]
        ):
            y = 445 + j * 209
            a = ramp(p, 0.55 + j * 0.18, 0.68 + j * 0.18)
            g.txt(1494, y, s, 47, INK, a=a)
            g.txt(1494, y + 70, t, 40, GREEN, 508, True, a)
            g.arc(960, 522, 1390, y, (p - 0.48 - j * 0.18) * 5, GREEN)


def pre(g, i, p):
    if i <= 5:
        g.title(
            [
                "先别急着合并",
                "特殊词元必须完整保留",
                "标点不该和单词一起学",
                "先把文档标记隔离",
                "GPT-2 正则预分词",
                "把合并限制在片段内部",
            ][i]
        )
        if i != 4:
            for j, (x, w, s) in enumerate(
                [(412, 401, "dog."), (960, 561, END), (1508, 401, "dog!")]
            ):
                if j == 1:
                    g.pill(x, 434, s, w, 114, VIOLET if i else SOFT, 54, mono=True)
                    if i:
                        for X in (630, 1290):
                            z = ramp(p, 0.07, 0.43) if i == 1 else 1
                            g.line(X, 434 - z * 105, X, 434 + z * 105, VIOLET, 6, z)
                else:
                    z = ramp(p, 0.25, 0.63) if i == 2 else float(i == 5)
                    g.token(x - 55 * z, 434, "dog", 266, BLUE if i >= 2 else SOFT)
                    g.token(x + 181 - 17 * z, 434, s[-1], 82, RED if i == 2 else SOFT)
                    if i == 5:
                        g.tape(x - 159, 688, "dog", 106)
                        g.line(x + 165, 601, x + 165, 771, RED, 5)
            if i != 5:
                if i == 0:
                    for j, s in enumerate(["标记被拆开", "标点黏住单词"]):
                        g.txt(
                            603 + j * 720,
                            692,
                            s,
                            50,
                            RED,
                            a=ramp(p, 0.22 + j * 0.28, 0.46 + j * 0.28),
                        )
                elif i == 1:
                    g.pill(960, 693, "ID 256", 342, 92, VIOLET, 48, ramp(p, 0.48, 0.78))
                elif i == 2:
                    g.txt(
                        960,
                        688,
                        "dog    ·    同一个片段，标点单独处理",
                        50,
                        BLUE,
                        a=ramp(p, 0.31, 0.63),
                    )
                else:
                    for j, x in enumerate([412, 1508]):
                        g.arrow(x, 548, x, 656, BLUE, 5, ramp(p, 0.05, 0.4))
                        g.txt(
                            x,
                            736,
                            "文档 " + str(j + 1),
                            49,
                            BLUE,
                            a=ramp(p, 0.23, 0.59),
                        )
            g.note(
                [
                    "两个风险",
                    "不拆分，不参与合并，也不跨过它",
                    "句号和感叹号各自保留",
                    "两侧分别进行预分词",
                    "",
                    "允许 d + o      ·      禁止 g + 标点",
                ][i],
                GOLD,
            )
        else:
            g.txt(960, 364, "“we're 42! ”", 78, INK, 1400, True)
            for j, (s, z) in enumerate(
                [
                    ("we", "单词"),
                    ("'re", "缩写"),
                    ("␣42", "数字"),
                    ("!", "标点"),
                    ("␣", "空白"),
                ]
            ):
                x = 312 + 324 * j
                a = ramp(p, 0.13 + j * 0.11, 0.37 + j * 0.11)
                g.pill(x, 556, s, 236, 106, BLUE if j % 2 == 0 else VIOLET, 54, a, True)
                g.txt(x, 699, z, 46, DIM, a=a)
            g.note("小槽表示一个实际空格    ·    数字前的空格仍属于该片段")
        return
    if i in (6, 7):
        g.title("相同的预分词，只保留一份")
        for j in range(5):
            for k in range(4):
                x = 225 + k * 191
                y = 340 + j * 101
                z = (
                    ramp(p, 0.1 + (j * 4 + k) * 0.024, 0.43 + (j * 4 + k) * 0.024)
                    if i == 6
                    else 1
                )
                g.pill(x, y, "the", 149, 68, SOFT, 41, 1 - ramp(z, 0, 0.17), True)
                if 0 < z < 1:
                    g.dot(
                        mix(x, 1097, z),
                        mix(y, 531, z) - 55 * sin(pi * z),
                        9,
                        BLUE,
                        sin(pi * z),
                    )
        g.txt(1340, 371, "去重后的记录", 46, DIM)
        g.token(1172, 537, "the", 251, BLUE)
        total = round(100000 * ramp(p, 0.13, 0.91)) if i == 6 else 100000
        g.txt(1539, 537, f"× {total:,}", 54, GOLD)
        if i == 7:
            for j, (w, n) in enumerate(
                [("low", 5), ("lower", 2), ("widest", 3), ("newest", 6)]
            ):
                y = 347 + j * 129
                a = ramp(p, 0.08 + j * 0.12, 0.29 + j * 0.12)
                g.token(413, y, w, 385, SOFT, a)
                g.txt(727, y, f"× {n}", 49, BLUE, a=a)
        g.note("相同片段的出现次数成为后续统计的权重", GREEN)
    else:
        g.title("接下来，手算六轮合并")
        for j, w in enumerate(WORDS):
            x = 359 + 403 * j
            g.token(x, 479, w, 360, SOFT, ramp(p, 0.04 + j * 0.1, 0.22 + j * 0.1))
            g.txt(
                x,
                666,
                f"× {WEIGHTS[j]}",
                60,
                BLUE,
                a=ramp(p, 0.34 + j * 0.1, 0.48 + j * 0.1),
            )
        g.note("从四条去重记录开始")


def slow(g, i, p):
    if i <= 2:
        g.title(
            [
                "第一遍   /   重新统计所有相邻对",
                "再扫描所有候选，找出最大值",
                "第二遍   /   遍历所有片段做替换",
            ][i]
        )
        q = min(3, int(4 * p))
        wordrows(g, STEPS[0]["rows"], ["s", "t"] if i == 2 else (), ramp(p, 0.56, 0.86))
        if i != 1:
            g.line(
                222,
                388 + 139 * q,
                222 + min(1, p * 4 - q) * 700,
                388 + 139 * q,
                GOLD,
                6,
            )
        for j, (pair, n) in enumerate(STEPS[0]["counts"][:5]):
            y = 328 + j * 102
            a = ramp(p, 0.12 * j, 0.16 + 0.12 * j) if i == 0 else 1
            if i == 1 and j == min(4, int(p * 6)):
                g.box(1082, y - 43, 617, 86, SOFT)
            g.txt(1258, y, " + ".join(pair), 46, GOLD if j == 0 else INK, 313, True, a)
            g.txt(1597, y, n, 47, BLUE, a=a)
        g.note(
            [
                "W   去重预分词数",
                "P   不同相邻对的数量    ·    这里只展示前五项",
                "又遍历了 W 个片段",
            ][i]
        )
    elif i <= 4:
        g.title("每一轮，都要从头再来")
        for j, (s, z) in enumerate(
            zip(["W", "L", "M"], ["去重片段数", "平均初始长度", "合并轮数"])
        ):
            x = 503 + j * 457
            a = ramp(p, j * 0.26, j * 0.26 + 0.21) if i == 3 else 1
            g.pill(x, 427, s, 231, 133, [BLUE, GREEN, GOLD][j], 76, a, True)
            g.txt(x, 573, z, 47, DIM, a=a)
        g.txt(
            960, 753, "O( M × W × L )", 76, INK, a=ramp(p, 0.08, 0.71) if i == 4 else 0
        )
        g.note("按词元操作计    ·    每轮最多扫描 W × L 个位置", BLUE)
    else:
        g.title("假设 48 种片段里，只有 3 种包含 s + t")
        for j in range(48):
            x = 224 + 134 * (j % 12)
            y = 355 + j // 12 * 119
            hit = j in (7, 21, 38)
            col = GREEN if hit else GOLD if i == 6 and int(p * 48) == j else SOFT
            a = (
                ramp(p, 0.006 * j, 0.2 + 0.006 * j)
                if i == 5
                else 0.37
                if i >= 7 and not hit
                else 1
            )
            g.pill(x, y, "st" if hit else str(j + 1), 109, 83, col, 42, a, True)
        if i == 6:
            j = min(47, int(p * 48))
            g.line(
                167,
                412 + 119 * (j // 12),
                214 + 134 * (j % 12),
                412 + 119 * (j // 12),
                GOLD,
                4,
            )
        g.note(
            [
                "亮起的是需要修改的片段",
                "每一轮仍然扫描全部 48 种",
                "只有 3 种要改，另 45 种没有变化",
                "怎样跳过无关片段，并快速找到赢家？",
            ][i - 5],
            GREEN if i == 7 else GOLD,
        )


def conclusion(g, i, p):
    g.title("从文本出发，再回到文本" if i == 0 else "感谢观看")
    for j, (s, n) in enumerate(
        [
            ("预分词", "划分边界"),
            ("训练", "学习规则"),
            ("编码", "按序合并"),
            ("解码", "拼接字节"),
        ]
    ):
        x = 339 + 414 * j
        a = ramp(p, 0.29 + j * 0.163, 0.45 + j * 0.163) if i == 0 else 1
        g.pill(x, 462, s, 298, 119, [VIOLET, BLUE, GOLD, GREEN][j], 56, a)
        g.txt(x, 638, n, 48, DIM, a=a)
        if j:
            g.arrow(x - 247, 462, x - 170, 462, BLUE, 5, a)
    g.note(
        "原词表   lowest  →  260, 258       ·       扩展后   lowest  →  264"
        if i == 0
        else "配套实现    /    apps/ai/bpe/solutions",
        GREEN,
    )


def quick_comparison(g, p):
    g.title("同一张词频表    ·    合并 1,000 次")
    for j, (label, seconds, c) in enumerate(
        [("朴素重算", 6.968, GOLD), ("倒排索引 + 堆", 0.361, GREEN)]
    ):
        y = 399 + j * 172
        f = ramp(p, 0.08 + j * 0.25, 0.31 + j * 0.25)
        g.txt(343, y, label, 48, INK, 435)
        g.box(623, y - 22, 864, 44, SOFT, 10)
        if f:
            g.box(623, y - 22, 864 * f * seconds / 6.968, 44, c, 10)
        g.txt(1659, y, f"{seconds:.3f} s", 48, c, 298, True, f)
    g.txt(960, 735, "训练耗时约为原来的 1 / 19", 56, GREEN, a=ramp(p, 0.58, 0.81))
    g.note(
        "6,412 种预分词   ·   不计预分词耗时   ·   两种实现的词表和合并顺序相同", DIM
    )
