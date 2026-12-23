"""Animated decisions, table lookups and measured training trajectory."""

import json
from math import pi, sin

from art import (
    BLUE,
    DIM,
    GOLD,
    GREEN,
    INK,
    LINE,
    RED,
    SOFT,
    VIOLET,
    mix,
    ramp,
)
from script import OUT

data = json.loads((OUT / "warmup.json").read_text())
LOG = data["log"]
IDS = data["ids"]
MARK = "<|tool_call|>"


def tag(g, x, y, s, c=BLUE, w=232, a=1, size=44):
    g.pill(x, y, s, w, 80, c, size, a)


def path(g, x, y, u, v, q, c=GOLD):
    if q > 0.005:
        g.arrow(x, y, mix(x, u, q), mix(y, v, q), c, 5, min(1, q * 6))


def signal(g, x, y, u, v, q, c=GREEN):
    if 0 < q < 1:
        for k in range(8):
            f = max(0, q - k * 0.015)
            g.dot(
                mix(x, u, f),
                mix(y, v, f),
                10 - k,
                c,
                (1 - k * 0.105) * sin(q * pi) ** 0.5,
            )


def numbers(g, x, y, ids, c=BLUE, a=1, dx=145):
    for j, n in enumerate(ids):
        g.token(x + (j - (len(ids) - 1) / 2) * dx, y, str(n), dx - 13, c, a, 78, 43)


def lookup(g, i, p):
    t = i + p
    g.title("给已有的分词器加一个词")
    g.token(506, 361, "lowest", 420, BLUE)
    z = ramp(t, 0.3, 0.89)
    for j, (s, n) in enumerate([("low", 260), ("est", 258)]):
        x = 506 + (2 * j - 1) * 155
        path(g, 506 + (2 * j - 1) * 61, 434, x, 524, z)
        g.token(x, 604, s, 249, SOFT, z)
        g.txt(x, 734, n, 59, GOLD, 180, True, z)
    g.line(953, 309, 953, 776, LINE, 3)
    tag(g, 1391, 361, "词表", SOFT, 322)
    for j, (s, n) in enumerate([("low", 260), ("est", 258), ("lowest", "新 ID")]):
        f = 1 if j < 2 else ramp(t, 1.05, 1.36)
        y = 481 + j * 112
        g.txt(1251, y, s, 51, GREEN if j == 2 else INK, 320, True, f)
        g.txt(1553, y, n, 48, GREEN if j == 2 else DIM, 216, a=f)
    if i in (1, 2):
        f = ramp(t, 1.46, 1.75)
        g.edge(251, 759, 778, RED, f)
    if i == 3:
        path(g, 1117, 705, 781, 388, ramp(p, 0.13, 0.74), GREEN)
        signal(g, 1117, 705, 781, 388, ramp(p, 0.5, 1))
    g.note(
        [
            "目标    lowest  →  1 枚词元",
            "只改词表    ·    原合并路径仍然生效",
            "词表    ·    字节串与编号的对应关系",
            "匹配规则    ·    哪些位置可以直接取新编号",
        ][i],
        GREEN if i == 3 else BLUE,
    )


def marker(g, i, p):
    t = i + p
    g.title("特殊词元   /   在预分词之前识别")
    if i == 8:
        g.txt(960, 331, MARK, 66, VIOLET, 1080, True)
        f = ramp(p, 0.37, 0.76)
        for k, (ch, num) in enumerate(zip(MARK, IDS[MARK][0])):
            x = 960 + (k - 6) * 128 * (1 - ramp(f, 0.38, 1))
            if f < 0.74:
                a = 1 - ramp(f, 0.03, 0.38)
                g.token(x, 478, ch, 111, SOFT, a, 84, 46)
                g.txt(x, 576, num, 40, DIM, 125, True, a)
            g.dot(x, 661 - 65 * f, 7, VIOLET, 1 - f)
        g.token(960, 556, MARK, 675, VIOLET, ramp(f, 0.45, 0.95), 112, 67)
        numbers(g, 960, 718, [263], GREEN, ramp(p, 0.69, 0.94), 222)
        g.note("13 枚    →    1 枚     ·     原有编号不变", GREEN)
        return
    a = ramp(t, 4.25, 4.76)
    for j, (s, x, w) in enumerate(
        [("low", 416, 238), (MARK, 960, 634), ("est", 1504, 238)]
    ):
        g.token(x, 363, s, w, VIOLET if j == 1 else SOFT, a, 111, 64)
    if i == 4:
        tag(g, 960, 611, "工具调用标记", VIOLET, 436, a)
        g.note("这里约定标记按原文精确匹配", DIM)
    if i == 5:
        f = ramp(p, 0.28, 0.94)
        x = mix(282, 1279, f)
        g.line(x, 288, x, 446, GOLD, 6)
        g.edge(646, 646 + 628 * ramp(f, 0.22, 1), 447, GOLD)
        g.txt(960, 627, "匹配标记     →     预分词     →     BPE", 54, INK)
        g.note("扫描方向    从左向右", BLUE)
    if i == 6:
        for k, (s, w) in enumerate([("<|tool", 296), (MARK, 634)]):
            f = ramp(p, 0.1 + 0.26 * k, 0.32 + 0.26 * k)
            col = (GREEN if k else RED) if p > 0.73 else SOFT
            g.token(643 + w / 2, 548 + 144 * k, s, w, col, f, 82, 50)
            g.txt(
                1492,
                548 + 144 * k,
                ["短前缀", "完整标记"][k],
                44,
                DIM if p < 0.73 else col,
                a=f,
            )
        g.line(624, 455, 624, 764, GOLD, 4)
        g.note("示例    同时注册两种标记时，起点相同取较长者", GOLD)
    if i == 7:
        for j, (x, n) in enumerate(zip([416, 960, 1504], IDS["low" + MARK + "est"][1])):
            z = ramp(p, 0.06 if j == 1 else 0.47, 0.33 if j == 1 else 0.86)
            c = VIOLET if j == 1 else BLUE
            path(g, x, 440, x, 599, z, c)
            numbers(g, x, 690, [n], c, z, 215)
        g.note("左侧走 BPE       ·       标记直接查表       ·       右侧走 BPE", GREEN)


def ordinary(g, i, p):
    t = i + p
    if i <= 11:
        g.title("普通词   /   匹配到子串就切？")
        z = ramp(t, 10.08, 10.4)
        q = ramp(t, 11.03, 11.59)
        g.txt(960, 344, "慢  →  最慢", 44, DIM, a=z)
        for j, ch in enumerate("slowest"):
            x = 960 + (j - 3.5) * 139 + 70 * z + (-175 if j == 0 else 78) * q
            g.token(
                x, 504, ch, 122, RED if j == 0 else BLUE, z if j == 0 else 1, 130, 71
            )
        g.edge(
            544 + 70 * z + 78 * q,
            1376 + 70 * z + 78 * q,
            612,
            GOLD,
            ramp(t, 9.37, 9.87),
        )
        g.txt(960 + 70 * z + 78 * q, 711, "lowest", 58, GOLD, 440, True)
        if i == 11:
            g.txt(543 - 175 * q, 711, "s", 58, RED, 123, True, q)
        g.note(
            [
                "待匹配    lowest",
                "slowest  中也有  lowest",
                "误切    s  +  lowest      →      115, 264",
            ][i - 9],
            RED if i == 11 else BLUE,
        )
        return
    if i <= 13:
        g.title(
            r"区分大小写    /    (?<!\w)lowest(?!\w)"
            if i == 12
            else "两侧不紧邻字母、数字或下划线"
        )
        for j, (word, label) in enumerate(
            [
                ("Lowest", "大小写不同"),
                ("slowest", "左边是字母"),
                ("lowest2", "右边是数字"),
                ("_lowest", "左边是下划线"),
            ]
        ):
            y = 337 + 132 * j
            a = ramp(t, 12.1 + j * 0.17, 12.42 + j * 0.17)
            col = (
                RED
                if (j == 0 and i == 12 or j > 0 and i == 13 and p > (j - 1) * 0.21)
                else DIM
            )
            g.token(406, y, word, 388, SOFT, a, 87, 54)
            g.txt(871, y, label, 46, col, 421, a=a)
            f = ramp(
                t,
                12.45 if j == 0 else 13.03 + 0.19 * (j - 1),
                12.78 if j == 0 else 13.29 + 0.19 * (j - 1),
            )
            path(g, 1099, y, 1230, y, f, DIM)
            numbers(g, 1502, y, IDS[word][1], SOFT, f, 143)
        g.note("未命中    →    沿用原来的预分词与合并规则", BLUE)
    else:
        g.title("匹配成功   /   保留两边的字符")
        q = ramp(t, 14.24, 14.69)
        for j, (s, c, n) in enumerate(
            zip(["␣", "lowest", "!"], [BLUE, GREEN, BLUE], IDS[" lowest!"][1])
        ):
            x = 960 + (j - 1) * (367 + 153 * q)
            g.token(x, 384, s, [177, 480, 177][j], c, 1, 118, 76)
            z = ramp(t, 14.51, 14.95) if j != 1 else ramp(t, 15.1, 15.79)
            path(g, x, 468, x, 592, z, c)
            numbers(g, x, 676, [n], c, z, 247)
        g.note(
            "空格与标点不被吞掉"
            if i == 14
            else "普通词  lowest    →    264      ·      特殊标记占用 263",
            GREEN,
        )


def resize(g, i, p):
    t = i + p
    g.title("模型也要认识新编号" if i < 19 else "输入与输出可以共享参数")
    for j, x in enumerate([505, 1415]):
        a = 1 if j == 0 else ramp(t, 18.0, 18.32)
        g.txt(x, 326, ["输入嵌入表", "输出权重"][j], 50, [BLUE, VIOLET][j], a=a)
        for k, s in enumerate(["0 … 262", "263", "264"]):
            y = 454 + 117 * k
            z = (
                a
                if k == 0
                else ramp(t, 17.32 + 0.11 * k + j * 0.87, 17.64 + 0.11 * k + j * 0.87)
            )
            col = [SOFT, VIOLET, GREEN][k]
            g.txt(x - 223, y, s, 39, DIM, 179, True, a)
            for r in range(6):
                g.box(
                    x - 102 + 78 * r,
                    y - 39,
                    68,
                    78,
                    col,
                    10,
                    z * (0.55 + 0.45 * ((3 * r + k) % 5) / 4),
                )
            if k == 2 and t < 17.59 and j == 0:
                g.txt(x + 128, y, "查不到", 49, RED, a=1 - ramp(t, 17.26, 17.59))
    if i < 18:
        g.token(1420, 438, "lowest", 450, BLUE)
        numbers(g, 1420, 627, [264], GOLD, 1, 245)
        path(g, 1256, 630, 912, 688, ramp(t, 16.22, 16.76))
    if i >= 19:
        z = ramp(t, 19.15, 19.66)
        path(g, 891, 688, 1039, 688, z, GREEN)
        path(g, 1039, 688, 891, 688, z, GREEN)
        g.txt(964, 585, "共享", 42, GREEN, a=z)
    g.note(
        [
            "旧表有 263 行    ·    最大编号 262",
            "添加两项    263 × d   →   265 × d      ·      d 为向量维数",
            "为每个新词元增加一个输出分数",
            "绑定权重    ·    输入和输出共用一张表",
            "新行要从哪里开始？",
        ][i - 16],
        GOLD if i == 20 else BLUE,
    )


def initialize(g, i, p):
    t = i + p
    g.title("用旧分词器找回组成它的词元" if i < 23 else "逐列求平均   /   四维示意")
    if i < 23:
        g.token(960, 378, "lowest", 446, BLUE)
        for n, (s, k) in enumerate([("low", 260), ("est", 258)]):
            x = 670 + 580 * n
            f = ramp(t, 21.52 + 0.22 * n, 22.06 + 0.22 * n)
            path(g, 960 + (2 * n - 1) * 89, 458, x, 532, f)
            g.token(x, 619, s, 341, SOFT, f)
            g.txt(
                x, 753, k, 56, GOLD, 180, True, ramp(t, 22 + 0.2 * n, 22.46 + 0.2 * n)
            )
        g.note("先保存旧切分    ·    不加入起止标记", GREEN)
        return
    vals = [[0.2, -0.4, 0.8, 0.0], [0.6, 0.2, 0.4, 0.8]]
    vals.append([(a + b) / 2 for a, b in zip(*vals)])
    for j, (name, row) in enumerate(
        zip(["low     260", "est     258", "lowest  264"], vals)
    ):
        y = [365, 496, 712][j]
        g.txt(379, y, name, 50, INK if j < 2 else GREEN, 459, True)
        for k, v in enumerate(row):
            x = 806 + 221 * k
            f = ramp(
                t,
                24.57 if k == 0 else 25.01 + 0.105 * (k - 1),
                24.88 if k == 0 else 25.23 + 0.105 * (k - 1),
            )
            a = ramp(t, 23.02 + 0.14 * j, 23.35 + 0.14 * j) if j < 2 else f
            c = GREEN if j == 2 else GOLD if k == 0 and i == 24 else BLUE
            g.token(x, y, f"{v:.1f}", 188, c, a, 94, 50)
            signal(g, x, 563, x, 648, f)
    g.line(174, 598, 1684, 598, LINE, 3)
    if i == 24:
        g.note("( 0.2 + 0.6 ) ÷ 2   =   0.4", GOLD, ramp(p, 0.15, 0.52))
    else:
        g.note("E[264]   =   ( E[260] + E[258] ) / 2", GREEN, ramp(t, 23.51, 23.93))


def purpose(g, i, p):
    g.title("特殊标记   /   用功能描述提供初值")
    g.token(960, 352, MARK, 678, VIOLET)
    go = ramp(i + p, 26.98, 27.45)
    for j, (s, v) in enumerate(
        [("符号本身", "<   |   …   |   >"), ("功能描述", "call a tool")]
    ):
        y = 537 + 160 * j
        a = go if j else 1
        c = GREEN if j else DIM
        g.txt(364, y, s, 47, c, a=a)
        g.token(920, y, v, 635, SOFT, a, 96, 50)
        path(g, 1280, y, 1420, y, a, c)
        g.txt(1603, y, "向量均值" if j else "语义有限", 43, c, 325, a=a)
    g.note(
        "一种启发式初值    ·    仍需用任务样本训练", GREEN, ramp(i + p, 27.32, 27.91)
    )


def probability(g, x, y, w, v, c, alpha=1):
    g.box(x, y - 19, w, 38, SOFT, 12, alpha)
    if w * v > 2:
        g.box(x, y - 19, w * v, 38, c, 11, alpha)
    g.txt(x + w + 130, y, f"{v:.1%}", 50, c, 251, True, alpha)


def quiz(g, i, p):
    t = i + p
    g.title(
        "取过平均值，为什么还要预热？"
        if i < 32
        else "只做了初始化，下一步更愿意写什么？"
    )
    if i == 28:
        for j, (word, c) in enumerate(
            [("low", BLUE), ("est", BLUE), ("lowest", GREEN)]
        ):
            x = 427 + 532 * j
            g.token(x, 396, word, 355, c)
            for k, v in enumerate((data["source"] + [LOG[0]["coords"]])[j]):
                g.box(x - 173 + k * 71, 509, 63, 99, c, 10, 0.32 + min(0.68, abs(v)))
        g.txt(693, 396, "+", 68, INK)
        g.txt(1226, 396, "均值 →", 39, GOLD, 159)
        g.txt(
            960,
            745,
            "新向量已就位，拿一道填空题来试试",
            49,
            GOLD,
            a=ramp(p, 0.47, 0.77),
        )
        g.note("第 264 行    ·    初始值取自两个旧向量的均值", DIM)
        return
    # The identifier, prefix and target remain aligned throughout the fill-in.
    x = 456
    prefix = "A" if t < 30.22 else "I"
    g.token(x, 393, prefix, 124, BLUE if prefix == "A" else GOLD)
    g.token(773, 393, "|min:", 434, SOFT)
    g.txt(777, 515, "最小值", 43, DIM)
    g.txt(
        x, 515, "训练" if prefix == "A" else "留出", 43, BLUE if prefix == "A" else GOLD
    )
    cover = ramp(t, 30.54, 30.86)
    g.token(1235, 393, "lowest", 391, GREEN, 1 - cover)
    g.token(1526, 393, "!", 138, BLUE, 1 - cover)
    if cover:
        g.box(1040, 343, 555, 108, SOFT, 16, cover)
        g.txt(1317, 393, "?", 71, GOLD, 120, True, cover)
    if i <= 31:
        for k, (s, c) in enumerate(
            [("训练用前缀    A … H", BLUE), ("验证用前缀    I、J", GOLD)]
        ):
            z = ramp(t, 29.14 + k * 0.96, 29.49 + k * 0.96)
            g.txt(619 + 704 * k, 684, s, 49, c, a=z)
        g.note("单层 Transformer    ·    合成样本    ·    同一格式，换一个前缀", DIM)
    else:
        for j, (label, key, c) in enumerate(
            [("low", "p_low", GOLD), ("lowest", "p_lowest", GREEN)]
        ):
            y = 623 + j * 126
            a = ramp(t, 32.05 + j, 32.62 + j)
            g.txt(457, y, label, 52, c, 313, True, a)
            probability(g, 688, y, 763, LOG[0][key] * a, c, a)
        g.note("同一处填空    ·    这里只列两个候选词元    ·    验证样本 I", DIM)


def recode(g, i, p):
    t = i + p
    practice = i >= 39
    g.title(
        "第 1 步    用新分词器重新编码样本"
        if practice
        else "以前要走两步，现在希望一步写完"
    )
    g.txt(960, 334, "A|min:lowest!", 60, INK, 1300, True)
    # Collapse two original tokens into a single ID while the exclamation moves left.
    clock = t - (39 if practice else 35)
    q = ramp(clock, 0.56 if practice else 1.04, 1.25 if practice else 1.70)
    for j in range(2):
        y = 480 + j * 199
        z = 1 if not j else q
        g.txt(
            275, y, "旧编码" if not j else "新编码", 47, BLUE if not j else GREEN, a=z
        )
        g.token(623, y, "A|min:", 402, SOFT, z, 90, 51)
        if not j:
            for k, w in enumerate(["low", "est"]):
                x = 1014 + k * 290
                g.token(x, y, w, 266, GOLD if (k == 0 and i == 35) or i == 41 else BLUE)
                g.txt(x, y + 82, [260, 258][k], 38, DIM, 150, True)
        else:
            g.token(1088, y, "lowest", 435, GREEN, z, 98, 54)
            g.txt(1088, y + 83, 264, 41, GREEN, 150, True, z)
        if j and i == 37:
            g.token(1414, y, "?", 131, GOLD)
        else:
            g.token(1552 - 138 * j * q, y, "!", 131, SOFT, z, 90, 58)
    if 0 < q < 1:
        for x in (1014, 1304):
            signal(g, x, 592, 1088, 632, q)
    if i == 37:
        z = ramp(p, 0.40, 0.74)
        path(g, 1190, 754, 1396, 754, z)
        g.txt(1548, 752, "预测后文", 40, GOLD, a=z)
    g.note(
        {
            35: "旧任务    先写 low，再写 est",
            36: "取平均值没有改变模型原先学到的预测习惯",
            37: "位置减少一个，读到新向量后也要学会继续预测",
            39: "训练样本    A … H    ·    实际使用时覆盖不同上下文",
            40: "核对目标    冒号与感叹号之间只有一个编号 264",
            41: "旧缓存仍是 260、258    ·    记得重新生成训练数据",
        }[i],
        GOLD if i == 41 else GREEN,
    )


def freeze(g, i, p):
    t = i + p
    if i == 38:
        g.title("预热    先让新向量在上下文里练习")
        g.token(960, 482, "264", 269, GREEN)
        for j, (x, c, s, detail) in enumerate(
            [
                (413, GOLD, "写出新词", "看到冒号，预测 lowest"),
                (1507, BLUE, "读入新词", "读到 lowest，预测后文"),
            ]
        ):
            z = ramp(p, 0.37 + j * 0.17, 0.52 + j * 0.17)
            g.txt(x, 405, s, 52, c, a=z)
            g.txt(x, 568, detail, 44, INK, 586, a=z)
            path(g, 695 + 459 * j, 482, 774 + 459 * j, 482, z, c)
        g.note("用预测误差训练新向量，先让原有参数保持不变", GREEN, ramp(p, 0.72, 0.93))
        return
    g.title("第 2 步    只把新增的参数交给优化器")
    for j, (s, c) in enumerate(
        [("模型主体", DIM), ("原词表与工具标记", DIM), ("新词  lowest", GREEN)]
    ):
        y = 370 + 161 * j
        g.txt(391, y, s, 48, c, 517)
        z = ramp(t, 42.10 + j * 0.2, 42.31 + j * 0.2)
        for k in range(8):
            g.box(
                740 + 78 * k,
                y - 39,
                66,
                78,
                GREEN if j == 2 else SOFT,
                10,
                (0.65 + 0.33 * sin(k + t * 4)) if j == 2 else 1,
            )
        tag(
            g,
            1587,
            y,
            "冻结" if j < 2 else "更新 264",
            SOFT if j < 2 else GREEN,
            311,
            z,
        )
    g.note(
        "只训练第 264 行    ·    旧参数不参与优化"
        if i == 42 or p < 0.46
        else "预热后，再按下游任务决定是否解冻更多参数",
        GOLD,
    )


def special_train(g, i, p):
    if i == 34:
        g.title("输入输出不共享权重时")
        for j, (s, role) in enumerate(
            [("输入嵌入表", "读入新词"), ("输出权重", "预测新词")]
        ):
            x = 550 + 820 * j
            g.txt(x, 358, s, 53, INK)
            for k in range(3):
                for n in range(7):
                    g.box(
                        x - 260 + n * 76,
                        428 + 91 * k,
                        66,
                        74,
                        SOFT if k < 2 else [BLUE, VIOLET][j],
                        10,
                        0.48 + 0.52 * ramp(p, 0.25 + 0.26 * j, 0.47 + 0.26 * j)
                        if k == 2
                        else 0.9,
                    )
            g.txt(
                x,
                765,
                role + "    ·    更新新行",
                44,
                [BLUE, VIOLET][j],
                a=ramp(p, 0.25 + 0.26 * j, 0.47 + 0.26 * j),
            )
        g.note("两张表分别扩容，各自初始化与训练", GREEN)
        return
    g.title("工具调用   /   教模型何时使用标记")
    for j, (s, target) in enumerate(
        [("查此刻的气温", MARK), ("解释什么是气温", "直接回答")]
    ):
        a = ramp(i + p, 35.06 + j * 0.42, 35.34 + j * 0.42)
        y = 402 + j * 194
        tag(g, 453, y, s, SOFT, 546, a, 48)
        path(g, 790, y, 1025, y, a)
        tag(g, 1424, y, target, VIOLET if j == 0 else BLUE, 637, a, 49)
    if i == 36:
        f = ramp(p, 0.14, 0.78)
        g.edge(1125, 1125 + 593 * f, 464, GREEN, f)
        g.txt(960, 780, "目标位置保留标签    ·    计算预测损失", 50, GREEN, a=f)
    else:
        g.note("训练样本示意    ·    工具可用时，区分需调用和无需调用的场景", DIM)


def predict(g, i, p):
    t = i + p
    g.title("第 3 步    在同一句话里，练习写和读")
    xs = [376, 678, 1034, 1431]
    for j, (x, w, c, width) in enumerate(
        zip(
            xs,
            ["A|min", ":", "lowest", "!"],
            [SOFT, GOLD, GREEN, BLUE],
            [359, 137, 408, 163],
        )
    ):
        g.token(x, 368, w, width, c, 1, 100, 58)
    for j, (c, name, detail) in enumerate(
        [
            (GOLD, "写出新词", "目标 264    ·    lowest"),
            (BLUE, "读懂新词", "目标 33    ·    !"),
        ]
    ):
        x, u = xs[j + 1 : j + 3]
        a = ramp(t, 44.55 + 0.16 * j, 44.72 + 0.16 * j)
        focus = ramp(t, 45 + 2 * j, 45.42 + 2 * j)
        g.line(x, 442, x, 496, c, 5, a)
        path(g, x, 496, u, 496, a, c)
        signal(g, x, 496, u, 496, ramp(t, 45.12 + 2 * j, 45.78 + 2 * j), c)
        g.dot(u, 496, 9, c, a)
        if i < 49:
            col = 546 + j * 826
            g.txt(col, 615, name, 50, c, a=a)
            g.txt(col, 717, detail, 46, INK, 712, a=focus)
    if i == 49:
        q = ramp(p, 0.41, 0.93)
        step = round(5 * q)
        for j, x in enumerate([810, 1275]):
            signal(g, x, 516, 1010, 628, ramp(p, 0.12, 0.42), [GOLD, BLUE][j])
        g.txt(306, 652, f"第 {step} 步", 46, GREEN)
        for k, n in enumerate(LOG[step]["coords"]):
            g.token(624 + 222 * k, 652, f"{n:+.3f}", 206, GREEN, 1, 94, 43)
    g.note(
        {
            44: "训练时将目标序列向左移一格    ·    图中只展开两个预测位置",
            45: "交叉熵损失  =  −log P(正确词元)    ·    概率越小，损失越大",
            46: "保留目标标签 264    ·    预测时依然看不到后面的答案",
            47: "训练时给定正确的上文    ·    继续预测下一项",
            48: "后文的预测误差，也能传回输入端的第 264 行",
            49: "平均损失    →    反向传播    →    更新第 264 行（展示前 5 维）",
        }[i],
        GREEN,
    )


def retest(g, i, p):
    t = i + p
    if i <= 55:
        g.title("第 4 步    同一道填空题，换回验证前缀 I")
        g.token(578, 374, "I|min:", 410, SOFT)
        g.token(1055, 374, "lowest" if i > 53 else "?", 410, GREEN if i > 53 else SOFT)
        g.token(1440, 374, "!" if i == 55 else "?", 173, BLUE if i == 55 else SOFT)
        for j, (lab, key, c) in enumerate(
            [("写出 lowest", "p_lowest", GREEN), ("接着写 !", "p_bang", BLUE)]
        ):
            y = 568 + j * 153
            q = ramp(t, 54.46 + 0.97 * j, 54.93 + 1.0 * j)
            step = round(40 * q)
            g.txt(323, y, lab, 44, INK, 430)
            g.txt(628, y, f"{LOG[0][key]:.1%}", 45, DIM, 236, True)
            g.arrow(751, y, 825, y, c)
            probability(g, 881, y, 589, LOG[step][key], c)
        g.note(
            "单层模型    ·    只训练第 264 行    ·    各项分别回放第 0 到 40 步", DIM
        )
        return
    if i < 58:
        g.title("何时停止预热？    新词和原有文本都要看")
        for j, (s, key, c) in enumerate(
            [
                ("写出新词", "new_nll", GREEN),
                ("预测后文", "next_nll", GREEN),
                ("不含新词的句子", "other_nll", GOLD),
            ]
        ):
            y = 414 + j * 144
            z = ramp(
                t,
                56.03 + j * 0.21 if j < 2 else 57.03,
                56.32 + j * 0.21 if j < 2 else 57.44,
            )
            g.txt(417, y, s, 48, INK, 608, a=z)
            g.txt(930, y, f"{LOG[0][key]:.4f}", 49, DIM, 310, True, z)
            path(g, 1140, y, 1293, y, z, c)
            g.txt(1495, y, f"{LOG[-1][key]:.4f}", 49, c, 320, True, z)
        g.txt(930, 306, "预热前", 39, BLUE)
        g.txt(1495, 306, "40 步后", 39, BLUE)
        g.note("验证前缀 I、J    ·    平均预测损失越低越好    ·    合成数据示例", DIM)
        return
    g.title("新词向量是怎样学出来的？")
    for j, (name, detail, c) in enumerate(
        [("初始化", "用旧词向量给出起点", BLUE), ("预热", "用上下文训练读写", GREEN)]
    ):
        x = 530 + j * 866
        a = ramp(p, 0.04 + 0.36 * j, 0.24 + 0.36 * j)
        tag(g, x, 428, name, c, 391, a, 58)
        g.txt(x, 594, detail, 53, INK, 738, a=a)
    path(g, 796, 428, 1127, 428, ramp(p, 0.32, 0.47))
    g.note(
        "重新编码    →    冻结旧参数    →    预测下一词元    →    验证新旧样本",
        GREEN,
        ramp(p, 0.62, 0.91),
    )


def lesson(g, i, p):
    if 50 <= i <= 52:
        special_train(g, i - 16, p)
        return
    for end, fn in [
        (4, lookup),
        (9, marker),
        (16, ordinary),
        (21, resize),
        (26, initialize),
        (28, purpose),
        (35, quiz),
        (38, recode),
        (39, freeze),
        (42, recode),
        (44, freeze),
        (50, predict),
        (59, retest),
    ]:
        if i < end:
            fn(g, i, p)
            return
    raise IndexError(i)
