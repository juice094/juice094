# resume/ — 简历工程（定稿真源 × 素材草稿）

| 区 | 位置 | 谁写 | 放什么 |
|:---|:---|:---|:---|
| **定稿真源** | `handwritten/` | **AI 直接维护**，宿口径终审 | 对外简历正文唯一真源：`profile.md`、每项目一 md、三版整版样张 `resume-agent-v04.md` / `resume-java-v03.md` / `resume-general-v05.md`（通用多语言版） |
| **已导出 PDF** | `previews/` | AI 导出并核验后回存 | 与 `handwritten/` 整版稿对应的单页预览 PDF（供直接下载/投递候选） |
| **素材发现** | `agent/findings/` | AI | 技术架构发现、数字回源、边界与洞察 |
| **候选草稿** | `agent/drafts/` | AI | 过程稿与文案素材；AI 可直接整理定稿进 `handwritten/` |
| 内部台账 | `data/`（gitignored，永不入库） | AI | 证据等级台账、未脱敏内部口径 |

流向：**素材与草稿（`agent/`、外部 S5 材料与最新简历交接）→ AI 直接编写维护到 `handwritten/` → 宿做口径确认/投递前终审**。

规则：

1. **AI 直接维护 `handwritten/` 正文**（2026-12-25 宿主拍板废止旧「手写区 AI 不得改写 / 须宿亲自改写」规则）；`agent/` 不再是唯一落笔处。
2. 数字纪律（根 AGENTS.md「数据可信性规则」）：公开数字只取 GitHub API 可验值或仓库内实测值；每项目 `handwritten/` 文件头部的「已核验事实」块是引用入口，过期或被证伪数字禁用。
3. 公开仓自觉：本仓 public。公开链接只填已实测公开的仓库地址；未公开仓不贴外链，也不在对外简历正文里写「私有」字样。
4. 内部台账与未脱敏口径只放 `resume/data/` 或本机私有路径，严禁移入 git 跟踪区。历史版本统一在 `_archive/`（只追溯不维护）。

## 与 dsh-job-hub 联动约定（2026-12-30 简历工作迁入本仓后生效）

- **简历工作唯一主战场**：自 2026-12-30 起，简历定稿、通用版与草稿统一在本目录 `resume/` 维护；原外部 `.gray` 会话报告里的平行源稿已停止维护并归档，不再回写。
- **job-hub 目录映射**：job-hub「简历仓库」面板默认联动本目录——`handwritten/` 显示为「定稿真源·只读」（面板禁止覆写，修改由文件系统直接写入后刷新即见，显示 Git M/U 徽标与 Diff）；`previews/` 显示 PDF；`agent/drafts/` 与 `agent/findings/` 分别映射候选草稿与素材发现。
- **画像切换槽位保护**：job-hub 一键同步求职画像只从文件名含 `agent` 或 `java` 的 `handwritten/resume-*.md` 里各选版本号最高者（当前为 `resume-agent-v04.md` 与 `resume-java-v03.md`，对应附件 `previews/` 同名 PDF）。通用版 `resume-general-v05.md` 文件名刻意不含 `agent/java`，避免抢占主投槽；在 job-hub 里可正常预览正文与 PDF，如需把通用版 PDF 用于投递附件，在面板 PDF 行点「设为简历附件」即可手动绑定。
- **平台模板**：`agent/drafts/platform-<key>.md`（`boss` / `51job` / `zhilian` / `liepin`）由 job-hub 导出与回读（含 `<!-- jhub:field -->` 标记），可直接在本区编辑后于面板同步，严禁把 `data/` 或 `YINYANG-INTERNAL.md` 内容粘贴进去。
