# 发现：syncthing-rust

> _provenance_: ai-assembled · 2026-12-04 · 在役维护项目。

## 数字回源

| 发现 | 值 | 等级 |
|:---|:---|:---|
| 版本 / star / commits | v3.0.5 · 9 · 442 | API 实测 |
| Windows 二进制 | ~16 MB（16,043,008 B） | releases API |
| workspace | 13 crate（8 库 + 5 二进制） | 口径裁定 |

## 技术与架构发现

1. **BEP over TLS 全栈重写**：prost + rustls + 自签名设备证书，`wire_compat` 集成测试验证与 Go 版线路级互操作——跨语言协议兼容是最硬的工程证据。
2. **多路径 NAT 穿透**：UDP 本地广播 / 全球发现 / STUN / UPnP / Relay 回退，覆盖 LAN、公网、中继三环境。
3. **引号路径缺陷（2026-11 修复）**：TUI 粘贴带引号 Windows 路径（文件名禁 `"`）导致每轮扫描失败且无明确报错；修法是四入口（REST 创建/更新 + TUI 新增/编辑）统一 `normalize_folder_path` + 加载期自愈回写存量配置——**入口收敛 + 存量自愈**是此类问题的通用修法。
4. **Windows 句柄冲突**：指数退避重命名回退 + 三路文本合并 + Simple/Staggered 版本归档。
5. 依赖安全门禁（RUSTSEC）5 项告警清零并登记已知问题。

## 待验证

72h 耐久压测（v3.1.0 准入线）未完成；测试覆盖率未配置工具。
