---
title: "Redis底层原理 补课讲解稿"
date: 2026-10-30
tags:
  - 专题
  - Redis
  - 补课
---

# Redis 底层原理 补课讲解稿

> 2026-10-30 课堂未有效听讲，课后自学整理。配合 [Redis底层数据结构详解](<Redis底层数据结构详解.md>) 与 [Redis 面试专题](<Redis 面试专题.md>) 使用。

## 0. 总纲

每个键值对是一个 redisObject：`type`（4 位，类型）、`encoding`（4 位，编码）、`ptr`（指向底层结构）、`refcount`、`lru`。

两个查看命令：`type key`、`object encoding key`。

**两个答案**：用户视角 5 种类型（string/list/hash/set/zset，另有 Stream/bitmap/HLL/GEO 扩展）；实现视角 7 种底层结构（SDS、dict、skiplist、intset、ziplist/listpack、quicklist、早期双端链表）。

type 决定能执行什么命令，encoding 决定内存怎么存、操作多快。同一 type 随规模切换 encoding，是 Redis 省内存的核心手法。

## 1. SDS

C 字符串三宗罪：求长度 O(n)、拼接不检查容量会溢出、非二进制安全。

结构（按长度分 sdshdr5/8/16/32/64，用不同宽度存 len 省内存）：`uint8_t len`、`uint8_t alloc`、`unsigned char flags`、`char buf[]`。

- O(1) 取长度：读 len
- 杜绝溢出：API 内检查 alloc
- 二进制安全：用 len 判结束，`\0` 只为兼容 C 函数

**扩容**：len < 1MB 时 alloc = 2*len；len >= 1MB 时 alloc = len + 1MB；缩短不立即缩容（惰性释放）。目的：减少系统调用。

用在哪：所有 key、string 的 value、AOF buffer、客户端输入缓冲区。

## 2. dict

用在：hash 大对象、**整个键空间 db.dict**、过期字典 db.expires、zset 的 score 索引。

三层结构：`dictEntry`（key/value/next 拉链）→ `dictht`（table/size/sizemask/used）→ `dict`（ht[2] + rehashidx）。

- size 取 2 的幂：`hash & sizemask` 代替取模
- 冲突：拉链 + **头插**（无尾指针，头插 O(1)）

**渐进式 rehash**：

- 触发：负载因子 used/size。扩容在无 BGSAVE 时 >=1，fork 期间 >=5；收缩 <0.1
- 流程：ht[1] 分配 → rehashidx=0 → 每次增删改查顺带搬一个桶 → 搬完释放 ht[0]
- 期间：查找先 ht[0] 后 ht[1]；新增只写 ht[1]；删除两边都删
- **为什么渐进**：一次性搬百万 key 会阻塞单线程

对比 JDK7 HashMap：都是数组+拉链；JDK8 尾插+树化，Redis 一直头插不树化，且 rehash 是渐进式。

## 3. skiplist

**只用于 zset**。

节点：`ele`、`score`、`backward`、`level[]{forward, span}`。跳表：`header`、`tail`、`length`、`level`。

- 层高随机，晋升概率 1/4，最大 32 层
- **span 是 Redis 特有**，让 ZRANK 能 O(log n) 算排名
- 查询：forward->score < 目标则前进，否则下降层；平均 O(log n)
- 排序：先 score，相同比 ele 字典序

**为什么不用红黑树**：范围查询天然有序、实现简单、缓存友好。

## 4. intset

使用：set 全整数且数量 <= `set-max-intset-entries`（默认 512）。

结构：`encoding`、`length`、`contents[]`。有序数组，二分 O(log n)，插删 O(n)。

**升级三步**：① 按新编码重分配；② 原有元素**从后往前**转类型放正确位置；③ 插入新元素保持有序。

**为什么不降级**：避免反复升降，实现简单，用内存换复杂度。

## 5. ziplist 到 listpack

ziplist 布局：`<zlbytes><zltail><zllen><entry>...<zlend>`。entry：`<prevlen><encoding><content>`。prevlen < 254 用 1 字节，>= 254 用 5 字节。

**连锁更新**：e1 长度 253→254，prevlen 从 1 涨到 5 字节，e1 总长 +4；若 e2 记录的 prevlen 恰好是 253，e2 也涨……最坏 O(n²)。这是 ziplist 的真正缺陷，不是慢。

**listpack**：entry 改为 `<encoding><data><backlen>`，记录**自己的长度**而非前驱长度。别人变长不传染，连锁更新消失。Redis 7.0 起 hash/zset 小对象改 listpack，配置项 `hash-max-listpack-*`。

## 6. quicklist

双向链表 + 每节点装一个 listpack。兼顾链表 O(1) 头尾操作与 listpack 紧凑局部性。`list-max-listpack-size` 控制节点大小（正数元素个数，负数字节档位如 -2 即 8KB）；`list-compress-depth` 中间节点 LZF 压缩。

## 7. 编码映射表

| 类型 | 编码 | 切换条件 |
| :--- | :--- | :--- |
| string | int | 整数且在 long 范围，未被 APPEND/SETRANGE 改过 |
| string | embstr | 长度 <= 44 字节 |
| string | raw | 长度 > 44 字节 |
| list | quicklist | 一直 |
| hash | listpack | field/value 均 <=64 且 field 数 <=512 |
| hash | hashtable | 超过任一阈值 |
| set | intset | 全整数且数量 <=512 |
| set | hashtable | 否则（7.2+ 中间档 listpack） |
| zset | listpack | 元素 <=128 且 member <=64 |
| zset | skiplist | 超过任一阈值 |

**embstr 的 44**：redisObject 16 + SDS 头 3 + `\0` 1 = 20，jemalloc 64 字节 size class，64-20 = 44。embstr 把 redisObject 与 SDS 放**同一块连续内存**，只分配一次；raw 分两次。embstr 只读，APPEND 即转 raw。

## 8. 单线程与 epoll

- 单线程指网络 IO + 命令执行；Redis 6 的 IO 线程只管网络读写
- 快在三件事：纯内存、无锁无上下文切换、epoll 事件驱动
- 事件循环 aeEventLoop：epoll_wait 拿就绪 fd → 读 → 执行 → 写回
- 慢命令（KEYS、大 value）阻塞整个循环

## 9. 持久化

- RDB：fork 子进程快照；恢复快文件小；丢数据窗口大、COW 内存风险
- AOF：追加写命令；可靠；文件大恢复慢；appendfsync 为 always/everysec/no
- 混合持久化（4.0+）：前半 RDB 后半增量 AOF

## 10. 过期与淘汰

- 过期：惰性删除（访问时检查）+ 定期删除（周期抽样）
- 淘汰：maxmemory 触发 allkeys-lru / allkeys-lfu / volatile-* / noeviction 等 8 种；默认 noeviction 拒写

## 11. 易错点清单

1. 把 5 种类型和 7 种底层结构混着说
2. 认为跳表用于所有有序场景——只用于 zset
3. 记不住 embstr 44 字节及其原因
4. 以为 ziplist 缺陷是慢，实际是连锁更新的 O(n²) 写放大
5. 以为 listpack 记录前驱长度——它记录自己的长度
6. 以为 rehash 一次性——dict 是渐进式
7. 以为 span 是普通跳表概念——它是 Redis 为 ZRANK 加的
