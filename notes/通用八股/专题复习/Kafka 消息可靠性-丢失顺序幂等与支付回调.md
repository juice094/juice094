# Kafka 消息可靠性笔记

> 整理自原始笔记。修正了 `acks=0` 的错误表述，合并重复内容，统一时序图风格，补充支付回调场景的完整链路。

---

## 总纲：消息可靠性三问

| 问题 | 本质 | 核心手段 |
|---|---|---|
| 消息会不会丢？ | 三个环节任一失守就丢 | `acks=all` + 多副本 + 手动提交 |
| 消息会不会重复？ | 至少一次语义的必然代价 | 消费端幂等（去重 + 状态机） |
| 消息会不会乱序？ | 跨分区无全局序 | 同 key 同分区 + 同线程串行 |

三者关系：**不丢必然可能重复，保序必然牺牲并发**。没有免费午餐。

---

## 一、消息丢失

### 1.1 acks 三种模式

```mermaid
sequenceDiagram
    participant Pr as 生产者
    participant L as Leader
    participant F as Follower (ISR)

    Note over Pr,F: acks = 0（最快，可能丢）
    Pr->>L: send 消息（不等回复）
    Note right of Pr: 立即返回成功，broker 收没收到不知道

    Note over Pr,F: acks = 1（默认，leader 挂会丢）
    Pr->>L: send 消息
    L-->>Pr: 写入本地成功，立即 ack
    Note right of L: 此时 Follower 可能还没同步
    L->>F: 异步同步（可能失败/延迟）
    Note over L: 若此刻 leader 宕机 → 该消息丢失

    Note over Pr,F: acks = all / -1（最可靠）
    Pr->>L: send 消息
    L->>F: 同步写入
    F-->>L: 副本写入成功
    L-->>Pr: 所有 ISR 确认后才 ack
    Note right of Pr: 任一 ISR 未确认则失败 → 触发 retries
```

> ⚠️ **修正原笔记**：原笔记写「acks=0 保存在硬盘上了」是**错的**。`acks=0` 是根本不等待任何确认，broker 存没存、存哪都不知道。可靠性来源不是「落盘」，而是「副本冗余 + ISR 确认」——Kafka 默认不 fsync。

### 1.2 三个丢失环节与对策

```mermaid
sequenceDiagram
    participant P as 生产者
    participant L as Leader 分区
    participant F as Follower (ISR)
    participant C as 消费者

    Note over P,C: ① 生产者 → Broker（网络/重试不足）
    P->>L: send 消息
    L-->>P: 未收到 / 超时 / 重试耗尽
    Note right of P: ❌ 丢失点1：消息根本没到 broker，或到了但 ack 丢了

    Note over P,C: ② Broker 内部（leader 宕机）
    P->>L: send 消息
    L-->>P: 写入本地即 ack（acks=1）
    L->>F: 异步同步（可能失败/延迟）
    Note over L: ❌ 丢失点2：此刻 leader 宕机，未同步数据丢失

    Note over P,C: ③ Broker → 消费者（提前提交 offset）
    L->>C: poll 返回消息
    C->>C: 业务处理中...
    C-->>L: 自动提交 offset（业务还没成功）
    Note over C: ❌ 丢失点3：处理失败但 offset 已提交，消息永不重放
```

| 环节 | 对策 | 关键参数 |
|---|---|---|
| ① 生产者 | 等所有 ISR 确认 + 失败重试 | `acks=all`、`retries=MAX`、`enable.idempotence=true` |
| ② Broker | 多副本 + 最小同步副本 + 禁止落后选举 | `replication.factor>=2`、`min.insync.replicas>=2`、`unclean.leader.election=false` |
| ③ 消费者 | 处理成功才提交 | `enable.auto.commit=false`、`ack-mode=MANUAL`、DLT 兜底 |

**一句话**：三端全开才叫「不丢」，任何一端单独开都只是降低概率。

---

## 二、消息顺序

### 2.1 顺序的三个级别

```mermaid
sequenceDiagram
    participant P as 生产者
    participant K as Partition
    participant C as 消费线程池

    Note over P,C: ① 正确：key 路由 + 同 key 同线程串行
    P->>K: send(key=orderId-001) 创建
    P->>K: send(key=orderId-001) 支付
    Note right of K: 同 key hash 到同一分区，offset 递增有序
    K-->>C: 同组内该分区只给一个 consumer
    C->>C: orderId-001 hash → Queue0 → 线程0 串行
    Note right of C: 同 key 串行有序，不同 key 并行保吞吐

    Note over P,C: ② 错误：多线程直接并发处理同一分区
    K-->>C: 创建 和 支付 同时丢给线程A/B
    Note right of C: ❌ 线程B 先跑完 → 支付先于创建，乱序

    Note over P,C: ③ 代价：热点倾斜 + 内存队列未消费完宕机
    P->>K: 热门 key 全落 P0，冷门散落 P1/P2
    Note right of K: P0 成瓶颈，单分区吞吐=整体上限
    Note over C: 内存 Queue 未处理完进程崩溃 → 消息丢<br/>对策：队列消费完再 ack，未 ack 重启重放 → 需幂等
```

### 2.2 核心规则

| 级别 | 能否保证 | 手段 |
|---|---|---|
| 分区内有序 | ✅ 天然保证 | offset 递增 |
| 同 key 跨分区有序 | ✅ 保证 | Producer 用业务键当 key，同 key 落同分区 |
| topic 全局有序 | ❌ 做不到 | 只能单分区，吞吐锁死 |

**消费端多线程的正确姿势**：预分配 N 个内存 Queue，按 key 哈希入队，N 个线程各自消费一个 Queue。**同 key 串行，不同 key 并行**。

**两个代价**：
- **热点**：热门 key 集中到单分区，该分区吞吐决定整体上限
- **内存队列可靠性**：进程崩溃会丢内存队列里的消息，对策是队列消费完再 ack（但可能重复，需幂等兜底）

> 面试追问：全局有序怎么做？→ 单分区，代价是并发度=1。多分区之间有序？→ Kafka 做不到，需业务层全局排序。

---

## 三、消息幂等（不重复消费）

### 3.1 为什么会重复

「至少一次」语义下，ack/offset 提交可能因网络故障、消费者宕机未到达 MQ，MQ 认为未消费而**再次投递**。重复不可避免，只能在消费端幂等。

### 3.2 幂等三板斧

| # | 手段 | 实现 | 适用 |
|---|---|---|---|
| ① | **全局唯一 ID 去重** | 生产者生成 msgId（雪花算法），消费端查去重记录 | 通用 |
| ② | **数据库唯一约束** | 消息消费记录表以 msg_id 建唯一索引，重复插入捕获异常 | 强可靠 |
| ③ | **状态机校验** | 只允许合法状态流转（PAID→SHIPPED），非法状态丢弃 | 有状态业务 |

**天然幂等的操作**：Redis `set`、按主键的 `update`、删除类操作——可放心重试。

**雪花算法**：64 位 long = 1 位符号 + 41 位时间戳 + 10 位机器 ID + 12 位序列号。本地生成、趋势递增、性能高，是互联网主流方案。

### 3.3 幂等消费时序

```mermaid
sequenceDiagram
    participant T as 测试用例
    participant C as Consumer
    participant S as Store（去重+状态机）
    participant B as 业务处理

    Note over T,B: ① msgId 去重：同一条消息投递两次
    T->>C: consume([m-1, m-1])
    C->>S: tryMarkProcessed(m-1)
    S-->>C: true（首次）
    C->>B: handleBusiness(m-1)
    Note right of B: [业务] 处理成功 m-1
    C->>S: tryMarkProcessed(m-1)
    S-->>C: false（已存在）
    Note right of C: [去重] 跳过重复消息 m-1<br/>processedCount=1，业务只执行一次

    Note over T,B: ② 状态机：SHIPPED 之后收到回退到 PAID
    T->>C: consume([m-1 PAID])
    C->>S: allowTransition(o-1, PAID)
    S-->>C: true（CREATED→PAID）
    T->>C: consume([m-2 SHIPPED])
    C->>S: allowTransition(o-1, SHIPPED)
    S-->>C: true（PAID→SHIPPED）
    T->>C: consume([m-3 PAID])
    C->>S: allowTransition(o-1, PAID)
    S-->>C: false（PAID 不是 SHIPPED 的下一步）
    Note right of C: [状态机] 非法流转，丢弃<br/>当前仍为 SHIPPED，状态不变

    Note over T,B: ③ 坏消息：不阻塞同批后续
    T->>C: consume([not-a-json, m-1 PAID])
    C->>C: objectMapper.readValue(not-a-json)
    Note right of C: 抛 JsonParseException → catch → continue<br/>（日志里的那坨堆栈就是这里）
    C->>S: tryMarkProcessed(m-1)
    S-->>C: true
    C->>B: handleBusiness(m-1)
    Note right of B: [业务] 处理成功 m-1<br/>坏消息跳过，好消息照常
```

**三个易混点**：
- ① 去重和 ② 状态机是**两道独立闸门**：msgId 新的（去重放行）+ 状态非法（状态机拦截）→ 两道都过才执行业务
- ② 拦截不是回滚，是「根本没写」，`currentStatus` 不变
- ③ 坏消息 `continue`，不影响同批后续

### 3.4 生产级注意

| 问题 | 现状（演示版） | 生产要求 |
|---|---|---|
| 去重 + 业务事务 | 两步，中间失败会「标记了没处理」 | 同一个 `@Transactional` |
| 并发同一 msgId | `newKeySet().add()` 原子 | DB 唯一索引 / Redis `SETNX` |
| 去重表膨胀 | 无清理 | 按对账周期设 TTL |
| 测试并发验证 | 未做 | `CyclicBarrier` 并发调用 100 次，断言只有一个成功 |

> 追问：exactly-once 等于不用幂等吗？→ **不等于**。事务只保证端到端读写原子性，业务写 DB 仍需自己幂等。

---

## 四、轮询 vs 推送

```mermaid
flowchart LR
    Q{"投递模型"}
    Q -->|"Push 推送"| P["Broker 主动推<br/>如 RocketMQ push"]
    Q -->|"Pull 拉取"| L["消费者主动拉<br/>Kafka 就是这个"]

    P --> P1["✅ 实时性高<br/>❌ 消费者处理不过来时<br/>被大量推送压垮"]
    L --> L1["✅ 消费者按节奏拉<br/>天然背压<br/>❌ 空轮询有开销"]

    style L fill:#d5e8d4
```

| 角度 | 结论 | 说明 |
|---|---|---|
| 业务 | 轮询好 | 消费者控制节奏，不会被压垮 |
| 资源消耗 | 推送好 | 省掉空轮询开销，但积压时反而更糟 |
| 本质 | **Kafka 是拉** | `@KafkaListener` 是容器后台 `poll()` 后回调，不是 broker 主动推 |

**系统开销不是越低越好**——要看瓶颈在哪。积压场景下推送把压力转移到消费者内存，比空轮询更危险。

---

## 五、RocketMQ 对比（速查）

| 维度 | Kafka | RocketMQ |
|---|---|---|
| 不丢 | `acks=all` + 副本 + 手动提交 | 同步发送 + 同步刷盘 + 主从 + 手动 ack |
| 顺序 | 同 key 同分区 | 同 key 选同一 MessageQueue，收发单线程 |
| 重试 | `retries` + DLT | 消费失败进 `%RETRY%`，18 次后进 `%DLQ%` |
| 堆积 | 扩容 consumer（受分区数限制） | consumer 与 queue 不对等时，建临时 topic 做「搬运工」分流 |
| 消息过期 | 按 `retention.ms` 删除 | 只有 commitLog 删除才消失，不因超时丢 |

**RocketMQ 堆积四板斧**：定位原因 → 扩容 consumer → consumer/queue 不对等时建临时 topic 搬运 → 修 bug 后恢复原链路。

---

## 六、实战：微信支付回调的幂等

### 6.1 完整链路

```mermaid
sequenceDiagram
    participant U as 客户端
    participant S as 商户服务器
    participant W as 微信支付
    participant DB as 订单库

    Note over U,DB: 下单与预支付
    U->>S: 1. 下单请求
    S->>W: 2. 统一下单（金额、订单号）
    W-->>S: 3. 返回 prepay_id
    S-->>U: 4. 返回 prepay_id，拉起付款页
    U->>W: 5. 用户输密码，微信扣款

    Note over U,DB: 回调通知（可能重复）
    W->>S: 6. 回调通知（HTTP POST，带签名）
    S->>S: 验签 + 幂等校验
    S->>DB: 更新订单状态 = PAID
    S-->>W: 返回 success
    Note over W,S: ❌ 若未及时收到 success，微信会重发 → 第 6 步重复执行

    Note over U,DB: 客户端查询
    U->>S: 7. 查询订单状态
    S->>DB: 查订单
    DB-->>S: 已支付
    S-->>U: 8. 付款成功
```

### 6.2 第 6 步为什么会重复

- 微信回调是 **HTTP 通知**，商户返回 `success` 才算送达
- 网络抖动、商户处理超时、返回非 `success` → 微信**按策略重发**（多次）
- 重发的是**同一条业务消息**，但 HTTP 请求可能是新的

**后果**：订单状态被重复更新、库存被重复扣减、积分被重复发放——**资损**。

### 6.3 幂等设计

| 手段 | 实现 | 说明 |
|---|---|---|
| **唯一键去重** | `订单号 + 回调类型` 建唯一索引 | 重复回调插入冲突 → 捕获后直接返回 `success` |
| **状态机** | 只允许 `UNPAID → PAID` | 已是 `PAID` 再收到回调，直接返回 `success`，不重复处理 |
| **同事务** | 更新订单 + 写去重记录在同一本地事务 | 防止「标记了没处理」或「处理了没标记」 |

**关键点**：重复回调**不能返回错误**，必须返回 `success`，否则微信会一直重发。

### 6.4 回调安全（原笔记末尾内容整理）

| 问题 | 说明 |
|---|---|
| 回调地址敏感性 | 回调 URL 属于敏感信息，不应明文暴露在公网文档/前端 |
| 现实约束 | 本质仍在公网传输，靠**签名**而非「藏地址」保证安全 |
| 验签机制 | 微信生成 API key，商户保存；回调带 `sign`，商户用 key 验签 |
| key 管理 | key 仅可见一次，丢失自负；泄露等于别人能伪造回调 |
| 验签内容 | 按规则拼接明文参数 → 用 key 计算签名 → 与回调 `sign` 比对 |

**流程**：收到回调 → 验签（防伪造）→ 幂等校验（防重复）→ 处理业务 → 返回 `success`。

---

## 七、一句话记忆

```text
不丢：acks=all + 副本>=2 + min.insync.replicas>=2 + 手动提交
不乱：同 key 同分区 + 同 key 同线程串行
不重：msgId 去重 + 唯一索引 + 状态机，且与业务同事务
支付：验签 → 幂等 → 处理 → 返回 success，重复回调也必须回 success
```

