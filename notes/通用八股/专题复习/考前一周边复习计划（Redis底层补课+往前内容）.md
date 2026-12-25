---
title: "考前一周边复习计划（Redis底层补课+往前内容）"
date: 2026-10-30
tags:
  - 专题
  - 复习计划
  - Redis
---

# 考前一周边复习计划（Redis 底层补课 + 往前内容）

> 考试：2026-11-08（下周日）。今天 10-30（周五），可自主支配约 6 个半天。
> 背景：10-30 课堂讲 Redis 底层原理，本人上课状态差，需先补课再复习。
> 教师要求：**Redis 及以前的内容全复习**。

## 一、范围界定（先明确“Redis 往前”到底考什么）

按课程推进顺序，Redis 出现在 [Week-10 JAVA微服务](<../../课程BASE/Week-10 JAVA微服务.md>) 模块五。往前 = 模块一~五 + 前面 Week 笔记核心 + BASE 表格。

| 层 | 内容 | 主要载体 | 优先级 |
| :--- | :--- | :--- | :--- |
| 微服务模块五 | Redis 缓存、三大问题、一致性、**底层原理（今天没听）** | [Week-10 JAVA微服务](<../../课程BASE/Week-10 JAVA微服务.md>) 模块五 | ★★★★★ |
| 微服务模块四 | 分布式事务、CAP、TCC/Saga、Seata AT、分布式锁 | [Week-10 JAVA微服务](<../../课程BASE/Week-10 JAVA微服务.md>) 模块四 | ★★★★ |
| 微服务模块三 | OpenFeign、服务间通信、数据水平扩展 | [微服务-Nacos与OpenFeign通讯实战](<微服务-Nacos与OpenFeign通讯实战.md>)、[微服务-分布式开发流程与回归测试](<微服务-分布式开发流程与回归测试.md>) | ★★★★ |
| 微服务模块二 | Nacos 注册发现与配置中心 | [Week-10 JAVA微服务](<../../课程BASE/Week-10 JAVA微服务.md>) 模块二 | ★★★ |
| 微服务模块一 | 网关与负载均衡（Nginx、gateway） | [Nginx配置心智模型与数据流转](<Nginx配置心智模型与数据流转.md>) | ★★★ |
| Week-06/07/08 | 数据库、MyBatis、Spring/SpringMVC/Boot | SQL数据库知识-BASE、MyBatis-知识-BASE、Java服务端-知识-BASE | ★★★★ |
| Week-05 / 04-02 | 并发、锁、CAS/AQS、JVM | Java并发知识-BASE | ★★★ |
| Week-03 | 容器、HashMap、异常 | Java容器-知识-BASE | ★★★ |
| Week-04-01 | IO、NIO、网络 | IO网络-知识-BASE | ★★ |
| Week-01/02 | Java 基础、面向对象 | Week 笔记 | ★★ |
| Week-09 Vue | 前端 | [Week-09 Vue前端](<../../课程BASE/Week-09 Vue前端.md>) | ★（大概率不考，最后扫一遍即可） |

> 判断依据：Redis 在微服务模块五，教师说“Redis 往前”，通常意味着模块一~五 + 微服务依赖的服务端栈（Spring/MyBatis/数据库/并发/容器）。Week-01/02 和 Vue 属于低权重，用零碎时间扫即可。

## 二、Redis 底层补课（今天没听的 60% 内容在这里）

源材料：[Redis底层数据结构详解](<Redis底层数据结构详解.md>)（外部转载，覆盖最全）、[Redis 面试专题](<Redis 面试专题.md>) 的“数据结构与过期淘汰”一节、[Week-10 JAVA微服务](<../../课程BASE/Week-10 JAVA微服务.md>) 模块五源码剖析段。

### 2.1 必背结构（考底层原理几乎必问）

| 结构 | 一句话定位 | 关键点（能口述） |
| :--- | :--- | :--- |
| SDS | 字符串底层 | `len/free/buf`；O(1) 取长度；预分配减少重分配；二进制安全；仍以 `\0` 结尾兼容 C |
| 链表 | 早期 list 底层 | `listNode{prev,next,value}` + `list{head,tail,len}`；双端、无环 |
| dict | 哈希表底层 | `dictht` + `dictEntry`，拉链法解决冲突；`sizemask = size-1` 算索引；类似 JDK7 HashMap |
| 跳表 skiplist | zset 有序部分 | 多层有序链表，上层是下层子集；平均 O(log n)；节点含 `level[]{forward,span}`、`backward`、`score`、`obj` |
| intset | 纯整数 set | 有序数组；`encoding` 决定真实类型；只升级不降级 |
| ziplist → listpack | 小对象紧凑存储 | ziplist 有**连锁更新**问题（`prevlen` 级联扩展）；Redis 7 用 listpack 替代，entry 不自含前驱长度 |
| quicklist | list 底层 | 双向链表 + 每节点一个 listpack/ziplist；兼顾增删与内存局部性 |

### 2.2 五种类型的编码映射（必背表）

| 类型 | 编码 | 切换条件（旧版口径） |
| :--- | :--- | :--- |
| string | int / embstr / raw | 整数用 int；≤32 字节用 embstr（redisObject 与 SDS 连续分配）；>32 用 raw |
| list | quicklist | 现代版本统一 quicklist |
| hash | ziplist / hashtable | 键值长度均 <64 且数量 <512 用 ziplist，配置 `hash-max-ziplist-value/entries` |
| set | intset / hashtable | 全整数且数量 <512 用 intset，配置 `set-max-intset-entries` |
| zset | ziplist / skiplist | 元素 <128 且长度 <64 用 ziplist；否则 skiplist + dict 双结构 |

> 命令：`type key` 看类型，`object encoding key` 看编码。
> 新版补充：Redis 7 起 hash/zset 的小对象编码统一走 listpack，答题时补一句“旧版 ziplist 已被 listpack 取代”即可加分。

### 2.3 必须能画/能说的四条链路

1. **一条命令的执行路径**：客户端连接 → `aeEventLoop` 事件循环 → epoll_wait 拿就绪 fd → 读请求解析 → 执行命令（单线程）→ 写回响应。
2. **为什么单线程还快**：纯内存 + 无锁无上下文切换 + epoll 事件驱动；慢命令（KEYS、大 value）会阻塞整个循环。
3. **持久化**：RDB 是 fork 子进程做快照，恢复快、有丢数据窗口；AOF 追加写命令，`appendfsync=always/everysec/no`；混合持久化 = RDB 头 + 增量 AOF。
4. **过期与淘汰**：惰性删除 + 定期抽样删除；maxmemory 触发 `allkeys-lru / allkeys-lfu / volatile-* / noeviction`。

### 2.4 今天没听的风险点（重点补）

- ziplist **连锁更新**为什么发生、listpack 怎么解决（entry 不再记录前驱长度）。
- 跳表与红黑树/B+ 树的选型对比（为什么 Redis 选跳表做 zset：范围查询天然有序、实现简单、并发友好）。
- embstr 与 raw 的内存布局差异（是否连续分配）。
- `intset` 升级过程三步，以及“为什么不降级”。

## 三、按天计划（10-30 → 11-08）

| 日期 | 时段 | 任务 | 产出/自检 |
| :--- | :--- | :--- | :--- |
| 10-30 周五 | 晚 2h | Redis 底层补课：2.1 结构表 + 2.2 编码表通读并手抄一遍 | 合上书默写七结构定位 + 五类型编码表 |
| 10-31 周六 | 上午 2h | Redis 底层：2.3 四条链路 + 2.4 风险点 | 口述“单线程为什么快”和“RDB vs AOF”，录音回听 |
| 10-31 周六 | 下午 2h | 模块五缓存：三大问题 + 一致性（[Redis缓存三大经典问题：穿透、击穿、雪崩的防御体系与实践方案](<Redis缓存三大经典问题：穿透、击穿、雪崩的防御体系与实践方案.md>)） | 用“发生→预防→挽救”三问各答一遍 |
| 11-01 周日 | 上午 2h | 模块四：分布式事务、CAP、TCC/Saga、Seata AT、Redisson 锁 | 画一张“本地事务 + 全局事务 + undo_log”流程 |
| 11-01 周日 | 下午 1.5h | 模块三：OpenFeign 三步走 + 踩坑 1-6 | 复述四版本演进和三个坑 |
| 11-02 周一 | 晚 1.5h | 模块二 Nacos + 模块一 网关/Nginx | 各写 5 条要点 |
| 11-03 周二 | 晚 1.5h | Week-08 服务端：Spring IoC/AOP/事务、MVC 请求链、Boot | 过 Java服务端-知识-BASE 目录 + 抽查 10 个点 |
| 11-04 周三 | 晚 1.5h | Week-06/07：SQL 索引与事务、MyBatis 映射与动态 SQL | 过两张 BASE 表，补 5 个薄弱点 |
| 11-05 周四 | 晚 1.5h | Week-05/04-02：并发、锁升级、CAS/AQS、线程池、JVM 内存 | 默写锁升级路径 + 线程池七参数 |
| 11-06 周五 | 晚 1.5h | Week-03 容器 + HashMap 源码 + 异常；Week-04-01 IO 网络扫读 | HashMap put 流程口述 |
| 11-07 周六 | 上午 2h | **第一轮总测**：自测题见第四节，闭卷 | 错题标红，回填对应笔记 |
| 11-07 周六 | 下午 1.5h | 错题回炉 + Redis 底层二次默写 | 编码表、七结构、四链路全对为止 |
| 11-08 周日 | 考前 1h | 只看错题清单 + Redis 编码表 + 三大问题口径 | 不再开新内容 |

> 弹性原则：哪天没完成，优先砍 Week-01/02 和 Vue，**不砍 Redis 底层和模块三~五**。

## 四、自测题（11-07 闭卷用）

### Redis 底层（10 题）
1. SDS 相比 C 字符串的三个优势？`free` 字段解决什么问题？
2. 字典的 `sizemask` 作用？扩容时 rehash 是渐进式还是一次性？
3. 跳表的平均查询复杂度？为什么 zset 用跳表而不是红黑树？
4. intset 升级三步？为什么不支持降级？
5. ziplist 连锁更新的触发条件？listpack 如何避免？
6. quicklist 为什么是“链表 + 紧凑数组”的混合体？
7. string 的 int/embstr/raw 三种编码的切换条件？embstr 内存布局特点？
8. hash 和 zset 分别在什么条件下从紧凑编码切到字典/跳表？阈值配置项叫什么？
9. Redis 单线程指什么？为什么还快？哪些命令会阻塞事件循环？
10. RDB 与 AOF 各自缺陷？混合持久化的结构？`appendfsync` 三策略的取舍？

### 微服务与往前（10 题）
1. 缓存穿透/击穿/雪崩分别防什么？各给两个手段。
2. 互斥锁和逻辑过期在击穿场景各牺牲了什么？
3. Cache-Aside 下延迟双删为什么删两次？第二次删失败怎么办？
4. CAP 在微服务里通常怎么取舍？TCC 三阶段分别做什么？
5. Seata AT 模式的 `undo_log` 作用？二阶段如何回滚？
6. OpenFeign 的底层实现原理？Map 跨服务传参为什么会强转失败，正确做法是什么？
7. Nacos 同时承担哪两个职责？配置变更如何推送到客户端？
8. Spring AOP 的代理方式？事务失效的常见原因列三条。
9. HashMap 的 put 流程？树化阈值？为什么容量是 2 的幂？
10. synchronized 锁升级路径？AQS 的核心思想？

## 五、答题口径速记（考场直接套）

- **Redis 为什么快**：内存操作 + 单线程无锁无切换 + epoll 事件循环；慢命令会阻塞。
- **底层结构一句话**：小对象用 listpack/intset 省内存，大 list 用 quicklist，zset 用跳表做范围查询。
- **过期与淘汰**：惰性 + 定期删除；满了按 allkeys-lfu/lru 淘汰，默认 noeviction 直接拒写。
- **三大问题**：穿透=空值缓存 + 布隆过滤器；击穿=互斥锁或逻辑过期；雪崩=随机 TTL + 多级缓存 + 熔断降级。
- **一致性**：先更新 DB 再删缓存 + TTL 兜底；并发高用延迟双删；要解耦上 Canal 订阅 binlog。

## 六、两份课堂实录已就位（2026-11-02 订正）

`[[Week-10 JAVA微服务]]` 模块三、模块五引用的两份课堂实录均已完成整理，可作 2.4 节“Redis 底层原理”的补充材料：

- `手写笔记/2026-10-27 微服务OpenFeign与Redis缓存 课堂笔记整理.md`
- `手写笔记/2026-10-28 SpringCache与Redis数据类型 课堂笔记整理.md`

> 原待办“找同学要 10-28 笔记”已失效，两稿分别于 10-27 / 10-28 五步流水线落地。

---

没事别乱上解析器，对象会没东西，内存泄露也有安全风险。该不查就不查
