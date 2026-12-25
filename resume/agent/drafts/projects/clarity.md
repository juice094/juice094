# 草稿：Clarity

> _provenance_: ai-assembled · 生成 2026-12-04 · AI 草稿素材（可直接定稿入 `handwritten/`，数字须与已核验事实一致）


- period：2026.04 — 2026.08｜metrics 草稿：1,026 commits · v0.3.3 · 已归档 · 零 panic

- 一句话定位（草稿）：让 AI 助手跨设备保持一致人格的本地 Agent 系统

## bullet 草稿

- 本地优先的 AI Agent 运行时：ReAct + Plan 双模式执行，步骤遗漏率从约 40% 降到接近零。
- MCP 工具协议三传输实现（stdio / SSE / WebSocket），LLM 可调本地文件、搜索、shell 等能力。
- SQLite 单文件混合记忆检索：手写向量相似度 UDF + BM25 关键词检索，零外部向量数据库依赖。
- 桌面 GUI（egui）、终端 UI（ratatui）、后台服务、移动端 FFI（UniFFI）共享同一 Agent 内核。
