---
title: "Java后端面试总复习"
date: 2026-09-14
tags:
  - 复习
  - 速查
  - 面试
  - java
---

# Java后端面试总复习

> 按面试考察场景组织的总入口。正文一律 `![[BASE#标题]]` 嵌入 notes/tables/ 的 BASE 大表，**不在此处复制内容**，答案维护以上游 BASE 表为准；指针型问题（面经题干）通过 `[[本文#章节]]` 回链到对应章节。
> 配套：[[字节跳动后端开发面经-27届秋招]]、[[Java 核心知识]]（JVM/微服务深挖稿）、[[Map-12 Java 注解式编程知识体系]]（注解知识点总入口）。

## Java 基础

| 考点 | 答案位置 |
| :--- | :--- |
| JDK / JRE / JVM 区别 | ![[Java基础-知识-BASE#比较视角：JDK vs JRE vs JVM]] |
| JVM 内存区域 | ![[Java基础-知识-BASE#JVM 内存区域]] |
| 四种引用类型 | ![[Java基础-知识-BASE#四种引用类型速查]] |
| String vs StringBuilder vs StringBuffer | ![[Java基础-知识-BASE#比较视角：String vs StringBuilder vs StringBuffer]] |
| 抽象类 vs 接口（JDK 8+） | ![[Java基础-知识-BASE#比较视角：抽象类 vs 接口（JDK 8+）]] |
| 深拷贝 vs 浅拷贝 | ![[Java基础-知识-BASE#比较视角：深拷贝 vs 浅拷贝]] |
| Lambda / Stream 高频 | ![[Java基础-知识-BASE#常用函数式接口速查]]、![[Java基础-知识-BASE#Stream 核心操作速查]] |

课程上游：[[Week-01 JAVA语言基础]]、[[Week-02 JAVA核心知识]]；总表：![[Java基础-知识-BASE#比较视角与速查总表（Java 基础）]]。

## 容器

| 考点 | 答案位置 |
| :--- | :--- |
| ArrayList vs LinkedList vs Vector | ![[Java容器-知识-BASE#比较视角：ArrayList vs LinkedList vs Vector]] |
| HashSet / LinkedHashSet / TreeSet 选型 | ![[Java容器-知识-BASE#比较视角：HashSet vs LinkedHashSet vs TreeSet]] |
| HashMap 核心机制（数据结构/常量/阈值） | ![[Java容器-知识-BASE#HashMap 核心机制总表]] |
| HashMap put 流程与面试考点 | ![[Java容器-知识-BASE#HashMap 面试与流程总表]] |
| ConcurrentHashMap 并发演进 / 树化与反树化 | ![[Java容器-知识-BASE#HashMap 并发与树化总表]] |
| 并发容器选型 | ![[Java容器-知识-BASE#并发容器选型速查]] |
| fail-fast vs fail-safe | ![[Java容器-知识-BASE#比较视角：fail-fast vs fail-safe]] |

课程上游：[[Week-03-01 Java容器基础与实现]]、[[Week-03-02 Java容器进阶与异常处理]]；异常总表：![[Java容器-知识-BASE#比较视角与速查总表（Java 异常）]]。

## 并发与线程池

| 考点 | 答案位置 |
| :--- | :--- |
| 进程 vs 线程 / 同步异步并发并行 | ![[Java并发知识-BASE#比较视角：进程 vs 线程]]、![[Java并发知识-BASE#比较视角：同步 vs 异步 vs 并发 vs 并行]] |
| 线程 6 态 / 创建方式 | ![[Java并发知识-BASE#线程 6 态迁移总表]]、![[Java并发知识-BASE#比较视角：线程创建方式]] |
| synchronized vs ReentrantLock | ![[Java并发知识-BASE#比较视角：synchronized vs ReentrantLock]] |
| volatile vs synchronized | ![[Java并发知识-BASE#比较视角：volatile vs synchronized]] |
| CAS 与 ABA 问题 | ![[Java并发知识-BASE#CAS 与 ABA 问题]] |
| AQS 核心机制 | ![[Java并发知识-BASE#AQS 核心机制]] |
| 死锁四条件与破坏 | ![[Java并发知识-BASE#死锁四条件与破坏]] |
| 线程池七大参数与执行流程 | ![[Java并发知识-BASE#线程池任务执行流程（四步）]] |
| 线程池容量计算（CPU/IO 密集）与 Executors 陷阱 | ![[Java并发知识-BASE#线程池容量计算]] |

课程上游：[[Week-05 并发基础与同步]]、[[Week-04-02 并发底层与运行时]]、[[Map-03 Java 并发核心知识体系]]；总表：![[Java并发知识-BASE#考前速查主表]]。

## JVM

| 考点                       | 答案位置                                                                    |
| :----------------------- | :---------------------------------------------------------------------- |
| JVM 内存区域（含元空间）           | ![[Java基础-知识-BASE#JVM 内存区域]]                                            |
| 堆内存分代                    | ![[Java基础-知识-BASE#JVM 堆内存分代]]                                           |
| 垃圾回收算法对比                 | ![[Java基础-知识-BASE#比较视角：垃圾回收算法对比]]                                       |
| CMS vs G1 vs ZGC / 回收器选型 | ![[Java基础-知识-BASE#比较视角：CMS vs G1 vs ZGC]]、![[Java基础-知识-BASE#常见垃圾回收器速查]] |
| GC 问题定位                  | ![[Java基础-知识-BASE#GC 问题定位速查]]                                           |
| 类加载器 / 双亲委派 / 对象头 / 反射深挖 | [[Java 核心知识]] 模块一                                                       |

## MySQL

| 考点 | 答案位置 |
| :--- | :--- |
| 索引分类与 B+树原理 | ![[SQL数据库知识-BASE#索引体系与查询优化总表]] |
| 聚簇 vs 非聚簇 vs 覆盖索引 | ![[SQL数据库知识-BASE#索引体系与查询优化总表]] |
| 索引失效场景 / EXPLAIN / ICP | ![[SQL数据库知识-BASE#索引体系与查询优化总表]]（失效场景 / EXPLAIN / ICP 见小节） |
| ACID / 隔离级别 / 锁体系 / MVCC | ![[SQL数据库知识-BASE#事务与并发控制总表]] |
| redo log / undo log / binlog 分工 | ![[SQL数据库知识-BASE#日志三兄弟]] |
| 大表深度分页优化 | ![[SQL数据库知识-BASE#大表分页优化方案]] |
| 慢查询排查思路 | ![[SQL数据库知识-BASE#常见 SQL 性能瓶颈根因定位]] |

课程上游：[[Week-06 数据库BASE]]、[[子查询导致索引失效及优化方法]]、[[MySQL 数据库管理完全手册]]；总表：![[SQL数据库知识-BASE#考前速查主表]]。

## Redis

> 答案已迁移至专题：[[Redis 面试专题]]（按"为什么快 → 持久化 → 缓存三大问题 → 一致性 → 底层结构"组织）。

| 考点 | 答案位置 |
| :--- | :--- |
| Redis 为什么快 / IO 多路复用 | [[Redis 面试专题#单线程模型与 IO 多路复用]] |
| RDB vs AOF 持久化与生产搭配 | [[Redis 面试专题#持久化 RDB 与 AOF]] |
| 缓存穿透 / 击穿 / 雪崩 | [[Redis 面试专题#缓存穿透 击穿 雪崩]] |
| 缓存与 DB 一致性 | [[Redis 面试专题#缓存一致性]] |
| 数据结构与过期淘汰 | [[Redis 面试专题#数据结构与过期淘汰]] |

现有可参考：[[Week-10 JAVA微服务]]、[[timeline-04-middleware]]。

## 计算机网络

| 考点 | 答案位置 |
| :--- | :--- |
| TCP vs UDP | ![[IO网络-知识-BASE#比较视角：TCP vs UDP]] |
| TCP 状态机 / 三次握手四次挥手 | ![[IO网络-知识-BASE#TCP 状态机关键风险]] |
| 拥塞控制 | ![[IO网络-知识-BASE#TCP 拥塞控制阶段速查]] |
| HTTP 请求与响应 / 状态码 / 请求头 | ![[Java服务端-知识-BASE#比较视角：HTTP 请求 vs 响应]]、![[Java服务端-知识-BASE#HTTP 状态码分类速查]] |
| HTTPS / TLS 握手 | [[HTTPS 与 TLS 握手]] |
| BIO vs NIO vs AIO | ![[IO网络-知识-BASE#比较视角：BIO vs NIO vs AIO]] |
| 粘包 / 拆包 | ![[IO网络-知识-BASE#粘包/拆包解决方案]] |

课程上游：[[Week-04-01 IO与网络]]、[[HTTP协议与SpringMVC]]；总表：![[IO网络-知识-BASE#I/O 与网络考前速查]]。

## Spring 与 MyBatis

| 考点 | 答案位置 |
| :--- | :--- |
| Bean 生命周期与三级缓存 | ![[Java服务端-知识-BASE#Spring Bean 生命周期与三级缓存]] |
| IoC vs DI vs DL | ![[Java服务端-知识-BASE#比较视角：IoC vs DI vs DL]] |
| AOP 术语 / 代理机制 / 通知类型 | ![[Java服务端-知识-BASE#AOP 核心术语速查]]、![[Java服务端-知识-BASE#比较视角：JDK 动态代理 vs CGLIB]] |
| 声明式事务 / 七大传播特性 | ![[Java服务端-知识-BASE#声明式事务配置速查]]、![[Java服务端-知识-BASE#七大传播特性速查]] |
| Java 注解基础 / 元注解 / 自定义注解 | ![[Java服务端-知识-BASE#Java 注解基础速查]] |
| Spring 核心注解速查 | ![[Java服务端-知识-BASE#Spring 核心注解速查]] |
| 声明式 vs 注解式 vs 约定式配置 | ![[Java服务端-知识-BASE#比较视角：声明式配置 vs 注解式配置 vs 约定式配置]] |
| 注解式编程面试考点 | ![[Java服务端-知识-BASE#注解式编程面试考点]] |
| Spring MVC 请求处理链 | ![[Java服务端-知识-BASE#Spring MVC 请求处理链速查]] |
| resultType vs resultMap / 关联映射 | ![[MyBatis-知识-BASE#比较视角：resultType vs resultMap]] |
| 预编译绑定 vs 字符串拼接（# 与 $） | ![[MyBatis-知识-BASE#比较视角：预编译绑定 vs 字符串拼接]] |
| 动态 SQL / 主键回填 | ![[MyBatis-知识-BASE#动态 SQL 标签速查]]、![[MyBatis-知识-BASE#比较视角：主键回填三方式]] |
| 一级缓存 vs 二级缓存 | ![[MyBatis-知识-BASE#比较视角：一级缓存 vs 二级缓存]] |

课程上游：[[Week-07 MyBatis持久层]]、[[Week-08 JAVA服务端]]；专题：[[MyBatis + Spring AOP 详细教学]]、[[Spring Boot 入门项目依赖解析]]。

### Spring 技术栈设计空间

> 课堂 checklist（根目录草稿 `未命名 2.md` 并入）。核心问题：**谁来创建、装配、销毁对象？** Spring 技术栈各组件分别回答设计空间中的一问。

- [ ] **对象生命周期** —— 谁来创建、装配、销毁对象？
- [ ] **快速整合** —— 如何少写配置把上面各层跑起来？
- [ ] **横切关注点** —— 日志、事务、鉴权如何不入侵业务？
- [ ] **Web 接入** —— 如何接收和响应 HTTP 请求？
- [ ] 如何把对象映射到数据库？

## 项目话术

> 待补：项目深挖题（索引设计、超借加锁、扩容架构、MQ 兜底）逐题话术待整理。

参考：[[面试与职场策略]]、[[后端开发长期主义：从课程笔记到工程能力]]、[[Week-08 Spring+MyBatis 项目练习复盘]]。

## 算法手写

| 考点 | 答案位置 |
| :--- | :--- |
| 数组与字符串算法 | ![[Java基础-知识-BASE#数组与字符串算法速查]] |
| 容器算法典型应用 | ![[Java容器-知识-BASE#容器算法典型应用速查]] |
| 快排（随机 pivot / 双路 / 三路分区） | [[快排]] |
| 归并排序（稳定 / 逆序对变体） | [[归并排序]] |
| 二分查找（lower/upper bound / 旋转数组 / 答案二分） | [[二分查找]] |
| 二叉树遍历（递归 + 迭代 + 层序） | [[二叉树遍历]] |
| 动态规划-爬楼梯（一维 DP 四步模板） | [[动态规划-爬楼梯]] |
| 动态规划-最长子序列（LIS / LCS） | [[动态规划-最长子序列]] |
| 链表题（反转及其变体） | [[算法-反转链表]] |
| 牛客题集 | [[牛客知识点-Java]] |
