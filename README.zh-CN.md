# Skyward Recovery · 小米 MIX Fold 2（`zizhan`）外屏版

[![Host tests](https://github.com/shawude/skyward-mix-fold-2-zizhan/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/shawude/skyward-mix-fold-2-zizhan/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/shawude/skyward-mix-fold-2-zizhan?include_prereleases&label=release)](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases)
[![License](https://img.shields.io/badge/license-AGPL--3.0--or--later-blue.svg)](LICENSE)

[English](README.md) | **简体中文**

本项目是基于 [Skyward 0.6.1](https://github.com/kirklin/skyward) 的非官方适配版本，专为运行国行 MIUI 13（`V13.1.6.0.SLRCNXM`，Android 12）的**小米 MIX Fold 2（`zizhan`）**打造。镜像将显示输出与触控输入固定在外屏，保持手机折叠即可完成触控操作、解密挂载内部存储与重启系统，内屏损坏的设备也可独立使用。

[下载镜像与校验文件](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases/tag/v0.6.1-zizhan.1) · [安装与回退](docs/usage.md) · [源码构建](docs/build.md) · [真机验证](docs/validation.md) · [适配说明](docs/port.md) · [版本记录](CHANGELOG.md)

> [!IMPORTANT]
> - 仅在国行小米 MIX Fold 2（`22061218C` / `zizhan`）的 MIUI `V13.1.6.0.SLRCNXM`（Android 12，当前槽位 A）上完成真机验证。
> - 刷入前请务必核对机型代号、系统版本与当前槽位，并提前备份原厂 `recovery` 分区。
> - 本镜像**不含内核**，不能通过 `fastboot boot` 临时启动；切勿将其刷入 `boot`、`vendor_boot` 或 `vbmeta` 分区。

## 兼容范围与支持状态

| 项目 | 规格与状态 |
| --- | --- |
| **目标机型** | Xiaomi MIX Fold 2（`22061218C`，代号 `zizhan`） |
| **目标系统** | MIUI `V13.1.6.0.SLRCNXM`（中国版）· Android 12（API 31） |
| **显示规格** | 仅外屏 · `1080 × 2520` · `60 Hz` · `440 dpi`（`DSI-2` / `panel1-backlight`） |
| **分区与镜像** | 独立 A/B `recovery` 分区 · `100 MiB`（`104857600` 字节）· Android 启动镜像头 v4 |
| **已验证** | ✅ A 槽启动、外屏触控、息屏唤醒、`/data` 与 `/sdcard` 挂载、返回 MIUI |
| **未验证** | ⚠️ 其他系统版本、其他锁屏配置、B 槽启动、OTA、卡刷其他 ROM、MTP / WLAN / 备份还原 / 双系统 |
| **不支持** | ❌ 内外屏切换、触摸振动反馈（因与原厂振动驱动不兼容，已关闭以避免界面重启） |

## 快速开始

1. **下载与校验**
   - 前往 [Releases](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases) 下载 `Skyward-0.6.1-zizhan-V13.1.6.0-outer.img` 和 `SHA256SUMS`（GitHub 自动生成的 `Source code` 压缩包仅供开发使用）。
   - 对照 [checksums/SHA256SUMS](checksums/SHA256SUMS) 核对镜像的 SHA-256 摘要。
2. **刷入前检查与安装**
   - 按照[安装前核验](docs/usage.md#2-安装前核验)确认 Bootloader 解锁状态、系统版本、当前槽位与目标分区大小。
   - 仅写入对应的 `recovery` 槽位（详见[通过 Fastboot 安装](docs/usage.md#3-通过-fastboot-安装)）。
3. **进入与日常操作**
   - 保持手机折叠，在已授权电脑上执行 `adb reboot recovery`。
   - 访问内部存储请进入「解密」页；「挂载」页仅用于管理 `super` 中的动态逻辑分区。
   - 空闲 **120 秒** 后外屏自动熄灭，短按一次电源键即可唤醒。
   - 首次启动时 Recovery 的 ADB 调试默认关闭，MTP 文件传输在「设置」中独立控制。

如遇持续黑屏、触控无响应或存储无法挂载，请先查阅[常见问题排查](docs/usage.md#7-常见问题排查)，切勿盲目点击或格式化数据。

## 文档导航

| 文档 | 说明 |
| --- | --- |
| [docs/usage.md](docs/usage.md) | 安装前核验、Fastboot 刷入、日常使用、恢复原厂、虚拟 A/B 异常处理与常见问题 |
| [docs/build.md](docs/build.md) | Linux / WSL 2 可复现构建流程、本地设备资源准备、镜像校验、主机测试与草稿发布维护 |
| [docs/validation.md](docs/validation.md) | 真机验证矩阵、镜像/AVB/ELF 结构检查、主机自动化测试结果与只读复核命令 |
| [docs/port.md](docs/port.md) | 技术适配说明：外屏与触控栈、Android 12 系统服务与存储解密适配、上游来源与许可 |
| [CHANGELOG.md](CHANGELOG.md) | 版本发布历史与变更记录 |

## 仓库结构

```text
.
├── checksums/          # 发布镜像、设备二进制资源及 MiSans 字体的 SHA-256 校验清单
├── crates/             # 与上游对齐的 Rust 工作区（Recovery 主程序、UI、硬件服务、打包工具）
├── devices/            # 设备配置（保留上游测试所需配置；当前仅发布 zizhan.toml 外屏版）
├── docs/               # 使用、构建、验证与技术适配文档
├── resources/fonts/    # 随仓库分发的 KirkMono 字体及 OFL 许可
├── scripts/            # 本地资源准备、构建打包、镜像/ELF 校验及主机测试脚本
└── .github/            # CI 工作流、草稿重组工作流及设备专用 Issue / PR 模板
```

> [!NOTE]
> `devices/` 中保留的其他机型配置仅用于通过上游工作区单元测试，本仓库仅构建并发布 `zizhan` 外屏版。原机备份、调试日志和提取的私有设备文件不会提交至 Git 历史。

## 来源与许可

- 本项目基于 [kirklin/skyward](https://github.com/kirklin/skyward) 及 [qq631250005-oss 的 MIX Fold 2 适配（PR #145）](https://github.com/kirklin/skyward/pull/145)。
- 仓库源码按 [AGPL-3.0-or-later](LICENSE) 协议开源。
- 第三方字体、厂商固件、内核模块与系统库的来源及许可说明见 [docs/port.md](docs/port.md#4-上游来源与开源许可合规)。

## 免责声明

刷写 Recovery 分区存在一定风险。请在充分核对机型与系统版本、完成原厂分区及个人数据备份后再行操作，因操作不当导致的设备异常或数据损失需由使用者自行承担。
