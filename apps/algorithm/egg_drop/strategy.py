"""片尾思考题。用每个状态的最优起点，还原每一次该从哪一层扔。"""

if __package__:
    from .solutions import best
else:
    from solutions import best


def decision_table(k, n):
    """返回最少次数和一张相对起点表。多存 O(kn) 个数，每次决策只用 O(1)。"""
    pick = [[0] * (n + 1) for _ in range(k + 1)]
    pick[1][1:] = [1] * n
    prev = list(range(n + 1))
    for e in range(2, k + 1):
        cur = [0] * (n + 1)
        p = 1
        for h in range(1, n + 1):
            while prev[p-1] < cur[h-p]:
                p += 1
            cur[h], x = best(prev, cur, h, p)
            pick[e][h] = x
        prev = cur
    return prev[n], pick


def play(k, n, breaks):
    """传入函数 breaks(实际楼层)，按策略逐步尝试并返回最高安全层。"""
    _, pick = decision_table(k, n)
    base, e, h = 0, k, n
    while h:
        x = pick[e][h]
        floor = base + x
        if breaks(floor):
            e, h = e - 1, x - 1
        else:
            base, h = floor, h - x
    return base
