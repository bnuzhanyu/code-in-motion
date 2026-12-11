// 场景二：N 很大、k 很小 —— 跳步加速 O(k log N)
// 题目：HDU 3089 — Josephus again
// 链接：https://acm.hdu.edu.cn/showproblem.php?pid=3089
// 数据范围：1 <= N <= 10^12, 1 <= k <= 1000（多组测试，EOF 结束）
//
// 核心思想：
//   当 f + t * k < m + t 时不触发取模，令 step = (m - f) / (k - 1)，
//   一次跳过 step 步，将递推次数降为约 O(k log N)。
// 时间复杂度：O(k log N)，空间复杂度：O(1)

#include <iostream>
using namespace std;

long long solve(long long n, long long k) {
    if (k == 1) return n;
    long long m = 1, f = 0;
    while (m < n) {
        long long step = (m - f) / (k - 1);
        if (step == 0) step = 1;           // 下一步绕圈：走 1 步普通递推
        if (m + step > n) step = n - m;    // 不能超过目标总人数 n
        m += step;
        f = (f + step * k) % m;            // 一次跳过 step 步
    }
    return f + 1;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(0);

    long long n, k;
    while (cin >> n >> k) {
        cout << solve(n, k) << '\n';
    }
    return 0;
}
