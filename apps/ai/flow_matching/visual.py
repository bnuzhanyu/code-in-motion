"""Cairo vector graphics with a fixed-scale timeline of empirical distributions."""

import os
from functools import lru_cache
from math import atan2, cos, pi, sin
from pathlib import Path

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from script import ASSETS

W, H = 1920, 1080
BG, PANEL, INK, MUTED, LINE = "080F1D", "101E32", "F1F6FF", "B2C6DF", "304860"
BLUE, JADE, RED, GOLD, PURPLE = "58AEFF", "4BF3B0", "FFA659", "FFCE54", "D895FF"
GRID, AXIS = "1B2C43", "344B66"
DATA = np.load(ASSETS / "samples.npz")
X0, X1, PATH, V, GRID_X, FIELD = [
    DATA[k] for k in ("start", "end", "path", "v", "grid", "field")
]
STEPS, N = len(V), len(X0)
BLUE_ID, GREEN_ID = 98, 993
CX, CY, UNIT = 1404, 302, 78
CN = os.getenv("FM_FONT")
if not CN:
    raise RuntimeError("请设置 FM_FONT，指定含中文的 TTF、TTC 或 OTF 字体路径")
FONTS = {name: (CN, 0) for name in ("bold", "med", "reg", "num", "mono")}
if Path(CN).name == "PingFang.ttc":
    FONTS.update(
        bold=(CN, 11),
        med=(CN, 7),
        reg=(CN, 3),
        num=("Avenir Next.ttc", 2),
        mono=("Menlo.ttc", 0),
    )
TAU = 2 * pi
assert np.allclose(PATH[:-1] + V / STEPS, PATH[1:], atol=2e-6)


def clamp(f):
    return min(1.0, max(0.0, f))


def ease(f):
    a = clamp(f)
    return a * a * (3 - 2 * a)


def position(train, t):
    """Continuous extension of an Euler step uses its own left-endpoint velocity."""
    if train:
        return (1 - t) * X0 + t * X1
    i = min(int(t * STEPS), STEPS - 1)
    return PATH[i] + (t - i / STEPS) * V[i]


def xy(p):
    return (CX + UNIT * float(p[0]), CY - UNIT * float(p[1]))


@lru_cache(256)
def rgb(h):
    return tuple(int(h[j : j + 2], 16) / 255 for j in (0, 2, 4))


@lru_cache(100)
def font(face, size):
    path, index = FONTS[face]
    return ImageFont.truetype(str(path), size, index=index)


@lru_cache(500)
def mask(label, size, face):
    f = font(face, size)
    l, t, r, b = f.getbbox(label)
    w, h = r - l + 4, b - t + 4
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w)
    m = Image.new("L", (stride, h))
    ImageDraw.Draw(m).text((2 - l, 2 - t), label, font=f, fill=255)
    return cairo.ImageSurface.create_for_data(
        bytearray(m.tobytes()), cairo.FORMAT_A8, w, h, stride
    )


class Canvas:
    def __init__(self):
        self.s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        self.c = cairo.Context(self.s)
        self.c.set_line_cap(cairo.LINE_CAP_ROUND)
        self.c.set_line_join(cairo.LINE_JOIN_ROUND)

    def color(self, col, a=1.0):
        self.c.set_source_rgba(*rgb(col), a)

    def text(
        self, x, y, words, size=42, col=INK, face="bold", anchor="l", limit=None, a=1.0
    ):
        img = mask(words, size, face)
        while limit and img.get_width() > limit:
            size -= 1
            assert size >= 12, words
            img = mask(words, size, face)
        left = round(x - img.get_width() * {"l": 0, "c": 0.5, "r": 1}[anchor])
        top = round(y - img.get_height() / 2)
        left = max(0, min(left, W - img.get_width()))
        self.color(col, a)
        self.c.mask_surface(img, left, top)

    def box(self, x, y, w, h, fill, edge=None, r=0, weight=2, a=1):
        ctx = self.c
        ctx.new_path()
        if r:
            for i, (u, z) in enumerate(
                [
                    (x + w - r, y + r),
                    (x + w - r, y + h - r),
                    (x + r, y + h - r),
                    (x + r, y + r),
                ]
            ):
                ctx.arc(u, z, r, (i - 1) * pi / 2, i * pi / 2)
            ctx.close_path()
        else:
            ctx.rectangle(x, y, w, h)
        if fill:
            self.color(fill, a)
            ctx.fill_preserve()
        if edge:
            self.color(edge, a)
            ctx.set_line_width(weight)
            ctx.stroke()
        ctx.new_path()

    def dot(self, x, y, r, col, a=1):
        self.c.arc(x, y, r, 0, TAU)
        self.color(col, a)
        self.c.fill()

    def line(self, points, col, width=4, a=1, dashed=False):
        self.color(col, a)
        c = self.c
        c.set_line_width(width)
        if dashed:
            c.set_dash([9, 9])
        c.move_to(*points[0])
        for point in points[1:]:
            c.line_to(*point)
        c.stroke()
        if dashed:
            c.set_dash([])

    def arrow(self, start, end, col=RED, width=5, head=14, a=1):
        x, y = end
        dx, dy = x - start[0], y - start[1]
        if dx * dx + dy * dy < 2:
            return
        q = atan2(dy, dx)
        head = min(head, 0.47 * (dx * dx + dy * dy) ** 0.5)
        self.line(
            [start, (x - head * 0.4 * cos(q), y - head * 0.4 * sin(q))], col, width, a
        )
        self.c.move_to(x, y)
        for j in (-1, 1):
            self.c.line_to(x - head * cos(q + j * 0.5), y - head * sin(q + j * 0.5))
        self.c.close_path()
        self.c.fill()

    def cloud(self, p, x, y, scale, radius, opacity, colors=(BLUE, JADE)):
        pts = p * np.array([scale, -scale]) + np.array([x, y])
        mid = len(pts) // 2
        # Thin luminous edges on the dark field, with separate cores in dense areas.
        if opacity >= 0.6 and radius > 2.5:
            for j, col in enumerate(colors):
                self.color(col, 0.085)
                for px, py in pts[j * mid : (j + 1) * mid]:
                    self.c.arc(px, py, radius * 1.63, 0, TAU)
                    self.c.fill()
            opacity = min(0.94, opacity * 1.23)
        # Alternate draw order to avoid hiding one class under the other.
        c = self.c
        for idx in range(0, mid, 25):
            for offset, color in ((0, colors[0]), (mid, colors[1])):
                self.color(color, opacity)
                for px, py in pts[offset + idx : offset + idx + 25]:
                    c.arc(px, py, radius, 0, TAU)
                    c.fill()

    def ring(self, x, y, col, scale=1.0):
        for r, b in [(20, PANEL), (17, INK), (14, GOLD), (10, PANEL), (7, col)]:
            self.dot(x, y, r * scale, b)


def grid(g, x, y, s, n, m):
    for i in range(-n, n + 1):
        g.line(
            [(x + s * i, y - s * m), (x + s * i, y + s * m)],
            GRID if i else AXIS,
            1.3 if i else 2,
        )
    for i in range(-m, m + 1):
        g.line(
            [(x - s * n, y + s * i), (x + s * n, y + s * i)],
            GRID if i else AXIS,
            1.3 if i else 2,
        )


MARKS = np.arange(11) / 10
CENTERS = np.linspace(120, 1800, 11)
FIELDS = np.load(ASSETS / "fields.npz")
DIGITS = np.load(ASSETS / "digits.npz")["x"]
FONT = "bold"
BLUE_NAME, GREEN_NAME = "上月牙", "下月牙"


def top(g, title, note="", col=MUTED):
    g.text(74, 68, title, 56, INK, limit=1020)
    if note:
        g.text(1845, 68, note, 36, col, anchor="r", limit=735)


def canvas():
    g = Canvas()
    g.box(0, 0, W, H, BG)
    g.box(0, 975, W, 105, "0E1A2B")
    return g


def central(g, x, y, s, size=42, col=INK, limit=None, face="bold", a=1):
    g.text(x, y, s, size, col, face, "c", limit=limit, a=a)


def interp(a, b, p):
    return a + (b - a) * clamp(p)


def backdrop(g, train, t):
    g.box(972, 51, 864, 548, PANEL, LINE, 24)
    grid(g, CX, CY + 23, UNIT, 5, 3)
    g.text(1806, 91, "训练插值" if train else "模型生成", 33, MUTED, anchor="r")
    g.text(1003, 91, f"t = {t:.2f}", 41, RED, "num")
    timeline(g, t, "train" if train else "generate")


@lru_cache(4)
def strip(mode):
    g = Canvas()
    g.box(0, 635, W, 333, BG)
    for j, (t, x) in enumerate(zip(MARKS, CENTERS)):
        g.box(x - 76, 655, 152, 154, PANEL, LINE, 12)
        grid(g, x, 732, 20.4, 3, 3)
        if mode == "fixed":
            pts = (1 - t) * X0 + t * X1[0]
            g.cloud(pts, x, 732, 20.4, 1.83, 0.76, (RED, RED))
        else:
            g.cloud(position(mode == "train", t), x, 732, 20.4, 1.82, 0.82)
        g.line([(x, 810), (x, 857)], AXIS, 3)
        central(
            g, x, 919, f"{t:.1f}" if 0 < j < 10 else str(j // 10), 40, INK, face="num"
        )
    g.arrow((57, 857), (1883, 857), MUTED, 4, 20)
    return g.s


def timeline(g, t, mode):
    g.c.save()
    g.c.rectangle(0, 636, W, 332)
    g.c.clip()
    g.c.set_source_surface(strip(mode), 0, 0)
    g.c.paint()
    g.c.restore()
    x = CENTERS[0] + t * (CENTERS[-1] - CENTERS[0])
    g.line([(CENTERS[0], 857), (x, 857)], RED, 7)
    for j, u in enumerate(CENTERS):
        proximity = max(0, 1 - abs(t - MARKS[j]) * 10)
        if proximity:
            g.box(u - 76, 655, 152, 154, None, RED, 12, 5, proximity)
        g.dot(u, 857, 8, RED if u <= x + 0.001 else MUTED)
    g.line([(x, 822), (x, 850)], RED, 5)
    g.dot(x, 857, 17, PANEL)
    g.dot(x, 857, 12, RED)


def image(g, data, x, y, size, pixels=False, alpha=1.0):
    """Pixel display mapping only. The sampler keeps the full, unclipped tensor."""
    level = np.clip((data + 1) * 127.5, 0, 255)
    buf = np.empty((28, 28, 4), dtype=np.uint8)
    for j, (low, high) in enumerate(((40, 255), (23, 250), (12, 231))):
        buf[:, :, j] = low + (high - low) * level / 255
    buf[:, :, 3] = 255
    src = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_RGB24, 28, 28)
    c = g.c
    c.save()
    c.translate(x - size / 2, y - size / 2)
    c.scale(size / 28, size / 28)
    c.rectangle(0, 0, 28, 28)
    c.clip()
    c.set_source_surface(src)
    c.get_source().set_filter(cairo.FILTER_NEAREST if pixels else cairo.FILTER_BILINEAR)
    c.get_source().set_extend(cairo.EXTEND_PAD)
    c.paint_with_alpha(alpha)
    c.restore()


def small_axes(g, cx, cy, s):
    grid(g, cx, cy, s, 3, 2)
    g.arrow((cx - 3.3 * s, cy), (cx + 3.33 * s, cy), MUTED, 3, 15)
    g.arrow((cx, cy + 2.33 * s), (cx, cy - 2.33 * s), MUTED, 3, 15)


@lru_cache(2)
def stack_base(angle):
    g = canvas()
    top(g, "沿时间轴竖起 11 张快照", "每层 1,000 个点   /   模型生成")
    for j, u in enumerate(MARKS):

        def proj(x, y):
            return project(angle, u, (x, y))

        frame = [
            proj(x * 3.55, y * 3.55) for x, y in [(-1, 1), (1, 1), (1, -1), (-1, -1)]
        ]
        g.c.move_to(*frame[0])
        for point in frame[1:]:
            g.c.line_to(*point)
        g.c.close_path()
        g.color(PANEL)
        g.c.fill()
        for n in range(-3, 4):
            col = GRID if n else AXIS
            g.line([proj(n, -3.55), proj(n, 3.55)], col, 1.5)
            g.line([proj(-3.55, n), proj(3.55, n)], col, 1.5)
        g.line(frame + [frame[0]], "4F6A89", 2.5)
        x, y = project(angle, u, (0, 0))
        g.line([proj(0, -3.55), (x, y + 315)], AXIS, 2, 1, True)
        a, b, d = projection(angle)
        pts = PATH[j] @ np.array([[a, b], [0, d]]) + [x, y]
        for k in range(0, 500, 25):
            for ofs, col in [(0, BLUE), (500, JADE)]:
                g.color(col, 0.88)
                for px, py in pts[ofs + k : ofs + k + 25]:
                    g.c.arc(px, py, 2.38, 0, 2 * pi)
                    g.c.fill()
        central(
            g,
            x,
            y + 360,
            f"{u:.1f}" if 0 < j < 10 else str(j // 10),
            36,
            INK,
            face="num",
        )
    return g.s


@lru_cache(200)
def projection(angle):
    yaw = angle * 72 * pi / 180
    pitch = 0.25 * angle
    s = 20.35 / cos(yaw)
    return s * cos(yaw), -s * sin(yaw) * sin(pitch), -s * cos(pitch)


def project(angle, t, q):
    a, b, d = projection(angle)
    shift = 1660 * (t - 0.5)
    return (960 + shift + a * q[0], 482 + shift * angle * 0.08038 + b * q[0] + d * q[1])


def stack(g, angle, t, trace):
    def rail(u):
        x, y = project(angle, u, (0, 0))
        return x, y + 315

    g.c.set_source_surface(stack_base(angle), 0, 0)
    g.c.paint()
    g.arrow(rail(-0.05), rail(1.05), MUTED, 4, 20)
    if trace:
        g.line([rail(0), rail(t)], RED, 7)
        g.dot(*rail(t), 13, RED)
        for idx, col, hue in ((BLUE_ID, BLUE, "FFB64D"), (GREEN_ID, JADE, "F0A0FE")):
            hist = [
                project(angle, u, PATH[j, idx]) for j, u in enumerate(MARKS) if u <= t
            ]
            now = project(angle, t, position(False, t)[idx])
            g.line(hist + [now], PANEL, 10)
            g.line(hist + [now], hue, 5.5)
            for pt in hist:
                g.ring(*pt, col, 0.62)
            g.ring(*now, col, 0.88)
    for u in MARKS:
        g.dot(*rail(u), 8, RED if trace and u <= t else INK)
