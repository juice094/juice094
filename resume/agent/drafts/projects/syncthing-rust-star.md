# STAR 素材：syncthing-rust

> _provenance_: ai-extracted · 2026-12-04 · 来源：项目级=README-zh.md（GitHub）；模块级=docs/design/topology.md、KNOWN_ISSUES、RELEASES.md（未逐份精读，见 §6）。

## 1. 材料提取表

| 字段 | 提取内容 | 来源 | 可信度 |
|:---|:---|:---|:---|
| 项目/模块名称 | syncthing-rust（13 workspace crate：8 库 + 5 二进制） | README 标题 + Cargo workspace | 高 |
| 业务/技术问题 | 需要不依赖云盘、可与官方 Go Syncthing 生态互通的 P2P 文件同步（自述定位，无大段背景） | README「项目能力」 | 中（定位自述） |
| 技术栈/方案 | BEP over TLS（prost + LZ4）、rustls + ed25519 自签设备证书、Tokio、 sled、Axum REST、ratatui TUI | README「技术栈」 | 高 |
| 核心动作 | **独立完成全栈实现**（协议/传输/同步状态机/存储/REST/TUI）+ **修复**（引号路径缺陷）+ **优化**（RUSTSEC 清零） | README + week18 周报 | 高 |
| 关键难点 | 跨语言线路兼容（wire_compat 集成测试）；Windows 文件名禁 `"` 致粘贴路径每轮扫描失败且无报错——四入口归一化 + 加载期自愈回写 | README + 修复记录 | 高 |
| 指标结果 | v3.0.5 · 9 star · 442 commits · Windows 单二进制 ~16MB（均 API 实测 12-04）；互操作经 wire_compat 验证（自述+测试存在） | §5 | 高/中 |
| 业务价值 | 真实自用生产部署：日本 VPS 节点与国内桌面端组网（非 localhost 玩具） | handwritten other 条目 | 中（定性） |
| 个人贡献边界 | **独立完成**（个人项目） | — | 高 |
| 证据链接 | github.com/juice094/syncthing-rust · Releases（v3.0.5 三平台资产）· docs/design/topology.md | README 链接 | 高 |

## 2. STAR 草稿

> 针对【云盘依赖与跨生态互通问题（取 README「项目能力」，一句压缩，不抄特性清单）】，使用【BEP over TLS：prost + rustls + ed25519 自签证书 + Tokio（取 README「技术栈」，只留与动作相关项）】完成【BEP 协议栈等 13 crate 全栈独立实现 + Windows 引号路径缺陷修复（取 README/修复记录，标注：新增实现 + 修复）】，实现【与官方 Go 守护进程线路级互操作（wire_compat 集成测试）、v3.0.5 三平台单二进制分发（Windows ~16MB，releases API 实测）（取 Releases/测试，模块级优先）】，支撑【自用生产部署：VPS 节点跨国组网真实在役（取部署事实，不写用户量空话）】。个人贡献：【独立完成（个人项目）】；证据：【仓库 README + Releases 页 + docs/design/topology.md】。

## 3. 精简版 bullet

- 独立实现 Syncthing BEP 协议全栈（13 crate），prost + rustls 自签证书，wire_compat 集成测试验证与 Go 版线路级兼容。
- 设计多路径 NAT 穿透（UDP 广播/全球发现/STUN/UPnP/Relay）与预测性健康检查，v3.0.5 单二进制三平台分发（~16MB）。
- 修复 Windows 引号路径扫描失败：四入口统一归一化 + 存量配置自愈回写，并清零 5 项依赖安全告警。

## 4. README 补强建议

1. README 补**测试基线数字**（当前无 cargo test 计数；`cargo test --workspace` 实测后写入，替换一切手写值）。
2. 「互操作验证」补**证据链接**（wire_compat 测试文件/CI 运行链接），自述变可点验。
3. 模块级：8 个库 crate 缺各自 README（参照 devbase 教训，别写占位 stub）——至少核心三 crate（协议/同步/传输）补「问题背景/关键设计/验证」三节。

## 5. 矛盾与口径裁决

| 简历抽象表述 | 实施事实 | 裁决 |
|:---|:---|:---|
| 「2025.11 开始」 | 建仓 2026-04-15（API） | **用 2026.04 起** |
| 「12MB / 13MB 单二进制」 | v3.0.5 Windows 资产 16,043,008B | **用 ~16MB**（分平台则列 API 值） |
| 「8+5 crate」vs「13 crate」 | 同物两口径 | 统一「13 workspace crate（8 库 + 5 二进制）」 |
| 「59K LOC」 | 手写值 | 不写 |

## 6. 缺失字段清单

- 缺**测试总数实测** → 补 `cargo test --workspace` 后再写；当前简历不写测试数。
- 缺**72h 压测报告**（v3.1.0 准入线未完成）→ 不写稳定性量化，面试可讲机制。
- 未读 docs/design/topology.md 全文 → 引用其结论前需精读核对。
