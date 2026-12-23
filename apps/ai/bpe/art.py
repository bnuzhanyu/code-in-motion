"""Vector drawing primitives for the lesson. Manim paths with Cairo rasterization."""

from functools import lru_cache
from math import atan2, cos, pi, sin
from pathlib import Path

import cairo
from manim import config, smooth
from PIL import Image, ImageDraw, ImageFont
from script import OUT

config.media_dir = str(OUT / "media")
W, H = 1920, 1080
BG, INK, DIM, LINE = "0C1526", "F2F7FF", "A7BDDA", "30455F"
BLUE, GREEN, RED, GOLD, VIOLET = "8ACCFF", "68F0C1", "FF887E", "FFCF64", "C7B6FF"
PANEL, SOFT, DARK = "16263D", "203A58", "081527"


def ramp(t, a=0, b=1):
    return ease((t - a) / (b - a))


def mix(x, y, t):
    return x + (y - x) * t


CN = next(
    Path("/System/Library/AssetsV2").glob("*/**/PingFang.ttc"),
    Path("/System/Library/Fonts/PingFang.ttc"),
)


def ease(t):
    return float(smooth(max(0, min(1, t))))


@lru_cache(128)
def font(size, mono):
    return ImageFont.truetype(
        "/System/Library/Fonts/Menlo.ttc" if mono else str(CN),
        size,
        index=1 if mono else 11,
    )


@lru_cache(1024)
def label(s, size, mono, limit):
    while True:
        f = font(size, mono)
        x, y, r, b = f.getbbox(s)
        if r - x <= limit:
            break
        size -= 1
    assert size >= 28, (s, size)
    width = (r - x + 11) // 4 * 4
    im = Image.new("L", (width, b - y + 8))
    ImageDraw.Draw(im).text((4 - x, 4 - y), s, font=f, fill=255)
    return cairo.ImageSurface.create_for_data(
        bytearray(im.tobytes()), cairo.FORMAT_A8, width, im.height, width
    )


@lru_cache(64)
def rgb(col):
    return tuple(int(col[i : i + 2], 16) / 255 for i in (0, 2, 4))


@lru_cache(1)
def paper():
    surface = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surface)
    gradient = cairo.RadialGradient(450, 250, 20, 470, 280, 1540)
    gradient.add_color_stop_rgb(0, *rgb("142D48"))
    gradient.add_color_stop_rgb(1, *rgb("091221"))
    c.set_source(gradient)
    c.paint()
    c.set_source_rgba(*rgb(BLUE), 0.105)
    for x in range(24, W, 48):
        for y in range(166, 926, 48):
            c.arc(x, y, 1.45, 0, 2 * pi)
            c.fill()
    return surface


class Page:
    def __init__(self):
        self.labels = []
        self.s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        self.c = cairo.Context(self.s)
        self.c.set_line_cap(cairo.LINE_CAP_ROUND)
        self.c.set_line_join(cairo.LINE_JOIN_ROUND)
        self.c.set_source_surface(paper(), 0, 0)
        self.c.paint()

    def color(self, col, a=1):
        self.c.set_source_rgba(*rgb(col), a)

    def txt(self, x, y, text, size=48, col=INK, width=1760, mono=False, a=1, align=0.5):
        if a <= 0 or text == "":
            return
        im = label(str(text), size, mono, width)
        self.color(col, a)
        left, top = round(x - align * im.get_width()), round(y - im.get_height() / 2)
        if a > 0.75:
            assert (
                left >= -8
                and left + im.get_width() <= W + 8
                and top >= 0
                and top + im.get_height() <= H
            ), (text, x, y)
            self.labels.append(
                (
                    str(text),
                    left + 6,
                    top + 6,
                    left + im.get_width() - 6,
                    top + im.get_height() - 6,
                )
            )
        self.c.mask_surface(im, left, top)

    def box(self, x, y, w, h, col, r=18, a=1):
        c = self.c
        r = min(w / 2, h / 2, r)
        for i, (cx, cy) in enumerate(
            (
                (x + w - r, y + r),
                (x + w - r, y + h - r),
                (x + r, y + h - r),
                (x + r, y + r),
            )
        ):
            c.arc(cx, cy, r, (i - 1) * pi / 2, i * pi / 2)
        c.close_path()
        self.color(col, a)
        c.fill()

    def line(self, x, y, u, v, col=LINE, w=4, a=1):
        c = self.c
        c.move_to(x, y)
        c.line_to(u, v)
        self.color(col, a)
        c.set_line_width(w)
        c.stroke()

    def dot(self, x, y, r, col, a=1):
        self.c.arc(x, y, r, 0, 2 * pi)
        self.color(col, a)
        self.c.fill()

    def arrow(self, x, y, u, v, col=BLUE, w=5, a=1):
        self.line(x, y, u, v, col, w, a)
        z = atan2(v - y, u - x)
        for q in [-0.56, 0.56]:
            self.line(u, v, u - 16 * cos(z + q), v - 16 * sin(z + q), col, w, a)

    def arc(self, x, y, u, v, t, col=BLUE, text="", lift=100):
        if not 0 < t < 1:
            return
        a = min(1, t * 8, (1 - t) * 8)
        for j in range(9):
            q = max(0, t - j * 0.012)
            X = mix(x, u, q)
            Y = mix(y, v, q) - lift * sin(pi * q)
            self.dot(X, Y, 11 - j, col, a * (1 - j / 10))
        if text:
            X, Y = mix(x, u, t), mix(y, v, t) - lift * sin(pi * t)
            if not any(
                l - 76 < X < r + 76 and top - 42 < Y < b + 42
                for _, l, top, r, b in self.labels
            ):
                self.pill(X, Y, text, max(92, 29 * len(text) + 28), 64, col, 36, a)

    def pill(self, x, y, s, w, h=80, col=BLUE, size=45, a=1, mono=False):
        self.box(x - w / 2, y - h / 2 + 6, w, h, DARK, 17, a * 0.7)
        self.box(x - w / 2, y - h / 2, w, h, col, 17, a)
        self.txt(
            x, y, s, size, DARK if col not in (PANEL, SOFT) else INK, w - 18, mono, a
        )

    def token(self, x, y, s, w, col=SOFT, a=1, h=98, size=58):
        if a <= 0:
            return
        self.box(x - w / 2, y - h / 2 + 7, w, h, DARK, 17, a * 0.8)
        self.box(x - w / 2, y - h / 2, w, h, col, 17, a)
        light = col not in (PANEL, SOFT)
        self.line(
            x - w / 2 + 19,
            y - h / 2 + 2,
            x + w / 2 - 19,
            y - h / 2 + 2,
            INK if light else BLUE,
            3,
            a * 0.42,
        )
        self.txt(x, y, s, size, DARK if light else INK, w - 14, True, a)

    def edge(self, x, u, y, col=GOLD, a=1):
        for X in (x, u):
            self.line(X, y, X, y + 16, col, 5, a)
        self.line(x, y + 16, u, y + 16, col, 5, a)

    def tape(self, x, y, seq, unit=112, pair=(), p=0, a=1, on=GOLD, merged=GREEN, h=98):
        # Fixed left anchoring, continuous collapse of the new block and all followers.
        i = 0

        def width(s):
            return unit * (1 + 0.45 * (len(s) - 1))

        while i < len(seq):
            s = seq[i]
            w = width(s)
            if pair and list(seq[i : i + 2]) == list(pair):
                z = width(pair[1])
                end = width("".join(pair))
                span = mix(w + z, end, p)
                if 0 < p < 1:
                    # Move each original glyph toward its final baseline. Never crossfade text.
                    yy = y - 12 * sin(pi * p)
                    gap = 12 * (1 - ramp(p, 0.02, 0.58))
                    split = span * w / (w + z)
                    col = on if p < 0.61 else merged
                    if gap > 0:
                        self.box(x + 6, yy - h / 2, split - 6 - gap / 2, h, col, 16, a)
                        self.box(
                            x + split + gap / 2,
                            yy - h / 2,
                            span - split - 6 - gap / 2,
                            h,
                            col,
                            16,
                            a,
                        )
                    else:
                        self.box(x + 6, yy - h / 2, span - 12, h, col, 16, a)
                    for ss, base, target in [
                        (s, w / 2, -len(pair[1]) * 17.45),
                        (pair[1], w + z / 2, len(s) * 17.45),
                    ]:
                        self.txt(
                            x + mix(base, end / 2 + target, p),
                            yy,
                            ss,
                            58,
                            DARK,
                            310,
                            True,
                            a,
                        )
                elif p >= 1:
                    self.token(x + span / 2, y, "".join(pair), span - 12, merged, a, h)
                else:
                    self.token(x + w / 2, y, s, w - 12, on, a, h)
                    self.token(x + w + z / 2, y, pair[1], z - 12, on, a, h)
                x += span
                i += 2
            else:
                self.token(x + w / 2, y, s, w - 12, SOFT if len(s) == 1 else BLUE, a, h)
                x += w
                i += 1
        return x

    def note(self, s, col=BLUE, a=1):
        self.txt(960, 856, s, 47, col, 1710, a=a)

    def title(self, s, col=INK):
        self.txt(960, 222, s, 56, col)
