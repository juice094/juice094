---
title: "牛客知识点-Java"
date: 2026-08-24
tags:
  - 复习
  - 速查
  - java
  - 速查
---

# 牛客知识点模块化复习笔记（Java 面试教学版）

> **记忆策略**：将 34 个高频考点拆解为 **6 大模块**（线性结构 → 树形图结构 → 算法范式 → 搜索枚举 → 排序位运算 → 数学博弈）。每个知识点遵循 **“一句话核心 → 伪代码骨架 → 代码用例 → 复杂度源码”** 四步法，便于形成肌肉记忆。  
> 全部代码使用 **Java 8+** 语法，集合优先选用 `ArrayList`、`HashMap`、`ArrayDeque` 等标准库。

---

## 模块一：线性结构与基础工具（9个）
> 包含：数组、字符串、链表、栈、队列、哈希、双指针、前缀和、单调栈

### 1. 数组
- **核心**：连续内存存储，随机访问 O(1)，增删中间 O(n)。
- **伪代码**：遍历 `for (int i=0; i<n; i++)`；双指针夹逼。
- **用例（最大子数组和 - Kadane）**：
```java
public int maxSubArray(int[] nums) {
    int cur = nums[0], maxSum = nums[0];
    for (int i = 1; i < nums.length; i++) {
        cur = Math.max(nums[i], cur + nums[i]);   // 要么重新开始，要么累加
        maxSum = Math.max(maxSum, cur);
    }
    return maxSum;
}
```
- **复杂度**：O(n) 时间，O(1) 空间。

### 2. 字符串
- **核心**：不可变（`String`），常用 `StringBuilder` 可变操作，结合哈希表、滑动窗口。
- **伪代码**：遍历 `for (char c : s.toCharArray())`；子串 `s.substring(i, j)`；反转 `new StringBuilder(s).reverse().toString()`。
- **用例（字符异位词分组）**：
```java
public List<List<String>> groupAnagrams(String[] strs) {
    Map<String, List<String>> map = new HashMap<>();
    for (String s : strs) {
        char[] arr = s.toCharArray();
        Arrays.sort(arr);
        String key = new String(arr);
        map.computeIfAbsent(key, k -> new ArrayList<>()).add(s);
    }
    return new ArrayList<>(map.values());
}
```
- **复杂度**：O(n * k log k)（n为个数，k为最长长度）。

### 3. 链表
- **核心**：节点 `val + next`，增删快（O(1) 已知位置），查找慢 O(n)。
- **伪代码**：遍历 `while (head != null)`；快慢指针判环/找中点。
- **用例（反转链表 - 迭代）**：
```java
public ListNode reverseList(ListNode head) {
    ListNode prev = null, cur = head;
    while (cur != null) {
        ListNode nxt = cur.next;
        cur.next = prev;
        prev = cur;
        cur = nxt;
    }
    return prev;
}
```
- **复杂度**：O(n) 时间，O(1) 空间。

### 4. 栈
- **核心**：后进先出（LIFO），Java 用 `Deque` 接口（`ArrayDeque` 或 `LinkedList`）实现。
- **伪代码**：`push(e)`、`pop()`、`peek()`、`isEmpty()`。
- **用例（有效括号）**：
```java
public boolean isValid(String s) {
    Deque<Character> stack = new ArrayDeque<>();
    Map<Character, Character> map = Map.of(')', '(', '}', '{', ']', '[');
    for (char ch : s.toCharArray()) {
        if (map.containsKey(ch)) {
            if (stack.isEmpty() || stack.pop() != map.get(ch)) return false;
        } else {
            stack.push(ch);
        }
    }
    return stack.isEmpty();
}
```
- **复杂度**：O(n) 时间，O(n) 空间。

### 5. 队列
- **核心**：先进先出（FIFO），Java 使用 `Queue` 接口（`ArrayDeque` 或 `LinkedList`）。
- **伪代码**：`offer(e)`、`poll()`、`peek()`。
- **用例（用队列实现BFS层次遍历 - 见BFS节）**。
- **复杂度**：入队出队 O(1)。

### 6. 哈希表
- **核心**：键值映射，查插删 O(1) 平均，Java 中 `HashMap`、`HashSet`。
- **伪代码**：`put(key, val)`、`get(key)`、`remove(key)`。
- **用例（两数之和）**：
```java
public int[] twoSum(int[] nums, int target) {
    Map<Integer, Integer> map = new HashMap<>();
    for (int i = 0; i < nums.length; i++) {
        int complement = target - nums[i];
        if (map.containsKey(complement)) {
            return new int[]{map.get(complement), i};
        }
        map.put(nums[i], i);
    }
    return new int[0];
}
```
- **复杂度**：O(n) 时间，O(n) 空间。

### 7. 双指针
- **核心**：同向（滑动窗口）或相向（对撞指针），将 O(n²) 降为 O(n)。
- **伪代码**：`int left=0, right=n-1; while (left < right) { ... }`。
- **用例（反转数组/回文判断）**：
```java
public boolean isPalindrome(String s) {
    int l = 0, r = s.length() - 1;
    while (l < r) {
        if (s.charAt(l) != s.charAt(r)) return false;
        l++; r--;
    }
    return true;
}
```
- **复杂度**：O(n) 时间，O(1) 空间。

### 8. 前缀和
- **核心**：`pre[i] = pre[i-1] + arr[i]`，快速求子数组和 `[l, r] = pre[r] - pre[l-1]`。
- **伪代码**：构建 `pre` 数组；配合哈希表优化。
- **用例（和为K的子数组个数）**：
```java
public int subarraySum(int[] nums, int k) {
    Map<Integer, Integer> map = new HashMap<>();
    map.put(0, 1);
    int curSum = 0, count = 0;
    for (int num : nums) {
        curSum += num;
        count += map.getOrDefault(curSum - k, 0);
        map.put(curSum, map.getOrDefault(curSum, 0) + 1);
    }
    return count;
}
```
- **复杂度**：O(n) 时间，O(n) 空间。

### 9. 单调栈
- **核心**：维护栈内元素单调递增/递减，用于找“下一个更大/更小元素”。
- **伪代码**：`while (!stack.isEmpty() && nums[stack.peek()] < nums[i]) { stack.pop(); }`。
- **用例（每日温度 - 下一个更高温度天数）**：
```java
public int[] dailyTemperatures(int[] T) {
    int[] res = new int[T.length];
    Deque<Integer> stack = new ArrayDeque<>();
    for (int i = 0; i < T.length; i++) {
        while (!stack.isEmpty() && T[stack.peek()] < T[i]) {
            int idx = stack.pop();
            res[idx] = i - idx;
        }
        stack.push(i);
    }
    return res;
}
```
- **复杂度**：O(n) 时间（每个元素入出栈一次），O(n) 空间。

---

## 模块二：树形与图结构（6个）
> 包含：树、图、堆、字典树、并查集、线段树

### 10. 树
- **核心**：递归定义（根+子树），遍历分前/中/后序（DFS）和层序（BFS）。
- **伪代码**：`void dfs(TreeNode node) { if (node == null) return; dfs(node.left); dfs(node.right); }`。
- **用例（二叉树最大深度）**：
```java
public int maxDepth(TreeNode root) {
    if (root == null) return 0;
    return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
}
```
- **复杂度**：O(n) 时间，O(h) 栈空间（h为高度）。

### 11. 图
- **核心**：邻接表/邻接矩阵存储，核心算法为BFS、DFS、拓扑排序、最短路径（Dijkstra）。
- **伪代码（拓扑排序 - Kahn）**：计算入度，入队0入度节点，弹出并减少邻居入度。
- **用例（课程表 - 判环）**：
```java
public boolean canFinish(int numCourses, int[][] prerequisites) {
    List<List<Integer>> graph = new ArrayList<>();
    int[] indeg = new int[numCourses];
    for (int i = 0; i < numCourses; i++) graph.add(new ArrayList<>());
    for (int[] edge : prerequisites) {
        int u = edge[0], v = edge[1];
        graph.get(v).add(u);
        indeg[u]++;
    }
    Queue<Integer> q = new ArrayDeque<>();
    for (int i = 0; i < numCourses; i++) if (indeg[i] == 0) q.offer(i);
    int cnt = 0;
    while (!q.isEmpty()) {
        int cur = q.poll();
        cnt++;
        for (int nxt : graph.get(cur)) {
            if (--indeg[nxt] == 0) q.offer(nxt);
        }
    }
    return cnt == numCourses;
}
```
- **复杂度**：O(V+E) 时间，O(V+E) 空间。

### 12. 堆（优先队列）
- **核心**：完全二叉树，根为极值（最大/最小），Java 用 `PriorityQueue`，插入/弹出 O(log n)，取极值 O(1)。
- **伪代码**：`offer(e)`、`poll()`、`peek()`。
- **用例（前K个高频元素）**：
```java
public int[] topKFrequent(int[] nums, int k) {
    Map<Integer, Integer> freq = new HashMap<>();
    for (int n : nums) freq.put(n, freq.getOrDefault(n, 0) + 1);
    // 小顶堆，按频率升序
    PriorityQueue<Integer> heap = new PriorityQueue<>((a, b) -> freq.get(a) - freq.get(b));
    for (int key : freq.keySet()) {
        heap.offer(key);
        if (heap.size() > k) heap.poll();
    }
    int[] res = new int[k];
    for (int i = 0; i < k; i++) res[i] = heap.poll();
    return res;
}
```
- **复杂度**：O(n log k) 时间，O(n) 空间。

### 13. 字典树（Trie）
- **核心**：多叉树用于高效前缀匹配，节点含 `children` 数组（或Map）和 `isEnd` 标志。
- **伪代码**：`insert(word): node=root; for ch: idx=ch-'a'; if child null create; node=child; node.isEnd=true`。
- **用例（实现前缀树）**：
```java
class Trie {
    private Trie[] children;
    private boolean isEnd;
    public Trie() { children = new Trie[26]; }
    public void insert(String word) {
        Trie node = this;
        for (char c : word.toCharArray()) {
            int idx = c - 'a';
            if (node.children[idx] == null) node.children[idx] = new Trie();
            node = node.children[idx];
        }
        node.isEnd = true;
    }
    public boolean search(String word) {
        Trie node = this;
        for (char c : word.toCharArray()) {
            int idx = c - 'a';
            if (node.children[idx] == null) return false;
            node = node.children[idx];
        }
        return node.isEnd;
    }
}
```
- **复杂度**：插入/搜索 O(L)（L为单词长度）。

### 14. 并查集（Union-Find）
- **核心**：解决连通性、集合合并，含“路径压缩”与“按秩合并”优化。
- **伪代码**：`find(x): return x if parent[x]==x else find(parent[x])`；`union(a,b): parent[find(a)] = find(b)`。
- **用例（岛屿数量 - 也可用DFS）**：
```java
class DSU {
    int[] parent;
    public DSU(int n) {
        parent = new int[n];
        for (int i = 0; i < n; i++) parent[i] = i;
    }
    public int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]]; // 路径压缩
            x = parent[x];
        }
        return x;
    }
    public void union(int a, int b) {
        int pa = find(a), pb = find(b);
        if (pa != pb) parent[pa] = pb;
    }
}
```
- **复杂度**：近乎 O(1)（阿克曼函数反函数）。

### 15. 线段树（Segment Tree）
- **核心**：用于区间查询（和/最大/最小）与单点/区间更新，递归建树。
- **伪代码**：`build(node, l, r)`、`query(node, l, r, ql, qr)`、`update(node, l, r, idx, val)`。
- **用例（区域和检索 - 数组可修改）**：
```java
class SegTree {
    private int[] tree;
    private int n;
    public SegTree(int[] nums) {
        n = nums.length;
        tree = new int[4 * n];
        build(nums, 1, 0, n-1);
    }
    private void build(int[] nums, int node, int l, int r) {
        if (l == r) { tree[node] = nums[l]; return; }
        int mid = (l + r) / 2;
        build(nums, node*2, l, mid);
        build(nums, node*2+1, mid+1, r);
        tree[node] = tree[node*2] + tree[node*2+1];
    }
    public int query(int ql, int qr) { return query(1, 0, n-1, ql, qr); }
    private int query(int node, int l, int r, int ql, int qr) {
        if (ql <= l && r <= qr) return tree[node];
        int mid = (l + r) / 2;
        int res = 0;
        if (ql <= mid) res += query(node*2, l, mid, ql, qr);
        if (qr > mid) res += query(node*2+1, mid+1, r, ql, qr);
        return res;
    }
}
```
- **复杂度**：建树 O(n)，查询/更新 O(log n)。

---

## 模块三：算法范式（5个）
> 包含：递归、分治、贪心、动态规划、记忆化搜索

### 16. 递归
- **核心**：函数调用自身，必须有终止条件（Base Case），将大问题拆为同质子问题。
- **伪代码**：`if (base) return base_val; return recurse(subproblem);`。
- **用例（斐波那契数列）**：
```java
public int fib(int n) {
    if (n <= 1) return n;
    return fib(n-1) + fib(n-2);
}
```
- **复杂度**：O(2^n) 裸递归（引出记忆化），O(n) 栈空间。

### 17. 分治
- **核心**：分解 → 解决子问题 → 合并结果。经典：归并排序、快排。
- **伪代码**：`mid = (l+r)/2; left = solve(l, mid); right = solve(mid+1, r); return merge(left, right);`。
- **用例（归并排序）**：
```java
public int[] mergeSort(int[] arr, int l, int r) {
    if (l >= r) return new int[]{arr[l]};
    int mid = (l + r) / 2;
    int[] left = mergeSort(arr, l, mid);
    int[] right = mergeSort(arr, mid+1, r);
    return merge(left, right);
}
private int[] merge(int[] a, int[] b) {
    int i=0, j=0, k=0;
    int[] res = new int[a.length + b.length];
    while (i < a.length && j < b.length) {
        if (a[i] <= b[j]) res[k++] = a[i++];
        else res[k++] = b[j++];
    }
    while (i < a.length) res[k++] = a[i++];
    while (j < b.length) res[k++] = b[j++];
    return res;
}
```
- **复杂度**：O(n log n) 时间，O(n) 辅助空间。

### 18. 贪心
- **核心**：每一步选择当前最优（局部最优），期望达到全局最优。需证明无后效性。
- **伪代码**：`sort by criterion; for each item: if feasible: select`。
- **用例（分发饼干 - 满足最多孩子）**：
```java
public int findContentChildren(int[] g, int[] s) {
    Arrays.sort(g); Arrays.sort(s);
    int i = 0, j = 0;
    while (i < g.length && j < s.length) {
        if (s[j] >= g[i]) i++; // 饼干满足胃口
        j++;
    }
    return i;
}
```
- **复杂度**：O(n log n + m log m) 时间（排序）。

### 19. 动态规划（DP）
- **核心**：重叠子问题 + 最优子结构。五步法：状态定义 → 转移方程 → 初始化 → 遍历顺序 → 返回结果。
- **伪代码**：`dp[0..n]初始化; for (i=1; i<=n; i++) dp[i] = f(dp[i-1]);`。
- **用例（0-1背包）**：
```java
public int knapsack(int[] weights, int[] values, int capacity) {
    int n = weights.length;
    int[][] dp = new int[n+1][capacity+1];
    for (int i = 1; i <= n; i++) {
        for (int w = 1; w <= capacity; w++) {
            if (weights[i-1] <= w) {
                dp[i][w] = Math.max(dp[i-1][w], dp[i-1][w-weights[i-1]] + values[i-1]);
            } else {
                dp[i][w] = dp[i-1][w];
            }
        }
    }
    return dp[n][capacity];
}
```
- **复杂度**：O(n * capacity) 时间，O(n * capacity) 空间（可优化为一维）。

### 20. 记忆化搜索
- **核心**：带缓存的DFS（自顶向下DP），用备忘录避免重复递归计算。
- **伪代码**：`if (cache[state] != -1) return cache[state]; cache[state] = dfs(substate);`。
- **用例（斐波那契优化）**：
```java
public int fib(int n) {
    int[] memo = new int[n+1];
    Arrays.fill(memo, -1);
    return dfs(n, memo);
}
private int dfs(int n, int[] memo) {
    if (n <= 1) return n;
    if (memo[n] != -1) return memo[n];
    memo[n] = dfs(n-1, memo) + dfs(n-2, memo);
    return memo[n];
}
```
- **复杂度**：O(n) 时间，O(n) 缓存空间。

---

## 模块四：搜索、枚举与模拟（5个）
> 包含：DFS、BFS、二分查找、模拟、穷举

### 21. DFS（深度优先搜索）
- **核心**：沿着一条路走到底，回溯时恢复状态（栈/递归），用于排列/组合/路径。
- **伪代码**：`dfs(step): if 终止: 记录; return; for 选择: 标记; dfs(step+1); 撤销`。
- **用例（全排列）**：
```java
public List<List<Integer>> permute(int[] nums) {
    List<List<Integer>> res = new ArrayList<>();
    boolean[] used = new boolean[nums.length];
    dfs(nums, new ArrayList<>(), used, res);
    return res;
}
private void dfs(int[] nums, List<Integer> path, boolean[] used, List<List<Integer>> res) {
    if (path.size() == nums.length) {
        res.add(new ArrayList<>(path));
        return;
    }
    for (int i = 0; i < nums.length; i++) {
        if (used[i]) continue;
        used[i] = true;
        path.add(nums[i]);
        dfs(nums, path, used, res);
        path.remove(path.size()-1);
        used[i] = false;
    }
}
```
- **复杂度**：O(n * n!) 时间（排列数）。

### 22. BFS（广度优先搜索）
- **核心**：逐层扩展（队列），用于无权图最短路径、拓扑层数。
- **伪代码**：`q.offer(start); while (!q.isEmpty()) { cur = q.poll(); for neighbor: if !visited: visited=true; q.offer(neighbor); }`。
- **用例（二叉树层序遍历）**：
```java
public List<List<Integer>> levelOrder(TreeNode root) {
    List<List<Integer>> res = new ArrayList<>();
    if (root == null) return res;
    Queue<TreeNode> q = new ArrayDeque<>();
    q.offer(root);
    while (!q.isEmpty()) {
        int size = q.size();
        List<Integer> level = new ArrayList<>();
        for (int i = 0; i < size; i++) {
            TreeNode node = q.poll();
            level.add(node.val);
            if (node.left != null) q.offer(node.left);
            if (node.right != null) q.offer(node.right);
        }
        res.add(level);
    }
    return res;
}
```
- **复杂度**：O(n) 时间，O(n) 空间。

### 23. 二分查找
- **核心**：在有序空间内，通过中间值不断折半缩小范围，查找/边界问题。
- **伪代码**：`l=0, r=n-1; while (l<=r) { mid=(l+r)/2; if (target==mid) return; else if (target<mid) r=mid-1; else l=mid+1; }`。
- **用例（搜索插入位置）**：
```java
public int searchInsert(int[] nums, int target) {
    int l = 0, r = nums.length - 1;
    while (l <= r) {
        int mid = l + (r - l) / 2;
        if (nums[mid] == target) return mid;
        else if (nums[mid] < target) l = mid + 1;
        else r = mid - 1;
    }
    return l; // 返回第一个大于target的位置
}
```
- **复杂度**：O(log n) 时间，O(1) 空间。

### 24. 模拟
- **核心**：完全按照题目描述的规则，用代码逐步复现过程，考验代码实现能力。
- **伪代码**：`while (条件) { 执行步骤1; 更新状态; }`。
- **用例（螺旋矩阵）**：
```java
public List<Integer> spiralOrder(int[][] matrix) {
    List<Integer> res = new ArrayList<>();
    int top = 0, bottom = matrix.length-1, left = 0, right = matrix[0].length-1;
    while (top <= bottom && left <= right) {
        for (int i = left; i <= right; i++) res.add(matrix[top][i]);
        top++;
        for (int i = top; i <= bottom; i++) res.add(matrix[i][right]);
        right--;
        if (top <= bottom) {
            for (int i = right; i >= left; i--) res.add(matrix[bottom][i]);
            bottom--;
        }
        if (left <= right) {
            for (int i = bottom; i >= top; i--) res.add(matrix[i][left]);
            left++;
        }
    }
    return res;
}
```
- **复杂度**：O(m*n) 时间。

### 25. 穷举
- **核心**：暴力枚举所有可能性（通常结合回溯或多重循环），适用于小数据范围。
- **伪代码**：`for (a : range) for (b : range) if (check()) record;`。
- **用例（三数之和 - 这里用双重循环+哈希降维，但本质穷举思想）**：略（常用双指针优化）。
- **复杂度**：视题目而定，通常 O(n^k)。

---

## 模块五：排序与位运算（2个）
> 包含：排序、位运算

### 26. 排序
- **核心**：比较排序（快排/归并/堆排 O(n log n)）及非比较排序（计数/桶 O(n+k)）。
- **伪代码（快速排序 - 分区思想）**：`partition(l,r): pivot=arr[r]; i=l-1; for j=l to r-1 if arr[j]<=pivot: i++, swap; swap(i+1,r);`。
- **用例（Java内置 + 自定义Comparator）**：
```java
List<int[]> list = new ArrayList<>();
list.sort((a, b) -> a[0] - b[0]);  // 按第一个元素升序
```
- **复杂度**：快排平均 O(n log n)，最差 O(n²)（优化随机pivot可避免）。

### 27. 位运算
- **核心**：`&`、`|`、`^`、`~`、`<<`、`>>`。利用异或性质（自反性）、判奇偶、交换、状态压缩。
- **伪代码**：`n & (n-1)` 清零最低位1；`n & -n` 取最低位1。
- **用例（只出现一次的数字）**：
```java
public int singleNumber(int[] nums) {
    int res = 0;
    for (int num : nums) res ^= num; // 异或满足交换律，成对出现消为0
    return res;
}
```
- **复杂度**：O(n) 时间，O(1) 空间。

---

## 模块六：数学专项（7个）
> 包含：基础数学、快速幂、数论、组合数学、概率论、博弈、计算几何

### 28. 基础数学
- **核心**：GCD、LCM、素数筛（埃氏/欧拉）、质因数分解。
- **伪代码（欧几里得 - 辗转相除）**：`gcd(a,b) = gcd(b, a%b)`。
- **用例（最大公约数）**：
```java
public int gcd(int a, int b) {
    while (b != 0) {
        int temp = a % b;
        a = b;
        b = temp;
    }
    return a;
}
```
- **复杂度**：O(log min(a,b))。

### 29. 快速幂
- **核心**：二分指数，`base *= base`，`exp >>= 1`，将 O(n) 降为 O(log n)。
- **伪代码**：`while (e > 0) { if (e & 1) res *= b; b *= b; e >>= 1; }`。
- **用例（Pow(x, n) 取模）**：
```java
public double myPow(double x, int n) {
    long N = n;
    if (N < 0) { x = 1 / x; N = -N; }
    double res = 1.0;
    while (N > 0) {
        if ((N & 1) == 1) res *= x;
        x *= x;
        N >>= 1;
    }
    return res;
}
```
- **复杂度**：O(log n) 时间，O(1) 空间。

### 30. 数论
- **核心**：模运算性质、逆元（费马小定理：`a^(p-2) mod p`）、同余。
- **伪代码**：`long inv = pow(a, mod-2, mod);`（mod为素数）。
- **用例（组合数取模 - 预处理阶乘）**：
```java
static final int MOD = 1_000_000_007;
public long[] precomputeFactorials(int n) {
    long[] fact = new long[n+1];
    long[] invFact = new long[n+1];
    fact[0] = 1;
    for (int i = 1; i <= n; i++) fact[i] = fact[i-1] * i % MOD;
    invFact[n] = pow(fact[n], MOD-2); // 费马小定理求逆
    for (int i = n; i >= 1; i--) invFact[i-1] = invFact[i] * i % MOD;
    return new long[][]{fact, invFact};
}
private long pow(long a, long e) { /* 快速幂实现 */ }
```
- **复杂度**：O(n) 预处理，O(1) 查询。

### 31. 组合数学
- **核心**：排列 `P(n,k)`、组合 `C(n,k)`，递推 `C(n,k)=C(n-1,k)+C(n-1,k-1)`（杨辉三角）。
- **伪代码**：`C[n][k] = C[n-1][k-1] + C[n-1][k]`。
- **用例（杨辉三角生成）**：
```java
public List<List<Integer>> generate(int numRows) {
    List<List<Integer>> res = new ArrayList<>();
    for (int i = 0; i < numRows; i++) {
        List<Integer> row = new ArrayList<>();
        row.add(1);
        for (int j = 1; j < i; j++) {
            row.add(res.get(i-1).get(j-1) + res.get(i-1).get(j));
        }
        if (i > 0) row.add(1);
        res.add(row);
    }
    return res;
}
```
- **复杂度**：O(numRows²)。

### 32. 概率论
- **核心**：期望线性性（`E[X+Y]=E[X]+E[Y]`）、条件概率、水塘抽样（等概率选取）。
- **伪代码（水塘抽样 - 从流中随机选k个）**：`for i in [0, k) res[i]=stream[i]; for i>=k: j=random(0,i); if j<k: res[j]=stream[i]`。
- **用例（洗牌算法 - Fisher-Yates）**：
```java
public void shuffle(int[] nums) {
    Random rand = new Random();
    for (int i = nums.length - 1; i > 0; i--) {
        int j = rand.nextInt(i + 1);
        int temp = nums[i];
        nums[i] = nums[j];
        nums[j] = temp;
    }
}
```
- **复杂度**：O(n) 时间。

### 33. 博弈
- **核心**：Nim游戏（石子异或和为0则先手必败），SG函数通用解法。
- **伪代码**：`int xorSum = 0; for (int p : piles) xorSum ^= p; return xorSum != 0;`。
- **用例（Nim游戏 - 能否赢）**：
```java
// 巴什博弈：一堆石子，每次取1~3个
public boolean canWinNim(int n) { return n % 4 != 0; }
// 通用Nim：多堆石子
public boolean nimGame(int[] piles) {
    int xor = 0;
    for (int p : piles) xor ^= p;
    return xor != 0;
}
```
- **复杂度**：O(n) 时间。

### 34. 计算几何
- **核心**：向量叉积（判断方向/面积）、点积（判断角度）、判断点在线段上/凸包。
- **伪代码**：`cross = (b-a) x (c-a) = (b.x-a.x)*(c.y-a.y) - (b.y-a.y)*(c.x-a.x)`。
- **用例（判断两个矩形是否重叠 - 投影法）**：
```java
public boolean isRectangleOverlap(int[] rec1, int[] rec2) {
    // rec = [x1, y1, x2, y2]
    return !(rec1[2] <= rec2[0] || rec2[2] <= rec1[0] ||
             rec1[3] <= rec2[1] || rec2[3] <= rec1[1]);
}
```
- **复杂度**：O(1)。

---

## 🚀 复习冲刺建议（Java 版）
1. **按模块刷题**：每个模块挑 2~3 道经典题（如模块一练“接雨水”，模块二练“LCA”）。
2. **默写模板**：考前在草稿纸上默写快排、并查集、KMP（未列入但高频）、Dijkstra 的 Java 代码。
3. **复杂度脱口而出**：面试时写完代码立刻附上复杂度分析，是加分项。
4. **注意 Java 特性**：善用 `Deque` 替代 `Stack`，`Arrays.sort()` 与 `Collections.sort()`，`HashMap` 的 `getOrDefault` 等。

> 所有知识点均以 **“理解核心思想 → 记住伪代码框架 → 手写简短用例”** 为目标，35+考点全覆盖，祝面试顺利！

---

## 练习题（牛客刷题实录）

> 2026-08 收编自 `AI 会话/` 下的牛客刷题会话（原始会话已归档至 `.archive/`）。每题含：题目 → 思路 → 代码。按题号排序。

### BM1 反转链表

**题目**：给定单链表头结点 `pHead`（该头节点有值），长度 n，反转链表后返回新链表表头。0≤n≤1000，要求空间 O(1)、时间 O(n)。

**思路**：三指针迭代原地反转 —— `prev` 指向前一个节点，`curr` 当前节点，`next` 暂存下一个节点，逐个把 `curr.next` 指向 `prev`。也可用栈（空间 O(n)）或递归（栈空间 O(n)），但面试首选迭代法。

**代码（迭代法，推荐）**：
```java
public class Solution {
    public ListNode ReverseList(ListNode head) {
        // 处理空链表或只有一个节点的情况
        if (head == null || head.next == null) {
            return head;
        }
        ListNode prev = null;      // 前一个节点
        ListNode curr = head;      // 当前节点
        ListNode next = null;      // 下一个节点
        while (curr != null) {
            next = curr.next;      // 保存下一个节点
            curr.next = prev;      // 反转指针
            prev = curr;           // 前移
            curr = next;           // 前移
        }
        return prev;  // prev 成为新的头节点
    }
}
```

**代码（栈法，空间 O(n)，不推荐但可作思路补充）**：
```java
public class Solution {
    public ListNode ReverseList(ListNode head) {
        if (head == null) {
            return null;
        }
        Stack<ListNode> stack = new Stack<>();
        ListNode curr = head;
        while (curr != null) {      // 所有节点入栈
            stack.push(curr);
            curr = curr.next;
        }
        ListNode newHead = stack.pop();   // 栈顶作为新头
        curr = newHead;
        while (!stack.isEmpty()) {        // 依次弹出并连接
            curr.next = stack.pop();
            curr = curr.next;
        }
        curr.next = null;  // 重要：新尾节点的 next 指向 null
        return newHead;
    }
}
```

**代码（递归法，简洁但空间 O(n)）**：
```java
public class Solution {
    public ListNode ReverseList(ListNode head) {
        if (head == null || head.next == null) {
            return head;
        }
        ListNode newHead = ReverseList(head.next);
        head.next.next = head;
        head.next = null;
        return newHead;
    }
}
```

**复杂度**：迭代法 O(n) 时间、O(1) 空间（满足题目要求）。

### BM3 链表中的节点每k个一组翻转

**题目**：将给出的链表中的节点每 k 个一组翻转，返回翻转后的链表；如果链表中的节点数不是 k 的倍数，将最后剩下的节点保持原样。不能更改节点中的值，只能更改节点本身。0≤n≤2000，1≤k≤2000，要求空间 O(1)、时间 O(n)。例如 `1→2→3→4→5, k=2` → `2→1→4→3→5`；`k=3` → `3→2→1→4→5`。

**思路**（Java 版，来自会话）：
1. 使用虚拟头节点 `dummy`，方便处理头节点变化。
2. 每次先检查剩余节点是否够 k 个：不够则直接返回，剩余部分保持不变；够则找到当前组的尾节点 `end`。
3. 将当前组 `[start, end]` 从链表中断开（`end.next = null`），翻转后再接回。
4. 更新 `pre` 为当前组翻转后的尾节点，继续处理下一组。

**代码（Java）**：
```java
public class Solution {
    public ListNode reverseKGroup(ListNode head, int k) {
        if (head == null || k <= 1) {
            return head;
        }
        ListNode dummy = new ListNode(0);
        dummy.next = head;
        ListNode pre = dummy;
        while (true) {
            ListNode end = pre;
            // 判断剩余节点是否够 k 个
            for (int i = 0; i < k; i++) {
                if (end.next == null) {
                    return dummy.next;
                }
                end = end.next;
            }
            ListNode start = pre.next;
            ListNode next = end.next;
            // 断开当前组
            end.next = null;
            // 翻转当前组，并接回原链表
            pre.next = reverse(start);
            start.next = next;
            // 更新 pre 为当前组翻转后的尾节点
            pre = start;
        }
    }
    private ListNode reverse(ListNode head) {
        ListNode prev = null;
        ListNode curr = head;
        while (curr != null) {
            ListNode next = curr.next;
            curr.next = prev;
            prev = curr;
            curr = next;
        }
        return prev;
    }
}
```

**代码（C++ 参考，先求总长度版）**：
```cpp
class Solution {
public:
    ListNode* reverseKGroup(ListNode* head, int k) {
        if (head == nullptr || k == 1) {
            return head;
        }
        // 1. 计算链表总长度
        int len = 0;
        ListNode* cur = head;
        while (cur != nullptr) {
            len++;
            cur = cur->next;
        }
        // 2. 虚拟头节点
        ListNode dummy(0);
        dummy.next = head;
        ListNode* pre = &dummy; // 上一组翻转后的尾部
        // 3. 每 k 个一组翻转
        while (len >= k) {
            ListNode* groupHead = pre->next; // 当前组原头
            ListNode* prev = nullptr;
            ListNode* node = groupHead;
            // 翻转 k 个节点
            for (int i = 0; i < k; i++) {
                ListNode* next = node->next;
                node->next = prev;
                prev = node;
                node = next;
            }
            // 连接：上一组尾部接新头，原头接下一组
            pre->next = prev;
            groupHead->next = node;
            // 更新 pre 为当前组翻转后的尾部
            pre = groupHead;
            len -= k;
        }
        return dummy.next;
    }
};
```

**常见坑（来自 2026-08-18 调试记录：运行超时）**：
- **超时根因不是复杂度，而是链表成环**：`reverse(start)` 若未先截断，会把从 `start` 到链表末尾的**所有节点**都反转（而非只反转当前 k 个）；再执行 `start.next = next` 时，因反转后 `next` 的指针已指向 `start`，形成环，`reverse` 里的 `while (curr != null)` 永远无法结束 → 超时。
- **两个修复要点**：① 探测循环要 `for (int i = 0; i < k; i++)` 从 `pre` 走满 k 步（写成 `i = 1` 会少走一步，`end` 没到第 k 个节点）；② 反转前必须 `end.next = null` 截断，并用 `end.next`（而非 `start.next`）保存后续链。
- 调试技巧：可在循环内 `System.out.println` 打印 `pre.val`、`end.val` 观察指针走向。

**复杂度**：O(n) 时间（每个节点只遍历常数次），O(1) 空间（仅有限指针）。

### NC3 链表中环的入口结点

**题目**：给一个长度为 n 的链表，若其中包含环，请找出该链表的环的入口结点，否则返回 null。

**思路**（Floyd 判圈算法，三步走）：
1. **判断是否有环**：慢指针 `slow` 每次走一步，快指针 `fast` 每次走两步；若 `fast == null` 或 `fast.next == null` 说明无环，返回 null。
2. **找到环中相遇点**：有环时快慢指针必在环内某节点相遇（记作 meetingNode）。
3. **找到环入口**：`slow` 放回链表头部，`fast` 留在相遇点，两指针每次都走一步，再次相遇的节点就是环入口。
- 数学原理：设头到环入口距离 a、环入口到相遇点距离 b、相遇点沿环到入口距离 c，快指针路程是慢指针 2 倍，推导得 `a = c`，因此从头和相遇点同时出发再次相遇处即入口。

**代码**：
```java
public class Solution {
    public ListNode EntryNodeOfLoop(ListNode pHead) {
        if (pHead == null || pHead.next == null) {
            return null;
        }
        // 1. 判断是否有环，并找到相遇点
        ListNode slow = pHead;
        ListNode fast = pHead;
        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next.next;
            if (slow == fast) {
                // 2. 有环，找入口：一个指针回头部，另一个留在相遇点，同步走
                ListNode entry = pHead;
                while (entry != slow) {
                    entry = entry.next;
                    slow = slow.next;
                }
                return entry;
            }
        }
        // 无环
        return null;
    }
}
```

**复杂度**：O(n) 时间（最多遍历两遍），O(1) 空间。

### NC52 有效括号序列

**题目**：判断括号序列是否有效（`()`、`[]`、`{}` 正确匹配与嵌套）。

**思路**：用栈匹配 —— 左括号入栈；右括号时若栈空（无匹配左括号）或栈顶与当前右括号不配对则返回 false；遍历结束栈空才为 true。

**代码**：
```java
import java.util.*;

public class Solution {
    public boolean isValid (String s) {
        // 空序列是有效括号序列
        if (s == null || s.length() == 0) {
            return true;
        }
        Stack<Character> stack = new Stack<>();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            // 左括号入栈
            if (c == '(' || c == '[' || c == '{') {
                stack.push(c);
            } else {
                // 右括号：栈空则无匹配左括号
                if (stack.isEmpty()) {
                    return false;
                }
                char top = stack.pop();
                if (c == ')' && top != '(') return false;
                if (c == ']' && top != '[') return false;
                if (c == '}' && top != '{') return false;
            }
        }
        return stack.isEmpty();
    }
}
```

**复杂度**：O(n) 时间，O(n) 空间（最坏栈存所有左括号）。

### NC61 两数之和

**题目**：给出一个整数数组 numbers 和目标值 target，找出数组中和为 target 的两个数，返回它们的索引（**1-based**）。

**思路**：HashMap 存「数值 → 索引」，边遍历边查补数 `target - numbers[i]`，命中即返回两个 1-based 索引。

**代码**：
```java
import java.util.*;

public int[] twoSum(int[] numbers, int target) {
    // 使用HashMap存储数值和索引的映射
    Map<Integer, Integer> map = new HashMap<>(numbers.length);
    for (int i = 0; i < numbers.length; i++) {
        int complement = target - numbers[i];
        if (map.containsKey(complement)) {
            // 返回两个索引，注意是 1-based
            return new int[]{map.get(complement), i + 1};
        }
        map.put(numbers[i], i + 1);
    }
    return new int[]{};
}
```

**注意**：牛客 NC61 返回 1-based 索引（LeetCode 两数之和返回 0-based），别写错。复杂度 O(n) 时间、O(n) 空间。

### 定义栈的数据结构（含 min 函数的栈）【牛客题号待确认：疑似 NC90 包含min函数的栈】

**题目**：定义栈的数据结构，请在该类型中实现一个能够得到栈中所含最小元素的 `min` 函数。此栈包含方法：`push(value)`、`pop()`、`top()`、`min()`；输入操作时保证 pop、top 和 min 操作时栈中一定有元素。要求 `min()` 为 O(1)。

**思路（辅助栈双栈法，推荐）**：主栈存数据，辅助栈同步存「每一步的最小值」—— push 时若新元素 ≤ 辅助栈栈顶则也压入辅助栈；pop 时若弹出的是当前最小值则辅助栈同步弹出；`min()` 直接返回辅助栈栈顶。

**代码（辅助栈法）**：
```java
import java.util.Stack;

public class Solution {
    // 主栈：存储所有元素
    private Stack<Integer> stack = new Stack<>();
    // 辅助栈：存储每一步的最小值
    private Stack<Integer> minStack = new Stack<>();

    public void push(int node) {
        stack.push(node);
        // 辅助栈为空 或 node 小于等于当前最小值，则入辅助栈
        if (minStack.isEmpty() || node <= minStack.peek()) {
            minStack.push(node);
        }
    }

    public void pop() {
        // 如果弹出的元素恰好是当前最小值，辅助栈也要弹出
        if (stack.peek().equals(minStack.peek())) {
            minStack.pop();
        }
        stack.pop();
    }

    public int top() {
        return stack.peek();
    }

    public int min() {
        return minStack.peek();
    }
}
```

**代码（单栈差值法，空间优化）**：栈中存「元素与当前最小值的差值」，另用变量 `min` 记录最小值；差值 < 0 说明新元素更小，需更新 `min`。空间常数更小，但不易理解，面试时作为进阶展示。
```java
import java.util.Stack;

public class Solution {
    private Stack<Long> stack = new Stack<>();  // 存储差值
    private long min;                           // 当前最小值

    public void push(int node) {
        if (stack.isEmpty()) {
            stack.push(0L);
            min = node;
        } else {
            long diff = (long)node - min;
            stack.push(diff);
            if (diff < 0) {
                min = node;  // 更新最小值
            }
        }
    }

    public void pop() {
        long diff = stack.pop();
        if (diff < 0) {
            // 当前栈顶曾经是最小值，回退到上一个最小值
            min = min - diff;
        }
    }

    public int top() {
        long diff = stack.peek();
        return diff < 0 ? (int)min : (int)(min + diff);
    }

    public int min() {
        return (int)min;
    }
}
```

**复杂度**：四种操作均 O(1) 时间；辅助栈法 O(n) 空间，单栈差值法空间常数更小。

### NC101 压缩字符串(一)

**题目**：利用字符重复出现的次数实现基本字符串压缩。如 `aabcccccaaa` → `a2bc5a3`。规则：① 只出现 1 次的字符不写数字；② 字符串只含大小写英文字母（a~z）。

**思路**：单遍扫描 + 计数器 —— 当前字符与下一个不同（或到末尾）时输出「字符 + 次数（>1 时）」，并重置计数器；相同则计数 +1。

**代码（Java）**：
```java
import java.util.*;

public class Solution {
    public String compressString (String param) {
        // 处理空字符串情况
        if (param == null || param.length() == 0) {
            return param;
        }
        StringBuilder result = new StringBuilder();
        int count = 1;
        for (int i = 0; i < param.length(); i++) {
            // 最后一个字符，或当前字符与下一个字符不同
            if (i == param.length() - 1 || param.charAt(i) != param.charAt(i + 1)) {
                result.append(param.charAt(i));
                if (count > 1) {          // 计数大于 1 才写数字
                    result.append(count);
                }
                count = 1;                // 重置计数器
            } else {
                count++;                  // 与下一个相同，计数增加
            }
        }
        return result.toString();
    }
}
```

**示例**：`aabcccccaaa` → `a2bc5a3`；`abc` → `abc`（每个字符只出现 1 次）。

**复杂度**：O(n) 时间，O(n) 空间（结果字符串）。（原会话另附 Rust 双指针/字节操作等优化版本，思路相同。）

### NC114 旋转字符串

**题目**：给定两字符串 A 和 B，如果能将 A 从中间某个位置分割为左右两部分（可以为空串），并将左边的字符串移动到右边字符串后面组成新字符串变为 B，返回 true。

**思路**：长度不同直接 false；A 与 B 相同返回 true；否则拼接 `A+A`，判断 B 是否为 `A+A` 的子串 —— B 若是 A 旋转所得，必是 `A+A` 的连续子串（长度等于 A.length()）。

**代码（Java）**：
```java
public class Solution {
    public boolean solve(String A, String B) {
        // 长度不同则不可能通过旋转得到
        if (A.length() != B.length()) {
            return false;
        }
        // 两个字符串相同，返回 true
        if (A.equals(B)) {
            return true;
        }
        // 拼接 A+A，判断 B 是否为其子串
        String combined = A + A;
        return combined.contains(B);
    }
}
```

**复杂度**：O(n) 时间（`contains` 内部为高效子串匹配），O(n) 空间（拼接串）。（原会话另附 Rust 迭代器零拷贝等优化版本，思路相同。）

### NC199 字符串解码

**题目**：给一个加密过的字符串解码，返回解码后的字符串。加密方法：`k[c]` 表示中括号中的字符串 c 重复 k 次，例如 `3[a]` 解码结果是 `aaa`。保证输入符合规则（不会出现 `3a`、`3[3]` 这类输入）。

**思路（双栈迭代，原会话为 Rust 版）**：
1. `num_stack` 存数字，`str_stack` 存遇到 `[` 之前的字符串；
2. 数字：累加到 `current_num`（处理多位数）；`[`：当前数字与字符串入栈后重置；`]`：弹出数字与之前字符串，将当前串重复 k 次拼到之前串后面；普通字符：直接追加到 `current_str`；
3. 最后返回 `current_str`。

**代码（Rust，原会话版本）**：
```rust
pub fn decodeString(&self, s: String) -> String {
    let mut num_stack: Vec<i32> = Vec::new();
    let mut str_stack: Vec<String> = Vec::new();
    let mut current_num = 0;
    let mut current_str = String::new();

    for ch in s.chars() {
        if ch.is_digit(10) {
            // 构建数字（可能不止一位）
            current_num = current_num * 10 + (ch as i32 - '0' as i32);
        } else if ch == '[' {
            // 将当前数字和字符串入栈，然后重置
            num_stack.push(current_num);
            str_stack.push(current_str.clone());
            current_num = 0;
            current_str.clear();
        } else if ch == ']' {
            // 弹出数字和之前的字符串进行拼接
            let repeat_times = num_stack.pop().unwrap();
            let prev_str = str_stack.pop().unwrap();
            let mut repeated = String::new();
            for _ in 0..repeat_times {
                repeated.push_str(&current_str);
            }
            current_str = prev_str + &repeated;
        } else {
            // 普通字符，直接添加到当前字符串
            current_str.push(ch);
        }
    }
    current_str
}
```

**思路（递归 DFS 版，原会话补充）**：遇到 `[` 递归处理括号内内容并返回新下标，重复 `num` 次拼入结果 —— 代码更简洁，天然支持嵌套；空间 O(n)（递归调用栈）。

**复杂度**：双栈迭代与递归均 O(n) 时间、O(n) 空间。
