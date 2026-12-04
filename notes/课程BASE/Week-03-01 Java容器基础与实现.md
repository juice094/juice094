---
title: Week-03-01 Java容器基础与实现
date: 2026-08-12
category: 笔记
tags:
  - 课程
  - java/集合
mastered:
---
> **学习主线**：数据结构基础 → 容器整体架构 → List → Set → Map → HashMap 源码 → 容器选型。每节遵循 **知识点 → 伪代码 → 代码示例 → 源码层面** 四层结构。
---

## 一、数据结构基础：容器从哪来？

### 知识点

- **数据结构**：研究数据在计算机中的存储形式，以及如何高效操作(增删改查)。
- **线性表**：数据元素之间具有"一对一"关系，两种经典实现：
  - **顺序表**：物理连续(数组)，查找快 O(1)，增删慢 O(n)。
  - **链表**：逻辑连续(指针)，增删快 O(1)(已知位置)，查找慢 O(n)。
- **理解扩容**：`ArrayList` 扩容的本质是"开新数组 + `Arrays.copyOf()` 复制"；链表没有容量概念，随用随连。

### 伪代码

```text
顺序表：
  1. 创建固定长度数组
  2. 查找：arr[index] → O(1)
  3. 中间插入：后移元素 → O(n)
  4. 扩容：新数组 = 旧数组 × 扩容因子，复制元素

链表：
  1. 创建节点(prev / item / next)
  2. 插入：修改前后节点指针 → O(1)
  3. 查找：从头/尾遍历 → O(n)
```

### 代码示例

```java
// 顺序表(数组)
int[] arr = new int[3];
arr[0] = 1; arr[1] = 2; arr[2] = 3;
int[] bigger = Arrays.copyOf(arr, arr.length * 2); // 扩容

// 链表(简化示意)
class Node<E> {
    E item;
    Node<E> next;
    Node<E> prev;
}
```

---

## 二、容器整体架构

### 知识点

Java 容器位于 `java.util` 包，分为两大平级体系：

- **Collection**：存储单个元素。
  - `List`：有序、可重复、有索引。
  - `Set`：无序(部分实现排序)、不可重复。
  - `Queue`：FIFO 队列或优先级堆。
- **Map**：存储键值对(Key-Value)，Key 不可重复。

> **口诀**：List 可重复有顺序，Set 去重有一套，Map 存键值对，Queue 排队讲先后。

### 架构图
![[Week03-Java 集合框架.canvas]]

> `Collection` 与 `Map` 是顶层根接口；`List`/`Set`/`Queue` 继承 `Collection`；`Map` 独立。`LinkedList` 同时实现 `List` 和 `Deque`。

#### ![[Java容器-知识-BASE#容器顶层选型速查]]

### 核心操作速记

容器方法虽然繁多，但可以按 **"动词族"** 来归类：

#### ![[Java容器-知识-BASE#容器方法族谱速查]]

#### ![[Java容器-知识-BASE#Queue / Deque 方法全景速查]]

#### ![[Java容器-知识-BASE#比较视角：Stack vs Deque]]

#### 速背口诀
```text
增：List/Set 用 add，Map 用 put，队列入队 offer，栈压顶 push。
删：通用 remove，队列出队 poll，栈弹出 pop。
改：List 按索引 set，Map 按 key 用 replace/put。
查：List 按索引 get，Map 按 key get，队列队首 peek。
定位只在 List 有，indexOf / lastIndexOf。
求长全部 size()，isEmpty() 判空通用。
```

---

## 三、List 实现详解

### 2.1 ArrayList(动态数组)

#### 知识点

- **底层**：`Object[] elementData`(JDK 9+ 为 `transient`)。
- **特性**：查询/修改快(O(1) 随机访问)，中间插入/删除慢(O(n)，需 `System.arraycopy` 移动元素)。
- **扩容机制**：无参构造默认初始容量 10(懒加载，首次 `add` 时创建)；扩容为 **旧容量 + 旧容量 >> 1(即 1.5 倍)**。
- **线程安全**：非线程安全。

#### 伪代码

```text
add(e):
  if (size == elementData.length) {
      newCapacity = oldCapacity + (oldCapacity >> 1); // 1.5倍
      elementData = Arrays.copyOf(elementData, newCapacity);
  }
  elementData[size++] = e;
```

#### 代码示例

```java
import java.util.*;

public class ListDemo {
    public static void main(String[] args) {
        List<String> list = new ArrayList<>();
        list.add("Orange");
        list.add("Apple");
        list.add("Banana");
        list.add(2, "Grape");
        System.out.println("初始列表: " + list);

        System.out.println("索引2的元素: " + list.get(2));
        list.remove("Apple");
        list.remove(1);

        System.out.print("遍历: ");
        for (String s : list) {
            System.out.print(s + " ");
        }
        System.out.println();

        Collections.sort(list);
        System.out.println("排序后: " + list);

        String[] array = list.toArray(new String[0]);
        System.out.println("数组: " + Arrays.toString(array));
    }
}
```

### 2.2 LinkedList(双向链表)

#### 知识点

- **底层**：`Node<E>` 内部类，含 `prev`、`next`、`item`。
- **特性**：插入/删除快(O(1)，改指针)，查询慢(O(n)，需二分遍历)。
- **额外**：实现了 `Deque` 接口，可作栈(`push/pop`)或双端队列。

#### 伪代码

```text
node(index):
  if (index < size / 2) 从 first 向后遍历
  else 从 last 向前遍历
```

#### 代码示例

```java
LinkedList<Integer> deque = new LinkedList<>();
deque.addFirst(1);   // [1]
deque.addLast(3);    // [1,3]
deque.add(1, 2);     // [1,2,3]
System.out.println(deque.pollFirst()); // 弹出 1
```

#### ![[Java容器-知识-BASE#比较视角：ArrayList vs LinkedList vs Vector]]

## 四、Set 实现详解

### 3.1 HashSet(哈希去重)

#### 知识点

- **底层**：包装了 `HashMap`，元素作为 Key，Value 统一为 `PRESENT` 占位对象。
- **去重原理**：先 `hashCode()` 定位桶，再 `equals()` 判断是否真正重复。
- **无序**：不保证迭代顺序。
- **允许 null**：最多一个。

#### 代码示例

```java
import java.util.*;

public class SetDemo {
    public static void main(String[] args) {
        Set<String> set = new HashSet<>();
        set.add("Banana");
        set.add("Apple");
        set.add("Orange");
        set.add("Apple"); // 重复，忽略
        System.out.println("HashSet (无序): " + set);

        System.out.println("是否包含 Apple? " + set.contains("Apple"));
        set.remove("Banana");

        // 集合运算(交集)
        Set<String> other = new HashSet<>(Arrays.asList("Apple", "Grape"));
        set.retainAll(other);
        System.out.println("交集结果: " + set);

        // TreeSet 排序
        Set<Integer> numbers = new TreeSet<>(Arrays.asList(5, 1, 4, 2, 3));
        System.out.println("TreeSet 排序: " + numbers); // [1,2,3,4,5]
    }
}
```

### 3.2 LinkedHashSet

- 继承 `HashSet`，内部使用 `LinkedHashMap` 维护双向链表，**保留插入顺序**。
- 性能略低于 `HashSet`，但迭代顺序可预测。

### 3.3 TreeSet(红黑树排序)

- **底层**：包装了 `TreeMap`，元素自动排序(自然顺序或自定义 `Comparator`)。
- **特性**：增删查均为 O(log n)，元素必须实现 `Comparable` 或传入 `Comparator`。
- **不允许 null**(若使用自然排序，比较时会抛出 NPE)。

```java
TreeSet<Integer> set = new TreeSet<>();
set.add(5); set.add(2); set.add(8); set.add(3);
System.out.println(set.first());     // 2(最小)
System.out.println(set.last());      // 8(最大)
System.out.println(set.ceiling(6));  // 8(≥6 的最小元素)
System.out.println(set.floor(6));    // 5(≤6 的最大元素)
System.out.println(set.pollFirst()); // 2(移除并返回最小)
```

#### ![[Java容器-知识-BASE#比较视角：HashSet vs LinkedHashSet vs TreeSet]]

#### ![[Java容器-知识-BASE#容器选型决策指南]]

## 五、Map 实现详解(面试核心)

### 5.1 HashMap(哈希表)

#### 知识点

- **底层**：JDK 1.8+ 为 **数组 + 链表 + 红黑树**。
- **核心字段**：
  - `Node<K,V>[] table`：哈希桶数组。
  - `size`：键值对数量。
  - `threshold`：扩容阈值 = 容量 × 负载因子。
  - `loadFactor`：默认 **0.75**。
- **哈希计算**：`(key == null) ? 0 : (h = key.hashCode()) ^ (h >>> 16)`(扰动函数，混合高位和低位)。
- **索引公式**：`(n - 1) & hash`(n 为 2 的幂次，等价于取模)。
- **树化条件**：链表长度 ≥ **8** 且数组长度 ≥ **64**，转为红黑树；长度降到 **6** 时退化为链表。
- **扩容**：容量翻倍(n << 1)，元素重新分配至新桶(要么原索引，要么 **原索引 + 旧容量**)。
- **允许 null**：一个 null key 和多个 null value。

> 有关 HashMap 的详细源码分析(put 流程、扩容、红黑树平衡等)，请参见 [六、HashMap 源码深度解析](#六hashmap-源码深度解析)。

遍历方式：
HashMap<String,String>
entrySet() 增强for循环
Set<String>
ketSet() 增强for循环

#### 代码示例

```java
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

public class MapDemo {
    public static void main(String[] args) {
        Map<String, Integer> map = new HashMap<>();
        map.put("语文", 98);
        map.put("数学", 100);
        map.put("语文", 95); // 覆盖旧值
        System.out.println(map.get("数学")); // 100
        System.out.println(map.getOrDefault("英语", 0)); // 0

        // 三种遍历方式
        for (String key : map.keySet()) { /* ... */ }
        for (Map.Entry<String, Integer> entry : map.entrySet()) {
            System.out.print(entry.getKey() + "=" + entry.getValue() + " ");
        }
        map.forEach((k, v) -> System.out.println(k + "=" + v));

        // 功能性更新(Java 8+)
        map.computeIfAbsent("英语", k -> 30);
        map.merge("语文", 5, Integer::sum); // 95+5=100

        // TreeMap 排序
        TreeMap<String, Integer> sorted = new TreeMap<>(map);
        System.out.println("TreeMap 按键排序: " + sorted);

        // ConcurrentHashMap(线程安全)
        ConcurrentMap<String, Integer> concurrent = new ConcurrentHashMap<>();
        concurrent.putIfAbsent("Key", 100);
        concurrent.computeIfPresent("Key", (k, v) -> v + 50);
        System.out.println("ConcurrentMap: " + concurrent);
    }
}
```

### 5.2 LinkedHashMap

- 继承 `HashMap`，内部维护双向链表记录插入顺序(默认)或访问顺序(`accessOrder=true`)。
- 常用于实现 **LRU 缓存**(重写 `removeEldestEntry`)。

### 5.3 TreeMap

- 按键的**自然顺序**或 `Comparator` 排序。
- 支持 `floorKey`、`ceilingKey`、`firstKey`、`lastKey` 等范围查找。

### 5.4 遗留与并发

- **Hashtable**：同步、不允许 null，新代码勿用。
- **WeakHashMap**：Key 使用弱引用，GC 时自动回收，适用于缓存。
- **ConcurrentHashMap**：高并发首选，JDK 1.7 分段锁，JDK 1.8 CAS + synchronized 锁头节点。

#### ![[Java容器-知识-BASE#比较视角：HashMap vs LinkedHashMap vs TreeMap vs 遗留/并发实现]]

### 5.5 笔试深挖：HashMap 与 ConcurrentHashMap

#### ![[Java容器-知识-BASE#HashMap 面试与流程总表]]

#### ![[Java容器-知识-BASE#HashMap 并发与树化总表]]

## 六、HashMap 源码深度解析

### 1. 核心数据结构

#### ![[Java容器-知识-BASE#HashMap 核心机制总表]]

```java
public class HashMap<K,V> extends AbstractMap<K,V> {
    transient Node<K,V>[] table;   // 哈希桶数组(核心容器)
    transient int size;            // 键值对数量
    int threshold;                 // 扩容阈值 = capacity * loadFactor
    final float loadFactor;        // 加载因子
}
```

#### 1.2 Node 节点(链表节点)

```java
static class Node<K,V> implements Map.Entry<K,V> {
    final int hash;
    final K key;
    V value;
    Node<K,V> next;
    
    Node(int hash, K key, V value, Node<K,V> next) {
        this.hash = hash;
        this.key = key;
        this.value = value;
        this.next = next;
    }
}
```

#### 1.3 TreeNode 节点(红黑树节点)

```java
static final class TreeNode<K,V> extends LinkedHashMap.Entry<K,V> {
    TreeNode<K,V> parent;  // 红黑树父节点
    TreeNode<K,V> left;    // 左子节点
    TreeNode<K,V> right;   // 右子节点
    TreeNode<K,V> prev;    // 双向链表前驱
    boolean red;           // 颜色标记
    
    TreeNode(int hash, K key, V value, Node<K,V> next) {
        super(hash, key, value, next);
    }
}
```

### 2. 常量与阈值设计

```java
if (链表长度 >= 8) {
    if (数组长度 >= 64) 树化();
    else 扩容();  // 优先扩容，树化是最后手段
}
```

> 核心常量：`DEFAULT_INITIAL_CAPACITY=16`、`DEFAULT_LOAD_FACTOR=0.75`、`TREEIFY_THRESHOLD=8`、`UNTREEIFY_THRESHOLD=6`、`MIN_TREEIFY_CAPACITY=64`。

### 3. put 方法完整流程

#### 3.1 扰动函数(hash 计算)

```java
static final int hash(Object key) {
    int h;
    return (key == null) ? 0 : (h = key.hashCode()) ^ (h >>> 16);
}
```

| 索引计算 | `i = (n - 1) & hash`(位运算代替取模，效率更高) |

**为什么容量必须是 2 的幂？**
- `(n - 1) & hash` 等价于 `hash % n`，但位运算更快。
- 扩容时元素新位置只有两种：原索引 或 原索引 + 旧容量(高低位拆分)，无需重新计算 hash。

#### 3.2 putVal 完整流程

```java
final V putVal(int hash, K key, V value, boolean onlyIfAbsent, boolean evict) {
    Node<K,V>[] tab; Node<K,V> p; int n, i;
    
    // ① 懒初始化：首次 put 时创建数组
    if ((tab = table) == null || (n = tab.length) == 0)
        n = (tab = resize()).length;
    
    // ② 桶位为空 → 直接插入
    if ((p = tab[i = (n - 1) & hash]) == null)
        tab[i] = newNode(hash, key, value, null);
    else {
        // ③ 哈希碰撞处理
        Node<K,V> e; K k;
        if (p.hash == hash && ((k = p.key) == key || (key != null && key.equals(k))))
            e = p;                                    // 头节点 key 相同
        else if (p instanceof TreeNode)
            e = ((TreeNode<K,V>)p).putTreeVal(this, tab, hash, key, value); // 红黑树插入
        else {
            // 链表遍历
            for (int binCount = 0; ; ++binCount) {
                if ((e = p.next) == null) {
                    p.next = newNode(hash, key, value, null);  // 尾插
                    if (binCount >= TREEIFY_THRESHOLD - 1)
                        treeifyBin(tab, hash);                // 检查树化
                    break;
                }
                if (e.hash == hash && ((k = e.key) == key || (key != null && key.equals(k))))
                    break;  // 找到相同 key
                p = e;
            }
        }
        // ④ 覆盖旧值
        if (e != null) {
            V oldValue = e.value;
            if (!onlyIfAbsent || oldValue == null)
                e.value = value;
            afterNodeAccess(e);
            return oldValue;
        }
    }
    // ⑤ 扩容检查
    ++modCount;
    if (++size > threshold)
        resize();
    afterNodeInsertion(evict);
    return null;
}
```

#### 3.3 put 流程可视化
![[Week03-HashMap put 流程.canvas]]

---

### 4. 扩容机制(resize)

![[HashMap第一阶段.png]]

![[HashMap第二阶段.png]]

#### 5.1 触发条件

1. **首次 put**：数组为空，进行懒初始化(容量 16，阈值 12)
2. **元素数量超过阈值**：`size > threshold`，容量和阈值均翻倍

#### 5.2 扩容过程

```java
final Node<K,V>[] resize() {
    Node<K,V>[] oldTab = table;
    int oldCap = (oldTab == null) ? 0 : oldTab.length;
    int oldThr = threshold;
    int newCap, newThr = 0;
    
    if (oldCap > 0) {
        if (oldCap >= MAXIMUM_CAPACITY) {
            threshold = Integer.MAX_VALUE;
            return oldTab;
        }
        // 新容量 = 旧容量 × 2，阈值也翻倍
        newCap = oldCap << 1;
        newThr = oldThr << 1;
    } else if (oldThr > 0) {
        // 指定初始容量
        newCap = oldThr;
    } else {
        // 默认初始化
        newCap = DEFAULT_INITIAL_CAPACITY;
        newThr = (int)(DEFAULT_LOAD_FACTOR * DEFAULT_INITIAL_CAPACITY);
    }
    
    // 创建新数组，迁移元素...
}
```

#### 5.3 高低位拆分(JDK 1.8 关键优化)

由于容量为 2 的幂，元素新位置只有两种：
- **低位**：原索引(`(e.hash & oldCap) == 0`)
- **高位**：原索引 + 旧容量(`(e.hash & oldCap) != 0`)

```java
// 链表拆分核心逻辑
do {
    next = e.next;
    if ((e.hash & oldCap) == 0) {
        // 低位链表 → 放回原索引
        if (loTail == null) loHead = e;
        else loTail.next = e;
        loTail = e;
    } else {
        // 高位链表 → 放到 原索引 + oldCap
        if (hiTail == null) hiHead = e;
        else hiTail.next = e;
        hiTail = e;
    }
} while ((e = next) != null);

// 低位放回原索引，高位放回 原索引+oldCap
if (loTail != null) { loTail.next = null; newTab[j] = loHead; }
if (hiTail != null) { hiTail.next = null; newTab[j + oldCap] = hiHead; }
```

**示例**：容量从 16 扩容到 32
- `hash = 1` → `1 & 16 = 0` → 低位，新位置 = 1(不变)
- `hash = 17` → `17 & 16 = 16 ≠ 0` → 高位，新位置 = 1 + 16 = 17

---

### 5. 红黑树平衡

#### 5.1 红黑树五大性质

1. 节点是红色或黑色
2. 根节点是黑色
3. 所有叶子(NIL)是黑色
4. 红色节点的两个子节点都是黑色(**不能有连续红**)
5. 从任一节点到其每个叶子的所有路径都包含相同数量的黑节点

#### 5.2 balanceInsertion 源码解读

```java
static <K,V> TreeNode<K,V> balanceInsertion(TreeNode<K,V> root, TreeNode<K,V> x) {
    x.red = true;  // 新节点默认红色(不破坏黑高)
    
    for (TreeNode<K,V> xp, xpp, xppl, xppr;;) {
        // Case 1: x 是根节点 → 染黑
        if ((xp = x.parent) == null) {
            x.red = false;
            return x;
        }
        // Case 2: 父黑 或 父为根 → 无需调整
        else if (!xp.red || (xpp = xp.parent) == null)
            return root;
        
        // Case 3: 父红，且父是左孩子
        if (xp == (xppl = xpp.left)) {
            // 3.1 叔红 → 颜色翻转(父/叔变黑，祖父变红，x上移)
            if ((xppr = xpp.right) != null && xppr.red) {
                xppr.red = false;
                xp.red = false;
                xpp.red = true;
                x = xpp;
            }
            // 3.2 叔黑
            else {
                // 3.2.1 LR型 → 先左旋父(转为LL)
                if (x == xp.right) {
                    root = rotateLeft(root, x = xp);
                    xpp = (xp = x.parent) == null ? null : xp.parent;
                }
                // 3.2.2 LL型 → 父变黑，祖父变红，右旋祖父
                if (xp != null) {
                    xp.red = false;
                    if (xpp != null) {
                        xpp.red = true;
                        root = rotateRight(root, xpp);
                    }
                }
            }
        }
        // Case 4: 父红，且父是右孩子(对称处理)
        else {
            if (xppl != null && xppl.red) {
                xppl.red = false;
                xp.red = false;
                xpp.red = true;
                x = xpp;
            } else {
                if (x == xp.left) {
                    root = rotateRight(root, x = xp);
                    xpp = (xp = x.parent) == null ? null : xp.parent;
                }
                if (xp != null) {
                    xp.red = false;
                    if (xpp != null) {
                        xpp.red = true;
                        root = rotateLeft(root, xpp);
                    }
                }
            }
        }
    }
}
```

#### ![[Java容器-知识-BASE#HashMap 并发与树化总表]]

#### ![[Java容器-知识-BASE#HashMap 并发与树化总表]]

```java
final void removeTreeNode(HashMap<K,V> map, Node<K,V>[] tab, boolean movable) {
    // ... 使用 prev/next 维护双向链表
    if (root == null || root.right == null || 
        (rl = root.left) == null || rl.left == null) {
        tab[index] = untreeify(map, first);  // 退化为链表
        return;
    }
    // ... 否则红黑树删除并平衡
}
```

---

#### ![[Java容器-知识-BASE#HashMap 面试与流程总表]]

# 七、容器选型指南

> 综合以上实现差异，实际开发中按“接口 → 有序性 → 线程安全 → 特殊需求”四层决策。

### ![[Java容器-知识-BASE#比较视角与速查总表（Java 容器）]]

### ![[Java容器-知识-BASE#容器总复习口诀]]