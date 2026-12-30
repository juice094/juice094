# STAR 素材：Clarity

> _provenance_: ai-extracted · 2026-12-04 · 来源：项目级=README.zh.md + PROJECT_STATUS.md（GitHub，本机无仓）；模块级=docs/planning/PROJECT_STATUS.md（pointer 指向，未精读）。

## 1. 材料提取表

| 字段 | 提取内容 | 来源 | 可信度 |
|:---|:---|:---|:---|
| 项目/模块名称 | Clarity — Rust 原生个人 AI 运行时（已归档） | README 标题 + API archived | 高 |
| 业务/技术问题 | AI 工具碎片化：聊天/编程/任务/记忆各自为政，无一覆盖完整工作流 | README「是什么 & 为什么」 | 中（定位自述） |
| 技术栈/方案 | 单 Agent 内核 + 六入口（TUI/egui/Web IDE/headless/托盘/移动 FFI）；Candle GGUF 本地推理；SQLite+BM25+向量混合记忆 | README「核心能力」 | 高 |
| 核心动作 | **独立完成**运行时架构与实现 + **设计** SPMC 事件总线统一前后端 | README + findings | 高 |
| 关键难点 | 六前端共享内核且不互相 import（WireMessage/ViewCommand 统一协议）；egui 文字测量精度（Pretext，文档记载 1.45% 偏差） | README + findings | 中 |
| 指标结果 | 1,026 commits · v0.3.3 · 已归档（API 实测）；测试数**三说矛盾**（§5）；CI 10-job 全绿（STATUS 自述） | §5 | 高/低 |
| 业务价值 | 单二进制零依赖分发（无需 Python/Node/Ollama），Releases 提供预构建安装包 | README | 中 |
| 个人贡献边界 | **独立完成**（个人项目） | — | 高 |
| 证据链接 | github.com/juice094/clarity · Releases · ARCHITECTURE.md · docs/planning/PROJECT_STATUS.md | README | 高 |

## 2. STAR 草稿

> 针对【AI 工具碎片化、会话与记忆不随人迁移（取 README「是什么 & 为什么」，一句压缩）】，使用【Rust 单内核多入口：Candle GGUF 本地推理 + SQLite 混合记忆 + MCP 工具协议（取 README「核心能力」，只留与动作相关项）】完成【本地优先 Agent 运行时独立实现（ReAct/Plan 双模式）+ SPMC 事件总线设计（取 README/findings，标注：新增实现）】，实现【六入口共享同一内核、单二进制零依赖分发、1,026 commits 至 v0.3.3 归档收官（取 API 实测 + Releases）】，支撑【离线可用的个人 AI 基础设施：无 API key 时自动回退本地推理（取 README 快速开始，定性）】。个人贡献：【独立完成】；证据：【仓库 README + Releases + ARCHITECTURE.md】。

## 3. 精简版 bullet

- 独立实现本地优先 AI Agent 运行时：ReAct/Plan 双模式 + MCP 三传输工具协议，Candle GGUF 本地推理零外部依赖。
- 设计 SPMC 事件总线统一六种前端入口（TUI/桌面/Web/无头/托盘/移动 FFI）共享同一 Agent 内核。
- SQLite 单文件混合记忆（BM25 + 手写向量 UDF），会话跨入口持久化；项目 1,026 commits 收官归档（v0.3.3）。

## 4. README 补强建议

1. **测试数三说必须先裁决再引用**：以归档前最后一次 CI 运行计数为准实测一次，写进 PROJECT_STATUS 并同步各 README——当前 1,243 / 1,378 / 1,889 三版并存是简历最大雷区。
2. 「步骤遗漏率 ~40% → 接近零」补**测量方法与样本**（多少次任务、如何判定遗漏），否则降级为机制描述。
3. 归档仓库 README 顶部补**归档声明与最终状态指针**（API 已 archived，README 未自述），访读者与 agent 都受益。

## 5. 矛盾与口径裁决

| 简历抽象表述 | 实施事实 | 裁决 |
|:---|:---|:---|
| 测试数 1,243（yaml）/ 1,889（zh 系）/ 1,378（STATUS 06-15） | 三说并存，均自述 | **都不用**；补实测后统一 |
| 「2026.04 — 至今」 | API archived=true，pushed 止 2026-08-11 | **用 2026.04 — 2026.08 + 已归档** |
| crates 22 vs 23 | 未决（本机无仓） | 不写 |
| 「步骤遗漏率 40%→0」 | 项目文档口径，无原始数据 | 可讲机制，精确数字标文档口径或不用 |
| Vercel 前端「公网可访问」 | 存活未验证 | 不写 |

## 6. 缺失字段清单

- 缺**本机仓库** → 测试数/crates/LOC 均无法实测；补实测需先 clone 归档仓。
- 缺**模块级 README**（crates/* 未见模块文档清单）→ 架构叙述目前只到 README/ARCHITECTURE 级。
- Plan 模式效果缺**原始实验记录** → 按 §4.2 处理。
