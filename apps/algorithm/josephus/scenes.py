"""约瑟夫问题讲解动画（Manim CE + 自动配音 + 字幕）。

渲染单个场景：  uv run manim -ql apps/algorithm/josephus/scenes.py S2Recurrence
完整构建：      uv run python apps/algorithm/josephus/build.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

APP_DIR = Path(__file__).resolve().parent
REPO_ROOT = APP_DIR.parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from manim import *  # noqa: E402,F403

from tools.narrated import FONT, NarratedScene, configure_output, register_tts_fixes  # noqa: E402

configure_output(REPO_ROOT / "output" / APP_DIR.name)
register_tts_fixes("edge", [("报数", "报树")])  # 避免 edge-tts 把名词“报数”(bào shù) 误读成 3 声

config.background_color = "#14171f"
config.no_latex_cleanup = True  # 并行渲染时避免互删 tex 中间文件

C_OLD = BLUE_C
C_NEW = YELLOW
C_OUT = RED_C
C_HL = YELLOW
C_OK = GREEN_C


# ------------------------------------------------------------------ helpers
def T(s, size=30, color=WHITE, **kw):
    return Text(s, font=FONT, font_size=size, color=color, **kw)


def M(s, size=40, color=WHITE, **kw):
    return MathTex(s, font_size=size, color=color, **kw)


def row(*items, buff=0.15):
    return VGroup(*items).arrange(RIGHT, buff=buff)


def title_bar(text, num=None):
    s = f"{num}  {text}" if num else text
    t = T(s, size=36, color=WHITE, weight=BOLD).to_corner(UL, buff=0.4)
    line = Line(LEFT, RIGHT, color=BLUE_D, stroke_width=3)
    line.stretch_to_fit_width(t.width + 0.4).next_to(t, DOWN, buff=0.12, aligned_edge=LEFT)
    return VGroup(t, line)


def ring_pos(i, n, radius, center=ORIGIN):
    ang = PI / 2 - TAU * i / n
    return center + radius * np.array([np.cos(ang), np.sin(ang), 0])


def make_ring(n, radius=2.0, center=ORIGIN, labels=None, r=0.33, color=C_OLD,
              size=26):
    g = VGroup()
    for i in range(n):
        p = ring_pos(i, n, radius, center)
        c = Circle(radius=r, color=color, stroke_width=3, fill_color=color,
                   fill_opacity=0.18).move_to(p)
        lab = Text(str(labels[i] if labels is not None else i + 1),
                   font_size=size).move_to(p)
        g.add(VGroup(c, lab))
    return g


def boxed(mob, color=YELLOW, buff=0.15):
    return SurroundingRectangle(mob, color=color, buff=buff, corner_radius=0.08)


class Base(NarratedScene):
    def clear_stage(self, run_time=0.6):
        mobs = [m for m in self.mobjects if m is not self._sub]
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=run_time)


# ================================================================ 1. 引入
class S1Intro(Base):
    def construct(self):
        title = T("约瑟夫问题", size=64, weight=BOLD)
        en = T("The Josephus Problem", size=30, color=GREY_B).next_to(title, DOWN)
        self.say("今天我们来讲一个经典的算法问题：约瑟夫问题。",
                 Write(title), FadeIn(en, shift=UP * 0.2))
        self.play(FadeOut(title, en))

        head = title_bar("问题描述")
        stmt = VGroup(
            T("· N 个人，编号 1 到 N，围成一圈"),
            T("· 从 1 号开始报数，报到 k 的人退出"),
            T("· 下一个人重新从 1 开始报数，直到只剩一人"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).scale(0.8)
        stmt.next_to(head, DOWN, buff=0.25, aligned_edge=LEFT)
        self.play(FadeIn(head))
        self.say("有 N 个人，编号从 1 到 N，围成一圈。", FadeIn(stmt[0]))
        self.say("从 1 号开始报数，每报到 k，这个人就退出；",
                 FadeIn(stmt[1]))
        self.say("然后下一个人重新从 1 开始报数，直到只剩下最后一个人。",
                 FadeIn(stmt[2]))

        # ---------------- 演示 N=7, k=3
        n, k = 7, 3
        center = LEFT * 3.2 + DOWN * 0.62
        ring = make_ring(n, radius=1.36, center=center, r=0.29, size=24)
        cap = row(M("N=7", 36), M("k=3", 36), buff=0.5).move_to(RIGHT * 1.8 + UP * 0.45)
        order_lab = T("退出顺序：", size=28).next_to(cap, DOWN, buff=0.55, aligned_edge=LEFT)
        self.say("我们用 N 等于 7，k 等于 3 来演示一下。",
                 Create(ring, lag_ratio=0.1), FadeIn(cap))
        self.play(FadeIn(order_lab), run_time=0.4)

        alive = list(range(n))
        idx = 0
        order_mobs = VGroup()
        lines = [
            ("1、2、3，3 号退出。", "1、2、3，3 号退出。"),
            ("接着从 4 号暑起，4、5、6，6 号退出。", "接着从 4 号数起，4、5、6，6 号退出。"),
            ("7、1、2，2 号退出。", "7、1、2，2 号退出。"),
            ("然后是 7 号，", "然后是 7 号，"),
            ("5 号，", "5 号，"),
            ("1 号。", "1 号。"),
        ]
        for rnd in range(n - 1):
            m = len(alive)
            sp, sb = lines[rnd]
            with self.voice(sp, sub=sb):
                fast = rnd >= 3
                rt = 0.18 if fast else 0.32
                for c in range(k):
                    who = alive[(idx + c) % m]
                    person = ring[who]
                    num = M(str(c + 1), 34, color=C_HL).move_to(
                        center + (person.get_center() - center) * 1.36)
                    self.play(person[0].animate.set_fill(C_HL, 0.7), FadeIn(num, scale=1.4),
                              run_time=rt)
                    self.play(person[0].animate.set_fill(C_OLD, 0.18), FadeOut(num),
                              run_time=rt * 0.6)
                pos = (idx + k - 1) % m
                who = alive.pop(pos)
                idx = pos
                person = ring[who]
                tag = M(str(who + 1), 36, color=C_OUT)
                if order_mobs:
                    tag.next_to(order_mobs, RIGHT, buff=0.3)
                else:
                    tag.next_to(order_lab, RIGHT, buff=0.25)
                order_mobs.add(tag)
                self.play(person[0].animate.set_stroke(C_OUT, opacity=0.5).set_fill(C_OUT, 0.12),
                          person[1].animate.set_opacity(0.35),
                          TransformFromCopy(person[1], tag), run_time=0.45)
        last = ring[alive[0]]
        win = T("最后留下：4 号", size=30, color=C_OK).next_to(order_lab, DOWN, buff=0.5, aligned_edge=LEFT)
        self.say("最后留下来的是 4 号。退出顺序是 3、6、2、7、5、1。",
                 last[0].animate.set_color(C_OK).set_fill(C_OK, 0.5),
                 Flash(last, color=C_OK), FadeIn(win))
        self.clear_stage()

        head2 = title_bar("本期内容")
        items = VGroup(
            T("一、最后留下的是谁？  k=2 公式与通用递推  O(N)"),
            T("二、N 很大、k 很小：  跳步加速"),
            T("三、完整的退出顺序：  树状数组  O(N log N)"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.5).scale(0.9).move_to(UP * 0.2)
        self.play(FadeIn(head2))
        self.say("这期视频分三部分。", FadeIn(items[0], shift=RIGHT * 0.3))
        self.say("第一，先看 k 等于 2 时的直接公式，再推导通用的递推公式；",
                 Indicate(items[0], color=C_HL),
                 sub="第一，先看 k = 2 时的直接公式，再推导通用递推公式；")
        self.say("第二，当 N 非常大而 k 很小的时候，怎样跳步加速；",
                 FadeIn(items[1], shift=RIGHT * 0.3))
        self.say("第三，用树状数组，在 N log N 的时间里求出完整的退出顺序。",
                 sub="第三，用树状数组，在 O(N log N) 时间里求出完整的退出顺序。",
                 *[FadeIn(items[2], shift=RIGHT * 0.3)])
        self.clear_stage()


# ================================================================ 1b. k=2 特例
class S1bCaseK2(Base):
    def construct(self):
        head = title_bar("先看特例：k = 2 的直接公式", "一")
        self.play(FadeIn(head))

        intro = T("当 k = 2 时（每数 2 个人退出 1 个），答案有非常漂亮的规律", 27).move_to(UP * 1.95)
        self.say("在推导通用公式之前，我们先看最经典的特例：k 等于 2，也就是每暑两个人退出一个。",
                 FadeIn(intro), sub="在推导通用公式前，先看经典特例：k = 2（每数 2 个人退出 1 个）。")

        # ---- 小规模打表 N = 1..12
        ns = list(range(1, 13))
        js = [2 * (n - (1 << (n.bit_length() - 1))) + 1 for n in ns]
        xs = [-4.6 + 0.86 * i for i in range(12)]
        hn = M("N", 34).move_to([-5.75, 0.95, 0])
        hj = M("J(N)", 32, color=C_HL).move_to([-5.75, 0.05, 0])
        nrow = VGroup(*[M(str(n), 32).move_to([x, 0.95, 0]) for n, x in zip(ns, xs)])
        jrow = VGroup(*[M(str(j), 34, color=(C_OK if j == 1 else C_HL)).move_to([x, 0.05, 0])
                        for j, x in zip(js, xs)])
        hline = Line([-6.35, 0.50, 0], [5.35, 0.50, 0], color=GREY)
        seps = VGroup(*[
            DashedLine([(xs[idx - 1] + xs[idx]) / 2, 1.32, 0],
                       [(xs[idx - 1] + xs[idx]) / 2, -0.35, 0], color=BLUE_C, stroke_width=2)
            for idx in (1, 3, 7)
        ])
        self.say("把 N 从 1 到 12 的最后幸存者列出来观察一下：",
                 FadeIn(hn, hj, hline, nrow), LaggedStart(*[FadeIn(x) for x in jrow], lag_ratio=0.08),
                 sub="把 N = 1 ~ 12 的幸存者 J(N) 列出来观察：")
        r1 = T("观察 1：留下的全是奇数（第一圈所有偶数号都会退出）", 25).move_to(DOWN * 1.05)
        r2 = T("观察 2：每到 N = 2ᵐ（1, 2, 4, 8）答案归 1；之后每多 1 人，答案 +2", 25, color=C_HL)
        r2.next_to(r1, DOWN, buff=0.28)
        self.say("第一，留下的全是奇数，因为第一圈所有偶数号就全退出了。",
                 FadeIn(r1), sub="观察 1：留下的全是奇数（第一圈所有偶数号都退出了）。")
        self.say("第二，每当 N 等于 1、2、4、8 这些 2 的幂时，答案都会回到 1；之后每多一个人，答案就加 2。",
                 Create(seps), FadeIn(r2),
                 *[Indicate(jrow[idx], color=C_OK) for idx in (0, 1, 3, 7)],
                 sub="观察 2：每当 N = 2ᵐ（1, 2, 4, 8）答案回到 1；之后每多 1 人，答案 +2。")
        self.clear_stage()

        # ---- 为什么 N = 2^m 时答案是 1？
        head = title_bar("k = 2：为什么 N = 2ᵐ 时必留 1 号？", "一")
        self.add(head)
        c8 = LEFT * 3.85 + DOWN * 0.20
        ring8 = make_ring(8, radius=1.45, center=c8, r=0.27, size=23)
        rx = -1.48
        p1 = T("以 N = 8 = 2³ 为例（从 1 号开始）：", 26).move_to([rx, 1.85, 0], aligned_edge=LEFT)
        self.say("为什么人数恰好是 2 的幂时，留下的一定是 1 号？拿 8 个人举例。",
                 FadeIn(ring8), FadeIn(p1), sub="为什么 N = 2ᵐ 时必留 1 号？以 N = 8 为例。")
        s1 = T("· 第 1 圈：2, 4, 6, 8 退出 → 剩 4 人，仍轮到 1 号报 1", 23).next_to(p1, DOWN, buff=0.35, aligned_edge=LEFT)
        self.say("第一圈，2、4、6、8 全退出，正好剩一半 4 个人，而且下一个报数的仍然是 1 号。",
                 FadeIn(s1),
                 *[ring8[i][0].animate.set_stroke(C_OUT, opacity=0.45).set_fill(C_OUT, 0.12) for i in (1, 3, 5, 7)],
                 *[ring8[i][1].animate.set_opacity(0.3) for i in (1, 3, 5, 7)],
                 Indicate(ring8[0], color=C_HL),
                 sub="第 1 圈：2, 4, 6, 8 退出 → 剩一半 4 人，仍从 1 号开始。")
        s2 = T("· 第 2 圈：3, 7 退出 → 剩 2 人，仍轮到 1 号", 23).next_to(s1, DOWN, buff=0.26, aligned_edge=LEFT)
        s3 = T("· 第 3 圈：5 退出 → 1 号留到最后！", 23, color=C_OK).next_to(s2, DOWN, buff=0.26, aligned_edge=LEFT)
        self.say("第二圈 3 和 7 退出，剩 2 个人，还是轮到 1 号；第三圈 5 退出，1 号留到最后。",
                 FadeIn(s2),
                 *[ring8[i][0].animate.set_stroke(C_OUT, opacity=0.45).set_fill(C_OUT, 0.12) for i in (2, 6)],
                 *[ring8[i][1].animate.set_opacity(0.3) for i in (2, 6)],
                 sub="第 2 圈 3, 7 退出；第 3 圈 5 退出 → 1 号留到最后！")
        self.play(FadeIn(s3),
                  ring8[4][0].animate.set_stroke(C_OUT, opacity=0.45).set_fill(C_OUT, 0.12),
                  ring8[4][1].animate.set_opacity(0.3),
                  ring8[0][0].animate.set_color(C_OK).set_fill(C_OK, 0.5), run_time=0.6)
        key_2m = T("结论：只要剩 2ᵐ 个人，谁第一个报数，谁就留到最后！", 23, color=C_HL)
        key_2m.next_to(s3, DOWN, buff=0.42, aligned_edge=LEFT)
        kb = boxed(key_2m, buff=0.14)
        self.say("归纳起来：只要场上人数是 2 的 m 次方，每圈人数减半、起点不变，谁第一个报数，谁就一定留到最后！",
                 FadeIn(key_2m), Create(kb),
                 sub="关键结论：只要人数是 2ᵐ，谁第一个报数，谁就留到最后！")
        self.clear_stage()

        # ---- 推广到任意 N = 2^m + l
        head = title_bar("k = 2：任意人数 N = 2ᵐ + l 的公式", "一")
        self.add(head)
        c11 = LEFT * 4.05 + DOWN * 0.20
        ring11 = make_ring(11, radius=1.55, center=c11, r=0.24, size=20)
        rx2 = -1.60
        d1 = row(T("把任意 N 拆成：", 24), M(r"N = 2^m + l\quad (0 \le l < 2^m)", 34), buff=0.12)
        d1.move_to([rx2, 1.95, 0], aligned_edge=LEFT)
        ex1 = T("例：N = 11 = 8 + 3  （2ᵐ = 8，多出 l = 3 人）", 23, color=GREY_B)
        ex1.next_to(d1, DOWN, buff=0.18, aligned_edge=LEFT)
        self.say("那任意 N 个人怎么办？把 N 拆成不超过它的最大 2 的幂 2 的 m 次方，加上多出来的 l 个人。比如 11 等于 8 加 3。",
                 FadeIn(ring11), FadeIn(d1), FadeIn(ex1),
                 sub="把任意 N 拆成 N = 2ᵐ + l（0 ≤ l < 2ᵐ），例如 11 = 8 + 3。")

        d2 = T("先让最前面 l 个人退出：依次淘汰 2, 4, …, 2l 号", 23).next_to(ex1, DOWN, buff=0.32, aligned_edge=LEFT)
        self.say("我们先让最前面的 l 个人退出：每退出一个要暑两个人，所以依次淘汰 2 号、4 号，一直到 2 l 号。这里淘汰 2、4、6。",
                 FadeIn(d2),
                 *[ring11[i][0].animate.set_stroke(C_OUT, opacity=0.45).set_fill(C_OUT, 0.12) for i in (1, 3, 5)],
                 *[ring11[i][1].animate.set_opacity(0.3) for i in (1, 3, 5)],
                 sub="先让前 l 个人退出：依次淘汰 2, 4, …, 2l 号（这里淘汰 2, 4, 6）。")

        d3 = VGroup(
            T("此时场上恰好还剩 2ᵐ 个人！", 24, color=C_HL),
            row(T("而下一个报数的起点，正是", 23), M("2l + 1", 34, color=C_OK), T("号（这里是 7 号）", 23), buff=0.10),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).next_to(d2, DOWN, buff=0.28, aligned_edge=LEFT)
        self.say("走了 l 个人之后，场上恰好就剩 2 的 m 次方个人！而此刻轮到谁报 1 呢？正是 2 l 后面的 2 l 加 1 号，也就是 7 号。",
                 FadeIn(d3), ring11[6][0].animate.set_color(C_OK).set_fill(C_OK, 0.5),
                 Flash(ring11[6], color=C_OK),
                 sub="此时恰好剩 2ᵐ 个人，且下一个报数起点正是 2l + 1 号（7 号）！")

        form_k2 = M(r"J(2^m + l) = 2l + 1 \quad (0 \le l < 2^m)", 40, color=C_HL)
        form_k2.next_to(d3, DOWN, buff=0.35, aligned_edge=LEFT)
        self.say("刚才已经证明，剩 2 的 m 次方个人时，谁第一个报数谁就留到最后。所以答案直接就是 2 l 加 1！",
                 Write(form_k2), Create(boxed(form_k2, buff=0.14)),
                 sub="剩 2ᵐ 人时起点必留到最后 → J(2ᵐ + l) = 2l + 1！")
        self.clear_stage()

        # ---- 二进制视角与过渡（带移位动画）
        head = title_bar("k = 2：二进制秒算与推广", "一")
        self.add(head)
        b_top = row(
            M(r"N = 2^m + l", 36), T("→ 去掉最高位 1 →", 22, color=GREY_B),
            M("l", 36), T("→ 左移补 1 →", 22, color=GREY_B),
            M("2l + 1", 36, color=C_HL), buff=0.14,
        ).move_to(UP * 2.18)

        # 4 位二进制位格：N = 11 = (1011)_2
        bit_boxes = VGroup(*[
            Square(0.82, color=BLUE_C, fill_opacity=0.15, stroke_width=2.5)
            for _ in range(4)
        ]).arrange(RIGHT, buff=0.22).move_to(UP * 0.45)
        bit_weights = VGroup(*[
            M(w, 24, color=GREY_B).next_to(bit_boxes[i], DOWN, buff=0.14)
            for i, w in enumerate(["8", "4", "2", "1"])
        ])
        bits_init = ["1", "0", "1", "1"]
        digits = VGroup(*[
            M(ch, 42, color=(C_HL if i == 0 else WHITE)).move_to(bit_boxes[i])
            for i, ch in enumerate(bits_init)
        ])
        left_eq = M(r"11 =", 40).next_to(bit_boxes, LEFT, buff=0.35)
        self.say("如果写成二进制就更妙了：拿 N 等于 11 举例，二进制是 1 0 1 1。",
                 FadeIn(b_top), FadeIn(bit_boxes, bit_weights, left_eq, digits),
                 bit_boxes[0].animate.set_stroke(C_HL, 3.5).set_fill(C_HL, 0.25),
                 sub="二进制视角：以 N = 11 = (1011)₂ 为例。")

        # 动画：去掉最高位 1 → 其余位整体左移 → 最高位 1 弧线移到最低位
        msb_lift = bit_boxes[0].get_center() + UP * 0.92
        arc_path = CubicBezier(
            msb_lift,
            msb_lift + RIGHT * 1.1 + UP * 0.35,
            bit_boxes[3].get_center() + UP * 1.27 + LEFT * 0.6,
            bit_boxes[3].get_center(),
        )
        arc_hint = DashedVMobject(
            CubicBezier(
                msb_lift + RIGHT * 0.22,
                msb_lift + RIGHT * 1.1 + UP * 0.35,
                bit_boxes[3].get_center() + UP * 1.25 + LEFT * 0.55,
                bit_boxes[3].get_top() + UP * 0.08,
                color=C_HL, stroke_width=2.5,
            ),
            num_dashes=16,
        )
        right_res = M(r"= 7", 42, color=C_OK).next_to(bit_boxes, RIGHT, buff=0.35)
        b_ex = row(
            T("等价于把二进制最高位的 1 循环移到最低位：", 24),
            M(r"(1011)_2 \;\to\; (0111)_2 = 7", 34, color=C_OK), buff=0.14,
        ).move_to(DOWN * 1.05)

        with self.voice(
            "减掉 2 的 m 次方，就是把最高位的 1 拿掉；再乘 2 加 1，就是其余位左移一位，末尾补上 1，相当于把最高位的 1 循环移到末尾，变成 0 1 1 1，正好等于 7。",
            sub="去掉最高位 1 → 其余位左移 → 末尾补 1，等价于最高位 1 循环移到最低位：0111₂ = 7！",
        ):
            # 1) 拿掉最高位 1
            self.play(
                Indicate(b_top[1], color=C_HL),
                FadeOut(left_eq),
                digits[0].animate.move_to(msb_lift).scale(1.1),
                bit_boxes[0].animate.set_stroke(BLUE_C, 2.5).set_fill(BLUE_C, 0.10),
                run_time=1.3,
            )
            self.wait(0.8)
            # 2) 其余位整体左移一格
            self.play(
                Indicate(b_top[3], color=C_HL),
                digits[1].animate.move_to(bit_boxes[0]),
                digits[2].animate.move_to(bit_boxes[1]),
                digits[3].animate.move_to(bit_boxes[2]),
                run_time=1.3,
            )
            self.wait(0.4)
            # 3) 最高位 1 沿弧线落入最低位
            self.play(Create(arc_hint), run_time=0.5)
            self.play(
                MoveAlongPath(digits[0], arc_path),
                bit_boxes[3].animate.set_stroke(C_OK, 3.5).set_fill(C_OK, 0.28),
                run_time=1.5,
            )
            # 4) 揭晓结果 = 7
            self.play(
                digits[0].animate.scale(1 / 1.1).set_color(C_OK),
                FadeIn(right_res, shift=RIGHT * 0.15),
                FadeIn(b_ex),
                Flash(bit_boxes[3], color=C_OK),
                run_time=0.9,
            )

        trans = T("但当 k ≥ 3 时，每圈不再对半消去，没有简单闭式 → 需要推导通用递推公式", 25, color=C_HL)
        trans.move_to(DOWN * 1.90)
        self.say("不过当 k 大于等于 3 时，每一圈不再对半整齐消去，没有这么简单的封闭公式。接下来我们就推导适用于任意 k 的通用递推公式。",
                 FadeIn(trans), sub="当 k ≥ 3 时没有简单闭式，接下来推导适用于任意 k 的通用递推公式。")
        self.clear_stage()


# ================================================================ 2. 递推公式
class S2Recurrence(Base):
    def construct(self):
        head = title_bar("最后留下的人：通用递推公式", "一")
        self.play(FadeIn(head))

        # ---- 0-based 编号
        n, k = 7, 3
        center = LEFT * 4.15 + UP * 0.18
        R = 1.30
        ring1 = make_ring(n, radius=R, center=center, r=0.28, size=24)
        ring0 = make_ring(n, radius=R, center=center, labels=list(range(n)), r=0.28, size=24)
        self.say("第一步，为了计算方便，我们把编号改成从 0 到 N 减 1。",
                 FadeIn(ring1), sub="第一步：为了方便计算，把编号改成 0 ~ N-1。")
        self.play(*[Transform(ring1[i][1], ring0[i][1]) for i in range(n)], run_time=1.0)

        rx = -1.55  # 右侧文字左边界
        f1 = row(T("报数", 25), M("c", 36), T("的人，编号是", 25), M(r"(c-1)\bmod m", 36))
        f1.move_to([rx, 1.85, 0], aligned_edge=LEFT)
        self.say("这样，报数为 c 的人，编号就是 c 减 1 再对人数 m 取模，非常整齐。",
                 FadeIn(f1), sub="报数为 c 的人，编号 = (c-1) mod m，非常整齐。")

        # ---- 谁退出
        f2 = row(T("m 个人从 0 号数，退出的是", 25), M(r"(k-1)\bmod m", 36, color=C_OUT))
        f2.next_to(f1, DOWN, buff=0.42, aligned_edge=LEFT)
        self.say("假设现在有 m 个人，从 0 号开始报数。",
                 sub="假设现在有 m 个人，从 0 号开始报数。")
        out_i = (k - 1) % n
        self.say("报到 k 的人，编号就是 k 减 1 对 m 取模。这里 m 等于 7，退出的是 2 号。",
                 FadeIn(f2), ring1[out_i][0].animate.set_color(C_OUT).set_fill(C_OUT, 0.4),
                 sub="退出的是 (k-1) mod m 号。这里 m=7、k=3，退出 2 号。")
        cross = Cross(ring1[out_i], stroke_width=4, scale_factor=0.8)
        self.play(Create(cross), ring1[out_i].animate.set_opacity(0.4), run_time=0.5)

        # ---- 重新编号
        start = k % n
        f3 = VGroup(
            row(T("下一个从", 25), M(r"k\bmod m", 36, color=C_NEW), T("号开始，", 25)),
            T("把他当成新的 0 号", 25, color=C_NEW),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).next_to(f2, DOWN, buff=0.38, aligned_edge=LEFT)
        self.say("接下来，从他后面的 k 对 m 取模号，也就是 3 号，重新开始报数。",
                 FadeIn(f3), Indicate(ring1[start], color=C_NEW),
                 sub="下一个从 k mod m 号（这里是 3 号）重新开始报数。")
        new_labels = VGroup()
        for j in range(n - 1):
            old = (j + k) % n
            p = ring_pos(old, n, R + 0.50, center)
            new_labels.add(M(str(j), 32, color=C_NEW).move_to(p))
        self.say("如果把 3 号当成新的 0 号，往后依次编号，",
                 LaggedStart(*[FadeIn(x, scale=1.3) for x in new_labels], lag_ratio=0.25),
                 run_time=2.5)
        sub_prob = T("剩下的 m-1 个人：同样的问题，规模小 1", 25, color=C_NEW)
        sub_prob.next_to(f3, DOWN, buff=0.38, aligned_edge=LEFT)
        self.say("剩下的 m 减 1 个人，就变成了一个一模一样、只是规模小 1 的约瑟夫问题。",
                 FadeIn(sub_prob), sub="剩下的 m-1 个人，就是一模一样、规模小 1 的约瑟夫问题。")

        legend = VGroup(
            row(Dot(color=C_OLD), T("蓝：m 人时的编号（旧）", 20)),
            row(Dot(color=C_NEW), T("黄：m-1 人时的编号（新）", 20)),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.10).move_to([center[0], -2.05, 0])
        self.play(FadeIn(legend), run_time=0.5)

        # ---- 新旧编号换算
        self.play(FadeOut(f1, f2, f3, sub_prob), run_time=0.5)
        q = T("假设 m-1 人时，最后留下的是新编号 f", 26).move_to(RIGHT * 2.5 + UP * 1.95)
        self.say("现在关键问题来了：假设我们已经知道，m 减 1 个人时最后留下的是新编号 f，",
                 FadeIn(q), sub="关键：假设 m-1 人时，最后留下的是新编号 f，")
        q2 = T("那么他在 m 人时的旧编号是多少？", 26).next_to(q, DOWN, buff=0.22)
        self.say("那么他在 m 个人时，旧编号是多少呢？", FadeIn(q2))

        # 映射表
        tab = VGroup()
        hdr = row(T("新", 26, color=C_NEW), T("→", 26), T("旧", 26, color=C_OLD), buff=0.35)
        for j in range(n - 1):
            old = (j + k) % n
            tab.add(row(M(str(j), 34, color=C_NEW), M(r"\to", 34), M(str(old), 34, color=C_OLD), buff=0.35))
        cols = VGroup(VGroup(*tab[:3]).arrange(DOWN, buff=0.18), VGroup(*tab[3:]).arrange(DOWN, buff=0.18))
        cols.arrange(RIGHT, buff=1.0)
        hdrs = VGroup(hdr.copy(), hdr.copy())
        for h, c in zip(hdrs, cols):
            h.next_to(c, UP, buff=0.2)
        table = VGroup(hdrs, cols).next_to(q2, DOWN, buff=0.4)
        self.say("我们对照一下：新 0 对应旧 3，新 1 对应旧 4，新 2 对应旧 5，",
                 FadeIn(hdrs), LaggedStart(*[FadeIn(x) for x in tab[:3]], lag_ratio=0.4))
        self.say("新的编号加上 k 就是旧编号，也就是整体平移了 k 个位置。",
                 sub="新编号 + k = 旧编号：整体平移了 k 个位置。")
        self.say("但是新 3 加 3 等于 6，新 4 加 3 等于 7，已经超出了 0 到 6 的范围，",
                 LaggedStart(*[FadeIn(x) for x in tab[3:]], lag_ratio=0.4),
                 sub="但新 4 + 3 = 7 超出了 0~6 的范围，")
        self.say("因为是一个圈，要绕回开头，所以要对 m 取模：7 对 7 取模等于 0。",
                 Indicate(tab[4], color=C_HL), Indicate(new_labels[4], color=C_HL),
                 sub="因为是一个圈，要绕回开头：对 m 取模，7 mod 7 = 0。")
        conv = row(T("旧编号 =", 30), M(r"(f + k)\bmod m", 44, color=C_HL))
        conv.next_to(table, DOWN, buff=0.4)
        self.say("所以，新编号 f 对应的旧编号就是：f 加 k，再对 m 取模。",
                 Write(conv), sub="所以：旧编号 = (f + k) mod m")
        self.play(Create(boxed(conv)), run_time=0.5)
        self.wait(0.3)
        self.clear_stage()

        # ---- 递推式
        head = title_bar("最后留下的人：通用递推公式", "一")
        self.add(head)
        fm = M(r"f_m", 40)
        d1 = row(T("记", 30), M(r"f_m", 44), T("= m 个人时，最后留下者的编号（0 开始）", 30))
        d1.move_to(UP * 1.9)
        self.say("我们记 f m 为 m 个人时最后留下的人的编号。",
                 FadeIn(d1), sub="记 f_m 为 m 个人时，最后留下者的编号（从 0 开始）。")
        base = row(T("边界：", 30), M(r"f_1 = 0", 48))
        base.next_to(d1, DOWN, buff=0.5)
        self.say("显然只有 1 个人的时候，留下的就是 0 号，f 1 等于 0。",
                 FadeIn(base), sub="只有 1 个人时，留下的就是 0 号：f_1 = 0。")
        rec = M(r"f_m = (f_{m-1} + k) \bmod m", 60, color=C_HL)
        rec.next_to(base, DOWN, buff=0.6)
        self.say("而刚才的换算告诉我们：f m 等于 f m减1 加 k，再对 m 取模。",
                 Write(rec), sub="由刚才的换算：f_m = (f_{m-1} + k) mod m")
        self.play(Create(boxed(rec, buff=0.2)))
        note = T("m 从 2 推到 N，每步 O(1)，总复杂度 O(N)；答案编号 = f_N + 1", 26, color=GREY_B)
        note.next_to(rec, DOWN, buff=0.55)
        self.say("让 m 从 2 一直推到 N，就得到答案。复杂度是 O N。如果编号从 1 开始，最后再加 1 就行。",
                 FadeIn(note), sub="m 从 2 推到 N，复杂度 O(N)；编号从 1 开始的话，最后加 1。")
        self.play(FadeOut(d1, base, note), rec.animate.scale(0.7).move_to(UP * 2.0),
                  *[FadeOut(m) for m in self.mobjects if isinstance(m, SurroundingRectangle)])

        # ---- 推一遍 N=7, k=3
        ms = list(range(1, 8))
        fs = [0]
        for m in range(2, 8):
            fs.append((fs[-1] + 3) % m)
        xs = [-4.5 + 1.35 * i for i in range(7)]
        hm = M("m", 40).move_to([-5.8, 1.15, 0])
        hf = M("f_m", 40).move_to([-5.8, 0.2, 0])
        mrow = VGroup(*[M(str(m), 40).move_to([x, 1.15, 0]) for m, x in zip(ms, xs)])
        frow = VGroup(*[M(str(f), 44, color=C_HL).move_to([x, 0.2, 0]) for f, x in zip(fs, xs)])
        grid = VGroup(Line([-6.3, 0.68, 0], [4.6, 0.68, 0], color=GREY), )
        self.say("用 N 等于 7，k 等于 3 实际推一遍。",
                 FadeIn(hm, hf, mrow, grid), sub="以 N=7、k=3 为例实际推一遍：")
        self.play(FadeIn(frow[0], scale=1.3), run_time=0.5)
        calc = None
        speak = [
            None,
            ("f 2 等于 0 加 3 对 2 取模，等于 1；", r"f_2=(0+3)\bmod 2=1"),
            ("f 3 等于 1 加 3 对 3 取模，等于 1；", r"f_3=(1+3)\bmod 3=1"),
            ("f 4 等于 4 对 4 取模，等于 0；", r"f_4=(1+3)\bmod 4=0"),
            ("f 5 等于 3；", r"f_5=(0+3)\bmod 5=3"),
            ("f 6 等于 6 对 6 取模，等于 0；", r"f_6=(3+3)\bmod 6=0"),
            ("f 7 等于 3 对 7 取模，等于 3。", r"f_7=(0+3)\bmod 7=3"),
        ]
        for i in range(1, 7):
            s, tex = speak[i]
            new_calc = M(tex, 42).move_to(DOWN * 1.05)
            arrow = Arrow(frow[i - 1].get_bottom() + DOWN * 0.05, frow[i].get_bottom() + DOWN * 0.05,
                          path_arc=PI / 2.2, color=GREY_B, stroke_width=3, buff=0.05,
                          max_tip_length_to_length_ratio=0.2)
            sb = tex.replace(r"\bmod", " mod ").replace("=", " = ")
            with self.voice(s, sub=sb):
                self.play(FadeTransform(calc, new_calc) if calc is not None else FadeIn(new_calc),
                          Create(arrow), run_time=0.6)
                self.play(TransformFromCopy(new_calc[0][-1], frow[i]), run_time=0.6)
                calc = new_calc
            self.remove(arrow)
        ans = row(M(r"f_7 = 3", 44), T("→ 1 开始的编号是", 28), M("3+1=4", 44, color=C_OK))
        ans.move_to(DOWN * 1.95)
        self.say("f 7 等于 3，换成从 1 开始的编号就是 4 号，和刚才的演示完全一致。",
                 FadeIn(ans), Indicate(frow[6], color=C_OK),
                 sub="f_7 = 3，换回 1 开始的编号就是 4 号，和演示一致！")
        self.clear_stage()


# ================================================================ 3. 跳步加速
class S3Jump(Base):
    def construct(self):
        head = title_bar("N 很大、k 很小：跳步加速", "二")
        self.play(FadeIn(head))
        q = row(T("如果", 30), M(r"N = 10^{10},\ k = 3", 44), T("呢？", 30)).move_to(UP * 1.9)
        self.say("如果 N 是一百亿，而 k 只有 3，O N 的递推也要算一百亿次，太慢了。",
                 FadeIn(q), sub="如果 N = 100 亿、k = 3，O(N) 的递推也要算 100 亿次，太慢。")

        # 明确变量含义：沿用上一节的 m 与 f
        chain = M(r"m=1 \;\to\; m=2 \;\to\; \cdots \;\to\; m \;\to\; \cdots \;\to\; N", 38, color=GREY_B)
        chain.next_to(q, DOWN, buff=0.38)
        defs = VGroup(
            row(M("m", 38, color=C_OLD), T("：递推中途，当前推到的子问题人数（从 1 一路推到 N）", 25), buff=0.12),
            row(M("f", 38, color=C_HL), T("：只有这 m 个人围成一圈时，幸存者的 0 起始编号（即 ", 25),
                M(r"f_m,\ 0 \le f < m", 32, color=C_HL), T("）", 25), buff=0.06),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.20).next_to(chain, DOWN, buff=0.35)
        self.say("我们先明确变量的含义：沿用刚才的记号，递推是从 1 个人开始，2 个人、3 个人，一路推到 N 个人。",
                 FadeIn(chain), FadeIn(defs[0]),
                 sub="明确变量含义：递推从 1 个人开始，一路推到目标总人数 N。")
        self.say("在中途某一步，记当前子问题的人数是 m，对应的幸存者编号是 f，也就是只有 m 个人围成一圈时最后留下谁，所以 f 一定小于 m。",
                 FadeIn(defs[1]),
                 sub="m = 当前子问题人数；f = 只有 m 个人时幸存者的编号（即 f_m，必有 0 ≤ f < m）。")
        self.play(FadeOut(q, chain, defs), run_time=0.5)

        # 观察：大多数步不取模
        rec = M(r"f_{m+1} = (f + k) \bmod (m + 1)", 48).move_to(UP * 1.45)
        self.say("看每推进一步：人数 m 只加 1，而幸存者编号 f 要加 k。",
                 FadeIn(rec), sub="每推进一步：子问题人数 m 加 1，幸存者编号 f 加 k。")
        obs = T("只要  f + k < m + 1 ，没有超过人数，取模就什么都没做！", 28, color=C_HL).next_to(rec, DOWN, buff=0.5)
        self.say("当人数 m 已经很大、而 f 还比较小的时候，f 加 k 根本超不过人数，取模什么都没做，",
                 FadeIn(obs), sub="当 m 较大、f 较小时，f + k 不会超过人数，取模什么都没做，")
        self.say("这时候就可以一次跳过很多步，直到 f 追上 m、真正需要绕圈取模为止。",
                 sub="于是可以一次跳过很多步，直到 f 追上 m、真正需要绕圈取模为止。")
        self.play(FadeOut(rec, obs))

        # ---- 数轴演示
        nl = NumberLine(x_range=[0, 16, 1], length=12.5, include_numbers=True,
                        font_size=26, color=GREY_B).move_to(UP * 1.1)
        self.say("画一条数轴来看得更直观：蓝标是当前子问题人数 m，黄标是这 m 个人里的幸存者编号 f。",
                 Create(nl), sub="数轴：蓝标 m = 当前子问题人数，黄标 f = m 个人时的幸存者编号。")

        def m_marker(v):
            tri = Triangle(color=C_OLD, fill_opacity=1).scale(0.14).rotate(PI)
            tri.next_to(nl.n2p(v), UP, buff=0.05)
            lab = M("m", 36, color=C_OLD).next_to(tri, UP, buff=0.05)
            return VGroup(tri, lab)

        def f_marker(v):
            tri = Triangle(color=C_HL, fill_opacity=1).scale(0.14)
            tri.next_to(nl.n2p(v), DOWN, buff=0.38)
            lab = M("f", 34, color=C_HL).next_to(tri, DOWN, buff=0.05)
            return VGroup(tri, lab)

        def gap_brace(fv, mv):
            line = Line(nl.n2p(fv), nl.n2p(mv))
            b = Brace(line, UP, buff=0.55, color=GREY_B)
            lab = M(f"m-f={mv - fv}", 30, color=GREY_B).next_to(b, UP, buff=0.05)
            return VGroup(b, lab)

        st_m, st_f = 9, 0
        mm, fm_ = m_marker(st_m), f_marker(st_f)
        valid = Line(nl.n2p(0), nl.n2p(st_m), color=C_OLD, stroke_width=10, stroke_opacity=0.35)
        self.say("比如推到 m 等于 9 个人时，幸存者恰好是 f 等于 0 号。因为编号是 0 到 8，f 必须落在 m 的左边。",
                 FadeIn(mm), FadeIn(fm_), Create(valid),
                 sub="例：推到 m = 9 人时幸存者 f = 0 号。合法编号 0~8，f 必须在 m 左边。")
        gb = gap_brace(st_f, st_m)
        self.say("此时 f 到边界 m 的距离，m 减 f 等于 9。", FadeIn(gb), sub="此时 f 到边界 m 的距离：m - f = 9。")

        # 表格
        tbl_hdr = row(M("m", 36), M("f", 36), M("m-f", 36), buff=0.95)
        tbl_hdr.move_to(DOWN * 0.85 + LEFT * 3.5)
        rows_g = VGroup()

        def tbl_row(mv, fv, color=WHITE):
            r = VGroup(M(str(mv), 34, color=color), M(str(fv), 34, color=color), M(str(mv - fv), 34, color=color))
            for mob, h in zip(r, tbl_hdr):
                mob.set_x(h.get_x())
            return r

        r0 = tbl_row(st_m, st_f).next_to(tbl_hdr, DOWN, buff=0.18)
        for mob, h in zip(r0, tbl_hdr):
            mob.set_x(h.get_x())
        rows_g.add(r0)
        self.play(FadeIn(tbl_hdr), FadeIn(r0), run_time=0.5)

        rule = VGroup(
            row(M("m", 36, color=C_OLD), T("每步 +1", 26)),
            row(M("f", 36, color=C_HL), T("每步 +k", 26)),
            row(T("距离每步缩小", 26), M("k-1", 36, color=C_OUT)),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to(RIGHT * 3.3 + DOWN * 1.5)
        self.say("往后推一步：人数 m 加 1，幸存者位置 f 加 k，也就是加 3。",
                 FadeIn(rule[0]), FadeIn(rule[1]), sub="往后推一步：m 加 1，f 加 k（= 3）。")
        fv, mv = st_f, st_m
        for t in range(4):
            fv, mv = fv + 3, mv + 1
            nr = tbl_row(mv, fv).next_to(rows_g[-1], DOWN, buff=0.1)
            for mob, h in zip(nr, tbl_hdr):
                mob.set_x(h.get_x())
            rows_g.add(nr)
            anims = [Transform(mm, m_marker(mv)), Transform(fm_, f_marker(fv)),
                     Transform(gb, gap_brace(fv, mv)),
                     Transform(valid, Line(nl.n2p(0), nl.n2p(mv), color=C_OLD, stroke_width=10, stroke_opacity=0.35)),
                     FadeIn(nr, shift=DOWN * 0.1)]
            if t == 0:
                self.say("距离从 9 变成 7，", *anims, sub="距离 m - f：9 → 7，")
            elif t == 1:
                self.say("再变成 5，", *anims, sub="→ 5，")
            elif t == 2:
                self.say("再变成 3。每走一步，f 都比 m 多走 k 减 1，距离就缩小 2。",
                         *anims, FadeIn(rule[2]), sub="→ 3。每走一步 f 比 m 多走 k-1，距离缩小 2。")
            else:
                self.say("走到第 4 步，距离只剩 1，f 等于 12，仍然在 m 等于 13 的左边。",
                         *anims, sub="第 4 步：距离只剩 1，f = 12 仍在 m = 13 左边。")
        self.say("这 4 步都不需要取模，可以直接一步到位。但如果再走第 5 步，12 加 3 等于 15，就超过 14 了，必须绕圈。",
                 Indicate(rows_g[-1], color=C_OUT),
                 sub="这 4 步都不必取模；再走第 5 步 12 + 3 = 15 ≥ 14，就必须绕圈了。")
        self.clear_stage()

        # ---- 公式推导
        head = title_bar("跳步：能安全走多少步？", "二")
        self.add(head)
        l1 = row(T("从当前状态", 26), M(r"(m,\ f)", 38), T("出发，连续推 t 步都不取模：", 26)).move_to(UP * 2.15)
        self.say("现在把它写成公式。从当前人数 m、当前幸存者编号 f 出发，连续推 t 步都不取模，",
                 FadeIn(l1), sub="写成公式：从 (m, f) 出发，连续推 t 步都不取模，")
        l2 = M(r"m \to m + t,\qquad f \to f + t\,k", 42).next_to(l1, DOWN, buff=0.28)
        self.say("人数变成 m 加 t，幸存者编号变成 f 加 t 乘 k。",
                 Write(l2), sub="人数变成 m + t，幸存者编号变成 f + t·k。")
        l3a = T("不绕圈的条件：编号仍然小于当时的人数", 26).next_to(l2, DOWN, buff=0.32)
        l3 = M(r"f + t\,k \;<\; m + t", 44).next_to(l3a, DOWN, buff=0.18)
        self.say("不绕圈的条件是：新的编号仍然小于当时的人数，也就是 f 加 t k 小于 m 加 t。",
                 FadeIn(l3a), Write(l3), sub="不绕圈 ⟺ 新编号 < 新人数：f + t·k < m + t")
        l4 = M(r"\Longleftrightarrow\quad t\,(k-1) \;<\; m - f", 44).next_to(l3, DOWN, buff=0.22)
        self.say("移项，把 t 合并到左边：t 乘 k 减 1，小于 m 减 f。",
                 Write(l4), sub="移项：t·(k-1) < m - f")
        self.say("这正对应数轴上的追及过程：每步追近 k 减 1，一共有 m 减 f 的距离可以追。",
                 Indicate(l4, color=C_HL),
                 sub="追及直观：每步追近 k-1，一共有 m - f 的距离可以追。")
        l5 = M(r"\text{step} = \left\lfloor \frac{m - f}{k-1} \right\rfloor", 50, color=C_HL)
        l5.next_to(l4, DOWN, buff=0.26)
        self.say("于是可以一次跳 step 步，step 等于 m 减 f 除以 k 减 1，向下取整。",
                 Write(l5), sub="于是一次跳 step = ⌊(m - f) / (k-1)⌋ 步。")
        l5_box = boxed(l5)
        self.play(Create(l5_box))
        self.wait(0.3)

        # 边界讨论
        self.play(FadeOut(l1, l2, l3a, l3, l4, l5_box), l5.animate.scale(0.85).move_to(UP * 1.75))
        b1 = VGroup(
            T("细节 1：整除时，最后一步恰好  f + step·k = m + step", 26),
            row(T("→ 刚好追上边界（绕回 0 号），跳完统一", 26), M(r"\bmod\ m", 36), T("即得 0", 26)),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        b2 = row(T("细节 2：step = 0 时（下一步就要绕圈），令 step = 1，走普通递推", 26))
        b3 = row(T("细节 3：总人数不能超过目标 N：", 26), M(r"\text{step} \le N - m", 36))
        bs = VGroup(b1, b2, b3).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to(DOWN * 0.55)
        self.say("注意三个细节：第一，当 m 减 f 刚好整除 k 减 1 时，最后一步会恰好追上边界，也就是 f 加 step 乘 k 等于 m 加 step。",
                 FadeIn(b1[0]),
                 sub="细节 1：整除时，最后一步恰好追上边界 f + step·k = m + step，")
        self.say("这代表刚好绕满一圈回到 0 号，跳完之后统一对新的 m 取模，结果是 0，完全正确。",
                 FadeIn(b1[1]), sub="代表刚好绕回 0 号，跳完统一对新的 m 取模得 0，完全正确。")
        self.say("第二，如果算出 step 等于 0，说明下一步就要绕圈，那就令 step 等于 1，走一步普通递推。",
                 FadeIn(b2), sub="细节 2：step = 0 说明下一步就要绕圈，就走 1 步普通递推。")
        self.say("第三，跳完之后的人数 m 加 step 不能超过目标总人数 N。", FadeIn(b3), sub="细节 3：跳完后的人数不能超过目标 N。")
        self.clear_stage()

        # ---- 代码
        head = title_bar("跳步加速：代码", "二")
        self.add(head)
        code = Code(code_string="""ll m = 1, f = 0;              // m=1 人时，幸存者编号 f=0
while (m < n) {
    ll step = (m - f) / (k - 1);
    if (step == 0) step = 1;      // 下一步绕圈：走 1 步普通递推
    if (m + step > n) step = n - m;
    m += step;
    f = (f + step * k) % m;       // 一次跳过 step 步
}
return f + 1;                     // 转成 1 开始的编号""",
                    language="cpp", formatter_style="github-dark",
                    background="window", add_line_numbers=False,
                    paragraph_config={"font": "Menlo", "font_size": 21})
        code.move_to(UP * 0.4)
        self.say("整理成代码非常清晰：m 从 1、f 从 0 出发，每轮算 step，处理两个边界，然后一次性跳过 step 步。",
                 FadeIn(code), sub="整理成代码：m=1, f=0 出发 → 算 step → 处理边界 → 一次跳 step 步。")
        self.say("其中 k 等于 1 时分母为 0，单独判一下，答案直接是 N。",
                 sub="注意 k = 1 时分母为 0，需特判：答案直接是 N。")
        self.play(FadeOut(code))

        # ---- 为什么快
        w1 = T("为什么快？", 32, color=C_HL).move_to(UP * 2.0)
        w2 = row(T("每次绕圈取模后，新的", 28), M("f < k", 40, color=C_HL), T("（非常小），于是下一跳", 28)).next_to(w1, DOWN, buff=0.4)
        w3 = M(r"\text{step} \approx \frac{m}{k-1}\quad\Rightarrow\quad m \to m\cdot\frac{k}{k-1}", 50)
        w3.next_to(w2, DOWN, buff=0.35)
        self.say("为什么这样就快了呢？每次绕圈取模之后，新的 f 都会落回开头，小于 k。",
                 FadeIn(w1), FadeIn(w2), sub="为什么快？每次绕圈取模后，新的 f < k（落回开头），")
        self.say("所以下一次能跳大约 m 除以 k 减 1 步，人数 m 直接乘上 k 减 1 分之 k，呈指数增长。",
                 Write(w3), sub="下一跳约 m/(k-1) 步，人数 m 直接乘以 k/(k-1)：指数增长！")
        cmp = VGroup(
            row(M(r"N=100,\ k=3:", 40), T("普通 99 步  →  跳步 14 次", 28)),
            row(M(r"N=10^{10},\ k=3:", 40), T("普通 100 亿步  →  跳步 80 次", 28, color=C_OK)),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).next_to(w3, DOWN, buff=0.5)
        self.say("实测一下：N 等于 100 时，只需跳 14 次；N 等于一百亿时，只需要跳 80 次。复杂度大约是 O k log N。",
                 FadeIn(cmp, lag_ratio=0.5),
                 sub="实测：N = 100 只需 14 次；N = 100 亿只需 80 次。约 O(k log N)。")
        self.clear_stage()


# ================================================================ 4. 退出顺序 - 逻辑下标
class S4Order(Base):
    def construct(self):
        head = title_bar("退出顺序：逻辑下标公式", "三")
        self.play(FadeIn(head))
        p1 = T("要输出完整的退出顺序，直接模拟：每次删除 O(N)，总共 O(N²)", 28).move_to(UP * 1.9)
        self.say("第三部分，我们要输出完整的退出顺序。直接模拟的话，每次从数组里删人要 O N，总共 O N 方。",
                 FadeIn(p1), sub="第三部分：输出完整的退出顺序。直接模拟每次删除 O(N)，总共 O(N²)。")
        self.say("我们先用一个公式算出每次该删谁，再用树状数组把删除和查找都降到 log N。",
                 sub="思路：先用公式算出每次删谁，再用树状数组把查找降到 O(log N)。")
        self.play(FadeOut(p1))

        # 排成一排的剩余人群
        n, k = 7, 3
        people = list(range(1, n + 1))
        W = 0.9

        def make_cells(ids):
            g = VGroup()
            for pid in ids:
                sq = Square(W, color=C_OLD, fill_opacity=0.15, stroke_width=3)
                g.add(VGroup(sq, M(str(pid), 38).move_to(sq)))
            g.arrange(RIGHT, buff=0.08)
            return g

        cells = make_cells(people).move_to(UP * 1.15)

        def make_idx(cg):
            return VGroup(*[M(str(j), 28, color=C_HL).next_to(c, DOWN, buff=0.12) for j, c in enumerate(cg)])

        idx_lab = make_idx(cells)
        cap_id = T("原编号", 22, color=GREY_B).next_to(cells, LEFT, buff=0.3)
        cap_ix = T("逻辑下标", 22, color=C_HL).next_to(idx_lab, LEFT, buff=0.3)
        self.say("把剩下的人按顺序排成一排，用逻辑下标表示他是剩余人群里的第几个，从 0 开始。",
                 FadeIn(cells), FadeIn(idx_lab), FadeIn(cap_id), FadeIn(cap_ix),
                 sub="把剩下的人排成一排；逻辑下标 = 他是剩余人群中的第几个（0 开始）。")

        formula = M(r"c \leftarrow (c + k - 1) \bmod R", 50, color=C_HL).move_to(DOWN * 0.72)
        expl = row(M("R", 34), T("：当前剩余人数    ", 23), M("c", 34), T("：上一次删除的逻辑下标（初始 0）", 23))
        expl.next_to(formula, DOWN, buff=0.25)
        self.say("公式是：c 等于 c 加 k 减 1，对剩余人数 R 取模。c 的初始值是 0。",
                 Write(formula), FadeIn(expl),
                 sub="公式：c ← (c + k - 1) mod R，R 是剩余人数，c 初始为 0。")
        self.play(Create(boxed(formula)), run_time=0.5)

        # 第一轮
        state = row(M("R=7", 38), M("c=0", 38), buff=0.6).move_to(UP * 2.15 + RIGHT * 3.5)
        self.play(FadeIn(state), run_time=0.4)
        ptr = Arrow(UP * 0.6, ORIGIN, color=C_HL, buff=0).scale(0.7)
        ptr.next_to(cells[0], UP, buff=0.05)
        self.say("一开始从下标 0 暑起，暑到第 k 个，就是下标 0 加 k 减 1 等于 2，对应 3 号。",
                 GrowArrow(ptr), sub="开始从下标 0 数起，数到第 k 个就是下标 0 + k - 1 = 2 → 3 号。")
        self.play(ptr.animate.next_to(cells[2], UP, buff=0.05),
                  cells[2][0].animate.set_color(C_OUT).set_fill(C_OUT, 0.4), run_time=0.6)

        # 删除并左移
        def remove_at(pos, extra_say, sub=None):
            nonlocal cells, idx_lab
            gone = cells[pos]
            rest = VGroup(*[c for j, c in enumerate(cells) if j != pos])
            target = rest.copy().arrange(RIGHT, buff=0.08).move_to(UP * 1.15)
            new_idx = make_idx(target)
            with self.voice(extra_say, sub=sub):
                self.play(FadeOut(gone, shift=UP * 0.5), run_time=0.5)
                self.play(Transform(rest, target), Transform(idx_lab, new_idx), run_time=0.9)
            cells = rest
            return

        self.play(Indicate(state[1], color=C_HL), run_time=0.3)
        remove_at(2, "删掉 3 号以后，后面的人都往前挪一格，原来他后面的 4 号，现在正好占据了下标 2。",
                  sub="删掉 3 号后，后面的人前移一格：4 号正好占据了下标 2。")
        self.play(ptr.animate.next_to(cells[2], UP, buff=0.05), Indicate(cells[2], color=C_HL), run_time=0.6)
        self.say("所以下一轮就从下标 c 本身开始暑，不需要加 1，暑 k 个人就到 c 加 k 减 1。",
                 sub="所以下一轮从下标 c 本身开始数，数 k 个人就到 c + k - 1。")
        self.say("人数变少了，超出范围就绕回开头，所以对剩余人数 R 取模。",
                 Indicate(formula, color=C_HL), sub="超出范围就绕回开头 → 对剩余人数 R 取模。")

        # 后续轮次
        alive = [p for p in people if p != 3]
        c = 2
        lines = {
            6: ("R 等于 6：2 加 2 等于 4，下标 4 是 6 号。", "R=6：c = (2+2) mod 6 = 4 → 6 号"),
            5: ("R 等于 5：4 加 2 等于 6，对 5 取模得 1，下标 1 是 2 号。", "R=5：c = (4+2) mod 5 = 1 → 2 号"),
            4: ("R 等于 4：1 加 2 等于 3，是 7 号。", "R=4：c = (1+2) mod 4 = 3 → 7 号"),
            3: ("R 等于 3：3 加 2 对 3 取模等于 2，是 5 号。", "R=3：c = (3+2) mod 3 = 2 → 5 号"),
            2: ("R 等于 2：2 加 2 对 2 取模等于 0，是 1 号。", "R=2：c = (2+2) mod 2 = 0 → 1 号"),
        }
        order = [3]
        order_g = row(T("顺序：", 26), M("3", 38, color=C_OUT)).move_to(DOWN * 2.10 + LEFT * 3)
        self.play(FadeIn(order_g), run_time=0.4)
        for Rn in range(6, 1, -1):
            c = (c + k - 1) % Rn
            s, sb = lines[Rn]
            new_state = row(M(f"R={Rn}", 38), M(f"c={c}", 38), buff=0.6).move_to(state)
            pid = alive[c]
            with self.voice(s, sub=sb):
                self.play(Transform(state, new_state), ptr.animate.next_to(cells[c], UP, buff=0.05),
                          cells[c][0].animate.set_color(C_OUT).set_fill(C_OUT, 0.4), run_time=0.7)
                tag = M(str(pid), 38, color=C_OUT).next_to(order_g, RIGHT, buff=0.3)
                self.play(TransformFromCopy(cells[c][1], tag), run_time=0.5)
                order_g.add(tag)
                gone = cells[c]
                rest = VGroup(*[x for j, x in enumerate(cells) if j != c])
                target = rest.copy().arrange(RIGHT, buff=0.08).move_to(UP * 1.15)
                self.play(FadeOut(gone, shift=UP * 0.4), Transform(rest, target),
                          Transform(idx_lab, make_idx(target)), run_time=0.6)
                cells = rest
            alive.pop(c)
        tag = M("4", 38, color=C_OK).next_to(order_g, RIGHT, buff=0.3)
        self.say("最后剩下 4 号。顺序是 3、6、2、7、5、1、4，和开头的演示一致。",
                 TransformFromCopy(cells[0][1], tag), cells[0][0].animate.set_color(C_OK),
                 sub="最后剩下 4 号：3 6 2 7 5 1 4，与开头演示一致。")
        self.clear_stage()

        # ---- 转化成前缀和
        head = title_bar("逻辑下标 → 原编号：前缀和", "三")
        self.add(head)
        self.say("问题是：c 只是剩余人群里的第几个，怎么快速知道他的原始编号？真的去删数组还是 O N。",
                 sub="问题：c 只是“剩余人群中的第几个”，怎样快速找到他的原编号？")
        a = [1, 1, 0, 1, 1, 0, 1]
        cells2 = VGroup()
        for j in range(7):
            sq = Square(0.9, color=C_OLD, fill_opacity=0.12, stroke_width=3)
            cells2.add(sq)
        cells2.arrange(RIGHT, buff=0.08).move_to(UP * 1.32 + RIGHT * 0.6)
        ids = VGroup(*[M(str(j + 1), 30, color=GREY_B).next_to(cells2[j], UP, buff=0.12) for j in range(7)])
        vals = VGroup(*[M(str(v), 40, color=(WHITE if v else C_OUT)).move_to(cells2[j]) for j, v in enumerate(a)])
        lab_id = T("原编号", 22, color=GREY_B).next_to(ids, LEFT, buff=0.3).set_x(cells2.get_left()[0] - 0.9)
        lab_a = T("在不在", 22).next_to(cells2, LEFT, buff=0.3)
        self.say("换个思路：不真的删人，而是保留原数组。每个位置放一个 1 表示人还在，退出就改成 0。",
                 FadeIn(cells2), FadeIn(ids), FadeIn(vals), FadeIn(lab_id), FadeIn(lab_a),
                 sub="换个思路：不删人。每个位置放 1 表示还在，退出就改成 0。")
        self.say("比如 3 号和 6 号已经退出，它们的位置就是 0。",
                 Indicate(vals[2], color=C_OUT), Indicate(vals[5], color=C_OUT),
                 sub="比如 3 号、6 号已退出，对应位置是 0。")
        pre = np.cumsum(a)
        pres = VGroup(*[M(str(v), 34, color=C_HL).next_to(cells2[j], DOWN, buff=0.18) for j, v in enumerate(pre)])
        lab_p = T("前缀和", 22, color=C_HL).next_to(pres, LEFT, buff=0.3).set_x(lab_a.get_x())
        self.say("再看前缀和：前缀和就是从 1 号到这里，还剩几个人。",
                 FadeIn(pres, lag_ratio=0.2), FadeIn(lab_p),
                 sub="前缀和 = 从 1 号到这里还剩几个人。")
        goal = row(T("找剩余人群中第", 28), M("X", 40), T("个人  ⟺  找前缀和等于", 28), M("X", 40),
                   T("的最小位置", 28)).move_to(DOWN * 0.85)
        self.say("那么，找剩余人群中的第 X 个人，就等价于：找前缀和等于 X 的最小位置。",
                 FadeIn(goal), sub="找剩余人群中第 X 个人 ⟺ 找前缀和 = X 的最小位置。")
        ex = row(T("例：第 2 个人 → 前缀和第一次等于 2 的位置是", 26), M("2", 38, color=C_OK),
                 T("；第 4 个人 → 位置", 26), M("5", 38, color=C_OK)).next_to(goal, DOWN, buff=0.32)
        self.say("比如第 2 个人，前缀和第一次等于 2 是在 2 号；第 4 个人，是在 5 号。",
                 FadeIn(ex), Indicate(pres[1], color=C_OK), Indicate(pres[4], color=C_OK),
                 sub="例：第 2 个人 → 位置 2；第 4 个人 → 位置 5。")
        self.say("为什么是最小位置？因为 6 号虽然前缀和也是 4，但它是 0，已经不在了。",
                 Indicate(pres[5], color=C_OUT),
                 sub="为什么取“最小”？6 号前缀和也是 4，但它是 0，已经不在了。")
        need = VGroup(
            T("需要一个数据结构，支持：", 26),
            T("① 单点修改：把某个位置的 1 改成 0", 25),
            T("② 查询：前缀和等于 X 的最小位置", 25),
            T("→ 树状数组，两种操作都是 O(log N)", 26, color=C_HL),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        self.play(FadeOut(goal, ex), run_time=0.4)
        need.move_to(DOWN * 1.12)
        self.say("所以我们需要一个数据结构，支持单点修改，以及查询前缀和等于 X 的最小位置。树状数组正好可以都在 log N 内完成。",
                 FadeIn(need, lag_ratio=0.3),
                 sub="需要：单点修改 + 查询前缀和 = X 的最小位置 → 树状数组，都是 O(log N)。")
        self.clear_stage()


# ================================================================ 5. 树状数组
class S5Fenwick(Base):
    def construct(self):
        head = title_bar("树状数组：结构", "三")
        self.play(FadeIn(head))
        N = 8
        a = [1, 0, 1, 1, 0, 1, 1, 1]
        lowbit = lambda x: x & (-x)
        tree = [0] * (N + 1)
        for i in range(1, N + 1):
            tree[i] = sum(a[i - lowbit(i):i])
        W = 0.94
        x0 = -6.62
        def cx(i):  # 第 i 个格子中心 x
            return x0 + (i - 0.5) * W
        ytop = 1.75
        cells = VGroup(*[Square(W - 0.08, color=C_OLD, fill_opacity=0.12, stroke_width=2.5).move_to([cx(i), ytop, 0])
                         for i in range(1, N + 1)])
        vals = VGroup(*[M(str(a[i - 1]), 34, color=(WHITE if a[i - 1] else C_OUT)).move_to(cells[i - 1])
                        for i in range(1, N + 1)])
        ids = VGroup(*[M(str(i), 25, color=GREY_B).next_to(cells[i - 1], UP, buff=0.08) for i in range(1, N + 1)])
        bins = VGroup(*[T(format(i, "04b"), 16, color=GREY_B).next_to(ids[i - 1], UP, buff=0.05)
                        for i in range(1, N + 1)])
        lab_a = M("a", 30).next_to(cells, LEFT, buff=0.14)
        self.say("先看树状数组的结构。这里用 8 个位置举例，a 是每个位置 0 或 1 的数组。",
                 FadeIn(cells), FadeIn(vals), FadeIn(ids), FadeIn(lab_a),
                 sub="树状数组的结构：以 8 个位置为例，a 是 0/1 数组。")

        RX = 1.22  # 右栏左边界（左栏第 8 格右缘为 +0.86）
        lb_def = M(r"\text{lowbit}(i) = i \,\&\, (-i)", 34).move_to([RX, 1.95, 0], aligned_edge=LEFT)
        lb_desc = T("= i 的二进制最低位的 1", 21, color=GREY_B).next_to(lb_def, DOWN, buff=0.12, aligned_edge=LEFT)
        self.say("定义 lowbit i，是 i 的二进制里最低位的那个 1 所代表的值。比如 6 是 1 1 0，lowbit 就是 2。",
                 FadeIn(bins), FadeIn(lb_def), FadeIn(lb_desc),
                 sub="lowbit(i) = i 的二进制最低位的 1。例：6 = 110₂，lowbit = 2。")
        tdef = VGroup(
            row(M(r"t[i] =", 32), T("以 i 结尾、长 lowbit(i)", 21), buff=0.12),
            row(T("即区间", 21, color=GREY_B), M(r"(i-\text{lowbit}(i),\,i]", 29, color=GREY_B), T("之和", 21, color=GREY_B), buff=0.10),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.10).next_to(lb_desc, DOWN, buff=0.32, aligned_edge=LEFT)
        self.say("树状数组的 t i，存的是从 i 往左、长度为 lowbit i 的这一段的和。",
                 FadeIn(tdef), sub="t[i] 存的是：以 i 结尾、长度为 lowbit(i) 的一段之和。")

        # 覆盖条（宽度充裕，文字不贴边）
        levels = {1: 0, 2: 1, 4: 2, 8: 3}
        bar_colors = [TEAL_C, GREEN_C, ORANGE, PURPLE_B]
        bars = {}
        bar_g = VGroup()
        for i in range(1, N + 1):
            lv = levels[lowbit(i)]
            y = 0.88 - lv * 0.56
            left = cx(i - lowbit(i) + 1) - W / 2 + 0.05
            right = cx(i) + W / 2 - 0.05
            rect = RoundedRectangle(corner_radius=0.08, width=right - left, height=0.44,
                                    color=bar_colors[lv], fill_opacity=0.25,
                                    stroke_width=2).move_to([(left + right) / 2, y, 0])
            lab = M(f"t[{i}]={tree[i]}", 20).move_to(rect)
            bars[i] = VGroup(rect, lab)
            bar_g.add(bars[i])
        self.say("lowbit 是 1 的位置，1、3、5、7，只管自己一个格子；",
                 *[FadeIn(bars[i]) for i in (1, 3, 5, 7)], sub="lowbit = 1：t[1]、t[3]、t[5]、t[7] 只管自己一格；")
        self.say("lowbit 是 2 的，2 和 6，管两个格子；",
                 *[FadeIn(bars[i]) for i in (2, 6)], sub="lowbit = 2：t[2]、t[6] 管两格；")
        self.say("t 4 管前 4 个，t 8 管全部 8 个。整体像一棵二叉树。",
                 *[FadeIn(bars[i]) for i in (4, 8)], sub="t[4] 管前 4 格，t[8] 管全部 8 格：像一棵二叉树。")

        # add 操作：虚线穿过 3、t[3]、t[4]、t[8]，并按读音逐个着重高亮
        upd = M(r"\text{add}(i):\ i \leftarrow i + \text{lowbit}(i)", 31).next_to(tdef, DOWN, buff=0.38, aligned_edge=LEFT)
        path = T("例：改 3 号 → 更新 t[3] → t[4] → t[8]", 21, color=C_HL).next_to(upd, DOWN, buff=0.16, aligned_edge=LEFT)
        self.say("单点修改时，让下标 i 不断加上 lowbit i，就能依次找到所有包含它的区间。",
                 FadeIn(upd), sub="单点修改：i += lowbit(i)，依次找到所有包含它的区间。")

        vline3 = DashedLine([cx(3), ytop + 0.45, 0], [cx(3), -1.15, 0],
                            color=C_HL, stroke_width=3.8, dash_length=0.11)
        with self.voice("比如修改 3 号，画一条虚线穿过它，会依次更新包含它的 t 3、t 4 和 t 8。",
                        sub="例：修改 3 号 → 虚线穿过的正是包含它的 t[3]、t[4]、t[8]。"):
            # 0.0s ~ 1.1s: 高亮 3 号元素
            self.play(FadeIn(path), cells[2].animate.set_stroke(C_HL, width=4).set_fill(C_HL, 0.35),
                      run_time=1.0)
            self.wait(0.6)
            # 1.6s ~ 3.0s: "画一条虚线穿过它"
            self.play(Create(vline3), run_time=1.35)
            self.wait(1.9)
            # ~4.85s: 念到 "t 3"
            self.play(bars[3][0].animate.set_stroke(C_HL, width=4.5).set_fill(C_HL, 0.50),
                      Indicate(bars[3][1], color=WHITE, scale_factor=1.22), run_time=0.70)
            # ~5.55s: 念到 "t 4"
            self.play(bars[4][0].animate.set_stroke(C_HL, width=4.5).set_fill(C_HL, 0.50),
                      Indicate(bars[4][1], color=WHITE, scale_factor=1.22), run_time=0.75)
            # ~6.30s: 念到 "t 8"
            self.play(bars[8][0].animate.set_stroke(C_HL, width=4.5).set_fill(C_HL, 0.50),
                      Indicate(bars[8][1], color=WHITE, scale_factor=1.22), run_time=0.75)
        self.clear_stage()

        # ================= 独立详解页：为什么 t[idx + 2^j] 恰好是紧邻的一段？
        head = title_bar("倍增原理：为什么查 t[idx + 2ʲ] 就够？", "三")
        self.add(head)

        intro_b = VGroup(
            T("倍增查找：从最高位到最低位，逐位决定要不要给 idx 加上 2ʲ", 25, color=C_HL),
            T("维护不变量：prefix(idx) < k（即第 k 个 1 一定在 idx 右边）", 23, color=GREY_B),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to(UP * 2.05)
        self.say("接下来看最核心的查询：用二进制倍增，找前缀和等于 k 的最小位置。",
                 FadeIn(intro_b[0]), sub="核心查询：用二进制倍增，从高位到低位逐位确定 idx。")
        self.say("我们维护 idx，始终保证 1 到 idx 的前缀和小于 k，也就是第 k 个 1 一定在 idx 的右边。",
                 FadeIn(intro_b[1]), sub="维护 idx：保证 prefix(idx) < k，即目标一定在 idx 右边。")

        # 4 位二进制位格演示
        bw = 1.05
        bit_boxes = VGroup(*[Square(0.76, color=BLUE_C, fill_opacity=0.15, stroke_width=2.5) for _ in range(4)])
        bit_boxes.arrange(RIGHT, buff=0.18).move_to([-3.25, 0.55, 0])
        bit_hdrs = VGroup(*[M(s, 26, color=GREY_B).next_to(bit_boxes[k_], UP, buff=0.10)
                            for k_, s in enumerate([r"2^3(8)", r"2^2(4)", r"2^1(2)", r"2^0(1)"])])
        bit_vals = VGroup(*[M("0", 36).move_to(bit_boxes[k_]) for k_ in range(4)])
        idx_tag = M(r"idx =", 34).next_to(bit_boxes, LEFT, buff=0.22)
        self.say("为什么每一步只需要查一次树状数组？我们拿 4 位二进制具体看一看。一开始 idx 是 0 0 0 0。",
                 FadeIn(idx_tag, bit_boxes, bit_hdrs, bit_vals),
                 sub="为什么每步只需查一次 t？用 4 位二进制具体举例：初始 idx = 0000₂。")

        # 举例 1: idx = 4 (0100), 当前尝试 2^1 = 2 (0010)
        v1 = M("1", 36, color=C_OK).move_to(bit_boxes[1])
        brace_hi = Brace(VGroup(bit_boxes[0], bit_boxes[1]), DOWN, buff=0.12, color=C_OK)
        txt_hi = T("高位：已定", 18, color=C_OK).next_to(brace_hi, DOWN, buff=0.06)
        brace_lo = Brace(VGroup(bit_boxes[2], bit_boxes[3]), DOWN, buff=0.12, color=C_HL)
        txt_lo = T("当前及低位：全 0", 18, color=C_HL).next_to(brace_lo, DOWN, buff=0.06)
        self.say("假设前面尝试 8 没跳，尝试 4 跳过去了，这时 idx 等于 4，二进制是 0 1 0 0。",
                 Transform(bit_vals[1], v1), bit_boxes[1].animate.set_stroke(C_OK, 3.5),
                 FadeIn(brace_hi, txt_hi),
                 sub="例：假设 8 没跳、4 跳了 → 此时 idx = 4 = (0100)₂。")
        self.say("注意：因为我们是从高位往低位走的，轮到尝试 2 的一次方时，这一位和更低的位都还没动过，一定全是 0！",
                 FadeIn(brace_lo, txt_lo),
                 Indicate(bit_vals[2], color=C_HL), Indicate(bit_vals[3], color=C_HL),
                 sub="关键：从高位往低位走，当前位和更低位都还没动过，必定全是 0！")

        # 右侧竖式加法 + 下方区间对照
        add_box = VGroup(
            M(r"idx = 4 = (0\,1\,0\,0)_2", 32),
            M(r"+\; 2^1 = 2 = (0\,0\,1\,0)_2", 32, color=C_HL),
            Line(LEFT * 1.7, RIGHT * 1.7, color=GREY_B, stroke_width=2),
            M(r"idx+2^1 = 6 = (0\,1\,1\,0)_2", 32, color=C_OK),
            M(r"\Rightarrow\ \text{lowbit}(6) = 2 = 2^1", 32, color=C_HL),
        ).arrange(DOWN, buff=0.12).move_to([3.35, 0.45, 0])
        self.say("现在把 idx 加上当前步长 2：0 1 0 0 加 0 0 1 0 等于 0 1 1 0，也就是 6。因为右边更低的位全是 0，相加后最低位的 1 必定就是刚加进来的这个 2！",
                 FadeIn(add_box[:4]),
                 sub="0100₂ + 0010₂ = 0110₂ (6)：因更低位全为 0，最低位的 1 必是刚加的 2！")
        self.say("也就是说，idx 加 2 的 j 次方，它的 lowbit 永远等于 2 的 j 次方本身！",
                 FadeIn(add_box[4]), Indicate(add_box[4], color=C_HL),
                 sub="所以 lowbit(idx + 2ʲ) 永远恰好等于 2ʲ 本身！")

        # 下方迷你 1..8 区间对照
        mw = 0.72
        mx0 = -5.6
        mcells = VGroup(*[Square(mw - 0.06, color=C_OLD, fill_opacity=0.12, stroke_width=2)
                          .move_to([mx0 + (i - 0.5) * mw, -1.45, 0]) for i in range(1, 9)])
        mids = VGroup(*[M(str(i), 22, color=GREY_B).move_to(mcells[i - 1]) for i in range(1, 9)])
        mline = DashedLine([mx0 + 4 * mw, -0.95, 0], [mx0 + 4 * mw, -2.35, 0], color=C_HL, stroke_width=3.5)
        mlab = M("idx=4", 24, color=C_HL).next_to(mline, UP, buff=0.05)
        seg6 = RoundedRectangle(corner_radius=0.07, width=2 * mw - 0.08, height=0.38,
                                color=GREEN_C, fill_opacity=0.45, stroke_width=3)
        seg6.move_to([(mcells[4].get_x() + mcells[5].get_x()) / 2, -2.08, 0])
        seg6_t = M("t[6]: (4,6]", 22).move_to(seg6)
        concl = VGroup(
            row(M(r"t[idx+2^j] =", 28, color=C_OK), T("区间", 21, color=C_OK),
                M(r"(idx,\,idx+2^j]", 28, color=C_OK), T("之和", 21, color=C_OK), buff=0.09),
            T("正好是 idx 右边紧挨着、长为 2ʲ 的那一段！", 21, color=C_HL),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.10).move_to([3.35, -1.65, 0])
        self.say("所以 t 6 管的区间是 6 往左 2 格，也就是 5 号和 6 号，正好就是从 idx 等于 4 往右紧挨着、长度为 2 的这一段！",
                 FadeIn(mcells, mids, mline, mlab), FadeIn(seg6, seg6_t), FadeIn(concl),
                 sub="于是 t[6] 管 (4, 6]（5、6 号）——正好是 idx=4 右边紧挨着、长 2 的一段！")

        # 再举 2^0 = 1 加深印象
        add_box2 = VGroup(
            M(r"idx = 4 = (0\,1\,0\,0)_2", 32),
            M(r"+\; 2^0 = 1 = (0\,0\,0\,1)_2", 32, color=C_HL),
            Line(LEFT * 1.7, RIGHT * 1.7, color=GREY_B, stroke_width=2),
            M(r"idx+2^0 = 5 = (0\,1\,0\,1)_2", 32, color=C_OK),
            M(r"\Rightarrow\ \text{lowbit}(5) = 1 = 2^0", 32, color=C_HL),
        ).arrange(DOWN, buff=0.12).move_to([3.35, 0.45, 0])
        seg5 = RoundedRectangle(corner_radius=0.07, width=mw - 0.08, height=0.38,
                                color=TEAL_C, fill_opacity=0.5, stroke_width=3)
        seg5.move_to([mcells[4].get_x(), -2.08, 0])
        seg5_t = M("t[5]", 20).move_to(seg5)
        self.say("再比如 6 没跳，idx 还是 4，下一步尝试 2 的 0 次方等于 1：0 1 0 0 加 0 0 0 1 等于 5，lowbit 是 1，t 5 就恰好是紧挨着 4 右边的第 5 格自己！",
                 Transform(add_box, add_box2), FadeOut(seg6, seg6_t), FadeIn(seg5, seg5_t),
                 sub="再如 idx=4 尝试 2⁰=1：4+1=5 (0101₂)，lowbit=1，t[5] 恰好是紧邻的第 5 格！")
        self.clear_stage()

        # ================= find_kth 逐步演示
        head = title_bar("树状数组：找前缀和 = k 的最小位置", "三")
        self.add(head)
        # 还原干净未高亮状态的树状数组覆盖条
        bars2 = {}
        bar_g2 = VGroup()
        for i in range(1, N + 1):
            lv = levels[lowbit(i)]
            y = 0.88 - lv * 0.56
            left = cx(i - lowbit(i) + 1) - W / 2 + 0.05
            right = cx(i) + W / 2 - 0.05
            rect = RoundedRectangle(corner_radius=0.08, width=right - left, height=0.44,
                                    color=bar_colors[lv], fill_opacity=0.25,
                                    stroke_width=2).move_to([(left + right) / 2, y, 0])
            lab = M(f"t[{i}]={tree[i]}", 20).move_to(rect)
            bars2[i] = VGroup(rect, lab)
            bar_g2.add(bars2[i])
        cells2 = VGroup(*[Square(W - 0.08, color=C_OLD, fill_opacity=0.12, stroke_width=2.5).move_to([cx(i), ytop, 0])
                          for i in range(1, N + 1)])
        vals2 = vals.copy(); ids2 = ids.copy(); bins2 = bins.copy(); lab2 = lab_a.copy()
        self.play(FadeIn(cells2, vals2, ids2, bins2, lab2, bar_g2), run_time=0.6)

        goal = VGroup(
            row(T("目标：找第", 22), M("k=4", 32, color=C_HL), T("个 1", 22), buff=0.10),
            T("（即前缀和 = 4 的最小位置，答案应为 6 号）", 19, color=GREY_B),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to([RX, 2.15, 0], aligned_edge=LEFT)
        self.say("明白了原理，我们完整演示一遍找第 k 等于 4 个 1，答案应该是 6 号。",
                 FadeIn(goal), *[Indicate(vals2[i - 1], color=C_OK) for i in (1, 3, 4, 6)],
                 sub="完整演示：找第 k = 4 个 1（1 在 1、3、4、6 号，答案应是 6 号）。")

        rule = VGroup(
            row(T("若", 21), M(r"k > t[idx+2^j]", 29), T("：整段不够，跳过去", 21), buff=0.08),
            M(r"idx \mathrel{+}= 2^j,\quad k \mathrel{-}= t[idx]", 29),
            T("否则：答案在段内，不跳", 21),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).next_to(goal, DOWN, buff=0.30, aligned_edge=LEFT)
        self.say("每一步规则很简单：如果还差的 k 大于眼前这一段的和，说明整段都不够，直接跳过去，同时 k 减去这一段的 1；否则就不跳。",
                 FadeIn(rule), sub="规则：若 k > t[idx+2ʲ]，整段不够，跳过去并扣减 k；否则不跳。")

        def bound_x(idx):
            return x0 + idx * W

        idx_line = DashedLine([bound_x(0), ytop + 0.55, 0], [bound_x(0), -1.15, 0], color=C_HL, stroke_width=4)
        state = row(M("idx=0", 34, color=C_HL), M("k=4", 34, color=C_HL), buff=0.55)
        state.next_to(rule, DOWN, buff=0.32, aligned_edge=LEFT)
        self.say("开始：idx 等于 0，还差 k 等于 4 个 1。", Create(idx_line), FadeIn(state),
                 sub="开始：idx = 0，k = 4。")

        steps = [
            # mask, t_idx, cond, new_idx, new_k, spoken, sub
            (8, 8, False, 0, 4, "先尝试最高位步长 8：t 8 等于 6，4 不大于 6，说明第 4 个 1 就在前 8 个里，不跳。",
             "尝试 2³=8：t[8]=6，4 > 6？否 → 不跳"),
            (4, 4, True, 4, 1, "接着尝试步长 4：t 4 等于 3，4 大于 3，前 4 个只有 3 个 1，不够！跳到 idx 等于 4，k 变成 4 减 3 等于 1。",
             "尝试 2²=4：t[4]=3，4 > 3？是 → idx=4，k=4-3=1"),
            (2, 6, False, 4, 1, "再尝试步长 2：看 t 6，它管 5 到 6 这一段，等于 1。k 等于 1 不大于 1，不跳。",
             "尝试 2¹=2：t[4+2]=t[6]=1（管 5~6），1 > 1？否 → 不跳"),
            (1, 5, True, 5, 1, "最后尝试步长 1：看 t 5，等于 0，1 大于 0，第 5 格没有 1，跳过去，idx 变成 5。",
             "尝试 2⁰=1：t[4+1]=t[5]=0，1 > 0？是 → idx=5，k=1-0=1"),
        ]
        idx = 0
        for s_i, (mask, t_idx, cond, nidx, nk, spoken, sb) in enumerate(steps):
            bar = bars2[t_idx]
            seg = SurroundingRectangle(VGroup(*cells2[idx:idx + mask]), color=(C_OUT if cond else C_OK),
                                       buff=0.04, stroke_width=4)
            with self.voice(spoken, sub=sb):
                self.play(bar[0].animate.set_fill(C_HL, 0.6), Create(seg), run_time=0.6)
                self.wait(0.5)
                anims = [bar[0].animate.set_fill(bar[0].get_color(), 0.25), FadeOut(seg)]
                if cond:
                    new_st = row(M(f"idx={nidx}", 34, color=C_HL), M(f"k={nk}", 34, color=C_HL), buff=0.55)
                    new_st.move_to(state, aligned_edge=LEFT)
                    anims += [idx_line.animate.set_x(bound_x(nidx)),
                              Transform(state, new_st)]
                self.play(*anims, run_time=0.8)
            idx = nidx

            # 在尝试完 8 之后，专门说明 N 不是 2^n 的处理方式
            if s_i == 0:
                np2_txt = VGroup(
                    T("若总长 N 不是 2ⁿ（如 N = 10）：", 20, color=C_HL),
                    T("① 起始步长取 ≤ N 的最大 2ⁿ（仍从 8 开始）", 19),
                    T("② 若 idx + 2ʲ > N（如 8+4=12 > 10），越界直接跳过", 19),
                ).arrange(DOWN, aligned_edge=LEFT, buff=0.09)
                np2_bg = SurroundingRectangle(np2_txt, color=BLUE_C, fill_color="#1d2330",
                                              fill_opacity=0.95, buff=0.14, corner_radius=0.08)
                np2_card = VGroup(np2_bg, np2_txt).move_to([-2.8, -1.85, 0])
                self.say("这里顺便说明一下：如果数组长度 N 不是 2 的幂，比如 N 等于 10，起始步长就取不超过 N 的最大 2 的幂，仍然从 8 开始；后续如果 idx 加步长超过了 N，比如 8 加 4 等于 12 大于 10，越界直接跳过不选就行。",
                         FadeIn(np2_card, shift=UP * 0.15),
                         sub="若 N ≠ 2ⁿ（如 N=10）：起点取 ≤N 的最大 2ⁿ；若 idx+2ʲ > N 越界则直接跳过。")
                self.play(FadeOut(np2_card), run_time=0.4)

        res = VGroup(
            T("结束：idx=5 是 prefix < 4 的最大位置", 21),
            row(T("→ 答案：", 23, color=C_OK), M("idx+1=6", 34, color=C_OK), buff=0.10),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).next_to(rule, DOWN, buff=0.30, aligned_edge=LEFT)
        self.say("四位都尝试完了。idx 等于 5，是前缀和小于 4 的最大位置。",
                 Transform(state, res), sub="四位尝试完毕：idx = 5 是前缀和 < 4 的最大位置。")
        self.say("那么下一个位置 6，前缀和就第一次达到 4，它就是前缀和等于 k 的最小位置。所以返回 idx 加 1。",
                 cells2[5].animate.set_fill(C_OK, 0.6), Flash(cells2[5], color=C_OK),
                 sub="于是 6 号的前缀和第一次达到 4 → 就是前缀和 = k 的最小位置，返回 idx + 1。")
        self.say("注意比较时用的是严格大于：相等时不跳，这样 idx 永远停在第 k 个 1 的左边，保证找到的是最小位置。",
                 Indicate(rule[0], color=C_HL),
                 sub="用严格大于：相等时不跳，idx 停在第 k 个 1 左边，保证得到最小位置。")
        self.say("一共只尝试了 log N 个二进制位，每次 O 1，所以查询是 O log N。",
                 sub="只尝试 log N 个二进制位，每位 O(1) → 查询 O(log N)。")
        self.clear_stage()

        # ---- 代码与总复杂度
        head = title_bar("退出顺序：完整算法", "三")
        self.add(head)
        code = Code(code_string="""def find_kth(k):            # 前缀和 = k 的最小位置
    idx, mask = 0, highest_pow2(n)
    while mask:
        t = idx + mask
        if t <= n and k > tree[t]:
            idx, k = t, k - tree[t]
        mask >>= 1
    return idx + 1

c = 0
for R in range(n, 0, -1):     # 剩余人数
    c = (c + k - 1) % R       # 逻辑下标
    pid = find_kth(c + 1)     # 第 c+1 个活人
    out.append(pid)
    add(pid, -1)              # 1 → 0""",
                    language="python", formatter_style="github-dark",
                    background="window", add_line_numbers=False,
                    paragraph_config={"font": "Menlo", "font_size": 19})
        code.move_to(UP * 0.48)
        self.say("把所有部分组合起来：每一轮先用公式算逻辑下标 c，再用 find kth 找到第 c 加 1 个活人，输出他，然后把他的位置改成 0。",
                 FadeIn(code), sub="组合：算逻辑下标 c → find_kth(c+1) 找原编号 → 输出 → 该位置改为 0。")
        cx_ = T("N 轮 × O(log N) = O(N log N)", 28, color=C_HL).next_to(code, DOWN, buff=0.20)
        self.say("一共 N 轮，每轮 log N，总复杂度 O N log N。",
                 FadeIn(cx_), sub="N 轮 × O(log N) = O(N log N)。")
        self.clear_stage()


# ================================================================ 6. 总结
class S6Summary(Base):
    def construct(self):
        head = title_bar("总结")
        self.play(FadeIn(head))
        cards = VGroup()
        data = [
            ("最后留下的人", r"f_m=(f_{m-1}+k)\bmod m", "k=2 闭式 2l+1；一般 k 重新编号递推", "O(1) / O(N)"),
            ("跳步加速", r"\text{step}=\left\lfloor\frac{m-f}{k-1}\right\rfloor", "距离每步缩小 k-1，不绕圈就一次跳完", "≈ O(k log N)"),
            ("退出顺序", r"c\leftarrow(c+k-1)\bmod R", "树状数组倍增：找第 c+1 个活人", "O(N log N)"),
        ]
        for name, tex, desc, cpx in data:
            box = RoundedRectangle(corner_radius=0.15, width=12.5, height=1.45, color=BLUE_D, stroke_width=2,
                                   fill_color=BLUE_E, fill_opacity=0.15)
            n_ = T(name, 28, color=C_HL, weight=BOLD)
            f_ = M(tex, 40)
            d_ = T(desc, 21, color=GREY_B)
            c_ = T(cpx, 25, color=C_OK)
            left = VGroup(n_, d_).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
            left.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.35)
            f_.move_to(box).shift(RIGHT * 1.30)
            c_.move_to(box).align_to(box, RIGHT).shift(LEFT * 0.35)
            cards.add(VGroup(box, left, f_, c_))
        cards.arrange(DOWN, buff=0.3).move_to(DOWN * 0.15)
        self.say("最后总结一下。求最后留下的人：k 等于 2 时有 2 l 加 1 的直接公式，一般情况重新编号得到递推式，O N。",
                 FadeIn(cards[0], shift=UP * 0.2),
                 sub="① 最后留下的人：k=2 闭式 2l+1；一般 k 用重新编号递推，O(N)。")
        self.say("N 很大、k 很小时：差距每步缩小 k 减 1，不绕圈就一次跳完，跳步次数只有对数级。",
                 FadeIn(cards[1], shift=UP * 0.2),
                 sub="② 跳步加速：差距每步缩小 k-1，不绕圈就一次跳完，对数级次数。")
        self.say("求退出顺序：用逻辑下标公式算出第几个人，再用树状数组倍增，找前缀和等于它的最小位置，O N log N。",
                 FadeIn(cards[2], shift=UP * 0.2),
                 sub="③ 退出顺序：逻辑下标公式 + 树状数组倍增查找，O(N log N)。")
        self.say("感谢观看！", sub="感谢观看！")
        self.clear_stage()
