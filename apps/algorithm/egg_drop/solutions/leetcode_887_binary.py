"""力扣 887 · 鸡蛋掉落 · 方法一 · 二分找交界
https://leetcode.cn/problems/super-egg-drop/

prev[h] 表示少一枚蛋、还剩 h 层时最坏要扔几次，cur[h] 表示当前蛋数的答案。
从第 x 层扔，碎了还需 A = prev[x-1] 次，没碎还需 B = cur[h-x] 次。
随着 x 增大，A 不减，B 不增。二分找第一个 A >= B 的位置 p。
"""


def crossing_by_binary(prev, cur, h):
    lo, hi = 1, h
    while lo < hi:
        x = (lo + hi) // 2
        if prev[x - 1] >= cur[h - x]:
            hi = x
        else:
            lo = x + 1
    return lo


def binary(k, n):
    """时间 O(kn log n)，额外空间 O(n)。"""
    prev = list(range(n + 1))  # 一枚蛋时，只能从低到高逐层尝试。
    for e in range(2, k + 1):
        cur = [0] * (n + 1)
        for h in range(1, n + 1):
            p = crossing_by_binary(prev, cur, h)
            # 在 p 处较大的是 A，在 p-1 处较大的是 B。再加上第一扔。
            worst = prev[p - 1]
            if p > 1:
                worst = min(worst, cur[h - p + 1])
            cur[h] = 1 + worst
        prev = cur
        # n+1 种临界层至少要 ceil(log2(n+1)) 次才能区分，达到下界即可停止。
        if prev[n] == n.bit_length():
            break
    return prev[n]


class Solution:
    def superEggDrop(self, k: int, n: int) -> int:
        return binary(k, n)
