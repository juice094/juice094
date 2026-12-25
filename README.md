<div align="center">

**Agent 运行时与插件化 · Java / Spring AI 应用 · 本地优先系统工具**

2027 届本科 · 关注 Cordis 插件化、MCP 工具治理、上下文与 RAG 工程及可验证的交付

[![GitHub](https://img.shields.io/badge/GitHub-juice094-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/juice094)
[![Email](https://img.shields.io/badge/Email-jingxiao.zhou.dev%40gmail.com-EA4335?style=flat-square&logo=gmail&logoColor=white)](mailto:jingxiao.zhou.dev@gmail.com)
[![Resume](https://img.shields.io/badge/Resume-材料索引-2ea44f?style=flat-square&logo=readthedocs&logoColor=white)](./resume/README.md)

</div>

<p align="center">
  <a href="#projects">精选项目</a> ·
  <a href="#practice">近期工程实践</a> ·
  <a href="#quickstart">快速运行</a> ·
  <a href="./projects/README.md">项目架构</a> ·
  <a href="./notes/README.md">技术笔记</a> ·
  <a href="./research/README.md">研究草稿</a>
</p>

---

<a id="projects"></a>
## 精选项目

> 在维护项目的指标徽章由 shields.io 实时拉取 GitHub API 渲染；下载区固定为已核验版本。

### [syncthing-rust](https://github.com/juice094/syncthing-rust) [![Stars](https://img.shields.io/github/stars/juice094/syncthing-rust?style=flat-square&label=stars&labelColor=555&color=181717)](https://github.com/juice094/syncthing-rust) [![Release](https://img.shields.io/github/v/release/juice094/syncthing-rust?style=flat-square&label=release&labelColor=555&color=2ea44f)](https://github.com/juice094/syncthing-rust/releases) [![Last Commit](https://img.shields.io/github/last-commit/juice094/syncthing-rust?style=flat-square&label=last%20commit&labelColor=555&color=181717)](https://github.com/juice094/syncthing-rust/commits) [![Commits](https://img.shields.io/github/commit-activity/t/juice094/syncthing-rust?style=flat-square&label=commits&labelColor=555&color=181717)](https://github.com/juice094/syncthing-rust/commits)

Syncthing BEP 协议的 Rust 实现，与官方 Go 守护进程线格式互通、可双向同步；零运行时依赖单静态二进制，带 TUI、REST API、系统托盘与 MCP Bridge。

<sub>2026-12 持续维护依赖升级与跨平台 CI。</sub>

### [webcode](https://github.com/juice094/webcode) [![Stars](https://img.shields.io/github/stars/juice094/webcode?style=flat-square&label=stars&labelColor=555&color=181717)](https://github.com/juice094/webcode) [![Release](https://img.shields.io/github/v/release/juice094/webcode?style=flat-square&label=release&labelColor=555&color=2ea44f)](https://github.com/juice094/webcode/releases) [![Last Commit](https://img.shields.io/github/last-commit/juice094/webcode?style=flat-square&label=last%20commit&labelColor=555&color=181717)](https://github.com/juice094/webcode/commits) [![Commits](https://img.shields.io/github/commit-activity/t/juice094/webcode?style=flat-square&label=commits&labelColor=555&color=181717)](https://github.com/juice094/webcode/commits)

连接网页 AI 与本地工作区的开源网关与浏览器扩展（基于 `three-water666/webcode` 重构维护）。支持 DSH 插件 bundle 安装、多标签工作区/角色会话、按令牌写锁、宿主能力抽象与分级工具审批。

> 源码之外的取舍与架构记录见 [项目架构索引](./projects/README.md)，含各项目关键决策与边界说明。

<details>
<summary>已归档项目 · 源码可读，不再维护</summary>

| 项目 | 一句话说明 | 状态 |
|:---|:---|:---|
| **[Clarity](https://github.com/juice094/clarity)** | 本地优先的分布式人格运行时：单二进制编排 LLM、MCP 工具与 BM25+向量记忆，跨模型与设备保持单一身份。 | 已归档 · `v0.3.3` · 1,026 commits |
| **[devbase](https://github.com/juice094/devbase)** | 开发者工作区编译器：把代码上下文、知识记忆与 Agent 推理路径收敛进一个 Rust 引擎。 | 已收尾 · `v0.20.1` · 489 commits |

</details>

---

<a id="practice"></a>
## 近期工程实践

> 以下工作位于私有工程仓或团队协作仓库，不附公开仓库链接；仅列职责与架构方向，详细口径以面试沟通与定稿简历为准。

| 方向 | 实践内容 | 技术关键词 |
|:---|:---|:---|
| **Agent 运行时与插件平台** | 基于 DSH / Cordis 的插件 bundle 化与预设级热重载补丁；统一本地网关与 Rust Job Object 子进程守护；工具调用预算熔断、MCP 按需挂载与上下文开销治理；本地离线语音朗读与网页会话向原生会话页的投影复用。 | `Cordis` · `MCP` · `插件生命周期` · `Rust Job Object` · `上下文工程` |
| **Java + AI 应用与后端一致性** | 考试系统独立 AI 复习服务（笔记 RAG、引用白名单、复习计划持久化与后端聚合）；团队 OA 的 Flowable 审批接入与本地事务对账、状态机条件更新与并发守卫、异步邮件与审计事件推送；商城交易一致性与安全上传链路。 | `Java` · `Spring Boot` · `Spring AI` · `MySQL` · `Redis` · `Flowable` |
| **检索召回与工程验证** | SQLite FTS5 + 向量 RRF 混合召回、检索基线与 goldset 回归评测、记忆冲突与语料治理；为个人项目建立从证据索引到测试实测的复刻材料流水线。 | `FTS5` · `RRF` · `向量检索` · `RAG 评测` |

---

<a id="quickstart"></a>
## Show me the code

### 1. webcode — 在 DSH 中直接安装

1. 在 DSH 打开 **插件 → 添加插件**，粘贴仓库地址 `https://github.com/juice094/webcode` 并批准构建脚本。
2. 在 Edge / Chrome 打开 `edge://extensions`（或 `chrome://extensions`），开启 **开发人员模式 → 加载解压缩的扩展**，选择日志中输出的 `bridge` 目录（默认位于 `%LOCALAPPDATA%\webcode\browser-extensions\bridge`）。
3. 刷新网页 AI 对话页，点击工具栏 `webcode` 图标，选择工作区与角色并配对。

详细步骤与独立 VS Code 模式见 [webcode README](https://github.com/juice094/webcode#readme)。

### 2. syncthing-rust — 下载即用静态二进制

> 当前已核验下载版本：**[v3.0.5](https://github.com/juice094/syncthing-rust/releases/tag/v3.0.5)** — *Data-Loss Hardening + E2E Race Elimination*（最新版本见 [Releases](https://github.com/juice094/syncthing-rust/releases)）

```bash
# Linux x86_64
curl -LO https://github.com/juice094/syncthing-rust/releases/download/v3.0.5/syncthing-x86_64-linux
chmod +x syncthing-x86_64-linux
./syncthing-x86_64-linux --help
```

```powershell
# Windows PowerShell (x86_64)
curl.exe -LO https://github.com/juice094/syncthing-rust/releases/download/v3.0.5/syncthing-x86_64-windows.exe
.\syncthing-x86_64-windows.exe --help
```

| 平台 | Release 资产 | 大小 |
|:---|:---|---:|
| Linux x86_64 | [`syncthing-x86_64-linux`](https://github.com/juice094/syncthing-rust/releases/download/v3.0.5/syncthing-x86_64-linux) | 12.3 MB |
| macOS x86_64 | [`syncthing-x86_64-darwin`](https://github.com/juice094/syncthing-rust/releases/download/v3.0.5/syncthing-x86_64-darwin) | 10.5 MB |
| Windows x86_64 | [`syncthing-x86_64-windows.exe`](https://github.com/juice094/syncthing-rust/releases/download/v3.0.5/syncthing-x86_64-windows.exe) | 15.3 MB |

---

**延伸阅读**

- [syncthing-rust 架构决策](./projects/syncthing-rust.md)
- [技术笔记库](./notes/README.md)（Rust / AI Agent / Java 后端学习路线与面试复盘）
- [简历定稿与单页 PDF（Agent 主投 v0.4 / Java 保底 v0.3）](./resume/handwritten/README.md)
- 近期项目单档案：[DSH × Cordis](./resume/handwritten/projects/dsh-platform.md) · [exam-system](./resume/handwritten/projects/exam-system.md) · [WebCode](./resume/handwritten/projects/webcode.md) · [OA](./resume/handwritten/projects/oa.md) · [拾光商城](./resume/handwritten/projects/shiguang-mall.md)
