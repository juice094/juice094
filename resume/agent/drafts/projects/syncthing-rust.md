# 草稿：syncthing-rust

> _provenance_: ai-assembled · 生成 2026-12-04 · AI 草稿素材（可直接定稿入 `handwritten/`，数字须与已核验事实一致）


- period：2026.04 — 2026.11｜metrics 草稿：13 workspace crate（8 库 + 5 二进制）· v3.0.5 · 9 star · Windows 单二进制 ~16 MB

- 一句话定位（草稿）：无需云盘的 P2P 文件同步工具

## bullet 草稿

- 从零实现 Syncthing BEP 协议，protobuf 编解码，wire_compat 集成测试验证与 Go 版线路兼容。
- 多路径 NAT 穿透：UDP 本地广播、全球发现、STUN、UPnP、Relay 中继回退。
- 块级文件同步 + Windows 句柄冲突退避 + 三路文本合并 + Simple/Staggered 版本归档。
- 统一四入口路径归一化，修复 Windows 引号路径导致的扫描失败；加载期自愈回写存量配置，清零依赖安全告警。
