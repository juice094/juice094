# 草稿：devbase

> _provenance_: ai-assembled · 生成 2026-12-04 · AI 草稿素材（可直接定稿入 `handwritten/`，数字须与已核验事实一致）


- period：2026.04 — 2026.06｜metrics 草稿：489 commits · v0.20.1 · 13 workspace crate

- 一句话定位（草稿）：把代码和笔记编译成 AI 能理解的上下文

## bullet 草稿

- 通过 MCP 协议（stdio）暴露工具集，覆盖代码符号检索、Git 分析、笔记搜索、YAML 工作流执行。
- 零云端依赖语义检索：Tantivy 全文/符号索引 + SQLite BLOB 存 embedding + 手写 cosine_similarity UDF。
- YAML DAG 工作流引擎：支持 Skill、子工作流、并行、条件判断、循环 5 种步骤类型。
