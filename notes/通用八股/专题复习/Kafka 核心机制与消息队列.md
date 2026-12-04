# Kafka 核心机制与消息队列笔记

> 整理自原始笔记。修正了 HW 与 `isolation.level` 对应关系的错误表述（默认是 `read_uncommitted`），合并零散重复内容，用图替代纯文字描述机制。

---

## 总纲：一条消息从生产到消费，要回答五个问题

| 问题 | 核心答案 | 对应章节 |
|---|---|---|
| 为什么用 MQ？ | 解耦、异步、削峰 | 一 |
| Kafka 为什么快？ | 顺序写、PageCache、零拷贝、批量 | 二 |
| 怎么保证高可用？ | 副本 + ISR + Leader 选举 | 三 |
| 消费者能读到哪？ | 高水位 HW | 四 |
| 怎么保证不丢不重？ | acks=all + 多副本 + 手动提交 + 幂等 | 五 |

---

## 一、消息队列：为什么用、有什么坑

### 1.1 三大场景

| 场景 | 做法 | 收益 |
|---|---|---|
| **解耦** | A 只发 MQ，谁需要谁消费 | 新增/下线消费方不改 A 的代码 |
| **异步** | 非核心流程（短信、积分、日志）走 MQ | 主链路只写库 + 发消息，响应从 ~950ms 降到 ~8ms |
| **削峰** | 突发 5k/s 先排队，系统按 2k/s 匀速拉 | 避免压垮数据库 |

**典型链路**：秒杀下单核心同步完成（~20ms），扣库存后的短信/积分/索引同步全走 MQ。

### 1.2 三个代价（面试必答）

| 代价 | 说明 | 应对 |
|---|---|---|
| **可用性降低** | MQ 挂了整条链路受影响 | MQ 集群高可用、降级预案 |
| **复杂度提高** | 重复消费、顺序、积压、可靠传输都要自己解决 | 幂等 + 顺序 key + 监控 |
| **一致性问题** | 请求已返回成功，下游有的写库成功有的失败 | 本地消息表 / 事务消息 / 对账补偿 |

> ⚠️ **强一致实时场景不适合 MQ**，比如支付扣款主流程。秒杀下单核心、银行转账核心都应该同步完成。

### 1.3 选型对比

| MQ | 语言 | 吞吐 | 特点 | 适用 |
|---|---|---|---|---|
| ActiveMQ | Java | 万级 | 功能完备、社区弱、有丢数据概率 | 遗留项目，新项目不选 |
| RabbitMQ | Erlang | 万级 | **微秒级延迟**、复杂路由（多 exchange） | 中小团队、延迟敏感 |
| RocketMQ | Java | **10 万级** | topic 上千级吞吐下降小、支持事务消息、可调优到 0 丢失 | 大流量核心链路 |
| Kafka | Scala | 10 万级 | topic 过多吞吐下降明显、日志/大数据事实标准 | 日志采集、流处理 |

**选型口诀**：中小团队 RabbitMQ；大流量业务 RocketMQ；日志/大数据 Kafka。

> 追问：延迟敏感为什么不用 Redis？——Redis 是缓存不是 MQ，没有持久化保证、没有消费组语义、没有重试/死信，只能当轻量队列用。

---

## 二、Kafka 高性能的四个支点

### 2.1 顺序写磁盘

```text
随机写：磁头来回寻道 → 慢
顺序写：追加到 log 文件末尾 → 机械盘免寻道，SSD 免写放大，OS 可预读+合并写
```

Kafka 消息**天生是追加写**，日志只需要记录长度和偏移量，一次计算就能定位，不需要 B+ 树那种随机 IO。

### 2.2 PageCache（OS 页缓存）

```mermaid
flowchart LR
    P["生产者写消息"] --> PC["PageCache<br/>（OS 页缓存）"]
    PC -->|"OS 异步刷盘"| D["磁盘"]
    C["消费者读消息"] -->|"优先命中"| PC
    PC -.->|"未命中"| D
    style PC fill:#d5e8d4
```

- 写消息**先写 PageCache**，由 OS 异步刷盘，不阻塞
- 读消息**优先命中 PageCache**，不需要读磁盘
- 数据在**堆外**，JVM 零 GC 压力
- **代价**：PageCache 启动时非常吃内存，Kafka 默认堆只要 2G 但机器内存要给足

### 2.3 零拷贝（Zero Copy）

**传统读写**（4 次拷贝 + 4 次上下文切换）：

```text
磁盘 → 内核缓冲区 → 用户态缓冲区 → Socket 缓冲区 → 网卡
       （DMA）      （CPU copy）    （CPU copy）  （DMA）
```

**零拷贝**（`sendfile` / `FileChannel.transferTo`，2 次拷贝 + 2 次切换）：

```text
磁盘 → 内核缓冲区 ──────────────► 网卡
       （DMA）         （DMA，内核态直发）
```

省掉了「内核态→用户态→内核态」的两次拷贝和上下文切换。

**Kafka 的两处零拷贝**：

| 位置 | 机制 | 为什么 |
|---|---|---|
| **日志数据发送** | `transferTo`（sendfile） | 大块数据直接送网卡，收益最大 |
| **索引文件** | `mmap`（内存映射） | 索引小、访问频繁、随机读多 |

**⚠️ 启用 SSL 后无法零拷贝**——加密必须在用户态做，数据必须先拷到用户态，零拷贝失效。这是 SSL 会显著降低吞吐的原因。

### 2.4 为什么日志不用 mmap（面试高频）

| 原因 | 说明 |
|---|---|
| **创建/销毁开销不确定** | mmap 建立映射的代价因 OS 而异，高开销会抵消收益 |
| **日志长度不确定** | mmap 需要预知映射空间，日志是持续追加的，无法预分配 |
| **PageCache 已足够** | 日志是纯顺序读写，PageCache 天然高效，不需要 mmap |

**结论**：**索引适合 mmap（小而固定），日志适合 sendfile（大而流式）**。这是 Kafka 刻意的取舍，不是随便选的。

### 2.5 批量 + 分区

| 层 | 机制 | 参数 |
|---|---|---|
| Producer | 攒批发送 | `batch.size`、`linger.ms` |
| Consumer | 批量拉取 | `fetch.min.bytes`、`fetch.max.wait.ms` |
| Broker | 分区打散并行读写 | `num.partitions` 分布到多 broker |

> **面试题**：网卡 1GB、机械盘，怎么扛 100 万 TPS？
> 答：分区打散并行度 + PageCache 命中大部分读 + sendfile 零拷贝 + 批量压缩（lz4/snappy），磁盘只承担缓存未命中的顺序读。**本质是空间换时间**。

---

## 三、Kafka 高可用：副本与 ISR

### 3.1 副本机制

```mermaid
flowchart LR
    P["Producer"] -->|"只写 Leader"| L["Partition Leader"]
    L -->|"同步"| F1["Follower 1"]
    L -->|"同步"| F2["Follower 2"]
    C["Consumer"] -->|"只读 Leader"| L
    style L fill:#ffe6cc
```

- 每个 partition 的数据同步到多台 broker 形成**副本**
- 所有副本选一个 **Leader**，生产者和消费者**只跟 Leader 交互**
- Follower **主动从 Leader 拉取**数据同步（不是 Leader 推）

> 0.8 版本之前没有副本机制，broker 宕机其上的 partition 直接不可用。

### 3.2 ISR / OSR / AR

| 术语 | 全称 | 含义 |
|---|---|---|
| **AR** | Assigned Replicas | 所有副本 = ISR + OSR |
| **ISR** | In-Sync Replicas | 与 Leader 保持同步的副本集合，由 Leader 维护 |
| **OSR** | Out-of-Sync Replicas | 同步滞后被踢出的副本 |

**ISR 收缩/扩张规则**：
- Follower 同步延迟 > `replica.lag.time.max.ms`（默认 30s）→ 踢出 ISR 进 OSR
- Follower 追上 Leader → 重新加入 ISR

**`acks=all` 时，只有 ISR 中所有副本 ack 才算 commit**。ISR 只剩 Leader 一个时，`acks=all` 退化成 `acks=1` 的效果。

### 3.3 Leader 选举

由 **Controller** 完成，4 种触发场景：

| 场景 | 策略 |
|---|---|
| `OfflinePartition` | 分区上线 |
| `ReassignPartition` | 副本重分配 |
| `PreferredReplicaPartition` | 优先 Leader 选举（AR 中第一个副本） |
| `ControlledShutdownPartition` | Broker 正常关闭 |

**共同思想**：从 AR 中选**第一个在 ISR 里的副本**当新 Leader。选 ISR 里的，是为了保证新 Leader 数据不落后。

### 3.4 为什么不支持读写分离

| 原因 | 说明 |
|---|---|
| **延迟高** | 主从同步要经过「主磁盘 → 网络 → 从磁盘」，比直接读主慢 |
| **一致性窗口** | 从库数据可能落后主库，读到旧数据 |

> 2.4 起 Follower 可有限度提供读服务（`replica.fetch.wait.max.ms` 等参数控制），但主流仍是读写都走 Leader。

---

## 四、高水位 HW（核心）

### 4.1 三个 offset 概念

| 术语 | 符号 | 含义 |
|---|---|---|
| **Log End Offset** | LEO | 当前副本最后一条消息的 offset + 1（下一条写入位置） |
| **High Watermark** | HW | 已成功复制到**所有 ISR 副本**的最后一条消息 offset + 1（消费者可见边界） |
| **Last Stable Offset** | LSO | 事务场景中已提交事务的最大 offset（LSO ≤ HW） |

**关键理解**：**HW 是「消费者能看到哪」的边界，LEO 是「数据写到哪」的位置**。两者之差就是「已写入但还未安全复制」的消息。

### 4.2 HW 更新机制

```mermaid
sequenceDiagram
    participant P as Producer
    participant L as Leader
    participant F as Follower

    P->>L: 发消息 offset=N
    L->>L: 本地写入，LEO=N+1
    F->>L: FetchRequest（当前 offset=M）
    L-->>F: 返回消息 [M, HW]
    F->>F: 写入消息，更新自己的 LEO
    F->>L: 下次 Fetch 携带新 offset
    L->>L: 收到 Follower 的新 offset 后<br/>重算 HW = min(所有 ISR 的 LEO)
    Note right of L: HW 推进后，新消息才对消费者可见
```

**计算公式**：

```text
HW = min(Leader_LEO, Follower1_LEO, Follower2_LEO, ...)  // 只看 ISR 内的
```

**示例**：

```text
Leader LEO = 10
Follower1 LEO = 9
Follower2 LEO = 8
→ HW = 8
```

### 4.3 HW 对消费者的影响

```text
分区日志示例：
Offset:  0   1   2   3   4   5   6   7   8
消息：   M1  M2  M3  M4  M5  M6  M7  M8
                    ↑           ↑
                  HW=5        LEO=8

消费者：
- 可消费 offset 0~4（HW 之前）
- offset 5~7 不可见（HW 之后，还在同步中）
```

### 4.4 `isolation.level`：能不能看到未提交消息

| 配置 | 可见范围 | 说明 |
|---|---|---|
| **`read_uncommitted`（默认）** | ≤ LEO | 能读到未提交事务的消息，性能高 |
| `read_committed` | ≤ LSO | 只读已提交事务的消息，事务场景必须用 |

> ⚠️ **修正原笔记**：原文写「`read_committed` 是默认」是**错的**。Kafka 默认 `read_uncommitted`。只有用事务消息时才必须改成 `read_committed`，否则会读到未提交事务的消息。

### 4.5 HW 与 ISR 的关系

| 关系 | 说明 |
|---|---|
| HW 只由 ISR 内的 LEO 决定 | OSR 副本不参与 HW 计算 |
| ISR 收缩 → HW 可能停滞 | ISR 只剩 Leader 时，HW = Leader LEO，但此时已无「多副本确认」的保护 |
| Follower 重启 → 从 HW 开始同步 | 不是从 LEO，因为 HW 之前的数据已被确认安全 |

**排查场景**：监控发现某 partition **ISR 只剩 Leader 一个** → Follower 同步严重落后或宕机 → 一旦 Leader 所在 broker 也挂，**直接丢数据** → 立即检查 broker 和网络。

### 4.6 Leader Epoch 解决什么问题

**问题**：HW 可能**回滚**导致数据不一致。

**场景**：
1. Leader A 有消息 M1~M10，HW=10，Follower B 同步到 M8（HW=8）
2. A 挂，B 当选新 Leader，HW 从 10 回退到 8
3. A 恢复后作为 Follower，从 B 拉取，**M9~M10 被截断**（认为它们是未提交的）
4. 但 M9~M10 可能已经被某些消费者看到了 → **数据不一致**

**解决**：引入 **Leader Epoch**（每次 Leader 变更 +1），副本记录 `(epoch, offset)`。新 Leader 上任时，Follower 按 epoch 判断哪些数据该保留、哪些该截断，**不再依赖 HW 回滚**。

### 4.7 监控与诊断

```bash
# 查看分区 HW 和 LEO
kafka-run-class.sh kafka.tools.GetOffsetShell \
  --broker-list localhost:9092 \
  --topic test-topic \
  --time -1

# 查看副本同步状态
kafka-topics.sh --describe \
  --bootstrap-server localhost:9092 \
  --topic test-topic
# 关键字段：Leader: 1 Replicas: 1,2,3 Isr: 1,2
# Isr 少了 3 → 副本 3 已掉出 ISR
```

**关键指标**：
- `UnderReplicatedPartitions`：ISR 少于副本数的分区数，正常应为 0
- `IsrShrinksPerSec` / `IsrExpandsPerSec`：ISR 收缩/扩张频率，频繁变化说明副本同步不稳定
- HW 推进速度：长期不推进说明 ISR 有问题

---

## 五、消息丢失与可靠性三端

### 5.1 acks 三种模式

```mermaid
sequenceDiagram
    participant P as 生产者
    participant L as Leader
    participant F as Follower (ISR)

    Note over P,F: acks = 0（最快，可能丢）
    P->>L: send 消息（不等回复）
    Note right of P: 立即返回成功，broker 收没收到不知道

    Note over P,F: acks = 1（默认，leader 挂会丢）
    P->>L: send 消息
    L-->>P: 写入本地成功，立即 ack
    Note right of L: 此时 Follower 可能还没同步
    L->>F: 异步同步（可能失败/延迟）
    Note over L: 若此刻 leader 宕机 → 该消息丢失

    Note over P,F: acks = all / -1（最可靠）
    P->>L: send 消息
    L->>F: 同步写入
    F-->>L: 副本写入成功
    L-->>P: 所有 ISR 确认后才 ack
    Note right of P: 任一 ISR 未确认则失败 → 触发 retries
```

### 5.2 三端对策

| 环节 | 对策 | 参数 |
|---|---|---|
| ① 生产者 | 等所有 ISR + 重试 + 幂等 | `acks=all`、`retries=MAX`、`enable.idempotence=true` |
| ② Broker | 多副本 + 最小同步副本 + 禁止落后选举 | `replication.factor>=3`、`min.insync.replicas>=2`、`unclean.leader.election=false` |
| ③ 消费者 | 处理成功才提交 + 幂等 | `enable.auto.commit=false`、`ack-mode=MANUAL`、去重表/状态机 |

**订单场景 0 丢失完整配置**：

```properties
# Producer
acks=all
retries=Integer.MAX_VALUE
enable.idempotence=true

# Topic
replication.factor=3
min.insync.replicas=2

# Consumer
enable.auto.commit=false
ack-mode=MANUAL
# 业务以订单号去重
```

### 5.3 重复消费与幂等

**为什么会重复**：至少一次语义下，ack/offset 提交可能因网络故障、消费者宕机未到达 MQ，MQ 认为未消费而重投。

**幂等三板斧**：

| 手段 | 实现 | 适用 |
|---|---|---|
| 全局唯一 ID 去重 | 雪花算法生成 msgId，查去重表 | 通用 |
| 数据库唯一约束 | `msg_id` 建唯一索引，冲突捕获 | 强可靠 |
| 状态机校验 | 只允许合法状态流转（PAID→SHIPPED） | 有状态业务 |

**关键**：去重记录和业务处理**必须在同一本地事务**，否则会出现「标记了没处理」或「处理了没标记」。

---

## 六、引入 MQ 后的新问题

### 6.1 数据一致性

**场景**：A 调 B 成功、C 失败，A 已返回成功给用户。

| 方案 | 说明 |
|---|---|
| **本地消息表** | 业务写库 + 写消息表同事务，定时任务扫表发送，下游幂等消费 |
| **事务消息** | RocketMQ 支持，半消息 + 回查，Kafka 用事务生产者 + `read_committed` |
| **对账补偿** | 定时对账，差异数据自动修复或告警 |

### 6.2 消息积压

```mermaid
flowchart LR
    A["积压发生"] --> B{"原因定位"}
    B -->|"消费者太少"| C["横向扩容 consumer"]
    B -->|"消费逻辑慢"| D["优化 SQL / 索引 / 异步化"]
    B -->|"consumer 与 queue 不对等"| E["建临时 topic 搬运<br/>旧 topic → 新 topic 分流"]
    C --> F["恢复"]
    D --> F
    E --> F
```

**RocketMQ 特有**：消费失败进 `%RETRY%`，重试 18 次后进 `%DLQ%` 死信队列。Kafka 用 `DefaultErrorHandler` + `DeadLetterPublishingRecoverer`。

### 6.3 缓存与数据库一致性

| 方案 | 说明 | 一致性 |
|---|---|---|
| 先删缓存再写库 | 简单，但并发下可能读到旧值 | 弱 |
| 先写库再删缓存 | 常用，仍可能短暂不一致 | 最终一致 |
| 延迟双删 | 写库后延迟再删一次 | 更强 |
| Canal 订阅 binlog | 异步删缓存，解耦 | 最终一致，推荐 |

### 6.4 分库分表（简版）

| 维度 | 说明 |
|---|---|
| **为什么** | 单表几百万行 SQL 性能骤降；单库并发经验值 1000/s 健康，2000/s 必须扩容 |
| **水平拆分** | 同表结构按规则分散到多库多表；哈希（均匀但扩容要迁移）或范围/时间（扩容简单但新数据热点） |
| **垂直拆分** | 按业务/字段拆；高频低频字段分表、不同业务拆库 |
| **中间件** | proxy 层（Mycat、Cobar，透明但多一跳）；client 层（Sharding-JDBC，性能好但侵入） |
| **带来的问题** | 跨库 join、分布式事务、全局 ID、跨库分页、数据迁移 |

---

## 七、没有标准答案的场景题（答题框架）

面试官问「你怎么设计」时，不要直接给方案，按这个框架展开：

```mermaid
flowchart TD
    A["场景题"] --> B["1. 明确约束<br/>QPS? 数据量? 一致性要求?"]
    B --> C["2. 识别瓶颈<br/>CPU? IO? 数据库? 网络?"]
    C --> D["3. 给方案<br/>缓存/队列/分库/异步"]
    D --> E["4. 主动说代价<br/>一致性? 复杂度? 可用性?"]
    E --> F["5. 给兜底<br/>降级/限流/对账"]
```

**常见追问方向**：
- Redis 崩溃怎么办？→ 本地缓存兜底 + 限流 + 降级
- MQ 高并发崩溃？→ 集群 + 生产端限流 + 消费端扩容
- 缓存与数据库不一致？→ 说清你选哪种方案、为什么、代价是什么
- 消息丢失/重复？→ 见第五章

> **核心心态**：系统总有漏洞面，面试考的是**你能不能把风险不断调整到最小**，而不是「设计一个完美系统」。

---

## 八、一句话记忆

```text
为什么用 MQ：解耦、异步、削峰，代价是可用性、复杂度、一致性
为什么快：顺序写 + PageCache + 零拷贝（sendfile 发日志、mmap 读索引）+ 批量 + 分区
怎么高可用：副本 + ISR + Leader 选举，选 ISR 里的第一个
消费者能读哪：HW 之前，HW = min(ISR 内所有 LEO)
怎么不丢：acks=all + 副本 3 + min.insync.replicas=2 + 手动提交 + 业务幂等
为什么日志不用 mmap：日志长度不确定，mmap 开销不确定，PageCache 已够
```

---
这段材料覆盖了端到端防丢的核心骨架，对于订单场景来说是**扎实且正确的起点**。但如果以“订单数据 0 丢失”为验收标准，这套配置在边界上仍留有几个**需要主动补全的盲点**——它们不常触发，一旦触发就会导致静默丢单。

### ✅ 配置骨架的正确性：为什么这些设置是必要的

`acks=all` 与 `min.insync.replicas=2` 的组合，是生产环境中最经典的数据耐久性配置。它的含义是：生产者要求消息被写入**至少 2 个** ISR 副本（含 Leader）后才算“已提交”，从而**最多容忍 1 个 Broker 故障**而不丢失已确认消息。`enable.idempotence=true` 则强制生产者采用 `acks=all` 和有限的重试安全策略，防止重试导致的重复写入。消费端“处理完成后再手动提交”则是防止“Offset 已提交但业务未完成”的最后一道闸门。

这套组合的官方语义保证可以精确概括为：**只要始终有至少 1 个 ISR 副本存活，已提交的消息就不会丢失**。下面要检查的，正是这个前提条件在真实故障中是否始终成立。

### ⚠️ 三个需要主动补全的盲点

#### 盲点一：`min.insync.replicas=2` 可能被 Kafka **静默降级**

这是最隐蔽也最危险的一个陷阱。如果你在 topic 级别设置了 `min.insync.replicas=2`，但**副本因子（replication.factor）被误设为 1**，Kafka **不会报错**，而是静默地将有效 `min.insync.replicas` 降为 1，然后**正常接受 `acks=all` 的写入**。

原因在于 Kafka 的内部逻辑：如果 `min.insync.replicas` 高于副本因子，topic 将永久无法接受写入。Kafka 选择“降低耐久性”而非“完全不可用”，而且**在 topic 创建时和 produce 时都没有任何警告**。你可能运行数月，自以为有双副本保护，实际上单副本一挂，数据即丢。

**补全措施**：对每个核心 topic 显式校验 `replication.factor ≥ 3` 且 `replication.factor > min.insync.replicas`，并监控 `UnderMinIsrPartitionCount` 指标，确保 `min.insync.replicas` 没有被实际降级。

#### 盲点二：`unclean.leader.election.enable=false` 未被提及

材料中没有指定这个 Broker 端参数。它的默认值在不同版本/发行版中可能为 `true`，意味着当 ISR 中所有副本都不可用时，Kafka **允许一个落后于原 Leader 的非 ISR 副本被选举为新 Leader**。这会**直接造成数据空洞**——已提交的消息在新 Leader 上不存在。

对于订单场景，必须**显式关闭**：`unclean.leader.election.enable=false`。代价是：当 ISR 中无可用副本时，该分区将**拒绝写入**，牺牲可用性来换取“不产生数据空洞”。这是“0 丢失”必须接受的取舍。

#### 盲点三：消费者 Offset **过期**导致的历史数据“静默跳过”

消费端“手动提交”只解决了“处理中崩溃”的问题，**没有解决 Offset 生命周期问题**。消费者组的 Offset 默认保留 **7 天**（`offsets.retention.minutes=10080`），且**仅在该消费者组完全为空（无任何活跃消费者）时才开始计时**。如果订单消费者因故障或维护停机超过 7 天，Offset 被清除，消费者重启后将回退到 `auto.offset.reset` 策略（通常为 `latest`），**停机期间产生的所有订单消息会被静默跳过**，且不会报错。

**补全措施**：根据业务可接受的停机窗口调整 `offsets.retention.minutes`，或建立消费者停机时的**积压监控与主动告警**，避免“消费者活着，但 Offset 已经死了”的隐性丢单。

### 📦 订单场景特有的额外考量

**分区键与顺序性**：订单消息应使用**订单号作为 key**，确保同一订单的所有事件（创建、支付、取消）落入同一分区，从而获得分区内的严格顺序。若使用轮询分区，同一订单的事件可能被并发处理，导致状态错乱。

**跨分区原子性不在本配置射程内**：`enable.idempotence=true` 和手动提交 Offset 的组合，覆盖的是“单分区、单生产者会话”内的精确一次写入，以及消费端的至少一次 + 业务去重。如果订单流程涉及**多个 topic/分区的原子写入**（例如“扣库存 + 创建订单”必须同时成功或同时失败），则需要引入 **Kafka 事务**（`transactional.id`），而非仅靠幂等生产者。

### 💎 补全后的配置清单

| 层面 | 材料已有 | 建议补全 |
| :--- | :--- | :--- |
| **Producer** | `acks=all`、无限重试、`enable.idempotence=true` | 确认 `max.in.flight.requests.per.connection ≤ 5`（幂等模式下自动约束） |
| **Broker / Topic** | RF=3、`min.insync.replicas=2` | **显式设置 `unclean.leader.election.enable=false`**；**校验 RF 不被误设为 1**，监控 `UnderMinIsrPartitionCount` |
| **Consumer** | 关闭自动提交、手动提交、业务以订单号去重 | 评估并调整 `offsets.retention.minutes`，或建立停机积压告警 |
| **语义边界** | — | 确认是否需要**事务**来覆盖跨分区原子性；否则明确接受“至少一次 + 业务幂等”的语义 |

这段材料的价值在于给出了正确的**主路径**；真正的“0 丢失”取决于是否把上述**静默降级、选举策略和 Offset 生命周期**这几个边缘但致命的开关也一并管住。

---

可靠性：
生产者
Confirm 机制（推荐，异步确认）或事务机制（重量级，且与 Confirm 互斥不能共存）

唯一ID 状态机 去重表

天气消息队列 W

地域消息队列 C

新闻消息队列 N

- AMQP 模型：生产者把消息发给 Exchange，Exchange 按路由键和绑定关系把消息路由到一个或多个 Queue，路由不到时丢弃或退回。

---
kimi 装py，调用py即可

好处：一开始不用要很高权限

 AMQP 传递过程

命令 llm 2 agent schema

mysql -u root -Pxxxxx
docker pull 

文件物理或逻辑上权限 指令支持，增删改查

高位可执行程序的隔离

操作系统提供平台 行为可追溯

对外身份鉴权：配置注入
对内身份：创建新用户：agent配置创建账号：账号与鉴权操作

独立服务账号身份而不是用户身份

资金操作 删除数据 批量修改(批操作)

禁止输密码

---

Confirm 异步 不可firm撤回不了

死信队列：AMQP重点 RabbitMQ Xchange 路由到哪个分区中

死信队列 消息被拒收 不代表消息处理有问题 同时满足requeue 放到死信

→ 死信队列怎么产生？（消息被拒且 requeue=false、消息过期、队列超长溢出。）

→ 镜像集群有什么缺点？（所有写都要同步多份，性能下降；不是分布式扩展吞吐的方案，只解决可用性。）kafka-1 全部写完才能返回，但没tagepage

kafka 四部分
zookeper 负载均衡
group模式：订阅发布者：不存在幂等性，只告诉状态

幂等不能拿通知来做：分布式事务：redis更快，不推荐拿消息队列来做：栅栏(其实不是)

责任链顺序是栅栏。广播消息，不承担栅栏功能，看实践业务

推送会产生积压，拉取在完成时获取

拉取过程
长轮询(保持连接，请求挂起，不断开不返回)-短轮询(一直询问)

拉取大于积压

为什么不用 broker 主动 push：push 速度由 broker 决定，消费慢时会大量堆积在 consumer 端且无法被其他 consumer 分担；pull 让消费者按自身处理能力匀速拉取，避免瓶颈。

**场景实战**

- 灰度场景：新上线的计费服务需要全量订单消息做全量对账——用广播消费让每个灰度实例都收到完整数据；而正常扣费业务用集群消费分摊流量，两者用不同 Consumer Group 订阅同一 Topic 即可并存。

→ NameServer 和 ZooKeeper 的区别？（NameServer 无状态、节点间不通信、AP 模型，靠 broker 定时上报和客户端拉取实现最终一致；zk 是 CP，半数节点挂掉即不可用。）

四大角色：
NameServer（无状态注册中心，存 broker 路由信息和元数据，节点间不通信）、
Broker（真正收发和持久化消息的节点）、
Producer（生产者）、
Consumer（消费者）。


心跳：主动上报：守护：主动探测

消费逻辑就是快扩容(横向扩容)，然后再检查(1.代码慢-优化 2.临时扩容)

**场景实战**

- 大促凌晨发现订单 topic 堆积 3000 万条、消费滞后 2 小时：先查是 DB 慢导致消费变慢还是流量突增；流量突增则按「临时 topic + 扩容 consumer + 消息搬运」三板斧处理；若是消费端 bug（某条消息处理抛异常阻塞）则修复后利用重试队列恢复。

发现订单 topic 堆积 3000 万条、消费滞后 2 小时 
3000 万条topic正常，堆积不正常

无损，消息队列，一定是扩容，改bug也要先扩容

同步(可靠，慢)/异步(写PageCache返回)刷盘 队列，补偿

1生产1并行，顺序问题，有事务要求

消息唯一，状态机，去重表

broker 去前去后

1.一致性，鲁棒性C 接收数据要快 虚拟线程 考虑IO，NIO非阻塞式IO 
2.怎么通知生产端 生产端 模拟kafka asks 0/1/-1 slave数据库，文件节点 asks解释的模式设置
3.推送通知还是拉取通知，RocketMQ 长轮询 降低推送处理压力 加大服务器压力 消息队列服务器 
4.数据保存过程，自己设计或参考 kafka，索引上内存复制 保存顺序：顺序写

### Q8-11 如果让你设计一个消息队列，你会怎么设计？

**参考答案**

- 这是开放设计题，考察体系化思维，按六个维度展开：
- ① 整体流程——producer 发消息给 broker 存储，broker 推/拉给 consumer，consumer 回 ack；
- ② 通信层——producer↔broker、broker↔consumer 是两次 RPC，参考 Dubby：服务发现+长连接+自定义协议+序列化（高效二进制，如 Protobuf）；
- ③ 存储层——日志式顺序追加文件（参考 Kafka）+ PageCache + 索引（时间戳/offset → 文件位置），兼顾吞吐与查询；要处理消息堆积，堆积本质就是磁盘顺序读，不怕；
- ④ 消费关系与路由——topic/partition 划分、消费组（同组分摊、异组广播）、offset 管理；
- ⑤ 可靠性——多副本+leader 选举（参考 Kafka ISR）、ack 机制、失败重试、死信队列；
- ⑥ 高可用——broker 宕机自动选主，注册中心（ZK/自研 Raft）管理元数据。
- 加分项：顺序消息（分区级有序）、延时消息（时间轮/临时队列）、事务消息（两阶段+本地消息表）、流量整形与配额。
- 答题节奏：先画「生产者-broker-消费者」主流程，再分层（网络-存储-路由-可靠性-高可用）逐层说取舍，最后点 2~3 个难点（副本一致性、消息顺序、堆积）的设计决策。

存储用数据库不行

pull，别posh