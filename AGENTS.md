# AGENTS.md — juice094 工作区指南

> 本文件面向 AI 编程 Agent。目标读者对该项目一无所知，阅读后即可安全地修改、生成或审查仓库内容。
> 项目文档与注释主要使用**简体中文**；Agent 应以中文回复用户，保留文件路径、命令、标识符原样。

---

## 仓库定性（所有整理与改动的裁判依据）

> **本仓库是"策展型个人技术作品集"。内容深度以 T2（可复用）为标准；分区生命周期遵循 LFX 的 Active / Stable / Archived；不追求全仓统一成熟度。任何不服务于"可理解、可复用、可追溯"之一的内容，移出公开面或显式标为 Archived。**

| 区域 | 定性 | 生命周期 | 成熟标准 |
|---|---|---|---|
| `README.md` | 策展面 | Active | 只放第一眼内容；不放大图或自动生成的统计卡片 |
| `projects/`、`notes/`、`research/` | 展示面 | Stable | T1 可理解，`projects/` 达 T2 |
| `resume/` 主链 | 可复用面 | Active | T2：单一数据源、可一键重建 |
| `archive/` | 存档面 | Archived | 只要求可追溯，不维护 |
| `scripts/`、`.github/` | 支撑面 | Active | 服务于以上三面，不自成目的 |

改动任何文件前，先确认它属于表中哪一行；不属于任何一行，就不该留在公开面。

### 数据可信性规则

公开面（README、`projects/`、`resume/`）出现的项目指标，只允许三类来源：

1. **commit 数** — GitHub commits API
2. **release 版本与资产大小** — GitHub releases API
3. **star 数** — 仓库元数据

无法从 API 获取的数字（crate 数、LOC、测试数）**不写手写值**；要么删除，要么标注「需仓库内实测」。

账户级聚合数据由 `scripts/aggregate_stats.py` 手动生成到 `profile/stats.json`，只读元数据与语言字节，不下载任何代码内容。该文件作为简历数字口径的背景基准，README 不引用。

历史审计（METRICS-AUDIT）已于 2026-12-04 完成使命并退役：已决项口径落入 `resume/data/modules/` 各模块，未决项与证据等级台账转入内部文档（未入库，见「内容板块来源」节）。会话报告见 `docs/SESSION-REPORT-2026-10-20.md`。

### 内容板块来源（AI 生成 vs 个人手写）

| 板块 | 来源 | 说明 |
|---|---|---|
| `notes/` | **个人手写** | 学习笔记、面经、八股，宿主本人产出 |
| `projects/`、`research/` | 手写 + AI 辅助 | 架构文档与论文草稿，事实由宿负责 |
| `resume/data/modules/` | **AI 组装、事实经核验** | 每模块 `_meta.provenance` 逐文件标注（handwritten / ai-assisted / ai-assembled-human-verified） |
| `resume/keyword-arsenal.md` | 混合 | 写作弹药库；其中数字如与模块冲突，以模块为准 |
| `README.md`、本文件 | 混合 | 结构性文字 AI 起草、宿裁定 |
| 内部台账（**未入库**） | AI 维护 | 简历数字的证据等级与未决项台账、周报蒸馏素材库，存于本地 `resume/` 下并已 gitignore（本仓 public 且有 auto-push，禁止入库） |

原则：对外数字的权威性顺序 = 模块（经核验）> 弹药库 > 历史文档；AI 组装内容必须有可回溯的事实来源，禁止无源数字。

---

## 项目概述

`juice094` 是周景潇的**个人技术主页 / 求职作品集仓库**，不是单一可运行程序。

仓库核心内容：

- `README.md`：GitHub 主页入口，按维护状态列出项目并提供可运行产物的下载入口。
- `projects/`：三个主力项目（Clarity、devbase、syncthing-rust）的架构说明文档。
- `resume/`：模块化简历——可插拔内容模块 + 拼装配置 + Jinja2/Typst 模板，一键构建 PDF。
- `notes/`：学习笔记库，包括项目学习路线、项目面试攻略、通用技术笔记、面经分享。
- `research/`：RAG 输出结构实证研究草稿。
- `scripts/` 与 `.claude/scripts/`：Windows 定时自动 push 脚本。
- `.agents/skills/`：Claude Code Agent 技能定义（简历优化、简历审查、面试模拟）。
- `.github/workflows/build.yml`：简历 PDF 自动构建 CI。

**注意**：真正的应用程序代码位于独立的 GitHub 仓库（见 README 与 `projects/*.md`），并不在本仓库中维护。本仓库只保存面向招聘方、面试官和合作者的文档资产。

---

## 仓库结构

```text
juice094/
├── README.md                     # GitHub 个人主页入口
├── AGENTS.md                     # 本文件
├── .gitignore                    # 忽略 Obsidian、LaTeX 产物、简历预览图
├── .github/workflows/build.yml   # 简历 PDF CI
├── .agents/
│   └── skills/                   # Agent 技能定义（MIT LICENSE）
│       ├── resume-craft/SKILL.md
│       ├── resume-reviewer/SKILL.md
│       └── interview-simulator/SKILL.md
├── .claude/
│   ├── scheduled_tasks.json      # 当前为空列表
│   └── scripts/                  # auto-push.bat / schedule-push.ps1
├── projects/
│   ├── clarity.md
│   ├── devbase.md
│   └── syncthing-rust.md
├── resume/
│   ├── build.py                  # 拼装器：模块 → 定向简历
│   ├── data/modules/             # 可插拔内容模块（项目一文件，含 _meta.provenance）
│   ├── configs/                  # 拼装配置（启用模块、项目顺序、定向覆盖）
│   ├── templates/                # Jinja2 模板（resume.typ.j2 / resume.md.j2）
│   ├── keyword-arsenal.md        # 关键词弹药库（写作参考，数字以模块为准）
│   └── output/                   # 生成产物（gitignore，可一键重建）
├── notes/                          # 学习笔记库
│   ├── README.md                   # 笔记库总索引
│   ├── 学习路线图/
│   ├── 项目面试攻略/
│   ├── 通用八股/
│   └── 面经/
├── research/
│   └── coupling-paper.md
└── scripts/
    ├── auto-push.bat
    └── schedule-push.ps1
```

---

## 技术栈与运行时

- **内容类型**：纯 Markdown 文档 + YAML 内容模块 + Jinja2 / Typst 模板 + PowerShell / Batch 脚本。
- **无应用代码**：本仓库不含 `Cargo.toml`、`package.json`、`pyproject.toml` 等应用级配置；`.gitignore` 仅处理文档产物。
- **主要语言**：简体中文；简历/面试资料以中文为主。
- **Obsidian**：`.obsidian/` 为本地 Obsidian 工作区配置，已加入 `.gitignore`，不应提交。
- **简历模板**：`resume/templates/` 只保留现役 Jinja2 拼装模板（`resume.typ.j2` / `resume.md.j2`）；第三方 LaTeX 模板（billryan / liweitianux）与 typst-damo 实验稿已于 2026-12-04 退役入回收站，需要时从上游或 git 历史取回。

---

## 构建、生成与自动化命令

### 简历构建（单链：模块化拼装，2026-12-04 起）

旧手写链（`zh.md` / `en.md` / 定向 md + Pandoc/LaTeX）已于 2026-12-04 退役入回收站（git 历史可追溯），独有内容（student-era 课程集、ML 技能行）已回填模块。当前唯一链路：

```
data/modules/*.yaml（内容真源，项目一文件）
  → configs/<target>.yaml（拼装配置：启用模块 + 项目顺序 + 定向覆盖）
  → build.py + templates/*.j2（拼装渲染）
  → output/*.{md,typ,pdf}
```

本地构建：

```bash
python resume/build.py --all --md --pdf   # 全部配置
python resume/build.py --config general   # 单配置（默认只出 .typ，--md/--pdf 可选）
```

依赖：Python 3 + `pyyaml` + `jinja2`；PDF 需 [Typst](https://typst.app/) CLI。

新增定向简历 = 在 `configs/` 加一个 yaml（声明模块子集、project_order、emphasis_tags、custom_summary），**不再手写整份简历**。新增项目/经历 = 在 `data/modules/` 加一个模块文件并在配置中登记。

### CI 自动构建

`.github/workflows/build.yml`：

- 触发条件：`push` 改动 `resume/data|configs|templates|build.py`，或手动触发。
- 步骤：setup-python → 装 pyyaml/jinja2 → setup-typst → `python resume/build.py --all --md --pdf` → 上传 `resume/output/*.pdf` 为 workflow artifact（不再自动 commit PDF 回仓库）。

### 定时同步脚本

- `scripts/auto-push.bat` / `.claude/scripts/auto-push.bat`：执行 `git add -A`、`git commit --allow-empty`（提交信息带时间戳）、`git push`。
- `scripts/schedule-push.ps1` / `.claude/scripts/schedule-push.ps1`：注册 Windows 计划任务 `juice094-auto-push`，默认每 2 小时执行一次。
- 用途：保持 GitHub 活跃图/备份本地文档，不含业务逻辑。

---

## 代码 / 文档风格与约定

### 语言与提交信息

- 文档、注释、提交信息主要使用**中文**。
- Git 提交信息采用约定式前缀：`docs:`、`ci:`、`chore:`、`feat:`、`fix:` 等。
- 文件路径、命令、标识符、GitHub 链接保留英文原样。

### 简历风格

- 使用 **STAR 法则**（Situation-Task-Action-Result）描述项目经历。
- 强调**量化指标**：crate 数量、测试数量、性能数据、二进制大小、准确率等。
- **真实性第一**：禁止编造数据、项目、公司或证书。
- 定向简历 = 新增 `resume/configs/<公司或岗位>.yaml` 拼装配置，不再手写整份 `.md`。
- 保持 ATS 友好：单栏、标准标题、常见字体、避免复杂表格承载关键信息。

### 项目文档风格

- `projects/*.md` 使用架构图、决策表、指标表；所有数字应与 `README.md` 保持一致。
- 技术术语统一：Contract-First、ReAct/Plan、MCP、BEP、TLS 1.3、NAT 穿透等。

### 学习笔记风格

- 使用层级标题、表格、Checklist、天数计划。
- 新增文档后应在 `notes/README.md` 的索引中更新路径与说明。

---

## 测试与质量

- **无单元测试 / 集成测试**：本仓库为静态文档集合，没有测试套件。
- **简历质量检查**：由 `.agents/skills/resume-reviewer/SKILL.md` 定义，流程包括：
  - PDF 可视化检查（`pdftoppm` 转 PNG）。
  - PDF 文本完整性检查（`pdftotext`）。
  - Typst 模板检查（中文字体栈、页边距、私有仓分支、过滤器接线）。
  - 内容模块检查（`_meta.provenance` 标注、数字与内部台账一致、无占位符）。
- **面试内容质量**：由 `.agents/skills/interview-simulator/SKILL.md` 定义；每次追问只包含 1 个问题，禁止复合提问。

---

## 安全与隐私

- 本仓库为 **public** GitHub 仓库。
- 简历中已包含公开联系方式（手机号、邮箱、GitHub）。编辑时应避免添加以下敏感信息：
  - 身份证号、住址、家庭详细信息
  - 银行账户、支付信息
  - 密码、API Key、Token、私钥
- `.gitignore` 已排除 `.obsidian/`、LaTeX 构建产物、简历预览 PNG。
- `research/coupling-paper.md` 中的 RAG 研究论文处于待提交状态，不要提前泄露详细实验数据或完整手稿。

---

## AI Agent 技能

`.agents/skills/` 下有三个 Claude Code 技能：

| 技能 | 文件 | 用途 |
|------|------|------|
| `resume-craft` | `.agents/skills/resume-craft/SKILL.md` | 根据目标 JD 优化简历：关键词匹配、STAR 改写、ATS 检查。 |
| `resume-reviewer` | `.agents/skills/resume-reviewer/SKILL.md` | 检查 PDF / 内容模块 / Typst 模板的排版与内容质量。 |
| `interview-simulator` | `.agents/skills/interview-simulator/SKILL.md` | 模拟面试官追问训练，覆盖行为、技术、案例面试。 |

---

## 常见任务速查

| 任务 | 命令 / 操作 |
|------|-------------|
| 生成简历 PDF | `python resume/build.py --all --md --pdf` |
| 注册定时 push | 管理员 PowerShell 中执行 `.\scripts\schedule-push.ps1` |
| 手动触发简历 CI | GitHub Actions → *Build Resume PDF* → *Run workflow* |
| 更新项目架构说明 | 编辑 `projects/<project>.md`，保持与 `README.md` 数据一致 |
| 更新学习笔记 | 编辑 `notes/` 下对应文件，并更新 `notes/README.md` 索引 |
| 新增 Agent 技能 | 在 `.agents/skills/<skill>/SKILL.md` 中定义，遵循现有 YAML frontmatter |

---

## 注意事项

- 不要在本仓库中初始化 Cargo、npm、Python 等应用项目；代码仓库在独立的 GitHub 组织中。
- 修改 `README.md`、简历、项目文档前，先核对数字/指标是否与其他文件一致（如 crate 数、测试数、时间范围、联系方式）。
- 新增脚本优先使用 PowerShell / Batch；若引入新语言或新依赖，需说明理由并在文档中记录安装步骤。
- 遵循用户级 `.agents/AGENTS.md`（Ponytail 原则）：能用现有工具就不新增依赖，能删则不增，保持最小可行方案。
