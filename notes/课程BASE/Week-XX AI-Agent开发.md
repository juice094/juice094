---
title: Week-14-17 AI-Agent 开发
date: 2026-08-14
category: 笔记
tags:
  - 课程
  - ai-agent
mastered:
---
>基于你提供的课程大纲，我为你重新整理了一套**模块化记忆笔记**。
为了便于理解和模块化记忆，我打破了原有“认知期-进阶期-实践期”的时间顺序，
改为**“基础概念 -> 核心交互 -> 高级增强 -> 大脑中枢 -> 落地实战”**的认知逻辑。
每个模块严格按照 **知识点->伪代码/流程->代码示例（Java）->源码/底层原理** 的结构组织。

| 课程阶段         | 课程内容                       | 知识点                                                                                                                                              |   时间   |
| :----------- | :------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------- | :----: |
| **AI-Agent** | **认知期** — Agent 开发基础（一）    | 1. Agent 与传统业务之间的区别<br>2. AI Agent 下的业务执行流<br>3. 常见的工具<br>4. Spring-AI 框架<br>5. 常见的名词与名词解释                                                       |  0.5   |
| **AI-Agent** | **认知期** — Agent 开发基础（二）    | 1. 传统业务中植入大模型<br>2. 使用 ChatClient 调用大模型<br>3. 使用同步与 SSE 流式问答<br>4. （可选）使用 Ollama 本地化模型<br>5. 接入本地模型，接入商业模型                                       |   1    |
| **AI-Agent** | **认知期** — LangChain4j      | 1. LangChain4j 基本调用方式<br>2. AIService 封装 AI 成 JAVA 接口<br>3. 模型客户端的管理与应用<br>4. 流式输出                                                               |   1    |
| **AI-Agent** | **Prompt 设计** — 基础         | 1. Prompt 设计思想<br>2. Prompt 的设计边界<br>3. 系统与用户级别的 Prompt<br>4. Context 与 Message<br>5. Few-shot                                                   |  0.5   |
| **AI-Agent** | **Prompt 设计** — 结构化输出      | 1. JAVA 结构化输出<br>2. 分类服务<br>3. 优先级判断<br>4. 业务判断<br>5. Prompt 输入与结果契约匹配<br>6. 失败与重试策略<br>7. Spring-AI 结构化输出实战<br>8. LangChain 结构化输出实战             |   1    |
| **AI-Agent** | **进阶期** — RAG              | 1. 什么是 RAG<br>2. 文档操作如何实现<br>3. 知识片段 Chunk 设计<br>4. 向量与向量库<br>5. 相似度检索<br>6. Rerank 在实际使用中的处理<br>7. 幻觉控制<br>8. Spring-AI-RAG<br>9. LangChain-RAG |   2    |
| **AI-Agent** | **进阶期** — Tool Calling     | 1. 为什么要 Tool Calling<br>2. 从问答到业务执行的信任过程<br>3. JAVA 业务即工具<br>4. Spring-AI-ToolCalling<br>5. LangChain-ToolCalling                                |   1    |
| **AI-Agent** | **进阶期** — Memory 和 History | 1. Spring-AI 会话记忆与长期记忆<br>2. LangChain 会话记忆与长期记忆                                                                                                 |   1    |
| **AI-Agent** | **进阶期** — MCP              | 1. 为什么要 MCP<br>2. Spring-AI 中的 MCP 定位与实现<br>3. LangChain 中的 MCP 实战                                                                               |  1.5   |
| **AI-Agent** | **实践期** — Agent 设计         | 1. SpringAI-AgentRuntime 使用<br>2. 最小化的 AgentLoop<br>3. 计划、分层、状态、审计、权限、工具选择、事件轨迹、事件推送<br>4. 全链路 Agent 打通                                          |   3    |
| **AI-Agent** | **实践期** — 项目实战             | 1. Agent 项目实战<br>2. 使用本地化的园区管理系统                                                                                                                 |   10   |
| **合计**       |                            |                                                                                                                                                  | **22** |

---

## AI Agent 组件设计空间

AI Agent 不是“大模型 + 提示词”那么简单，而是由**模型接入、Prompt 控制、记忆、知识增强、工具调用、决策中枢** 六个维度组成的系统。每个维度解决不同问题：模型负责推理，Prompt 负责约束，记忆负责上下文连续性，RAG 负责事实准确性，Tool Calling / MCP 负责连接外部世界，AgentLoop 负责把这一切编排成可收敛的循环。

| 维度 | 核心问题 | 关键组件 | 设计权衡 |
|------|---------|---------|---------|
| **模型接入** | 调用哪个模型、如何返回？ | ChatClient、SSE 流式、Ollama / OpenAI | 成本、延迟、能力、隐私 |
| **Prompt 工程** | 如何约束模型输出？ | 系统提示、结构化输出、Few-shot、结果契约 | 自由度 vs 可控性 |
| **记忆** | 对话上下文和长期知识如何保留？ | History、Vector DB、长期记忆 | 上下文长度 vs 召回精度 |
| **知识增强** | 如何让模型基于事实而非幻觉？ | RAG、Chunk、Embedding、Rerank | 检索精度 vs 响应延迟 |
| **工具调用** | 如何让模型操作外部系统？ | Tool Calling、MCP、Function Calling | 标准化 vs 灵活性 |
| **决策中枢** | 如何编排思考-行动-观察循环？ | AgentLoop、ReAct、计划、状态、审计 | 自主性 vs 可控性 |

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {'primaryColor': '#1e3a5f', 'primaryTextColor': '#000000', 'primaryBorderColor': '#60a5fa', 'secondaryColor': '#1e40af', 'secondaryTextColor': '#000000', 'secondaryBorderColor': '#60a5fa', 'tertiaryColor': '#172554', 'tertiaryTextColor': '#000000', 'tertiaryBorderColor': '#60a5fa', 'lineColor': '#93c5fd', 'fontSize': '14px'}}}%%
mindmap
  root((AI Agent 组件设计空间))
    模型接入
      ChatClient
      同步 / 流式 SSE
      本地 Ollama
      商业 API
    Prompt 工程
      系统提示
      结构化输出
      Few-shot
    记忆
      短期 History
      长期 Vector DB
    知识增强
      RAG
      Chunk
      Embedding
      Rerank
    工具调用
      Tool Calling
      MCP
    决策中枢
      AgentLoop
      ReAct
      计划与状态
```

> 看图记忆：Agent = 模型（脑） + Prompt（约束） + 记忆（上下文） + RAG（事实） + 工具（手） + AgentLoop（心）。设计一个 Agent 时，按这六个维度检查是否齐全，再决定每个维度用轻量方案还是重型方案。

---

### 模块零：认知基座（Agent 核心概念）
*（整合原：Agent开发基础一、常见名词）*

- **知识点**
  - **Agent vs 传统业务**：传统业务是**确定性的指令驱动**（If-Else）；Agent 是**目标驱动的自主决策**（LLM 思考 -> 调用工具 -> 反思）。
  - **核心执行流**：`用户提问` -> `AgentLoop（思考-行动-观察）` -> `调用Tool/知识库` -> `返回最终结果`。
  - **关键名词**：**RAG**（检索增强生成）、**Tool Calling**（函数调用/工具）、**MCP**（模型上下文协议，标准化工具接入）、**Vector DB**（向量数据库，存储长期记忆与知识）、**Chunk**（知识切片）。
- **伪代码/流程**
  ```text
  while (未完成) {
     思考: LLM 分析当前状态，决定下一步 (Action / Finish);
     行动: 若为 Action，执行 Tool (如查天气/调API)，获取 Observation;
     观察: 将 Observation 拼回上下文，进入下一轮思考;
  }
  ```
- **代码示例（概念级）** —— *Spring-AI 入口*
  ```java
  // 区别于普通 Service，Agent 注入的是 ChatClient 和 Tool
  @Service
  public class AgentOrchestrator {
      private final ChatClient chatClient;
      // 执行时，Spring-AI 会自动处理 Tool Calling 的 Loop
      public String execute(String userTask) {
          return chatClient.prompt(userTask)
              .tools(new WeatherTools()) // 注册业务工具
              .call()
              .content();
      }
  }
  ```
- **源码/底层**
  - `Spring-AI` 底层通过 `ClientProxy` 和 `FunctionCallback` 包装 Java Method 为 LLM 可识别的 JSON Schema。
  - `LangChain4j` 则通过 `ToolExecutionRequest` 处理器实现循环。

---

### 模块一：模型接入层（调用、流式与封装）
*（整合原：Agent开发基础二、LangChain4j 基础）*

- **知识点**
  - **同步 vs 流式**：同步阻塞等待全量返回；SSE（Server-Sent Events）流式逐字输出，提升用户体验。
  - **本地 vs 商业**：Ollama 接入本地（省钱/隐私），OpenAI/通义接入商业（能力强）。
  - **AIService 封装**：将底层调用封装为业务 Interface，只需定义方法签名和注解，无需写实现类（类似 Feign）。
- **伪代码/流程**
  ```text
  1. 引入依赖 (spring-ai-openai-spring-boot-starter 或 ollama)
  2. 配置 application.yml (base-url, api-key, model-name)
  3. 注入 ChatClient Bean
  4. 调用 .stream() 返回 Flux<String> 处理 SSE
  ```
- **代码示例（Java）**
  ```java
  // 1. 流式调用
  @GetMapping(value = "/chat/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
  public Flux<String> streamChat(@RequestParam String msg) {
      return chatClient.prompt(msg).stream().content();
  }

  // 2. LangChain4j 的 AIService 封装 (只需写接口)
  public interface Assistant {
      @SystemMessage("你是一个严谨的翻译官")
      String translate(@UserMessage String text);
  }
  // 源码里使用动态代理 + 反射，在运行时将方法调用转为 Prompt 请求
  ```
- **源码/底层**
  - `Spring-AI` 的 `ChatClient` 是 `DefaultChatClient` 实现，内部持有 `ChatModel`。
  - SSE 底层依靠 `Reactor` 的 `Flux` 背压机制，调用 `RestClient` 的流式 API 解析 `text/event-stream`。

---

### 模块二：Prompt 工程（逻辑控制与结构化输出）
*（整合原：Prompt设计基础、结构化输出）*

- **知识点**
  - **System vs User**：System 定义**人设与铁律**（优先级最高），User 是**具体指令**。
  - **Few-shot**：在 Prompt 中给 1-3 个例子，大幅提升格式遵从度。
  - **结构化输出**：强制 LLM 返回 JSON，并映射为 Java Bean（`OutputParser`）。
  - **契约匹配与重试**：定义返回字段的 `description`；若解析失败，启用 `RetryTemplate` 或回退 Prompt 重试。
- **伪代码/设计思想**
  ```text
  Prompt 构建 = 系统角色界定 + 输出格式 Schema + 少量示例 (Few-shot) + 用户上下文
  ```
- **代码示例（Java）**
  ```java
  // Spring-AI 结构化输出
  record PriorityResponse(String level, String reason) {} // 必须有无参构造

  PriorityResponse result = chatClient.prompt()
      .system("你是一个优先级判断专家。只返回 JSON。")
      .user("评估这个故障的紧急程度：服务器 CPU 飙升 99%")
      .call()
      .entity(PriorityResponse.class); // Spring-AI 自动解析 JSON

  // LangChain4j 结构化输出
  PriorityResponse res = assistant.analyze("..."); // 配合 JsonOutputParser
  ```
- **源码/底层**
  - Spring-AI 通过 `BeanOutputConverter` 利用 Jackson 将 LLM 返回的 String 转为 Bean。
  - 若 LLM 返回格式错误，会触发 `RetryTemplate` 机制，将错误信息作为 User Message 再次发给 LLM 修正（自我修正循环）。

---

### 模块三：高阶增强（RAG 与 Memory）
*（整合原：RAG、Memory & History）*

- **知识点**
  - **RAG 流程**：文档加载 -> 切分(Chunk) -> 向量化(Embedding) -> 存入向量库 -> 相似度检索(ANN) -> 注入上下文。
  - **Rerank（重排序）**：向量检索召回 Top-N（如 20 条），用精排模型重打分，取 Top-K（如 5 条），解决“语义相似但无关”问题。
  - **幻觉控制**：系统 Prompt 强制要求“基于提供的上下文回答，不知道就说不知道”。
  - **Memory（记忆）**：短期记忆（当前会话 Window 滑动窗口）；长期记忆（历史对话摘要存入向量库，按需检索）。
- **伪代码/流程**
  ```text
  User: 问问题
  -> 向量化问题 (Query Embedding)
  -> 向量库检索相似 Chunk (Top-N)
  -> Rerank 重排 (取 Top-K)
  -> 构造 Prompt: System(基于资料) + Context(资料内容) + User(问题)
  -> LLM 生成 (附带历史摘要)
  ```
- **代码示例（Spring-AI RAG）**
  ```java
  // Spring-AI 通过 Advisor 自动增强 RAG
  @Bean
  public QueryRetriever retriever(VectorStore vectorStore) {
      return vectorStore::similaritySearch;
  }

  // 调用时直接带 Advisor
  String answer = chatClient.prompt()
      .advisors(new QuestionAnswerAdvisor(vectorStore, SearchRequest.defaults()))
      .user(query)
      .call()
      .content();
  ```
- **源码/底层**
  - `Spring-AI` 默认使用 `SimpleVectorStore`（内存），生产环境可替换为 `PgVector` 或 `Milvus`。
  - 相似度计算依赖 `EmbeddingModel`（如 OpenAI 的 `text-embedding-ada-002`）。Rerank 暂未内置，需手动集成 `Cohere` 或 `Cross-Encoder`。
- **【课堂实操（2026-11-25）】** Spring AI 记忆体系落地：三层分工（`ChatMemory` 存储 / `MessageChatMemoryAdvisor` 顾问 / `ChatService` 业务）→ 关键认知「注册 ChatMemory Bean ≠ 自动有记忆」→ `aroundCall` 五步（取 CONVERSATION_ID → get 历史 → 拼上下文 → chain.next → add 写回，写回发生在模型返回之后，流式要等 Flux 收敛）→ 官方 `JdbcChatMemoryRepository` 只有 `conversation_id` 一维无 user 概念，故自研 `MybatisChatMemoryRepository` 并用 `"userId:sessionId"` 编码多租户维度 → 窗口策略「读时截断 20 条、写时全量」。控 token 四路：滑动窗口 / 摘要压缩（Spring AI 无内置，要自己调模型生成）/ 预算公式「窗口 × 0.4 − 提示词 − 当前输入 − 工具预留」/ 分层记忆（短中长三层，长期无现成件）。踩坑：手写 insert 与 advisor 重复存两份、conversationId 格式契约崩溃、`clear()` 空实现、call 与 stream 都要挂 advisor、`queryAllConversationIDs` 的 XML 当时只有空标签。验证只到「编译 + 装配」层，未发真实请求验落库。完整整理稿见 [2026-11-25 Spring AI 记忆体系 课堂笔记整理](<../课堂笔记/2026-11-25 Spring AI 记忆体系 课堂笔记整理.md>)，四分区 canvas 见 `assets/2026-11-25 Spring AI 记忆体系 课堂笔记.canvas`，存储选型与三层记忆架构见 [Spring AI 记忆体系：ChatMemory、Advisor 与压缩策略](<../通用八股/专题复习/Spring AI 记忆体系：ChatMemory、Advisor 与压缩策略.md>)，对照表嵌入 `![[Java服务端-知识-BASE#比较视角：内存记忆 vs 持久化记忆]]`。
- **【课堂实操（2026-11-26）】** 摘要压缩与前缀缓存：建 `SPRING_AI_CHAT_SUMMARY` 表（`start_sequence_id` 记录压过哪段、`end_sequence_id` 作读原文的起点锚）→ 原版把「每条摘要一个 SystemMessage + 原文全量」前置，是模式 A 的恶化变种 → 新版改为「压缩后在 recent 中剔除被压段 + 多条摘要合并成一条 + 中置在 recent 之前」，即主窗口模式 D、存储形式 C → 压缩调用走旁路（独立 system 含规则/schema/`<EXISTING>`，user 只装 `<SOURCE>`，六条纪律含防注入条款与取舍优先级），主窗口不受压缩污染 → 四种插入模式的前缀稳定性对比（A 最差 / B 低频改写 / C append-only 命中高但窗口线性增长 / D 推荐默认），判定标准是总 prefill token × 频率而非命中率。踩坑：压缩区间起点用 `rawValid.get(0)` 而非 `afterSeq`，窗口一滑就重复压同一段（实测 SQLog 中摘要区间恒为 `[0,10]` 印证）；`saveAll` 覆盖式重写让序列号每轮重排，摘要锚点失效；11:27 的摘要行在重启后残留会压住新会话第一轮；`ConcurrentHashMap` 会话锁只是进程内锁，多实例不成立。完整整理稿见 [2026-11-26 Spring AI 摘要压缩与前缀缓存 课堂笔记整理](<../课堂笔记/2026-11-26 Spring AI 摘要压缩与前缀缓存 课堂笔记整理.md>)，四分区 canvas 见 `assets/2026-11-26 Spring AI 摘要压缩与前缀缓存 课堂笔记.canvas`，对照表嵌入 `![[Java服务端-知识-BASE#控 token 手段速查]]`。

---

### 模块四：业务工具化（Tool Calling 与 MCP）
*（整合原：Tool Calling、MCP）*

- **知识点**
  - **信任过程**：为什么需要 Tool Calling？LLM 无法计算、无法查实时数据。工具是 Agent 连接**物理世界/业务系统**的手脚。
  - **Java 业务即工具**：普通的 Java Bean 方法加上 `@Tool` 注解即可被 Agent 调度。
  - **MCP（模型上下文协议）**：为了解决“每个 AI 厂商各有一套 Tool 规范”，MCP 统一了**工具（Tools）**、**资源（Resources）**和**提示（Prompts）**的接入标准。Agent 作为 MCP Client，工具作为 MCP Server。
- **伪代码/流程**
  ```text
  用户: "帮我查一下工号 001 的权限并重置密码"
  -> LLM 决策: 调用 getPermission(001) + resetPwd(001)
  -> Agent 执行两个 Tool (串行/并行)
  -> 将结果汇总返回
  ```
- **代码示例（Spring-AI + MCP）**
  ```java
  // 1. 定义 Spring-AI Tool
  @Component
  public class UserTools {
      @Tool(description = "根据工号查询用户权限等级")
      public String getPermission(String userId) { return "Admin"; }
  }

  // 2. 启动 MCP Server (Spring-AI 官方 Starter)
  // 配置: spring.ai.mcp.server.enabled=true
  // 在 Agent 中直接注入 McpToolCallbackProvider，即可将外部 MCP Server 的工具视为本地工具。
  ```
- **源码/底层**
  - `Spring-AI` 的 `Tool Calling` 本质是将 `@Tool` 方法转化为 `FunctionCallback` 实例，在 LLM 请求体中的 `tools` 字段传递 JSON Schema。
  - `MCP` 基于 JSON-RPC 2.0，通过 `Stdio`（本地进程）或 `SSE`（远程）通信，实现跨语言工具的标准化调用。

---

### 模块五：Agent 大脑中枢（AgentLoop 与状态机）
*（整合原：实践期 — Agent 设计）*

- **知识点**
  - **最小化 AgentLoop**：`初始化状态` -> `LLM 决策` -> `执行工具` -> `更新状态` -> `判断终止`。
  - **规划与分层**：复杂任务拆解为子任务（Plan-and-Solve）。
  - **审计与轨迹**：记录每一次思考（Thought）、行动（Action）、观察（Observation），形成不可变的事件轨迹（Event Tracing），用于审计和 Debug。
  - **权限与工具选择**：根据当前状态（State）动态屏蔽敏感工具；利用 RAG 从工具库中检索 Top-K 相关工具（避免上下文太长）。
- **伪代码/流程（状态机）**
  ```text
  State: IDLE -> THINKING -> ACTION -> OBSERVING -> FINALIZED (或继续 THINKING)
  每步触发事件 (Event) 推送到前端 (WebSocket/SSE)
  ```
- **代码示例（Spring-AI AgentRuntime）**
  ```java
  // Spring-AI 的 AgentRuntime 抽象
  @Bean
  public AgentRuntime agentRuntime(ChatClient chatClient, List<ToolCallback> tools) {
      return DefaultAgentRuntime.builder()
          .chatClient(chatClient)
          .toolCallbacks(tools)
          .maxIterations(10) // 防止死循环
          .build();
  }

  // 执行并监听事件
  AgentResponse response = agentRuntime.run(userQuery);
  // 获取完整轨迹 (Tracing)
  List<AgentEvent> traces = response.getTraces(); 
  ```
- **源码/底层**
  - 核心是 `while` 循环 + 状态枚举。每一轮将 `Tool Execution Result` 拼入 `ChatMemory` 作为 `Observation`。
  - 事件推送依赖 `ApplicationEventPublisher`（Spring 事件机制），可异步推送到 Kafka 或 WebSocket。

---

### 模块六：全链路实战（园区管理系统落地）
*（整合原：实践期 — 项目实战）*

- **知识点**
  - **本地化部署**：Ollama + Qwen 作为基座模型，避免敏感数据外泄。
  - **架构分层**：
    - **接入层**：园区管理员的自然语言指令。
    - **业务层**：集成园区门禁、访客预约、报修工单、能耗监测等已有 API。
    - **数据层**：MySQL（结构化业务数据）+ 向量库（非结构化规章制度/操作手册）。
  - **关键能力**：实现“帮我查一下 A 栋 3 楼空闲会议室，并预约明天 10 点”这种**多工具联动**（查询 + 预约 + 发送通知）。
- **伪代码（核心业务流）**
  ```text
  用户提问 -> NLU 意图识别(分类器) -> 确定调用的 API 链 -> 
  补全参数(从上下文/数据库抓取) -> 执行工具(分布式锁防并发) -> 
  格式化结果返回 + 持久化操作日志(审计)
  ```
- **代码示例（模拟业务 Tool）**
  ```java
  @Component
  public class MeetingRoomTool {
      @Tool(description = "查询指定时间段空闲会议室")
      public List<Room> queryRooms(String building, String time) { ... }

      @Tool(description = "预约会议室，需传入 roomId 和 userId")
      public BookingResult bookRoom(String roomId, String userId, String timeSlot) { 
          // 调用内部 RPC 或 MySQL
          return bookingService.book(roomId, userId, timeSlot);
      }
  }
  // Agent 会自动组合这两个工具调用
  ```
- **源码/底层细节**
  - **事务与补偿**：Tool 方法需要支持幂等。Agent 执行失败时，需利用 `Saga` 模式或 `Compensating Transaction`（补偿事务）回滚业务（例如预约失败则释放锁）。
  - **Prompt 防注入**：对于工具入参（如 `userId`），需在 `@Tool` 的 `description` 中严格约束格式，或在工具方法入口做正则校验。

---

### 总结：模块化记忆脑图

```text
┌─────────────────┐
│  模块零：概念基座  │ (Agent Loop, Tool, RAG, MCP 定义)
└────────┬────────┘
         │
┌────────▼────────┐
│  模块一：模型接入  │ (同步/流式, 本地/商业, AIService)
└────────┬────────┘
         │
┌────────▼────────┐
│  模块二：Prompt  │ (System/User, Few-shot, 结构化输出/重试)
└────────┬────────┘
         │
┌────────▼────────┐          ┌────────────────┐
│  模块三：增强检索  │ <-------> │  模块四：工具行动  │ (RAG + Tool + MCP)
└────────┬────────┘          └────────────────┘
         │
┌────────▼────────┐
│  模块五：中枢循环  │ (AgentRuntime, 状态机, 审计轨迹)
└────────┬────────┘
         │
┌────────▼────────┐
│  模块六：项目实战  │ (园区多工具联动 + 事务补偿)
└─────────────────┘
```
