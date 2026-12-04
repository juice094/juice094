# 发现：devbase

> _provenance_: ai-assembled · 2026-12-04 · 已收尾（停滞未归档）。

## 数字回源

| 发现 | 值 | 等级 |
|:---|:---|:---|
| commits / 版本 | 489 · v0.20.1 | API 实测 |
| workspace | 13 crate | 本机 cargo metadata 实测 |
| MCP 工具数 | 71 为手写值，未实测 | **勿直接用，用「工具集」定性** |

## 技术与架构发现

1. **世界模型编译器定位**：tree-sitter 解析 + SQLite 注册表 + Tantivy 索引，把代码库/PARA 笔记/工作流编译为 AI 可推理的结构化上下文，经 MCP（stdio）暴露。
2. **零云端语义检索**：SQLite BLOB 存 embedding + 自定义 `cosine_similarity` UDF，默认构建零 ML 运行时依赖。
3. **架构红线工程化**：G1–G7 / RF-1–RF-7 红线进 CI 强制检查（依赖注入、测试密封性、零生产 panic），生产代码 `unwrap/expect/panic` 为 0。
4. **crate 拆分纪律**：以无耦合根 crate 为锚，内部引用超 5 个即禁止继续拆——防依赖方向腐化。
5. **YAML DAG 工作流引擎**：5 种步骤类型、拓扑调度、变量插值、子工作流递归。

## 教训

「12 crate」旧口径与本机实测 13 不符（含主 crate）——workspace 成员数以 `cargo metadata` 为准，不沿用文档。
