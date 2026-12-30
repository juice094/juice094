# 历史存档（Archived）

本目录保存已完成历史使命的内容，按仓库定性基线属于 **存档面 / Archived**：

- **只要求可追溯，不维护、不更新、不保证链接有效。**
- 新内容不应写入本目录；正在使用的内容应留在对应功能区（`resume/`、`projects/`、`profile/` 等）。
- 本目录内容公开可见，用于展示迭代过程，不代表当前状态。

## 子目录

| 目录 | 内容 |
|---|---|
| `resume/` | 简历的历史版本、旧构建脚本与中间产物 |
| `profile/` | 曾用于 README 但已不再引用的统计图 |
| `supporting/` | 求职相关的分析、规则与辅助材料 |

## 2026-12 归档批次

2026-12-20 按「档案整理与迁移」指令，从 `resume/agent/drafts/` 原样迁入（文件名、内容未改）：

| 文件 | 说明 |
|---|---|
| `resume/java-backend-v1-2026-12-13.md` | 第一版结构稿（被 v3 取代） |
| `resume/java-backend-v3-2026-12-13.md` | Java 后端 v3（被 v4 起的版本取代） |
| `resume/java-backend-v4-2026-12-19.md` / `.pdf` | v4 混源扩展稿（被 v5 取代） |
| `resume/java-backend-v5-s5-2026-12-19.md` / `.pdf` | 严格 S5 版 v5（被 v6 取代；含占位电话等已知缺陷） |
| `resume/java-backend-v6-2026-12-19.md` / `.pdf` | v6 五项目版（被 v7 取代） |
| `resume/boss-online-resume-v6-2026-12-19.md` | v6 BOSS 填写稿（旧） |

这些均为 AI 草稿历史版本，**不可投递、不代表当前状态**；当前草稿与索引只看 `resume/agent/drafts/README.md`。归档件内部「见同目录 vX」的指针是当时留痕，不再维护。

同日，旧构建管线的未入库生成物 `resume/output/`（damo / general 的 md、pdf、typ 共 6 件）经核对无活引用后送入 Windows 回收站，不在本存档目录。

### 2026-12-27 清理批次

按「简历方面的工作整理与清理」指令，从 `resume/agent/drafts/` 原样迁入 18 件（移动前后 SHA-256 一致，正文未改）：

| 位置 | 内容 |
|---|---|
| `resume/java-backend-v7-2026-12-19.md` / `.pdf` / `-notes.md`、`boss-online-resume-v7-2026-12-19.md` | v7 全套（宿评「不可直接用」，不可投递） |
| `resume/early-drafts/`（4 篇） | 早期分节草稿 `practice.md` / `research.md` / `skills.md` / `summary.md`；`handwritten/profile.md` 已不引用 |
| `resume/draft-projects/`（10 篇） | 旧 `projects/` 草稿与 `-star` STAR 稿；部分口径已被后续定稿推翻（如 OA 旧稿的 Flowable 取舍），不可作事实源 |

本轮未改 `handwritten/`、`previews/`、简历正文与 `resume/data/` 台账；未写 BOSS 线上。当前入口见 `resume/agent/drafts/README.md`。`.gray/subagents/reports/_archive/resume-2026-12/manifest-2026-12-27.json` 记有对应哈希。
