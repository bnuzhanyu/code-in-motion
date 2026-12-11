// 场景一：最后留下的是谁？—— 通用递推 O(N)
// 题目：洛谷 P8671 [蓝桥杯 2018 国 AC] 约瑟夫环
// 链接：https://www.luogu.com.cn/problem/P8671
//
// 递推公式（0-based）：
//   f_1 = 0
//   f_m = (f_{m-1} + k) % m
// 答案（1-based）：f_N + 1
// 时间复杂度：O(N)，空间复杂度：O(1)

#include <iostream>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(0);

    long long n, k;
    if (cin >> n >> k) {
        long long f = 0;
        for (long long m = 2; m <= n; ++m) {
            f = (f + k) % m;
        }
        cout << f + 1 << '\n';
    }
    return 0;
}
