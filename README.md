<div align="center">

# juice094

[![GitHub](https://img.shields.io/badge/GitHub-juice094-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/juice094)
[![Email](https://img.shields.io/badge/Email-humiao2007%40gmail.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:humiao2007@gmail.com)
[![Résumé](https://img.shields.io/badge/R%C3%A9sum%C3%A9-Agent%20%26%20Java-2ea44f?style=for-the-badge&logo=markdown&logoColor=white)](./resume/handwritten/README.md)

</div>

<p align="center">
  <a href="#项目">项目</a> ·
  <a href="#show-me-the-code">Show me the code</a> ·
  <a href="./projects/README.md">项目架构</a> ·
  <a href="./notes/README.md">技术笔记</a> ·
  <a href="./research/README.md">研究草稿</a> ·
  <a href="./resume/README.md">简历</a>
</p>

## 简历与近期主力项目

- **简历定稿（Markdown / PDF）**：
  - Agent 主投（Agent 平台 / 运行时方向）：[Markdown](./resume/handwritten/resume-agent-v04.md) · [PDF](./resume/previews/resume-agent-v04.pdf)
  - Java 保底（Java + AI 应用开发方向）：[Markdown](./resume/handwritten/resume-java-v03.md) · [PDF](./resume/previews/resume-java-v03.pdf)
  - 项目单文件档案与技能清单：[resume/handwritten/](./resume/handwritten/README.md)

| 项目方向 | 一句话定位 | 项目档案 | 公开代码仓 |
|:---|:---|:---|:---|
| DeepSeek Harness × Cordis Agent 平台实践 | 11 个插件包 bundle 治理、预设热重载补丁、子进程托管与工具预算守卫 | [项目档案](./resume/handwritten/projects/dsh-platform.md) | 代码仓未公开 |
| WebCode 本地工具网关 | 面向网页 AI 的本地工具网关，多工作区会话写锁与宿主解耦 | [项目档案](./resume/handwritten/projects/webcode.md) | [juice094/webcode](https://github.com/juice094/webcode) |
| exam-system 在线测评与 AI 复习系统 | Spring Boot + Spring AI 2.0 混合检索 RAG、引用护栏与意图分流 | [项目档案](./resume/handwritten/projects/exam-system.md) | 代码仓未公开 |
| 企业级团队协作平台 OA | Flowable 观测态审批接入、状态机并发防重与四层权限守卫 | [项目档案](./resume/handwritten/projects/oa.md) | 团队项目（本仓存档案） |
| 拾光市集 shiguang-mall | 商城下单库存条件更新、独立事务订单号序列与多路推荐 | [项目档案](./resume/handwritten/projects/shiguang-mall.md) | 代码仓未公开 |

> 代码链接只列已实测公开的仓库；标注「代码仓未公开」的项目以本仓项目档案、决策点与技术栈说明供面试与审阅参考。下方为基础/早期代表项目。

## 项目

**仍在维护**

- **[syncthing-rust](https://github.com/juice094/syncthing-rust)** — Syncthing BEP 协议的 Rust 实现，与官方 Go 版本线格式互通，可互相同步。三平台预编译单文件，无需运行时依赖。当前版本 v3.0.5。

**已收尾 / 已归档（源码可读，不再维护）**

- **[Clarity](https://github.com/juice094/clarity)** — 本地优先的分布式人格运行时，单一身份跨模型与设备。v0.3.3 后归档。
- **[devbase](https://github.com/juice094/devbase)** — 开发者工作区编译器，把代码上下文、知识记忆与 Agent 推理路径放进一个 Rust 引擎。v0.20.1 后收尾。

## Show me the code

> 最新可运行产物：**syncthing-rust v3.0.5** — *Data-Loss Hardening + E2E Race Elimination*

~~~bash
# 单文件静态二进制，零运行时依赖
curl -LO https://github.com/juice094/syncthing-rust/releases/download/v3.0.5/syncthing-x86_64-linux
chmod +x syncthing-x86_64-linux
./syncthing-x86_64-linux --help

# 启动后 TUI 实时同步状态，同时暴露 REST API 与 Prometheus /metrics
./syncthing-x86_64-linux
~~~

| 平台 | Release 资产 | 大小 |
|---|---|---|
| Linux x86_64 | [`syncthing-x86_64-linux`](https://github.com/juice094/syncthing-rust/releases/download/v3.0.5/syncthing-x86_64-linux) | 12.3 MB |
| macOS x86_64 | [`syncthing-x86_64-darwin`](https://github.com/juice094/syncthing-rust/releases/download/v3.0.5/syncthing-x86_64-darwin) | 10.5 MB |
| Windows x86_64 | [`syncthing-x86_64-windows.exe`](https://github.com/juice094/syncthing-rust/releases/download/v3.0.5/syncthing-x86_64-windows.exe) | 15.3 MB |

**源码与架构**：[syncthing-rust 源码](https://github.com/juice094/syncthing-rust) · [架构决策表](./projects/syncthing-rust.md) · 19 个 MCP tools 供 Agent 直接调用
