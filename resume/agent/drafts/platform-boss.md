---
title: "Boss直聘在线简历逐栏稿（Agent 主投版）"
type: resume-platform-template
platform: boss
variant: agent
updated: 2026-12-30
status: draft
---

> 由求职聚合助手从 resume/handwritten/ 定稿真源生成/同步（Agent 主投版），存放于 agent/drafts/ 候选草稿区。
> 线上填写、保存与投递前须本人逐栏终审；字数上限以平台当前页面提示为准，此处标注仅作参考。

## 基本与优势字段

### 个人优势（参考上限 1000 字）
<!-- jhub:field advantages -->
具备 Agent 运行时扩展与 Java AI 应用交付经验：在开源 DSH 上以本地补丁补齐预设热重载，通过统一网关与工具结果压缩控制上下文开销；使用 Spring AI 2.0 落地混合检索与引用护栏，并以 Java 完成测评后端的事务一致性与权限治理。

Agent 平台 / 运行时开发工程师（2027 届本科），在校-月内到岗，可实习 3–6 个月（每周 5 天）
<!-- jhub:end -->

### 期望职位（参考上限 40 字）
<!-- jhub:field expectRole -->
Agent 平台 / 运行时开发工程师
<!-- jhub:end -->

### 求职类型（参考上限 20 字）
<!-- jhub:field jobType -->
实习
<!-- jhub:end -->

### 薪资要求（参考上限 30 字，请核对本人预期后填写）
<!-- jhub:field expectSalary -->

<!-- jhub:end -->

### 工作城市（参考上限 40 字，请核对本人意向）
<!-- jhub:field expectCity -->

<!-- jhub:end -->

### 期望行业（参考上限 80 字）
<!-- jhub:field industry -->
人工智能 / 计算机软件 / 互联网
<!-- jhub:end -->

### 专业技能（参考上限 2000 字）
<!-- jhub:field skillsText -->
1. 熟练使用 Java 进行后端开发，具备集合、并发、IO 与 JVM 基础，有多个后端项目开发经验。
2. 熟练使用 Spring Boot 开发后端服务，能运用 Spring MVC、MyBatis-Plus、JUnit 5 完成接口设计、业务实现与测试。
3. 熟练使用 MySQL 进行数据建模与 SQL 开发，具备事务、索引、隔离级别及并发一致性处理经验。
4. 熟练使用 Spring AI 2.0 进行 Agent 应用开发，能运用 ChatMemory、Advisor、上下文压缩、Tool Calling、RAG 与 Ollama 集成。
5. 熟悉 Cordis 插件化框架，能进行模块化功能设计，理解服务注入、生命周期、配置、事件与插件扩展边界。
6. 熟悉 MCP 与工具调用，能运用 MCP SDK、Function Calling/Tool Calling、工具注册与路由、执行安全与权限审计。
7. 熟悉 Docker 与 Docker Compose，能进行容器化部署与常见镜像、容器、卷、网络配置。
8. 熟悉 Redis 与 Kafka，能运用 Redis 常用数据结构与缓存方案，理解 Kafka 消息队列、分区与消费者组基础及可靠性实践。
9. 熟悉 Flowable 工作流，能进行审批流程、待办/已办、退回/重提等业务开发。
10. 熟悉微服务与分库分表实践，有 Mycat 分库分表与业务垂直拆分经验，了解常见微服务治理环节。
11. 熟悉 Node.js 与 Vue 3（Vite）前端开发，有实际项目使用经验，可结合 VibeCoding 完成快速原型落地。
12. 熟悉 Python 工具开发，能运用 MCP SDK、ASGI/uvicorn 与 Ollama 接口实现本地工具服务与数据调用管线，并有将 Python 通路改写为 Rust 常驻服务的实践；了解 LangChain 核心组件。
<!-- jhub:end -->

## 项目经历

### 项目 1 · DeepSeek Harness Agent 运行时与工具调用
<!-- jhub:project 0 -->
#### 项目名称
<!-- jhub:pfield name -->
DeepSeek Harness Agent 运行时与工具调用
<!-- jhub:end -->

#### 项目角色
<!-- jhub:pfield role -->
独立设计并实现扩展插件
<!-- jhub:end -->

#### 起止时间
<!-- jhub:pfield period -->
2026.10–2026.12
<!-- jhub:end -->

#### 项目链接
<!-- jhub:pfield link -->

<!-- jhub:end -->

#### 项目描述
<!-- jhub:pfield description -->
技术栈：TypeScript · Node.js · Rust · Python · Cordis · MCP · SQLite FTS5 · Ollama
不改上游仓库源码，用本地补丁补齐预设插件热重载；以引用计数包装子进程启动并接管 Windows 作业对象，防止热更新误杀运行中进程、卸载恢复原方法；14 项 Node 与 9 项 Rust 测试通过。
针对只能输出文本的网页模型，自研工具指令解析与执行循环：拒绝白名单外工具与危险命令路径，依赖前序结果或先写后读的调用排到下一轮，只读并发、写入串行；216 项离线测试通过。
为控制网页委派多轮重发历史带来的上下文膨胀，自研工具结果压缩：保留报错原文、路径与哈希行，折叠重复内容并标省略量，超 2 万字符改为文本附件、发送失败按行分段；自建夹具字节减少 82.5–97.0%。
治理长会话工具循环不靠一刀切硬停：按用户输入轮次设置调用预算，分别限制桌面操作、同工具连续失败与超长等待，超预算仅可修改文件收尾，拒绝时说明原因、不改参数；8 项单测通过并在真实会话触发验证。
将子组件分散端口统一到一个本地网关：校验请求来源与随机令牌，网页配对默认拒绝，事件写数据库失败时先落暂存文件并在重启后回放，避免事件丢失；109 项网关测试通过。
用零外部依赖的纯 Rust 重写笔记 MCP 服务、去掉 Python 环境依赖，对齐原版的参数校验与标题路径规则，仅本机 HTTPS 回环地址接受自签证书；10 项单测与 49 项兼容性测试全过。
<!-- jhub:end -->

#### 项目业绩
<!-- jhub:pfield achievement -->
不改上游仓库源码，用本地补丁补齐预设插件热重载；以引用计数包装子进程启动并接管 Windows 作业对象，防止热更新误杀运行中进程、卸载恢复原方法；14 项 Node 与 9 项 Rust 测试通过。
<!-- jhub:end -->

### 项目 2 · exam-system 在线测评与 AI 复习系统
<!-- jhub:project 1 -->
#### 项目名称
<!-- jhub:pfield name -->
exam-system 在线测评与 AI 复习系统
<!-- jhub:end -->

#### 项目角色
<!-- jhub:pfield role -->
个人全栈项目
<!-- jhub:end -->

#### 起止时间
<!-- jhub:pfield period -->
2026.09–2026.12
<!-- jhub:end -->

#### 项目链接
<!-- jhub:pfield link -->

<!-- jhub:end -->

#### 项目描述
<!-- jhub:pfield description -->
技术栈：Java 17 · Spring Boot 4.1.1 · Spring AI 2.0.3 · Ollama · MyBatis-Plus · MySQL · Vue 3 · TypeScript
基于 Spring Boot 与 Spring AI 2.0 独立交付笔记复习微服务，以 BM25 与向量倒数排名融合完成混合检索，按文本块哈希复用未变向量并在向量异常时降级关键词检索；完成 169 篇本地演示笔记、3291 个文本块的索引验证。
构建问答与规划意图分流的复习助手，模型输出的引用仅保留当轮召回白名单内的链接并校正行号；服务端强制计划初始为待开始状态，仅允许用户显式推进进度，模型调用异常时回退真实章节地图生成计划。
实现业务后端与 AI 微服务的隔离接入，通过服务间令牌鉴权、默认关闭配置与超时控制保障安全，将 HTTP 外呼置于数据库事务之外；按用户标识过滤计划数据并归档旧生效计划，防止跨用户进度篡改。
将单体后端按业务域拆分为九个模块，以显式数据范围对象替代隐式 SQL 改写；完善检索降级与越权校验等自动化测试，本机环境通过微服务 19 例、后端 97 例与前端 120 例测试。
<!-- jhub:end -->

#### 项目业绩
<!-- jhub:pfield achievement -->
将单体后端按业务域拆分为九个模块，以显式数据范围对象替代隐式 SQL 改写；完善检索降级与越权校验等自动化测试，本机环境通过微服务 19 例、后端 97 例与前端 120 例测试。
<!-- jhub:end -->

### 项目 3 · WebCode 面向网页 AI 的本地工具网关
<!-- jhub:project 2 -->
#### 项目名称
<!-- jhub:pfield name -->
WebCode 面向网页 AI 的本地工具网关
<!-- jhub:end -->

#### 项目角色
<!-- jhub:pfield role -->
独立维护 fork
<!-- jhub:end -->

#### 起止时间
<!-- jhub:pfield period -->
2026.10–2026.12
<!-- jhub:end -->

#### 项目链接
<!-- jhub:pfield link -->
https://github.com/juice094/webcode
<!-- jhub:end -->

#### 项目描述
<!-- jhub:pfield description -->
技术栈：TypeScript · Node.js · Express · Chromium MV3 扩展 · zod · MCP SDK · Playwright
抽象 6 个宿主接口解耦网关与编辑器 API，将 24 个文件改为构造注入并平移原有实现，无终端宿主下自动过滤不可用工具，使网关可作为无头进程嵌入外部 Agent 宿主，530 条网关单元测试通过。
针对多标签页共享网关时单令牌无法区分调用方的问题，设计按工作区持久化的多租户会话表，在同一工作区根内按令牌串行执行写类工具、跨根并行，读类不阻塞，会话过期或吊销时强制释放，22 条写锁用例通过。
针对超长构建与测试日志撑爆网页输入框并稀释模型注意力的问题，构建工具结果压缩管线，依次执行进度噪声过滤、重复行折叠与首尾保留，对含路径、哈希和错误码的行设置保护，初始化快照强制豁免压缩。
<!-- jhub:end -->

#### 项目业绩
<!-- jhub:pfield achievement -->
抽象 6 个宿主接口解耦网关与编辑器 API，将 24 个文件改为构造注入并平移原有实现，无终端宿主下自动过滤不可用工具，使网关可作为无头进程嵌入外部 Agent 宿主，530 条网关单元测试通过。
<!-- jhub:end -->
