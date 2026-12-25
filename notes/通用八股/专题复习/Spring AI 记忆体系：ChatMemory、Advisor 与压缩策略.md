---
title: "Spring AI 记忆体系：ChatMemory、Advisor 与压缩策略"
date: 2026-11-27
category: 专题
type: 专题
status: active
tags:
  - SpringAI
  - ChatMemory
  - Advisor
  - 摘要压缩
  - 前缀缓存
---

# Spring AI 记忆体系：ChatMemory、Advisor 与压缩策略

> [!info] 本文的来历
> 由 2026-11-25 / 11-26 两天的根目录散件合并而成，按「同主题优先扩写既有文件、不新建近重复制品」归并：
>
> - `Spring AI 2.0：Memory.md`（CSDN 专题，各存储实现 + 多层次记忆架构）→ §一、§三
> - `Spring AI ChatMemory 对话记忆配置JDBC方式到Mysql数据库实战示例与原理讲解.md`（CSDN，JDBC 落地与自动配置原理）→ §三、§五
> - `未命名 9.md`（腾讯云转载，ChatClient 结构 + Advisor 链源码级拆解）→ §二
>
> 课堂实操部分**不在这里**，见手写笔记两篇（见文末链接）。三份原文已完成消化，本体归档至 `.archive/AI 会话/`。

## 一、记忆的四种归宿与三层分工

Spring AI 从不「内置」记忆，它内置的是**存储原语 + 顾问钩子**。先把这四件事分清：

| 层 | 接口 / 类 | 职责 | 会不会自动生效 |
|:---|:---|:---|:---|
| 存储层 | `ChatMemoryRepository`（持久化）/ `ChatMemory`（窗口 + 读写门面） | 管 add / get / clear | 不参与调用链 |
| 顾问层 | `MessageChatMemoryAdvisor`、`PromptChatMemoryAdvisor`、`VectorStoreChatMemoryAdvisor` | 在调用前后读写存储、组装 prompt | 挂了才生效 |
| 业务层 | 你的 `ChatService` | 只传 `conversationId` | — |
| 模型层 | `ChatModel` / `ChatClient` | 纯推理，不感知记忆 | — |

> [!important] 一句话记住
> **注册 `ChatMemory` Bean ≠ 自动有记忆。** 必须由 Advisor 把「取历史 → 拼上下文 → 调模型 → 写回」挂进调用链。

### 1.1 存储层与窗口层的分家

框架在 1.1.0 之后把老的 `JdbcChatMemory` 标 `@Deprecated`，改成
`MessageWindowChatMemory`（管窗口）+ `ChatMemoryRepository`（管持久化）的组合。
意义不只是改名：**窗口策略与存储介质正交**，同一个窗口实现底下可以换任意 Repository。

```java
ChatMemory chatMemory = MessageWindowChatMemory.builder()
        .chatMemoryRepository(repository)   // 换介质只改这一行
        .maxMessages(20)                    // 默认 20
        .build();
```

`MessageWindowChatMemory` 的行为要点：

- 超过 `maxMessages` 时移除**最旧的对话消息**，但**保留 `SystemMessage`**；
- `get()` 时先合并窗口内已有消息，再整体交给 Repository 的 `saveAll()` 写回。

## 二、`ChatClient` 与 Advisor 链：调用到底怎么跑的

### 2.1 `ChatClient` 的三层结构

2.0 把 `ChatClient` 拆成接口层、委托层、单次会话层：

| 实现 | 承载 | 适用 |
|:---|:---|:---|
| `ChatClient`（接口） | `prompt()` / `entity()` 等 Fluent API 入口 | 对外契约 |
| `DelegatingChatClient` | 客户端级默认配置：默认系统提示词、默认工具、默认 Advisor | 绝大多数业务场景 |
| `OneShotChatClient` | 单次独立对话，不带历史 | 工具调用、结构化输出等无状态场景 |

这层拆分的实际价值：**「一个实例、部分请求带记忆、部分完全无状态」可以直接选实现，不必在业务代码里手拼。**

### 2.2 Advisor 链是双端队列，不是列表遍历

`DefaultAroundAdvisorChain` 的核心成员是两个 `Deque`：

```java
private final Deque<CallAroundAdvisor>   callAroundAdvisors;
private final Deque<StreamAroundAdvisor> streamAroundAdvisors;
```

`nextAroundCall` 每次从队首 `pop()` 一个 Advisor，交给它执行 `aroundCall(request, this)`，
Advisor 内部再调 `chain.nextAroundCall(...)` 继续下一环：

```java
public AdvisedResponse nextAroundCall(AdvisedRequest advisedRequest) {
    if (this.callAroundAdvisors.isEmpty()) {
        throw new IllegalStateException("No AroundAdvisor available to execute");
    }
    var advisor = this.callAroundAdvisors.pop();   // ← 关键：取队首并移除
    // ... 包一层 observation ...
    return AI_ADVISOR.observation(...).observe(() -> advisor.aroundCall(advisedRequest, this));
}
```

**排序规则**：`getOrder()` 越小，前置越先执行，后置越后执行（洋葱模型）。
注意 `pop()` 是从队首取，所以入队时已按 order **升序**排好，先进先出即「小 order 先执行」。

流式同理走 `nextAroundStream`，区别只是返回 `Flux<AdvisedResponse>` 并在 `doFinally` 里收尾 observation。

### 2.3 自定义 Advisor 的最小骨架

```java
public class TimingCustomAdvisor implements CallAroundAdvisor {

    @Override
    public AdvisedResponse aroundCall(AdvisedRequest req, CallAroundAdvisorChain chain) {
        long start = System.currentTimeMillis();       // ① 前置
        AdvisedResponse resp = chain.nextAroundCall(req);  // ② 交给下一环
        long cost = System.currentTimeMillis() - start;    // ③ 后置
        log.info("[{}] 耗时 {}ms", getName(), cost);
        return resp;
    }

    @Override
    public String getName() { return "TimingCustomAdvisor"; }

    @Override
    public int getOrder() { return Integer.MAX_VALUE; }    // 最外层
}
```

两个 Advisor 的实测顺序（`Integer.MAX_VALUE - 1` 的 `FormatCustomAdvisor` 先于 `Integer.MAX_VALUE` 的 `TimingCustomAdvisor`）：

```text
[FormatCustomAdvisor] - 前置 AdvisorRequest 增强
[TimingCustomAdvisor] - 前置 ...
... 模型调用 ...
[TimingCustomAdvisor] - 后置 ...
[FormatCustomAdvisor] - 后置 advisedResponse 增强
```

即**前置按 order 升序，后置按 order 降序**，标准的环绕三层结构。

### 2.4 `MessageChatMemoryAdvisor` 的五步

```text
aroundCall(request, chain):
  1. 从 context 取 CONVERSATION_ID
  2. history = chatMemory.get(conversationId)                 ← 读历史
  3. newPrompt = history + 当前 userMessage                    ← 拼上下文
  4. response = chain.next(newPrompt)                          ← 调模型
  5. chatMemory.add(conversationId, [userMsg, assistantMsg])   ← 写回
  6. return response
```

三个直接推论：

- **入库发生在模型返回之后**。全仓搜 `insert` 只命中 `ChatMemory.add()` 一处是正常的，不代表被删。
- **流式要等流结束**：`aroundStream` 里必须等 Flux 收敛、聚合出完整 assistant 文本再 `add`。
- **不传 `CONVERSATION_ID` 就没有记忆**，这是最常见的一处静默失效。

`CONVERSATION_ID` 的传法有两种等价的 key：

```java
.advisors(a -> a.param(ChatMemory.CONVERSATION_ID, convId))                             // 通用常量
.advisors(spec -> spec.param(MessageChatMemoryAdvisor.CHAT_MEMORY_CONVERSATION_ID_KEY, convId)
                          .param(MessageChatMemoryAdvisor.CHAT_MEMORY_RETRIEVE_SIZE_KEY, 10))  // 可顺带指定窗口
```

## 三、存储实现对照与 JDBC 落地

### 3.1 一张表看清该选谁

| 实现 | 介质 | 适用 | 坑点 |
|:---|:---|:---|:---|
| `InMemoryChatMemoryRepository` | JVM 堆 `ConcurrentHashMap` | 仅 demo | 重启即丢；多实例不共享；量大 OOM |
| `JdbcChatMemoryRepository` | MySQL / PostgreSQL / SQL Server / HSQLDB / H2 | 要审计、要跨实例 | 只有 `conversation_id` 一个维度，无 user 概念 |
| `RedisChatMemoryRepository` | Redis | 高并发、只留最近 N 条 | 官方版与 Spring AI Alibaba 版 starter 坐标不同 |
| `MongoChatMemoryRepository` | MongoDB | 文档型历史、TTL 自动过期 | 官方 / Alibaba 各一套 |
| `ElasticsearchChatMemoryRepository` | ES | 需要全文检索历史 | 多走 Alibaba 的 starter |

InMemory 与 JDBC 的分水岭：

| 维度 | InMemory | JDBC |
|:---|:---|:---|
| 数据生命周期 | 随 JVM 重启丢失 | 持久化，重启不丢 |
| 跨实例共享 | 不支持 | 支持（共享同一库） |
| 内存压力 | 长期占堆 | 数据库承担 |
| 审计与分析 | 不支持 | 可直接查表 |
| 配置复杂度 | 零配置 | 需数据源 + JDBC 依赖 |

### 3.2 JDBC 落地的三件事

**依赖**（关键是 starter 里已经捆了自动配置，不需要手写 `JdbcChatMemoryRepository` Bean）：

```xml
<dependency>
  <groupId>org.springframework.ai</groupId>
  <artifactId>spring-ai-starter-model-chat-memory-repository-jdbc</artifactId>
</dependency>
<dependency>
  <groupId>com.mysql</groupId>
  <artifactId>mysql-connector-j</artifactId>
  <scope>runtime</scope>
</dependency>
```

**建表**（框架约定表名 `SPRING_AI_CHAT_MEMORY`，不要自行改名）：

```sql
CREATE TABLE IF NOT EXISTS SPRING_AI_CHAT_MEMORY (
    id              BIGINT NOT NULL AUTO_INCREMENT,
    conversation_id VARCHAR(36) NOT NULL,
    content         TEXT NOT NULL,
    type            VARCHAR(10) NOT NULL,
    timestamp       TIMESTAMP NOT NULL,
    PRIMARY KEY (id),
    INDEX idx_conv_ts (conversation_id, timestamp)
);
```

> 联合索引 `(conversation_id, timestamp)` 正好覆盖 `findByConversationId()` 的
> `WHERE conversation_id = ? ORDER BY timestamp`，**覆盖索引、无需回表**。
> `TIMESTAMP` 比 `DATETIME` 紧凑（4 vs 8 字节）且受时区设置影响，适合追踪时序。

**配置**：

```yaml
spring:
  ai:
    chat:
      memory:
        repository:
          jdbc:
            initialize-schema: always                  # 开发用 always，生产用 never
            schema: classpath:sql/schema-mysql.sql     # 不写则用框架内置脚本
logging:
  level:
    org.springframework.ai.chat.client.advisor: DEBUG  # 想看 Advisor 在干什么就开这个
```

`initialize-schema` 三档：`always`（每次启动都建）/ `embedded`（仅内嵌库自动建）/ `never`（不建，交 DBA）。
框架内置的各库脚本在 `org/springframework/ai/chat/memory/jdbc/sql/` 下，按数据源类型自动挑。

### 3.3 自动配置是怎么把 InMemory 换掉的

```text
引入 jdbc starter  →  JdbcChatMemoryRepository 进入 classpath
   →  ChatMemoryAutoConfiguration 检测到它 + 有 DataSource
      →  自动创建 JdbcChatMemoryRepository Bean
         →  InMemory 的自动配置被条件装配跳过
            →  ChatMemory Bean 注入 JDBC 实现，窗口策略完全不变
```

**业务代码零改动**：把 `new InMemoryChatMemoryRepository()` 换成注入的 `JdbcChatMemoryRepository` 即可。

### 3.4 ⚠️ `saveAll` 是全量替换，不是增量

`JdbcChatMemoryRepository.saveAll()` 内部是 **先 DELETE 该会话全部旧行，再 INSERT 全部新行**。
这是 Spring AI 的**覆盖式契约**，不是某个实现的怪癖——自研 Repository 也必须遵守同样的语义。

它带来三个必须知道的后果：

1. **序列号/时间戳如果跟着重算**，任何「基于序列号做锚点」的设计都会失效（详见 §四.3）。
2. **内容有损的列（如扩展的自定义列）在重写时要自己负责保留**。
3. 好处是避免并发下的增量合并困局；代价是每次 `add` 都写全窗口。

> [!note] 自研实现可以偏离这个契约（2026-11-27 实测补记）
> 上述是**官方 `JdbcChatMemoryRepository` 的契约**。自研 Repository 若把 `saveAll`
> 改成「查最大序列号 → 只追加最新一条」，就变成增量语义，序列号天然稳定，锚点设计反而更简单。
> 代价是**必须自己保证不重复写入**（官方靠全量替换天然去重）。
> 换句话说：全量替换不是框架强加的规矩，而是「不想自己管去重」时最省心的选择——
> 选了增量，就得自己把幂等做对。

### 3.5 生产配置推荐值

| 配置项 | 说明 | 推荐 |
|:---|:---|:---|
| `maxMessages` | 记忆窗口大小 | 10–20，按模型上下文窗口定 |
| `initialize-schema` | 建表策略 | `never`，交 Flyway / Liquibase |
| `schema` | 自定义脚本路径 | `classpath:sql/schema-mysql.sql`，版本化管理 |

## 四、控 token 的四条路

### 4.1 手段对照

| 手段 | 丢信息程度 | 额外成本 | 适用 |
|:---|:---|:---|:---|
| 滑动窗口 `MessageWindowChatMemory` | 高（最旧的直接没了） | 零 | 上下文短、聊天类 |
| 摘要压缩 Summary Memory | 中（有损但保语义） | 每次压缩一次 LLM 调用 | 长会话、要连续性 |
| Token 预算控制 | 低（约束而非裁剪） | 零 | 所有场景都该先做 |
| 分层（短 / 中 / 长期） | 低 | 工程量大、需异步任务 | 多用户长期记忆产品 |

### 4.2 预算公式

```text
历史预算 = 模型上下文窗口 × 0.4 − 系统提示词 − 当前输入 − 工具返回预留
```

- 0.4 是留给「历史」的份额，其余三方先扣，剩余才给对话；
- **压缩触发点定在预算的 0.8**，留 20% 缓冲给突然变长的一轮；
- 压缩走**异步任务**，不阻塞主流程。

### 4.3 摘要压缩：Spring AI 没有内置

`MessageWindowChatMemory` 只做窗口截断。摘要要靠自己实现，标准做法是
「消息超阈值时调一次模型生成摘要，作为 System 消息插进历史」。

> [!danger] 「插进历史最前面」是个性能陷阱
> 摘要一旦变化，从它之后的所有 token 前缀全部失效。缓存是**前缀匹配**，不是片段匹配。
> 正确位置是**静态系统头之后、滑动窗口之前**，且复数摘要要**合并成一条**再放。
> 完整推导见 [2026-11-26 Spring AI 摘要压缩与前缀缓存 课堂笔记整理](<../../课堂笔记/2026-11-26 Spring AI 摘要压缩与前缀缓存 课堂笔记整理.md>) 的四种模式。

摘要 Prompt 的三条硬要求：

1. **明确取舍优先级**：事实与结果 > 用户偏好/约束 > 可复用方法论 > 草稿候选。否则模型平均用力把关键压没。
2. **明确保留与剔除**：保留用户已确认的事实、偏好、禁忌、未解决的问题；不要包含寒暄。
3. **增量而非重写**：把已有摘要作为背景传入，本轮只输出增量，避免结论被反复稀释。

### 4.4 多层次记忆架构

| 层级 | 存储内容 | 介质 | Spring AI 对应 |
|:---|:---|:---|:---|
| 近期记忆 | 原始最近 N 轮 | Redis / MySQL | `ChatMemory`、`MessageWindowChatMemory` |
| 中期记忆 | 全部历史对话的向量 | 向量数据库（Milvus、DashScope 等） | RAG 向量检索 |
| 长期记忆 | 结构化摘要、用户偏好 | MySQL / Redis / 文件 | **自己开发，无内置组件** |

- 近期 = **全部塞进 prompt**；中期 = **检索挑选一部分塞进 prompt**。
- 中期的固有缺陷是**相似度召回不一定命中真正需要的内容**。
- 长期记忆只存结构化要点，不存完整对话（Claude Code 用 `MEMORY.md` 就是这一层的朴素实现），
  常见分类：`user`（偏好习惯）/ `feedback`(纠正) / `project`(项目知识) / `reference`(通用资料)。

长期记忆的两种写入策略：

| 方式 | 做法 | 优点 | 缺点 |
|:---|:---|:---|:---|
| 定时批处理 | 每日/每周批量读全部对话 → LLM 提炼 → 写库 | 计算集中、成本低，适合大量用户 | 有延迟，感知不到刚说的新信息 |
| 写入触发器 | 每轮额外调一次 LLM 判断是否含关键信息 | 实时生效 | 每轮多一次调用，token 开销上升 |

### 4.5 三层对比（可直接当面试骨架）

| 维度 | 短期 STM | 中期 MTM | 长期 LTM |
|:---|:---|:---|:---|
| 类比 | 工作台 / L1 缓存 | 档案柜 | 经验库 |
| 时间范围 | 当前轮次 / 会话 | 数天～数月 | 跨会话、长期 |
| 数据形态 | 消息流 + 结构化 state | 全量日志 + 阶段摘要 | 事实 / 事件 / 技能 |
| 写入策略 | 每步覆写 | 全量归档 + 摘要 | 谨慎审批、可更新可遗忘 |
| 检索算法 | 窗口裁剪 / 摘要 | BM25 + 向量混合 | 向量 / 图 / 规则召回 |
| 注入方式 | 直接拼 prompt | 召回片段带来源 | 少量证据 + 强制约束 |
| 失败代价 | 上下文丢失、跑偏 | 找不到历史证据 | 偏好冲突、系统性出错 |

> [!important] 压缩会丢信息
> 订单金额、身份证号、审批状态这类**重要业务数据不能只活在自然语言摘要里**，
> 必须单独落到结构化 State 或数据库，由代码写、不由模型抽。

## 五、落地选型清单

1. **只做简单问答**：`MessageWindowChatMemory` + Redis/JDBC，够用。
2. **要审计可回放**：JDBC，并记住 `saveAll` 是全量替换。
3. **要跨实例**：JDBC 或 Redis，别用 InMemory。
4. **要多租户隔离**：官方 Repository 缺 user 维度，把 `userId` 编进 `conversationId`，
   或扩表加 `user_id` 并自研 Repository（见手写笔记 11-25）。
5. **要长会话连续性**：上摘要压缩，但**摘要在主窗口外生成、在主窗口内单条中置**。
6. **要记住用户永久偏好**：再加一层长期记忆（Spring AI 无现成件）。

---

## 相关笔记

- [2026-11-25 Spring AI 记忆体系 课堂笔记整理](<../../课堂笔记/2026-11-25 Spring AI 记忆体系 课堂笔记整理.md>)：advisor 自动入链、自研 `MybatisChatMemoryRepository`、userId 编进 conversationId、窗口策略与真实验证
- [2026-11-26 Spring AI 摘要压缩与前缀缓存 课堂笔记整理](<../../课堂笔记/2026-11-26 Spring AI 摘要压缩与前缀缓存 课堂笔记整理.md>)：摘要表设计、压缩后剔除原文、锚点 bug、四种摘要插入模式
- [Week-XX AI-Agent开发](<../../课程BASE/Week-XX AI-Agent开发.md>) 模块三：RAG 与 Memory
- Java服务端-知识-BASE：`比较视角：内存记忆 vs 持久化记忆`

## 原文出处

| 来源 | 类型 | 覆盖内容 |
|:---|:---|:---|
| CSDN《Spring AI 2.0：Memory》 | 原创 | 各存储实现依赖与配置、多层次记忆架构、三层对比 |
| CSDN《ChatMemory 对话记忆配置 JDBC 方式到 MySQL》 | 原创 | JDBC 落地全流程、自动配置原理、索引与序列化、最佳实践 |
| 腾讯云《Spring AI 2.0 实战：ChatClient、Advisor 链与 MCP 集成》 | 转载 | `ChatClient` 三层结构、Advisor 双端队列与 order 验证 |
