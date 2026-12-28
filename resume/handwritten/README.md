# handwritten/ — 对外简历正文定稿真源

本区是公开仓对外展示的简历定稿区，**由 AI 直接编写与维护**（2026-12-25 废止「AI 不得改写 / 须宿亲笔」旧规则），宿负责最终口径拍板与线上投递确认。规则：

1. 每个文件独立治理、不搞拼装管线；文件头部的「已核验事实」块列来源与核验日期，正文数字必须能指回事实区。
2. 修改项目数字时先核对事实块，过期数字（如 syncthing 旧 434/442 测试、13 crate 口径）一律清除。
3. 对外正文不贴未实测公开的仓库链接，不出现内部路径、内部评审标记或「待写」占位。
4. 两版整版样张与 `previews/` PDF 保持同版一致；改定稿正文后同步更新对应整版样张。

## 整版样张与 PDF

| 方向 | Markdown 定稿 | 预览 PDF | 定位 |
|:---|:---|:---|:---|
| Agent 主投 | [resume-agent-v04.md](./resume-agent-v04.md) | [PDF](../previews/resume-agent-v04.pdf) | Agent 平台 / 运行时开发工程师（基于 S6-B v0.4，12-24 交接确认当前最新） |
| Java 保底 | [resume-java-v03.md](./resume-java-v03.md) | [PDF](../previews/resume-java-v03.pdf) | Java + AI 应用开发工程师（基于 Java 保底 v0.3） |

## 项目单文件

| 文件 | 项目 | 当前定位 |
|:---|:---|:---|
| `profile.md` | 个人资料、技能与证书 | 主投/保底通用事实与锁定技能栏 |
| `projects/dsh-platform.md` | DeepSeek Harness Agent 运行时与工具调用 | Agent 主投头条 |
| `projects/webcode.md` | WebCode 本地工具网关 | Agent 主投 / 公开开源项目 |
| `projects/exam-system.md` | exam-system 在线测评与 AI 复习系统 | 主投/保底双用（Spring AI RAG） |
| `projects/oa.md` | 组织协作平台 OA | Java 保底核心（Flowable / 权限 / 一致性） |
| `projects/shiguang-mall.md` | 拾光市集 shiguang-mall 商城 | Java 保底（事务 / 并发 / 推荐） |
| `projects/syncthing-rust.md` | syncthing-rust P2P 同步 | 系统/协议专项替换项（公开开源） |
| `projects/clarity.md` | Clarity（已归档） | 早期历史项目档案（不占当前主投简历位） |
| `projects/devbase.md` | devbase（已收尾） | 早期历史项目档案（不占当前主投简历位） |
| `projects/student-era.md` | 数据科学课程项目集 | 按需启用的广度补充，默认不进一页简历 |

> 对外状态说明：两版整版稿源自 2026-12-24 交接确认的最新样张（v0.4 / v0.3），作为本仓定稿展示；2026-12-28 已按宿主三项拍板与追加指令同步照片（`../assets/resume-photo.jpg`）、GPA/证书与竞赛荣誉、技能第 12 条、新 DSH 项目正文、中性标题及“团队→组织、同学→成员”用语，并同步重出两份 `previews/` PDF（未 commit/push）。投递到 BOSS 线上与正式附件替换仍以宿最终确认的版本为准。
