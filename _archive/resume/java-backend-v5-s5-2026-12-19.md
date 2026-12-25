> 状态：**已由 v6 取代（superseded）**。严格 S5 版候选 v5（2026-12-19）；v6 已修掉占位电话并重写正文，请改看 `java-backend-v6-2026-12-19.md`。原说明：分隔线以上为投递正文，内容只取 5 个项目 `materials/S5-项目经历.md` 的 HR 可读版（压缩合并）；以下为来源核对与说明，不随简历投递。A4 一页 PDF 预览见同目录 `java-backend-v5-s5-2026-12-19.pdf`。上一稿 v4 是混入旧简历稿/旧台账的扩展稿，已降为对照，不再作为「S5 产出」使用。

# 周景潇

**求职意向：Java 后端开发** ｜ 2027 届本科 ｜ 可实习 3–6 个月

电话 136xxxxxxxx ｜ 邮箱 jingxiao.zhou.dev@gmail.com ｜ github.com/juice094

## 技术能力

- **语言**：Java（主力）· TypeScript · Rust · SQL
- **后端**：Spring Boot · MyBatis-Plus · Shiro · Flowable · MySQL · Redis · Flyway · JWT · JUnit 5 · Maven
- **工程**：Docker Compose · CI · Playwright · MCP · Tauri

## 项目经历

### 企业级团队协作平台（OA，团队项目）｜2026.11

`Java 17 · Spring Boot · MyBatis-Plus · Shiro · Flowable · MySQL · Redis · Vue 3 · MinIO · Kafka · Docker · Tauri`

- **Flowable 审批与对账**：实现请假、报销流程部署、待办/已办与历史轨迹；采用本地事务为准、事务后镜像与对账降级的方案，Flowable 模块 39 条历史回归通过（2026-12-04）。
- **业务状态机**：任务、缺陷与审批通过步骤与主表条件更新防止并发双推，支持撤回、退回、重提、动态表单与依赖阻塞；审计与业务写入同事务，团队核心模块 71 条历史回归通过（同口径）。
- **权限与异步协作**：实现四层角色、接口权限码与数据归属守卫；完成邮件模板渲染、异步投递与补偿扫描、IMAP UID 增量索引，以及审计事件 SSE 回放与增量推送。
- **文档与全栈交付**：完成在线文档模块合入、编排与补测，打通 MinIO 文件版本、OnlyOffice 配置与回调及 WebDAV；完成 Vue 3 工作台、Docker Compose 编排与 Tauri 安装包构建。

### 拾光市集 shiguang-mall（个人全栈项目）｜2026

`Java 25 · Spring Boot 3.5 · MyBatis-Plus · MySQL · JWT · Flyway · Vue 3 · TypeScript · Element Plus · Docker Compose`

- **交易一致性**：以数据库条件更新扣减库存并按受影响行数判定，统一处理订单状态迁移、超时取消及库存、销量、优惠券回滚；H2 下 20 项订单流程测试通过。
- **原子订单号**：原按当日订单数推导订单号存在并发重号窗口，改为独立事务维护日序列并加行锁，接受失败空号而拒绝重号；50 线程并发取号无重复，跨日独立重置。
- **认证与上传安全**：实现双角色 JWT 鉴权、登录失败锁定与下单频控，前端按请求域隔离双令牌并统一处理 HTTP 与业务码 401；上传按文件头魔数识别格式、服务端生成 UUID 文件名并按日期分目录，删除时校验原始及解码路径，16 项测试通过。
- **全栈交付**：交付用户端与后台管理前端及 Compose/nginx/CI 配置；后端 136 项测试通过（2026-12-13，H2），Compose 三服务完成 10 项部署冒烟，前端类型检查与生产构建通过。

### AI 编程助手桥接网关（开源 fork 二次开发）｜2026.10 — 至今

`TypeScript · Node.js · Express · Chromium MV3 扩展 · zod · MCP SDK · Playwright`

*上游 fork（MIT）；全仓 681 次提交中本人 118 次（17.3%），以下为本人主导模块。*

- **多会话写锁**：多标签页共享同一网关时单令牌无法区分调用方；改为按工作区持久化会话表，写类工具按令牌先进先出、读类不排队，会话过期或吊销时强制释放锁，相关 10 条用例通过。
- **宿主抽象**：网关核心原直连编辑器 API；抽出 6 个宿主接口并做纯平移适配，24 个文件改为构造注入，无终端宿主下自动过滤不可用工具；网关单测 477 条通过。
- **执行安全与结果压缩**：新增敏感文件审批门禁与审计，路径统一走工作区真实路径校验，超时由被动等待改为中止子进程树；超长日志折叠重复行并保留首尾，初始化快照不压缩。

### syncthing-rust（个人开源项目）｜2026.04 — 至今｜v3.0.5

`Rust · Tokio · rustls · Protobuf · LZ4 · sled · Axum · Ratatui · Rayon · Argon2id · AES-GCM/SIV`

- **协议兼容与同步闭环**：从零实现 BEP 协议栈与块级增量同步引擎，兼容官方 Go 节点双向同步；编译为零运行时依赖的单静态二进制，仓库内 434 项测试通过（2026-12-13）。

## 科研经历

**ACR-Select：农业问答 RAG 评测（个人研究项目）｜2026**

- **固定种子评测**：覆盖 6 个开源模型、4 种检索策略和 5 个随机种子，产出 120 组条件结果并独立复算主表均值。
- **检索深度选择**：实现无训练的选择算法，以模型容量为上限，联合边际检索增益与输出不确定性决定停止深度；补全边界用例与离线 k-grid 分析，自适应 Agent 原型产出 80 条单种子记录。

## 教育背景

**甘肃农业大学** · 数据科学与大数据技术 · 工学学士 · 2023.09 — 2027.06<br>均分 83 / 核心课 86 · 专业前 10% · 主修：数据结构与算法、数据库原理、计算机网络、操作系统、分布式系统

**证书**：AI 应用工程师（中级，工业和信息化部）｜ CET-4 ｜ 日语专业四级

---

# 附：v5 来源核对（不随简历投递）

## 一、核查结论与更正

上一轮说「v4 主体来自 S5」不准确。逐条对照后，v4 只有 **WebCode 3 条、syncthing-rust 1 条、ACR-Select 1 条**与 S5 HR 版对应；**OA 的 5 条、题库系统的 5 条并不是这些 materials/S5 文件的内容**，而来自 v3 旧稿、12-14 汇总稿与旧证据台账（`java-backend-master` 等）。题库系统（`dev/exam-system`）也没有 project-to-materials 产物。

核实到的 `project-to-materials` 技能产物（按该技能 `SKILL.md` 第 41 行，默认目录名是项目根下 `materials/`）如下：

| 项目 | 产物目录 | S5 最后修改 | progress 状态 |
|:---|:---|:---:|:---|
| OA | `JeecgBoot/materials/` | 2026-12-13 22:39 | `S4 confirmed` / `S5 completed`（12-13） |
| 拾光市集 | `mall-design/materials/` | 2026-12-14 00:08 | `S4 completed（用户已确认）` / `S5 completed` |
| WebCode | `webcode/materials/` | 2026-12-13 21:53 | `S4 completed（用户已确认）` / `S5 completed` |
| syncthing-rust | `syncthing-rust/materials/` | 2026-12-13 23:56 | `S4 done（已确认）` / `S5 done` |
| ACR-Select（agri-paper） | `thesis/agri-paper/materials/` | 2026-12-15 08:54 | `S4 completed`（用户 12-15 许可 S5）/ `S5 completed` |

每套目录均实际存在 `S0`–`S5` 六份阶段文件 + `progress.md`。全盘扫描没有找到名为 `project-to-materials` 的项目产物目录（只有同名技能目录）；`exam-system` 下没有 `materials/` 或 S0–S5 产物（检索 S4/S5/项目经历/模块判定均无）。

## 二、v5 正文逐块溯源

| v5 正文块 | 实际来源（S5 §一 HR 可读版） | 说明 |
|:---|:---|:---|
| OA · Flowable 审批与对账 | OA S5 HR-1 | 取 HR-1，压缩连接词 |
| OA · 业务状态机 | OA S5 HR-2 | 取 HR-2 |
| OA · 权限与异步协作 | OA S5 HR-3 | 取 HR-3 |
| OA · 文档与全栈交付 | OA S5 HR-4 + HR-5 | 两条合并，删除协作边界元话术 |
| 拾光 · 交易一致性 | 拾光 S5 HR-1 | 取 HR-1 |
| 拾光 · 原子订单号 | 拾光 S5 HR-2 | 取 HR-2 |
| 拾光 · 认证与上传安全 | 拾光 S5 HR-3 + HR-5 | 两条合并 |
| 拾光 · 全栈交付 | 拾光 S5 HR-6 | 取 HR-6 |
| 网关 · 多会话写锁 | WebCode S5 HR-1 | 取 HR-1 |
| 网关 · 宿主抽象 | WebCode S5 HR-2 | 取 HR-2（477 条为 S5 口径） |
| 网关 · 执行安全与结果压缩 | WebCode S5 HR-4 + HR-5 | 两条合并，去掉初始化协议 HR-3 |
| syncthing-rust · 协议兼容与同步闭环 | syncthing-rust S5 HR-1 | 只留这一条（HR-2..5 省去） |
| ACR-Select · 固定种子评测 | ACR-Select S5 HR-1 | 取 HR-1 |
| ACR-Select · 检索深度选择 | ACR-Select S5 HR-2 + HR-5 第 5 条 | 合并；HR-3/4 省去 |

技能、教育、证书与联系方式的个人事实来自手写区 `handwritten/profile.md` 与 v3/v4 的同一组占位口径；项目经历本身上述之外没有新增事实。没有使用 12-18/12-15 等 S5 之后的新增模块，也没有采用 12-14 汇总稿里经改写的旧数字。

## 三、相对 v4 的改动（只按 S5）

1. **删除题库系统整块（5 条）**：它没有 P2M 的 S5/S4 产物，之前是从旧简历稿与旧台账带过来的；严格 S5 版先拿掉。若要保留，需先补做题库系统的 project-to-materials（过 S4 后出 S5），或另标旧稿来源放扩展版。
2. **OA 改回 S5 HR 版事实**：用 Flowable、状态机、权限与异步协作、文档与全栈交付四块；不再使用 S5 未覆盖的「73ms 缓存回收」「Realm 否决」「skipTests/21 条/变异验证」等旧稿细节。
3. **补入拾光市集（4 条）**：来自 mall S5 HR 版，因为 Java 后端主线需要它补 Java 项，也是原 S5 已产出的项目。
4. **数字回到 S5 时点口径**：WebCode 681 / 118（17.3%）、网关 477；syncthing 434；不写后来 handoff 的 684/121、519、472 等更新数字。它们不是 S5 里的口径，另列为「S5 外的新进展」。
5. **仍是一页**：14 条经历 bullet + 3 行技能；与 v4 相同的 A4 打印样式。Edge 无头打印实测 1 页 / 51 行。

## 四、S5 外的新进展（本轮不进 v5 正文）

- WebCode 12-14/15/18 handoff：单 daemon 多根、宿主能力桥、多标签关闭释放、popup；当前 git 684 提交 / 本人 121（17.7%）；12-18 验证 gateway 519/530、bridge 30/31、宿主网关 99。
- syncthing 12-14：三笔依赖升级合并后 472 passed。
- 题库系统 12-13 之后及 AI 复习微服务（12-17/18）：无 P2M 产物；微服务 19/19、后端 97/97、前端 120/120，工作区 18 项未提交。
- 这些可供下一轮补 S4/S5；在未确认前不混回严格版。

## 五、需要你确认

1. **题库系统是否补 P2M**：v5 按严格 S5 删掉了它；若要保留它作为主项目，需要补做或接受「非 S5 来源的扩展版 v4」。
2. **目标方向**：本版仍 Java 后端；若转 AI 应用 / Agent 平台，可在 S5 内换序（网关、ACR-Select 前置）。
3. **联系方式**：v5 仍沿用 v3 的 `136xxxxxxxx` 与 `jingxiao.zhou.dev@gmail.com`；`handwritten/profile.md` 是另一组手机号与 Gmail，投递前需统一。

## 六、验证

- 已读回：5 套 `materials/S5-项目经历.md` 与各自 `progress.md`；全盘目录扫描确认无 `project-to-materials` 同名项目产物目录、exam-system 无 materials。
- 已运行：v5 预览用 Edge 无头打印，A4 一页、51 行文本；脱敏检查通过（见交付记录）。
- 未运行：任何 Maven/pnpm/Cargo 测试或模型推理；所有项目数字为 S5 所载的带日期口径，本轮没有复跑。
