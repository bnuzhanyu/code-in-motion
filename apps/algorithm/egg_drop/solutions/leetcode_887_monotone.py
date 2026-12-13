"""力扣 887 · 鸡蛋掉落 · 方法二 · 决策单调性
https://leetcode.cn/problems/super-egg-drop/

prev 和 cur 分别记录少一枚蛋和当前蛋数时，各种楼高的最少尝试次数。
固定蛋数，p 是第一个满足 prev[p-1] >= cur[h-p] 的起点。
楼高 h 增加时，左侧不变，右侧不会减小。先前不满足条件的位置仍不满足，
所以沿用上一格的 p 继续右移即可。换了蛋数才把 p 重置为 1。
"""


def best(prev, cur, h, p):
    """返回最少次数和起点。并列时选交界 p。"""
    # p 处由碎了的分支决定最坏次数，p-1 处由没碎的分支决定。
    at_p = 1 + prev[p - 1]
    if p > 1:
        at_left = 1 + cur[h - p + 1]
        if at_left < at_p:
            return at_left, p - 1
    return at_p, p


def monotone(k, n):
    """方法二。保留上一次的交界，时间 O(kn)，空间 O(n)。"""
    prev = list(range(n + 1))
    for e in range(2, k + 1):
        cur = [0] * (n + 1)
        p = 1
        for h in range(1, n + 1):
            while prev[p-1] < cur[h-p]:
                p += 1
            cur[h], x = best(prev, cur, h, p)
        prev = cur
    return prev[n]


class Solution:
    def superEggDrop(self, k: int, n: int) -> int:
        return monotone(k, n)
