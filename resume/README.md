# resume/ — 简历工程（手写区 × AI 辅助区 双区隔离）

| 区 | 位置 | 谁写 | 放什么 |
|:---|:---|:---|:---|
| **手写区** | `handwritten/` | 宿本人 | 对外简历正文（唯一真源）：profile + 每项目一 md，分别治理 |
| **AI 辅助区** | `agent/findings/` | AI | 技术与架构发现：数字回源、缺陷与架构洞察、未覆盖项 |
| **AI 辅助区** | `agent/drafts/` | AI | 简历文案草稿：供宿采纳时**亲自改写**，禁止整段搬运 |
| 内部台账 | `data/`（gitignored） | AI 维护 | 证据等级台账、周报蒸馏素材库（本仓 public，永不入库） |

流向：**agent/（发现与草稿）→ 宿阅读改写 → handwritten/（定稿）**。反向禁止。

规则：

1. AI 不得直接改写 `handwritten/` 正文；AI 的一切产出只落 `agent/`。
2. 数字纪律（根 AGENTS.md「数据可信性规则」）：公开数字只取 GitHub API 可验值或仓库内实测值；每项目 `handwritten/` 文件头部的「已核验事实」块是引用入口。
3. 不设统一格式模板与拼装管线（2026-12-04 退役）——简历的表达方式由宿决定；需要 PDF 时自行导出（pandoc / typst / Word 均可）。
4. 新增项目 = `handwritten/projects/` 与 `agent/findings/`、`agent/drafts/projects/` 各加一文档，分别治理。
