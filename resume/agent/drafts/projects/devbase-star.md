# STAR 素材：devbase

> _provenance_: ai-extracted · 2026-12-04 · 来源：项目级=README.md（本机仓）；模块级=crates/*/README.md ×11（**均为占位 stub，不可用**，见 §4/§6）。

## 1. 材料提取表

| 字段 | 提取内容 | 来源 | 可信度 |
|:---|:---|:---|:---|
| 项目/模块名称 | devbase — 开发者工作空间的世界模型编译器 | README 标题 | 高 |
| 业务/技术问题 | 代码上下文、知识记忆与智能体推理分散，AI 缺少可推理的结构化环境模型 | README「简介」 | 中（定位自述） |
| 技术栈/方案 | tree-sitter 多语言解析 + Tantivy BM25 + SQLite BLOB 向量（cosine_similarity UDF）+ MCP stdio + ratatui | README「技术栈」 | 高 |
| 核心动作 | **独立完成**架构与实现（感知→编码→编译三层）+ **新增** YAML DAG 工作流引擎 + **建立**架构红线 CI | README + findings | 高 |
| 关键难点 | 零 ML 运行时依赖下做语义检索（SQLite UDF 替代向量库）；crate 依赖方向防腐（引用超 5 个禁止再拆） | README + findings | 高 |
| 指标结果 | 489 commits · v0.20.1（API 实测）；13 workspace crate（cargo metadata 实测）；README badge「616+ tests / 71 tools / 0 clippy」为**自述徽章未实测** | §5 | 高/低 |
| 业务价值 | 本地优先零数据出机；人类 TUI 仪表盘 + AI 经 MCP 调用双入口（自述定位） | README | 中 |
| 个人贡献边界 | **独立完成**（个人项目） | — | 高 |
| 证据链接 | github.com/juice094/devbase · docs/reference/mcp-tools.md（README 指向） | README | 中 |

## 2. STAR 草稿

> 针对【代码/笔记/工作流分散、AI 缺少可推理上下文（取 README「简介」，一句压缩）】，使用【tree-sitter + Tantivy + SQLite 向量 UDF + MCP stdio（取 README「技术栈」，只留与动作相关项）】完成【三层「世界模型编译器」独立实现 + YAML DAG 工作流引擎新增（取 README/结构，标注：新增实现）】，实现【13 workspace crate 依赖方向受控、生产代码零 panic 的架构红线 CI（取本机实测 + CI 红线，README 徽章数字未实测不用）】，支撑【本地优先：TUI 给人、MCP 工具集给 AI 的双入口自用工作流（取 README 定位，定性）】。个人贡献：【独立完成】；证据：【仓库 README + docs/reference/mcp-tools.md】。

## 3. 精简版 bullet

- 独立设计「世界模型编译器」：tree-sitter + Tantivy + SQLite 向量 UDF，零云端依赖把代码库与笔记编译为 AI 可推理上下文。
- 以 MCP 协议（stdio）暴露工具集，配套 YAML DAG 工作流引擎（5 种步骤类型、拓扑调度、子工作流递归）。
- 落地 G1–G7 架构红线 CI：依赖注入、测试密封、生产代码零 panic，13 crate 依赖方向受控。

## 4. README 补强建议

1. **crate 级 README 全是占位 stub**（「一句话职责：devbase-workflow-model workspace crate.」）——这是模块级提取断链的根因：至少核心 crate（registry/search/mcp/workflow-model）补真实三节（问题/设计/验证）。
2. badge 数字（616+ tests / 71 tools）改**实测口径**或摘链接到可复跑命令；当前属自述，简历不可用。
3. 补一篇**架构决策记录**（为何 SQLite UDF 而非向量库）——已有素材散落在红线文档，聚合一处即可被 STAR 直接引用。

## 5. 矛盾与口径裁决

| 简历抽象表述 | 实施事实 | 裁决 |
|:---|:---|:---|
| 「71 个 MCP 工具」 | README 自述 badge，未实测 | 写「工具集」定性；或数完注册表实测后再用 |
| 「616+ tests」 | README 自述 badge | 同上，未实测不用 |
| 「12 crate」 | cargo metadata 实测 13 | **用 13** |
| 「2026.01 开始」 | 建仓 2026-04-15 | **用 2026.04 — 2026.06** |

## 6. 缺失字段清单

- 缺**模块级 README 真实内容**（11 份全 stub）→ §4.1 补齐前，模块级字段只能引用主 README 与 findings。
- 缺**测试/工具数实测** → 补实测命令输出后再进简历。
- 项目停滞 160 天未归档 → 简历已写止期 2026.06；若重启再更新。
