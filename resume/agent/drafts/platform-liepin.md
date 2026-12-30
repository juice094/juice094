---
title: "猎聘在线简历逐栏稿（Agent 主投版）"
type: resume-platform-template
platform: liepin
variant: agent
updated: 2026-12-30
status: draft
---

> 由求职聚合助手从 resume/handwritten/ 定稿真源生成/同步（Agent 主投版），存放于 agent/drafts/ 候选草稿区。
> 线上填写、保存与投递前须本人逐栏终审；字数上限以平台当前页面提示为准，此处标注仅作参考。

## 基本与优势字段

### 个人优势
<!-- jhub:field advantages -->
具备 Agent 运行时扩展与 Java AI 应用交付经验：在开源 DSH 上以本地补丁补齐预设热重载，通过统一网关与工具结果压缩控制上下文开销；使用 Spring AI 2.0 落地混合检索与引用护栏，并以 Java 完成测评后端的事务一致性与权限治理。

Agent 平台 / 运行时开发工程师（2027 届本科），在校-月内到岗，可实习 3–6 个月（每周 5 天）
<!-- jhub:end -->

### 期望职位
<!-- jhub:field expectRole -->
Agent 平台 / 运行时开发工程师
<!-- jhub:end -->

### 期望薪资（请核对本人预期后填写）
<!-- jhub:field expectSalary -->

<!-- jhub:end -->

### 期望城市（请核对本人意向后填写）
<!-- jhub:field expectCity -->

<!-- jhub:end -->

### 期望行业
<!-- jhub:field industry -->
人工智能 / 计算机软件 / 互联网
<!-- jhub:end -->

### 技能标签
<!-- jhub:field skillsText -->
Java、Spring Boot、MyBatis-Plus、MySQL、Spring AI、RAG、Ollama、MCP、Cordis、Node.js、TypeScript、Vue 3、Docker、Redis、Kafka、Flowable、Python、Rust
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
<!-- jhub:end -->
#### 项目业绩
<!-- jhub:pfield achievement -->
为控制网页委派多轮重发历史带来的上下文膨胀，自研工具结果压缩：保留报错原文、路径与哈希行，折叠重复内容并标省略量，超 2 万字符改为文本附件、发送失败按行分段；自建夹具字节减少 82.5–97.0%。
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
