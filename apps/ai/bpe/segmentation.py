"""Animated pre-tokenization. Draw the pre-tokenization chapter."""

import json

import chapters as base
from art import (
    BLUE,
    DARK,
    DIM,
    GOLD,
    GREEN,
    INK,
    LINE,
    PANEL,
    RED,
    SOFT,
    VIOLET,
    Page,
    mix,
    ramp,
)
from script import BOOK, FPS, META, OUT

DATA = json.loads((OUT / "example.json").read_text())
PARTS = DATA["pieces"]
COLORS = [BLUE, VIOLET, BLUE, GOLD, BLUE, BLUE, BLUE, RED, GREEN, BLUE, RED]


def width(s, unit):
    return sum(unit * (1.55 if ord(c) > 127 else 1) for c in s)


def layout(strings, unit, pad, gap, center=960):
    widths = [width(s, unit) + pad for s in strings]
    x = center - (sum(widths) + gap * (len(strings) - 1)) / 2
    for w in widths:
        yield x + w / 2, w
        x += w + gap


def letters(g, x, y, s, unit, col, a=1, show=True):
    start = x - width(s, unit) / 2
    for c in s:
        w = width(c, unit)
        if c == " ":
            if show:
                X = start + w / 2
                g.edge(X - w * 0.34, X + w * 0.34, y + unit * 0.02, col, a)
        elif c == "？":
            g.txt(start + w / 2, y, "?", round(unit * 1.57), col, 90, True, a)
        else:
            # Keep Latin glyphs on a shared baseline by drawing runs in block().
            g.txt(start + w / 2, y, c, round(unit * 1.5), col, 100, c.isascii(), a)
        start += w


def glyph(g, x, y, s, unit, col, a=1, show=True):
    lead = len(s) - len(s.lstrip(" "))
    if lead:
        letters(g, x - width(s[lead:], unit) / 2, y, " " * lead, unit, col, a, show)
    body = s[lead:]
    if not body:
        return
    x += lead * unit / 2
    if body == "？":
        g.txt(x, y, "？", round(unit * 1.61), col, 110, False, a)
    else:
        dy = -unit * 0.45 if body.startswith("'") and len(body) == 1 else 0
        g.txt(
            x,
            y + dy,
            body,
            round(unit * (1.635 if body.isascii() else 1.48)),
            col,
            round(width(body, unit) + 12),
            body.isascii(),
            a,
        )


def block(g, x, y, s, unit, w, c, a=1, h=83):
    g.box(x - w / 2, y - h / 2 + 5, w, h, DARK, 15, a * 0.55)
    g.box(x - w / 2, y - h / 2, w, h, c, 15, a)
    glyph(g, x, y, s, unit, INK if c in [SOFT, PANEL] else DARK, a)


def row(g, words, cols, y, unit=34, pad=40, gap=13, center=960, a=1):
    for (x, w), s, col in zip(
        layout(words, unit, pad, gap, center), words, cols, strict=True
    ):
        block(g, x, y, s, unit, w, col, a)


def boundary(g, i, p):
    g.title(
        [
            "预分词   /   先确定合并的边界",
            "在单词和句号之间切开",
            "片段内可以继续合并",
            "相邻次数再多，也要先看边界",
            "跨过边界的配对不参与统计",
            "这些边界由谁决定？",
        ][i]
    )
    t = i + p
    line = ramp(t, 1.42, 1.87)
    if i == 0:
        g.txt(960, 375, "dog.", 88, INK, 800, True)
        z = ramp(p, 0.44, 0.78)
        g.arrow(960, 449, 960, 540, BLUE, 6, z)
        g.token(872 - 20 * z, 642, "dog", 306, BLUE, z)
        g.token(1090 + 59 * z, 642, ".", 116, RED, z)
        g.note(
            "原始文本     →     预分词片段     →     字节级 BPE",
            GREEN,
            ramp(p, 0.63, 0.97),
        )
        return
    g.token(844, 350, "dog", 390, BLUE)
    g.token(1210, 350, ".", 166, RED)
    g.line(1080, 340 - 77 * line, 1080, 340 + 430 * line, GOLD, 7, line)
    g.txt(1080, 814, "边界", 42, GOLD, a=line)
    for x in (844, 1210):
        g.arrow(x, 434, x, 519, DIM, 5, ramp(t, 1.65, 2.18))
    a = ramp(t, 1.74, 2.18)
    yy = 613
    # Two successive binary merges, followed by a return to the initial pair.
    if t < 2.64:
        g.tape(649, yy, ["d", "o", "g"], 131, ("d", "o"), ramp(t, 2.27, 2.62), a)
    elif t < 3.14:
        g.tape(
            649,
            yy,
            ["do", "g"],
            131,
            ("do", "g"),
            ramp(t, 2.66, 2.96),
            a * (1 - ramp(t, 3, 3.14)),
        )
    else:
        for n, c in enumerate("dog"):
            g.token(
                713 + n * 131, yy, c, 114, RED if n == 2 else SOFT, ramp(t, 3.14, 3.29)
            )
    g.token(1210, yy, ".", 131, RED, a)
    if i == 2:
        g.txt(
            820,
            755,
            "d + o   →   do" if p < 0.64 else "do + g   →   dog",
            40,
            GREEN,
            430,
            True,
            a,
        )
    if i >= 3:
        f = ramp(t, 3.24, 3.91)
        g.edge(947, 1240, 688, RED, f)
        g.txt(1496, 610, f"× {round(10000 * f):,}", 54, RED, 340, True, f)
        q = ramp(t, 4.03, 4.4)
        for sign in (1, -1):
            g.line(
                1080 - 24 * q,
                705 - sign * 24 * q,
                1080 + 24 * q,
                705 + sign * 24 * q,
                RED,
                9,
                q,
            )
        g.txt(1496, 716, "候选次数  0", 45, GREEN, 417, a=q)
    if i == 5:
        g.pill(391, 484, "GPT-2", 296, 105, GOLD, 62, ramp(p, 0.31, 0.81), True)
        g.arrow(563, 484, 684, 484, GOLD, 5, ramp(p, 0.45, 0.92))


# One cursor and one source stay on screen. Tokens fly from their original span
# to the ordered output. Whitespace glyphs never enter the tokenizer itself.
TIMES = [
    (9.10, 9.8),
    (10.20, 10.9),
    (11.41, 11.94),
    (13.06, 13.84),
    (14, 14.32),
    (14.32, 14.64),
    (14.64, 14.96),
    (15.26, 15.85),
    (17.04, 17.42),
    (17.49, 17.96),
    (19.57, 19.98),
]
TOP = list(layout(PARTS, 37, 0, 0))
BOTTOM = list(layout(PARTS, 28, 31, 10))


def scan(g, i, p):
    t = i + p
    rebuild = ramp(t, 20.02, 20.74)
    g.title("GPT-2   /   从左到右匹配" if i < 20 else "按顺序拼回原句")
    y = 332
    reveal = ramp(t, 6.58, 7.15)
    for n, ((x, w), (u, d), s, c, (begin, end)) in enumerate(
        zip(TOP, BOTTOM, PARTS, COLORS, TIMES, strict=True)
    ):
        progress = ramp(t, begin, end)
        cut = ramp(t, begin, begin + 0.54 * (end - begin))
        fly = ramp(t, begin + 0.48 * (end - begin), end)
        alpha = 0.68 if progress == 1 else 1
        if i == 6:
            alpha = ramp(p, n * 0.052, n * 0.052 + 0.22)
        g.box(
            x - w / 2 + 1,
            y - 47,
            max(0, (w - 2) * cut),
            94,
            c,
            9,
            0.23 * cut * (1 - rebuild),
        )
        glyph(
            g,
            x,
            y,
            s,
            37,
            c if cut > 0.1 else INK,
            alpha * (1 - ramp(rebuild, 0.30, 0.72)),
            reveal > 0.08,
        )
        if n in (8, 9) and i in (16, 17):
            g.edge(x - w / 2 + 4, x - w / 2 + 33, 388, GOLD, ramp(t, 16.12, 16.54))
        if progress > 0:
            g.line(
                x - w / 2 + 2,
                390,
                x - w / 2 + 2 + (w - 4) * cut,
                390,
                c,
                5,
                1 - rebuild,
            )
        if fly > 0:
            q = fly * (1 - rebuild)
            X, Y = mix(x, u, q), mix(y, 708, q)
            if i >= 20:
                g.box(
                    X - mix(w, d, q) / 2, Y - 41, mix(w, d, q), 82, c, 14, 1 - rebuild
                )
                glyph(g, X, Y, s, mix(37, 28, q), INK if rebuild > 0.5 else DARK)
            else:
                block(
                    g,
                    X,
                    Y,
                    s,
                    mix(37, 28, q),
                    mix(w + 12, d, q),
                    c,
                    ramp(fly, 0.24, 0.38),
                )
            g.txt(u, 792, n + 1, 33, DIM, 110, True, ramp(fly, 0.8, 1) * (1 - rebuild))
    if i == 6:
        g.txt(
            960,
            555,
            "我们正在教 42 只猫写代码。你信吗？",
            62,
            GREEN,
            a=ramp(p, 0.2, 0.74),
        )
        return
    if i == 7:
        x = TOP[0][0] - TOP[0][1] / 2
        g.arrow(
            x,
            453,
            x + max(1, 1490 * ramp(p, 0.51, 0.94)),
            453,
            BLUE,
            6,
            ramp(p, 0.51, 0.75),
        )
        for j, s in enumerate(["缩写", "字母", "数字", "符号", "空白"]):
            g.pill(
                380 + 290 * j,
                619,
                s,
                235,
                96,
                [VIOLET, BLUE, GOLD, RED, GREEN][j],
                50,
                ramp(p, 0.06 + j * 0.09, 0.27 + j * 0.09),
            )
        g.note("小槽代表原文中的一个普通空格")
        return
    if i == 8:
        x = TOP[0][0] - TOP[0][1] / 2
        g.arrow(x, 471, x, 399, GOLD, 6)
        for j, s in enumerate(["缩写", "字母", "数字", "符号", "空白"]):
            z = ramp(p, 0.27 + 0.26 * j, 0.49 + 0.26 * j) if j < 2 else 0
            g.pill(
                380 + 290 * j,
                585,
                s,
                235,
                96,
                ([RED, BLUE][j] if j < 2 and z > 0.5 else SOFT),
                50,
            )
            if j < 2:
                g.txt(
                    380 + 290 * j,
                    697,
                    ["未匹配", "匹配 We"][j],
                    41,
                    [RED, BLUE][j],
                    a=z,
                )
        g.note("当前位置   →   依次试规则   →   匹配成功后向右移动")
        return
    if i >= 20:
        g.txt(
            960, 581, "11 个片段     →     1 条原文", 66, GREEN, a=ramp(p, 0.28, 0.67)
        )
        g.note("顺序不变    ·    空格保留    ·    可以还原", GREEN, ramp(p, 0.58, 0.92))
        return
    x = TOP[0][0] - TOP[0][1] / 2
    for (_, w), (a, b) in zip(TOP, TIMES):
        x += w * ramp(t, a, a + 0.54 * (b - a))
    g.arrow(
        x,
        450,
        x,
        402,
        GOLD,
        5,
        1
        - max(
            ramp(t, a + 0.5 * (b - a), a + 0.64 * (b - a))
            * (1 - ramp(t, a + 0.74 * (b - a), b))
            for a, b in TIMES
        ),
    )
    info = [
        ("字母", "We", "连续字母", "遇到撇号停止"),
        ("缩写", "'re", "'s   't   're   've   'm   'll   'd", "缩写后缀优先匹配"),
        ("字母", " teaching", "空格  +  teaching", "前导空格属于片段"),
        (
            "可选空格",
            " teaching",
            "字母串   /   数字串   /   符号串",
            "每类前面可带一个普通空格",
        ),
        ("数字", " 42", "空格  +  4  +  2", "连续数字放在同一块"),
        (
            "字母",
            [" cats", " to", " code"][min(2, int(p * 3))],
            "前导空格  +  单词",
            "每次匹配都从上次结束处继续",
        ),
        ("符号", "!!", "!  +  !", "连续符号可以同属一个片段"),
        ("空白", "  ", "第一个空格    第二个空格", "两个相邻的普通空格"),
        (
            "空白" if p < 0.46 else "字母",
            " " if p < 0.46 else " 你信吗",
            "单独保留    /    随后文走",
            "前一个独立，后一个跟随汉字",
        ),
        ("字母", " 你信吗", "Unicode 字母类   \\p{L}", "连续汉字也能匹配同一条规则"),
        (
            "符号" if p > 0.57 else "字母",
            "？" if p > 0.57 else " 你信吗",
            "汉字串    /    问号",
            "问号与汉字分开",
        ),
    ]
    tag, body, caption, note = info[i - 9]
    col = {
        "字母": BLUE,
        "缩写": VIOLET,
        "数字": GOLD,
        "符号": RED,
        "空白": GREEN,
        "可选空格": GOLD,
    }[tag]
    fade = 1 - max(
        (
            ramp(t, a + 0.56 * (b - a), a + 0.68 * (b - a))
            * (1 - ramp(t, a + 0.82 * (b - a), b))
            for a, b in TIMES
        ),
        default=0,
    )
    g.pill(297, 541, tag, 284, 89, col, 45, fade)
    block(g, 734, 541, body, 43, 494, SOFT, fade, 104)
    g.txt(1407, 541, caption, 46, INK, 764, a=fade)
    g.txt(960, 872, note, 43, col, 1610)


def tokens(g, i, p):
    t = i + p
    g.title("11 个片段就等于 11 个词元吗？" if i == 21 else "片段内再做字节级 BPE")
    for k, ((x, w), s, c) in enumerate(zip(BOTTOM, PARTS, COLORS)):
        block(
            g,
            x,
            347,
            s,
            28,
            w,
            c if k == 4 else SOFT,
            1 if k == 4 else 1 - 0.65 * ramp(t, 21.39, 21.98),
        )
    x = BOTTOM[4][0]
    z = ramp(t, 21.64, 22.37)
    g.arrow(x, 406, mix(x, 960, z), mix(408, 492, z), BLUE, 5, z)
    for n, b in enumerate(PARTS[4].encode()):
        a = ramp(t, 22.02 + 0.067 * n, 22.36 + 0.067 * n)
        X = 960 + (n - 2) * 144
        block(g, X, 561, chr(b), 40, 124, BLUE, a)
        g.txt(X, 651, b, 38, DIM, 120, True, a)
    if i == 21:
        g.note("预分词确定范围，合并规则决定最终结果", GOLD, ramp(p, 0.68, 0.96))
    if i == 22:
        g.note("UTF-8    ·    5 个字节", BLUE, ramp(p, 0.25, 0.57))
    if i == 23:
        for n, (parts, v) in enumerate([([" cat", "s"], 517), ([" cats"], 1403)]):
            f = ramp(p, 0.04 + 0.55 * n, 0.38 + 0.55 * n)
            g.arrow(
                960 + (2 * n - 1) * 139,
                698,
                mix(960 + (2 * n - 1) * 140, v, f),
                mix(699, 752, f),
                GREEN,
                5,
                f,
            )
            row(g, parts, [GREEN] * len(parts), 825, 33, 45, 12, v, f)
            g.txt(v + 260, 825, ["2 枚", "1 枚"][n], 45, INK, 210, a=f)
        g.txt(271, 562, "示意", 45, DIM)


def compare(g, i, p):
    t = i + p
    g.title("同一句话，三种预分词边界" if i < 29 else "训练与编码沿用同一套边界")
    raw = PARTS[6:]
    for (x, w), s in zip(layout(raw, 43, 0, 0), raw):
        glyph(g, x, 329, s, 43, INK)
    rows = [
        ("GPT-2", raw, [BLUE, RED, GREEN, BLUE, RED]),
        ("按空白切分", DATA["whitespace"][-2:], [GOLD, GOLD]),
        ("BERT 基础分词", DATA["bert_cased_tail"], [VIOLET] * 7),
    ]
    for j, (name, parts, colors) in enumerate(rows):
        y = 456 + j * 145
        f = ramp(t, [24.09, 25.02, 26.01][j], [24.48, 25.48, 26.61][j])
        g.txt(111, y, name, 45, [BLUE, GOLD, VIOLET][j], 404, a=f, align=0)
        g.line(504, y - 37, 504, y + 37, LINE, 4, f)
        for k, ((x, w), s, c) in enumerate(
            zip(layout(parts, 36, 51, 15, 1155), parts, colors)
        ):
            z = ramp(f, 0.44 * k / len(parts), 0.54 + 0.46 * k / len(parts))
            block(g, x, y + 26 * (1 - z), s, 36, w, c, z)
            if (
                (j == 1 and k == 0)
                or (j == 2 and k in [1, 2, 3, 4, 5])
                or (j == 0 and k == 1)
            ):
                q = ramp(
                    t,
                    [28.14, 25.55, 27.02][j] + (0.31 if k > 2 else 0),
                    [28.59, 25.91, 27.46][j] + (0.31 if k > 2 else 0),
                )
                g.line(
                    x - w * 0.36, y + 56, x - w * 0.36 + w * 0.72 * q, y + 56, c, 5, q
                )
    g.txt(
        960,
        881,
        [
            "对照句尾    ·    小槽表示一个普通空格",
            "按空白切分会舍弃分隔用的空白",
            "原版 BERT    ·    保留大小写的示例",
            "标点逐个分开，常用汉字逐字切开",
            "能否跨过标点，由预分词边界决定",
            "本次作业    ·    训练与编码均使用 GPT-2 规则",
        ][i - 24],
        42,
        GREEN if i == 29 else DIM,
    )


def draw(name, k):
    assert name == BOOK[1]
    t = k / FPS
    data = META[name]
    i = max(idx for idx, c in enumerate(data["cues"]) if c["start"] <= t)
    cue = data["cues"][i]
    p = min(1, (t - cue["start"]) / (cue["end"] - cue["start"]))
    g = Page()
    g.pill(133, 84, "02", 105, 74, BLUE, 46, mono=True)
    g.txt(222, 84, base.TITLES[1], 56, INK, 1060, align=0)
    for z in range(7):
        x = 1365 + 69 * z
        g.line(x, 83, x + 49, 83, LINE, 10)
        if z < 2:
            g.line(
                x,
                83,
                x + 49 * (1 if z == 0 else k / data["frames"]),
                83,
                GREEN if z == 0 else BLUE,
                10,
            )
    g.line(80, 153, 1840, 153, LINE, 2)
    if i < 4 or i >= 34:
        base.pre(g, i if i < 4 else i - 28, p)
    else:
        n = i - 4
        (boundary if n < 6 else scan if n < 21 else tokens if n < 24 else compare)(
            g, n, p
        )
    return g
