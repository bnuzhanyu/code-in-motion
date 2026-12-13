"""力扣 887 · 鸡蛋掉落 · 方法三 · 逆向思维
https://leetcode.cn/problems/super-egg-drop/

cover[e] 表示给定次数和 e 枚蛋，能保证确定临界层的最大楼高。
第一扔碎了，下方能覆盖上轮的 cover[e-1] 层。没碎，上方能覆盖上轮的
cover[e] 层。加上第一扔所在的那一层，就是新的覆盖范围。
从大到小更新 e，才能读到上轮的 cover[e-1]。T 是满足条件的最少次数。
"""


def reverse(k, n):
    """方法三。用 t 次机会覆盖的楼层数反推答案，时间 O(kT)，空间 O(k)。"""
    cover = [0] * (k + 1)
    t = 0
    while cover[k] < n:
        t += 1
        for e in range(k, 0, -1):
            cover[e] += 1 + cover[e-1]
    return t


class Solution:
    def superEggDrop(self, k: int, n: int) -> int:
        return reverse(k, n)
