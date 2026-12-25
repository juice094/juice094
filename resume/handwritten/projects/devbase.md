---
project: devbase
period: 2026.04 — 2026.06
repo: https://github.com/juice094/devbase
status: 已收尾（早期历史项目档案，不进当前一页主简历）
governance: 正文 AI 直接维护
---

# devbase — 开发者知识库与上下文编译器（早期项目档案）

## 已核验事实

| 事实 | 值 | 来源 | 核验日期 |
|:---|:---|:---|:---|
| commits / 版本 | 489 commits · v0.20.1 | GitHub API（12-04 快照） | 2026-12-04 |
| workspace 结构 | 13 crate | 本机 `cargo metadata` 实测 | 2026-12-04 |

> 禁用未实测数字：MCP 工具数（71 为手写未实测值）、LOC、测试数。当前主投简历不占位，仅保留项目档案。

## 正文（定稿）

- 开发者工作区上下文工具，将代码与笔记整理为 Agent 可检索的上下文；版本 v0.20.1，工作区含 13 个 crate（本机 `cargo metadata` 实测）。
- 通过 MCP 协议（stdio）暴露工具集，覆盖代码符号检索、Git 分析、笔记搜索与 YAML 工作流执行。
- 本地语义检索链路采用 Tantivy 全文/符号索引配合 SQLite BLOB 存储 embedding 与手写余弦相似度 UDF，不依赖云端向量服务。
- 提供 YAML DAG 工作流引擎，支持顺序步骤、子工作流、并行、条件与循环五种步骤类型。
