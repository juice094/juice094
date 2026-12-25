---
project: Clarity
period: 2026.04 — 2026.08
repo: https://github.com/juice094/clarity
status: 已归档（早期历史项目档案，不进当前一页主简历）
governance: 正文 AI 直接维护
---

# Clarity — 本地优先 AI Agent 系统（早期项目档案）

## 已核验事实

| 事实 | 值 | 来源 | 核验日期 |
|:---|:---|:---|:---|
| commits / 最终版本 | 1,026 commits · v0.3.3 | GitHub API（12-04 快照） | 2026-12-04 |
| 归档状态 | 已归档（pushed 止于 2026-08-11） | GitHub API | 2026-12-04 |

> 禁用未核实数字：测试数（1,243 vs 1,889 两说）、crate 数（22 vs 23 两说）、LOC、「步骤遗漏率 40%→接近零」（未在已核验事实区）。当前对外主简历以 Agent 平台 / exam-system / WebCode 等近期项目为主，本项目只作背景档案。

## 正文（定稿）

- 早期本地优先 AI Agent 运行时探索，支持 ReAct / Plan 两种执行模式，最终版本 v0.3.3，累计 1,026 次提交（12-04 快照），现已归档不再维护。
- 实现 MCP 工具协议的 stdio / SSE / WebSocket 三种传输方式，使 LLM 能调用本地文件、搜索与 shell 能力。
- 基于 SQLite 单文件实现混合记忆检索（向量相似度 UDF + BM25 关键词检索），不依赖外部向量数据库。
- 同一 Agent 内核支撑桌面 GUI（egui）、终端 UI（ratatui）、后台服务与移动端 FFI（UniFFI）多端入口。
