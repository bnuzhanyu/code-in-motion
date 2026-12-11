// 场景三：求完整的退出顺序 —— 逻辑下标 + 树状数组倍增 O(N log N)
// 题目：洛谷 P1996 约瑟夫问题
// 链接：https://www.luogu.com.cn/problem/P1996
// 大数据同款：CSES 2163 Josephus Problem II (N <= 2e5, k <= 1e9)
//   链接：https://cses.fi/problemset/task/2163
//   注意：CSES 2163 的 k 表示“跳过 k 个人”（等价于报数到 k+1），
//         把下面 `c = (c + k - 1) % R` 改成 `c = (c + k) % R` 即可通过 CSES 2163。
//
// 时间复杂度：O(N log N)，空间复杂度：O(N)

#include <iostream>
#include <vector>
using namespace std;

int n;
long long k;
vector<int> tree;

void add(int i, int delta) {
    for (; i <= n; i += i & -i) {
        tree[i] += delta;
    }
}

// 树状数组倍增：返回前缀和 >= target 的最小位置（即第 target 个活人的原编号）
int find_kth(int target) {
    int idx = 0, mask = 1;
    while ((mask << 1) <= n) mask <<= 1;
    for (; mask; mask >>= 1) {
        int t = idx + mask;
        if (t <= n && target > tree[t]) {
            idx = t;
            target -= tree[t];
        }
    }
    return idx + 1;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(0);

    if (!(cin >> n >> k) || n == 0) return 0;
    tree.assign(n + 1, 0);
    for (int i = 1; i <= n; ++i) add(i, 1);

    long long c = 0;
    for (int R = n; R >= 1; --R) {
        c = (c + k - 1) % R;          // 逻辑下标（0-based）
        int pid = find_kth(c + 1);    // 第 c+1 个活人的原编号
        if (R < n) cout << ' ';
        cout << pid;
        add(pid, -1);                 // 标记退出：1 -> 0
    }
    cout << '\n';
    return 0;
}
