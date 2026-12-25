---
title: "牛客知识点-Python"
date: 2026-08-17
tags:
  - 复习
  - 速查
  - python
  - 速查
---

# 牛客知识点模块化复习笔记（面试教学版）

> **记忆策略**：将34个高频考点拆解为 **6大模块**（线性结构 → 树形图结构 → 算法范式 → 搜索枚举 → 排序位运算 → 数学博弈）。每个知识点遵循 **“一句话核心 → 伪代码骨架 → 代码用例 → 复杂度源码”** 四步法，便于形成肌肉记忆。

---

## 模块一：线性结构与基础工具（9个）
> 包含：数组、字符串、链表、栈、队列、哈希、双指针、前缀和、单调栈

### 1. 数组
- **核心**：连续内存存储，随机访问 O(1)，增删中间 O(n)。
- **伪代码**：遍历 `for i=0 to n-1`；双指针夹逼。
- **用例（最大子数组和 - Kadane）**：
```python
def maxSubArray(nums):
    cur = max_sum = nums[0]
    for num in nums[1:]:
        cur = max(num, cur + num)      # 要么重新开始，要么累加
        max_sum = max(max_sum, cur)
    return max_sum
```
- **源码/复杂度**：O(n) 时间，O(1) 空间。

### 2. 字符串
- **核心**：不可变字符序列（Python）/ 可变（Java/C++），常结合哈希表、滑动窗口。
- **伪代码**：字符遍历 `for ch in s`；子串截取 `s[i:j]`；反转 `s[::-1]`。
- **用例（字符异位词分组）**：
```python
from collections import defaultdict
def groupAnagrams(strs):
    mp = defaultdict(list)
    for s in strs:
        key = ''.join(sorted(s))   # 排序后作为键
        mp[key].append(s)
    return list(mp.values())
```
- **复杂度**：O(n * k log k)（n为个数，k为最长长度）。

### 3. 链表
- **核心**：节点 `val + next`，增删快（O(1) 已知位置），查找慢 O(n)。
- **伪代码**：遍历 `while head:`；快慢指针判环/找中点。
- **用例（反转链表 - 迭代）**：
```python
def reverseList(head):
    prev = None
    cur = head
    while cur:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev
```
- **复杂度**：O(n) 时间，O(1) 空间。

### 4. 栈
- **核心**：后进先出（LIFO），用于括号匹配、表达式求值、DFS回溯。
- **伪代码**：`push(e)`、`pop()`、`top()`、`isEmpty()`。
- **用例（有效括号）**：
```python
def isValid(s):
    stk = []
    mp = {')': '(', '}': '{', ']': '['}
    for ch in s:
        if ch in mp:
            if not stk or stk.pop() != mp[ch]: return False
        else:
            stk.append(ch)
    return not stk
```
- **复杂度**：O(n) 时间，O(n) 空间。

### 5. 队列
- **核心**：先进先出（FIFO），用于BFS、滑动窗口、任务调度。
- **伪代码**：`push(e)`、`pop()`、`front()`。
- **用例（用队列实现BFS层次遍历 - 见BFS节）**。
- **复杂度**：入队出队 O(1)。

### 6. 哈希表
- **核心**：键值映射，查插删 O(1) 平均，用于去重、计数、缓存。
- **伪代码**：`insert(key, val)`、`find(key)`、`delete(key)`。
- **用例（两数之和）**：
```python
def twoSum(nums, target):
    mp = {}
    for i, num in enumerate(nums):
        if target - num in mp:
            return [mp[target - num], i]
        mp[num] = i
```
- **复杂度**：O(n) 时间，O(n) 空间。

### 7. 双指针
- **核心**：同向（滑动窗口）或相向（对撞指针），将 O(n²) 降为 O(n)。
- **伪代码**：`left=0, right=n-1; while left < right:`。
- **用例（反转数组/回文判断）**：
```python
def isPalindrome(s):
    l, r = 0, len(s)-1
    while l < r:
        if s[l] != s[r]: return False
        l += 1; r -= 1
    return True
```
- **复杂度**：O(n) 时间，O(1) 空间。

### 8. 前缀和
- **核心**：`pre[i] = pre[i-1] + arr[i]`，快速求子数组和 `[l, r] = pre[r] - pre[l-1]`。
- **伪代码**：构建 `pre` 数组；配合哈希表优化。
- **用例（和为K的子数组个数）**：
```python
def subarraySum(nums, k):
    mp = {0: 1}
    cur_sum = count = 0
    for num in nums:
        cur_sum += num
        if cur_sum - k in mp: count += mp[cur_sum - k]
        mp[cur_sum] = mp.get(cur_sum, 0) + 1
    return count
```
- **复杂度**：O(n) 时间，O(n) 空间。

### 9. 单调栈
- **核心**：维护栈内元素单调递增/递减，用于找“下一个更大/更小元素”。
- **伪代码**：`while stack and nums[stack[-1]] < nums[i]: pop`。
- **用例（每日温度 - 下一个更高温度天数）**：
```python
def dailyTemperatures(T):
    res = [0] * len(T)
    stack = []
    for i, t in enumerate(T):
        while stack and T[stack[-1]] < t:
            idx = stack.pop()
            res[idx] = i - idx
        stack.append(i)
    return res
```
- **复杂度**：O(n) 时间（每个元素入出栈一次），O(n) 空间。

---

## 模块二：树形与图结构（6个）
> 包含：树、图、堆、字典树、并查集、线段树

### 10. 树
- **核心**：递归定义（根+子树），遍历分前/中/后序（DFS）和层序（BFS）。
- **伪代码**：`dfs(node): if not node: return; dfs(left); dfs(right)`。
- **用例（二叉树最大深度）**：
```python
def maxDepth(root):
    if not root: return 0
    return 1 + max(maxDepth(root.left), maxDepth(root.right))
```
- **复杂度**：O(n) 时间，O(h) 栈空间（h为高度）。

### 11. 图
- **核心**：邻接表/邻接矩阵存储，核心算法为BFS、DFS、拓扑排序、最短路径（Dijkstra）。
- **伪代码（拓扑排序 - Kahn）**：计算入度，入队0入度节点，弹出并减少邻居入度。
- **用例（课程表 - 判环）**：
```python
from collections import deque, defaultdict
def canFinish(numCourses, prerequisites):
    graph = defaultdict(list)
    indeg = [0] * numCourses
    for u, v in prerequisites:
        graph[v].append(u); indeg[u] += 1
    q = deque([i for i in range(numCourses) if indeg[i] == 0])
    cnt = 0
    while q:
        cur = q.popleft(); cnt += 1
        for nxt in graph[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0: q.append(nxt)
    return cnt == numCourses
```
- **复杂度**：O(V+E) 时间，O(V+E) 空间。

### 12. 堆（优先队列）
- **核心**：完全二叉树，根为极值（最大/最小），插入/弹出 O(log n)，取极值 O(1)。
- **伪代码**：`heapq.push(heap, item)`、`heapq.pop(heap)`。
- **用例（前K个高频元素）**：
```python
import heapq
from collections import Counter
def topKFrequent(nums, k):
    cnt = Counter(nums)
    return heapq.nlargest(k, cnt.keys(), key=cnt.get)
```
- **复杂度**：O(n log k) 时间，O(n) 空间。

### 13. 字典树（Trie）
- **核心**：多叉树用于高效前缀匹配，节点含 `children` 字典和 `isEnd` 标志。
- **伪代码**：`insert(word): node=root; for ch in word: if not child: create; node=node.child; node.isEnd=True`。
- **用例（实现前缀树）**：
```python
class Trie:
    def __init__(self):
        self.children = {}
        self.isEnd = False
    def insert(self, word):
        node = self
        for ch in word:
            if ch not in node.children: node.children[ch] = Trie()
            node = node.children[ch]
        node.isEnd = True
    def search(self, word):
        node = self
        for ch in word:
            if ch not in node.children: return False
            node = node.children[ch]
        return node.isEnd
```
- **复杂度**：插入/搜索 O(L)（L为单词长度）。

### 14. 并查集（Union-Find）
- **核心**：解决连通性、集合合并，含“路径压缩”与“按秩合并”优化。
- **伪代码**：`find(x): return x if parent[x]==x else find(parent[x])`；`union(a,b): parent[find(a)] = find(b)`。
- **用例（岛屿数量 - 也可用DFS）**：
```python
class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]] # 路径压缩
            x = self.parent[x]
        return x
    def union(self, a, b):
        pa, pb = self.find(a), self.find(b)
        if pa != pb: self.parent[pa] = pb
```
- **复杂度**：近乎 O(1)（阿克曼函数反函数）。

### 15. 线段树（Segment Tree）
- **核心**：用于区间查询（和/最大/最小）与单点/区间更新，递归建树。
- **伪代码**：`build(node, l, r)`、`query(node, l, r, ql, qr)`、`update(node, l, r, idx, val)`。
- **用例（区域和检索 - 数组可修改）**：
```python
class SegTree:
    def __init__(self, nums):
        self.n = len(nums)
        self.tree = [0] * (4 * self.n)
        self._build(nums, 1, 0, self.n-1)
    def _build(self, nums, node, l, r):
        if l == r: self.tree[node] = nums[l]; return
        mid = (l+r)//2
        self._build(nums, node*2, l, mid)
        self._build(nums, node*2+1, mid+1, r)
        self.tree[node] = self.tree[node*2] + self.tree[node*2+1]
    def query(self, node, l, r, ql, qr):
        if ql <= l and r <= qr: return self.tree[node]
        mid = (l+r)//2; res = 0
        if ql <= mid: res += self.query(node*2, l, mid, ql, qr)
        if qr > mid: res += self.query(node*2+1, mid+1, r, ql, qr)
        return res
```
- **复杂度**：建树 O(n)，查询/更新 O(log n)。

---

## 模块三：算法范式（5个）
> 包含：递归、分治、贪心、动态规划、记忆化搜索

### 16. 递归
- **核心**：函数调用自身，必须有终止条件（Base Case），将大问题拆为同质子问题。
- **伪代码**：`if base: return base_val; return recurse(subproblem)`。
- **用例（斐波那契数列）**：
```python
def fib(n):
    if n <= 1: return n
    return fib(n-1) + fib(n-2)
```
- **复杂度**：O(2^n) 裸递归（引出记忆化），O(n) 栈空间。

### 17. 分治
- **核心**：分解 → 解决子问题 → 合并结果。经典：归并排序、快排。
- **伪代码**：`mid = (l+r)//2; left = solve(l, mid); right = solve(mid+1, r); return merge(left, right)`。
- **用例（归并排序）**：
```python
def merge_sort(arr):
    if len(arr) <= 1: return arr
    mid = len(arr)//2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    # 合并两个有序数组
    i=j=0; res=[]
    while i<len(left) and j<len(right):
        if left[i] <= right[j]: res.append(left[i]); i+=1
        else: res.append(right[j]); j+=1
    return res + left[i:] + right[j:]
```
- **复杂度**：O(n log n) 时间，O(n) 辅助空间。

### 18. 贪心
- **核心**：每一步选择当前最优（局部最优），期望达到全局最优。需证明无后效性。
- **伪代码**：`sort by criterion; for each item: if feasible: select`。
- **用例（分发饼干 - 满足最多孩子）**：
```python
def findContentChildren(g, s):
    g.sort(); s.sort()
    i = j = 0
    while i < len(g) and j < len(s):
        if s[j] >= g[i]: i += 1   # 饼干满足胃口
        j += 1
    return i
```
- **复杂度**：O(n log n + m log m) 时间（排序）。

### 19. 动态规划（DP）
- **核心**：重叠子问题 + 最优子结构。五步法：状态定义 → 转移方程 → 初始化 → 遍历顺序 → 返回结果。
- **伪代码**：`dp[0..n]初始化; for i in 1..n: dp[i] = f(dp[i-1])`。
- **用例（0-1背包）**：
```python
def knapsack(weights, values, capacity):
    n = len(weights)
    dp = [[0]*(capacity+1) for _ in range(n+1)]
    for i in range(1, n+1):
        for w in range(1, capacity+1):
            if weights[i-1] <= w:
                dp[i][w] = max(dp[i-1][w], dp[i-1][w-weights[i-1]] + values[i-1])
            else:
                dp[i][w] = dp[i-1][w]
    return dp[n][capacity]
```
- **复杂度**：O(n * capacity) 时间，O(n * capacity) 空间（可优化为一维）。

### 20. 记忆化搜索
- **核心**：带缓存的DFS（自顶向下DP），用备忘录避免重复递归计算。
- **伪代码**：`if cache[state] != -1: return cache; cache[state] = dfs(substate)`。
- **用例（斐波那契优化）**：
```python
from functools import lru_cache
@lru_cache(None)
def fib(n):
    if n <= 1: return n
    return fib(n-1) + fib(n-2)
```
- **复杂度**：O(n) 时间，O(n) 缓存空间。

---

## 模块四：搜索、枚举与模拟（5个）
> 包含：DFS、BFS、二分查找、模拟、穷举

### 21. DFS（深度优先搜索）
- **核心**：沿着一条路走到底，回溯时恢复状态（栈/递归），用于排列/组合/路径。
- **伪代码**：`dfs(step): if 终止: 记录; return; for 选择: 标记; dfs(step+1); 撤销`。
- **用例（全排列）**：
```python
def permute(nums):
    res = []
    def dfs(path, used):
        if len(path) == len(nums):
            res.append(path[:]); return
        for i, num in enumerate(nums):
            if used[i]: continue
            used[i] = True; path.append(num)
            dfs(path, used)
            path.pop(); used[i] = False
    dfs([], [False]*len(nums))
    return res
```
- **复杂度**：O(n * n!) 时间（排列数）。

### 22. BFS（广度优先搜索）
- **核心**：逐层扩展（队列），用于无权图最短路径、拓扑层数。
- **伪代码**：`q.push(start); while q: cur = q.popleft(); for neighbor: if not visited: visited=True; q.push(neighbor)`。
- **用例（二叉树层序遍历）**：
```python
from collections import deque
def levelOrder(root):
    if not root: return []
    res, q = [], deque([root])
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            if node.left: q.append(node.left)
            if node.right: q.append(node.right)
        res.append(level)
    return res
```
- **复杂度**：O(n) 时间，O(n) 空间。

### 23. 二分查找
- **核心**：在有序空间内，通过中间值不断折半缩小范围，查找/边界问题。
- **伪代码**：`l=0, r=n-1; while l<=r: mid=(l+r)//2; if target==mid: return; elif target<mid: r=mid-1; else: l=mid+1`。
- **用例（搜索插入位置）**：
```python
def searchInsert(nums, target):
    l, r = 0, len(nums)-1
    while l <= r:
        mid = (l+r)//2
        if nums[mid] == target: return mid
        elif nums[mid] < target: l = mid+1
        else: r = mid-1
    return l   # 返回第一个大于target的位置
```
- **复杂度**：O(log n) 时间，O(1) 空间。

### 24. 模拟
- **核心**：完全按照题目描述的规则，用代码逐步复现过程，考验代码实现能力。
- **伪代码**：`while 条件: 执行步骤1; 更新状态;`。
- **用例（螺旋矩阵）**：
```python
def spiralOrder(matrix):
    res = []
    top, bottom, left, right = 0, len(matrix)-1, 0, len(matrix[0])-1
    while top <= bottom and left <= right:
        for i in range(left, right+1): res.append(matrix[top][i])
        top += 1
        for i in range(top, bottom+1): res.append(matrix[i][right])
        right -= 1
        if top <= bottom:
            for i in range(right, left-1, -1): res.append(matrix[bottom][i])
            bottom -= 1
        if left <= right:
            for i in range(bottom, top-1, -1): res.append(matrix[i][left])
            left += 1
    return res
```
- **复杂度**：O(m*n) 时间。

### 25. 穷举
- **核心**：暴力枚举所有可能性（通常结合回溯或多重循环），适用于小数据范围。
- **伪代码**：`for a in range: for b in range: if check(): record`。
- **用例（三数之和 - 这里用双重循环+哈希降维，但本质穷举思想）**：略（常用双指针优化）。
- **复杂度**：视题目而定，通常 O(n^k)。

---

## 模块五：排序与位运算（2个）
> 包含：排序、位运算

### 26. 排序
- **核心**：比较排序（快排/归并/堆排 O(n log n)）及非比较排序（计数/桶 O(n+k)）。
- **伪代码（快速排序 - 分区思想）**：`partition(l,r): pivot=arr[r]; i=l-1; for j in range(l,r): if arr[j]<=pivot: i++, swap; swap(i+1,r)`。
- **用例（Python内置 + 自定义Key）**：
```python
arr = [(1, 'a'), (3, 'b'), (2, 'c')]
arr.sort(key=lambda x: x[0])  # 按第一个元素排序
```
- **复杂度**：快排平均 O(n log n)，最差 O(n²)（优化随机pivot可避免）。

### 27. 位运算
- **核心**：&、|、^、~、<<、>>。利用异或性质（自反性）、判奇偶、交换、状态压缩。
- **伪代码**：`n & (n-1)` 清零最低位1；`n & -n` 取最低位1。
- **用例（只出现一次的数字）**：
```python
def singleNumber(nums):
    res = 0
    for num in nums:
        res ^= num   # 异或满足交换律，成对出现消为0
    return res
```
- **复杂度**：O(n) 时间，O(1) 空间。

---

## 模块六：数学专项（7个）
> 包含：基础数学、快速幂、数论、组合数学、概率论、博弈、计算几何

### 28. 基础数学
- **核心**：GCD、LCM、素数筛（埃氏/欧拉）、质因数分解。
- **伪代码（欧几里得 - 辗转相除）**：`gcd(a,b) = gcd(b, a%b)`。
- **用例（最大公约数）**：
```python
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a
```
- **复杂度**：O(log min(a,b))。

### 29. 快速幂
- **核心**：二分指数，`base *= base`，`exp >>= 1`，将 O(n) 降为 O(log n)。
- **伪代码**：`while e: if e&1: res*=b; b*=b; e>>=1`。
- **用例（Pow(x, n) 取模）**：
```python
def myPow(x, n):
    if n < 0: x, n = 1/x, -n
    res = 1.0
    while n:
        if n & 1: res *= x
        x *= x
        n >>= 1
    return res
```
- **复杂度**：O(log n) 时间，O(1) 空间。

### 30. 数论
- **核心**：模运算性质、逆元（费马小定理：`a^(p-2) mod p`）、同余。
- **伪代码**：`inv = pow(a, mod-2, mod)`（mod为素数）。
- **用例（组合数取模 - 预处理阶乘）**：
```python
MOD = 10**9+7
def precompute(n):
    fact = [1]*(n+1); inv_fact = [1]*(n+1)
    for i in range(1, n+1): fact[i] = fact[i-1]*i%MOD
    inv_fact[n] = pow(fact[n], MOD-2, MOD)  # 费马小定理求逆
    for i in range(n, 0, -1): inv_fact[i-1] = inv_fact[i]*i%MOD
    return fact, inv_fact
```
- **复杂度**：O(n) 预处理，O(1) 查询。

### 31. 组合数学
- **核心**：排列 `P(n,k)`、组合 `C(n,k)`，递推 `C(n,k)=C(n-1,k)+C(n-1,k-1)`（杨辉三角）。
- **伪代码**：`C[n][k] = C[n-1][k-1] + C[n-1][k]`。
- **用例（杨辉三角生成）**：
```python
def generate(numRows):
    dp = [[1]*(i+1) for i in range(numRows)]
    for i in range(2, numRows):
        for j in range(1, i):
            dp[i][j] = dp[i-1][j-1] + dp[i-1][j]
    return dp
```
- **复杂度**：O(numRows²)。

### 32. 概率论
- **核心**：期望线性性（`E[X+Y]=E[X]+E[Y]`）、条件概率、水塘抽样（等概率选取）。
- **伪代码（水塘抽样 - 从流中随机选k个）**：`for i in range(k): res[i]=stream[i]; for i>k: j=random(0,i); if j<k: res[j]=stream[i]`。
- **用例（洗牌算法 - Fisher-Yates）**：
```python
import random
def shuffle(nums):
    for i in range(len(nums)-1, 0, -1):
        j = random.randint(0, i)
        nums[i], nums[j] = nums[j], nums[i]
    return nums
```
- **复杂度**：O(n) 时间。

### 33. 博弈
- **核心**：Nim游戏（石子异或和为0则先手必败），SG函数通用解法。
- **伪代码**：`xor_sum = reduce(xor, piles); return xor_sum != 0`。
- **用例（Nim游戏 - 能否赢）**：
```python
def canWinNim(n):
    return n % 4 != 0   # 经典的巴什博弈
# 通用Nim: 多堆石子
def nimGame(piles):
    xor_sum = 0
    for p in piles: xor_sum ^= p
    return xor_sum != 0
```
- **复杂度**：O(n) 时间。

### 34. 计算几何
- **核心**：向量叉积（判断方向/面积）、点积（判断角度）、判断点在线段上/凸包。
- **伪代码**：`cross = (b-a) x (c-a) = (b.x-a.x)*(c.y-a.y) - (b.y-a.y)*(c.x-a.x)`。
- **用例（判断两个矩形是否重叠 - 投影法）**：
```python
def isRectangleOverlap(rec1, rec2):
    # rec = [x1, y1, x2, y2]
    return not (rec1[2] <= rec2[0] or rec2[2] <= rec1[0] or
                rec1[3] <= rec2[1] or rec2[3] <= rec1[1])
```
- **复杂度**：O(1)。

---

## 🚀 复习冲刺建议
1. **按模块刷题**：每个模块挑 2~3 道经典题（如模块一练“接雨水”，模块二练“LCA”）。
2. **默写模板**：考前在草稿纸上默写快排、并查集、KMP（未列入但高频）、Dijkstra 的伪代码。
3. **复杂度脱口而出**：面试时写完代码立刻附上复杂度分析，是加分项。

> 所有知识点均以 **“理解核心思想 → 记住伪代码框架 → 手写简短用例”** 为目标，35+考点全覆盖，祝面试顺利！
