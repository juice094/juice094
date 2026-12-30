# agent/drafts · 简历草稿索引（2026-12-27 清理后）

> 当前对外定稿真源在 [`../../handwritten/`](../../handwritten/README.md)（AI 直接维护，宿口径终审）；本目录只保留生效中的规则卡、素材母版与 BOSS 截图存档。已失效的过程稿原样迁入 [`../../../_archive/resume/`](../../../_archive/README.md)，只作历史追溯。
> **审新项目前先读 `WRITING-RULES.md`**（三读者、语域黑名单、结构规则、流程）。

## 当前保留（本目录）

| 文件 | 用途 | 状态 | 能不能投 |
|:---|:---|:---|:---|
| `WRITING-RULES.md` | **写作规则卡**（跨会话必读）：三读者、书面语域、正反例、审稿流程、工作纪律 | active | — |
| `java-backend-master-2026-12-13.md` | 素材母版：事实校准、决策归属、追问预演 | 素材 | ❌ 不投（太长） |
| `platform-boss.md` | job-hub 平台模板：BOSS 在线简历逐栏稿（Agent 主投版，含 `jhub:field` 标记） | active（2026-12-30 导出） | 经本人终审后在 job-hub 辅助同步 |
| `platform-51job.md` | job-hub 平台模板：前程无忧（51job）在线简历逐栏稿 | active（2026-12-30 导出） | 同上，按目标岗位选版终审 |
| `platform-zhilian.md` | job-hub 平台模板：智联招聘在线简历逐栏稿 | active（2026-12-30 导出） | 同上，按目标岗位选版终审 |
| `platform-liepin.md` | job-hub 平台模板：猎聘在线简历逐栏稿 | active（2026-12-30 导出） | 同上，按目标岗位选版终审 |
| `assets/boss-add-project-form-2026-12-20.png`、`assets/boss-add-work-internship-form-2026-12-20.png` | BOSS「添加项目经历」「添加工作/实习经历」空白弹窗截图存档（2026-12-20 宿主提供）；逐栏模板说明见 `.gray/subagents/reports/boss-form-templates-2026-12-20.md` | reference | — |

- 现行对外定稿：`../../handwritten/`，对应预览 `../../previews/`。
- 现行简历线入口（已全部收敛至本仓 `resume/`）：定稿真源在 `../../handwritten/`（Agent 主投 `resume-agent-v04.md`、Java 保底 `resume-java-v03.md`、通用多语言 `resume-general-v05.md` 及 `projects/*.md`）；在线平台逐栏填写优先用本目录 `platform-<平台>.md`（job-hub 从最新定稿生成，内嵌字段标记可无损导回）。
- 原外部 `.gray` 会话报告目录中的旧简历源稿、交接稿与旧预览已于 2026-12-30 全部迁入该外部工作区的内部归档区，不再作为现行源稿或链接入口。

## 已归档（全部在 `../../../_archive/resume/`，只作历史对照，不可投递）

### 2026-12-27 清理批次

- **v7 全套**（`java-backend-v7-2026-12-19.md`、`java-backend-v7-2026-12-19-notes.md`、`java-backend-v7-2026-12-19.pdf`、`boss-online-resume-v7-2026-12-19.md`）：宿 2026-12-19 21:41 评「不可直接用」，v5/v6/v7 均不作为投递稿；BOSS 线上未写入、附件未替换。现迁至 `_archive/resume/`。
- **早期分节草稿 4 篇**（`practice.md` / `research.md` / `skills.md` / `summary.md`）：迁至 `_archive/resume/early-drafts/`；`handwritten/profile.md` 当前已不引用。
- **旧项目草稿 10 篇**（原 `projects/`：clarity、devbase、oa、syncthing-rust、webcode 的普通稿与 `-star` STAR 稿、student-era）：迁至 `_archive/resume/draft-projects/`。部分口径已被后续定稿推翻（例如 OA 旧 STAR 稿写「显式不上 Flowable」，现行定稿为 Flowable 观测态旁路接入），**不可作事实源**；以 `handwritten/projects/` 与各项目 `materials/S5-项目经历.md` 为准。

### 2026-12-20 归档批次

2026-12-20 仅做档案整理，未改任何简历内容。以下 superseded 文件原样迁入 `_archive/resume/`（文件名不变、内容未改、不再维护）：

- v6：`java-backend-v6-2026-12-19.md` / `.pdf`、`boss-online-resume-v6-2026-12-19.md`
- v5：`java-backend-v5-s5-2026-12-19.md` / `.pdf`（含占位电话等未修问题，历史对照）
- v4：`java-backend-v4-2026-12-19.md` / `.pdf`（混源扩展稿，不是 S5 产物，已按实更正来源）
- v3：`java-backend-v3-2026-12-13.md`
- v1：`java-backend-v1-2026-12-13.md`

详细清单见 [`../../../_archive/README.md`](../../../_archive/README.md)。归档件正文里的「同目录 vX」「请改看 …」是当时留痕，不再维护；当前状态以本 README 与 `handwritten/` 为准。

## 版本演进与取舍（历史速览）

- **v1**：结构化 bullet，每项目 4–5 条。问题：每条等长、权重相等，读起来像模板。
- **v2（未落盘）**：曾尝试"人味版"；经评估对 ATS/HR 是负优化，未采用，**文件从未创建**（2026-12-13 更正）。内容口径转为面试口述素材。
- **v3**：保留 v1 结构，增补五处决策点，删第一人称与未完成项，数字全部可溯源。
- **v4（2026-12-19）**：压到 A4 一页，但混用 S5 与旧简历稿/旧台账；已更正来源。
- **v5（2026-12-19）**：严格只用五份 `materials/S5-项目经历.md` 的 HR 可读版重出；数字回到 S5 时点。
- **v6（2026-12-19）**：修掉占位电话；邮箱/教育/证书对齐；去掉同构开头；技能分组重写；新增 BOSS 在线逐栏填写稿。仍 A4 一页、五个 S5 项目。
- **v7（2026-12-19）**：独立上下文重写；一页 PDF 定向 Java 后端保留 OA / 拾光 / syncthing 三项目；WebCode 与 ACR 移出 PDF 但保留在 BOSS 填写稿。**2026-12-19 21:41 宿评：不可直接用。后由 12-24 交接的两版新样张（v0.4 / v0.3）取代，12-25 落入 `handwritten/`。**

## v7 遗留问题（历史记录，随 v7 归档，不再作为当前待办）

0. **用户 2026-12-19 21:41 判定：v7 不可直接用。** 不得投递、不得写入 BOSS、不得作为 v8 的“已确认基线”。
1. 宿审 v7 的一页取舍：是否接受一页 PDF 只保留 OA / 拾光 / syncthing 三项目。
2. 证书名：旧稿「日语专业四级」与「大学日语四级」口径不一（**后续 2026-12-24 已按宿主口径定为 CJT4**）。
3. 两项校奖学金口径（**现行 `handwritten/profile.md` 已保留并于 12-25 核定**）。
4. 线上实习经历占位内容（**现行两版 `handwritten/` 未收录该段**）。
5. 旧 BOSS 3 个旧项目待替换为 S5 项目（后续已产出 6 项目全集；线上未写入）。
6. 题库系统当时无 P2M 产物（**后续 exam-system 已补齐 S0–S5**）。

> 以上为 v7 阶段原文摘要，仅作追溯；现行口径以 `handwritten/`、12-24 交接与最新报告为准。

## 隐私与推送提醒

- 本目录所有 md 已过脱敏 grep（内部代号/私有仓名/内网地址/本机路径零命中）。
- 仓规：仓库为 public，新增或移动文件前必须跑脱敏自查。`juice094-auto-push` 计划任务 2026-12-25 实测为 **Disabled**，不要依赖它自动入库。
