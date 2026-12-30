# Skyward Recovery · 小米 MIX Fold 2 外屏版

[![Host tests](https://github.com/shawude/skyward-mix-fold-2-zizhan/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/shawude/skyward-mix-fold-2-zizhan/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/shawude/skyward-mix-fold-2-zizhan?include_prereleases&label=release)](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases)
[![License](https://img.shields.io/badge/license-AGPL--3.0--or--later-blue)](LICENSE)

基于 [Skyward 0.6.1](https://github.com/kirklin/skyward) 的非官方适配。保持手机折叠，即可在外屏完成触控操作、挂载内部存储和重启系统。内屏损坏的设备也可以使用。

**[下载镜像和校验文件](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases/tag/v0.6.1-zizhan.1)** · [安装与回退](docs/usage.md) · [自行构建](docs/build.md) · [真机验证](docs/validation.md)

> [!IMPORTANT]
> 仅在国行小米 MIX Fold 2（`zizhan`）的 MIUI `V13.1.6.0.SLRCNXM` 上完成验证。请先核对机型、系统版本和当前槽位，并保存原厂 Recovery。本镜像不含内核，不能用 `fastboot boot` 临时启动。

## 兼容范围

| 项目 | 本版配置 |
| --- | --- |
| 机型 | Xiaomi MIX Fold 2 · 22061218C · `zizhan` |
| 系统 | MIUI 13.1.6.0 中国版 · Android 12（API 31） |
| 显示 | 1080 × 2520 · 60 Hz · 440 dpi · 仅外屏 |
| 分区 | 独立 A/B Recovery · 100 MiB · 镜像头 v4 |
| 已验证 | A 槽启动、触控、息屏唤醒、`/data` 和 `/sdcard` 挂载、返回 MIUI |
| 限制 | 不切换内外屏，关闭触摸振动。其他固件、其他锁屏配置、OTA 和双系统未验证 |

## 下载与使用

1. 在 [Releases](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases) 下载 `Skyward-0.6.1-zizhan-V13.1.6.0-outer.img` 和 `SHA256SUMS`。GitHub 自动生成的 Source code 压缩包仅供开发使用。
2. 核对 [SHA-256](checksums/SHA256SUMS)，按照[安装前检查](docs/usage.md#安装前检查)确认目标分区。不要写入 `boot`、`vendor_boot` 或 `vbmeta`。
3. 已安装时，在获授权的电脑上执行 `adb reboot recovery`。访问内部存储请进入「解密」，「挂载」页管理的是动态分区。

空闲 120 秒后外屏会自动熄灭，短按一次电源键可以唤醒。若仍黑屏、触摸无响应或存储打不开，请先看[常见问题](docs/usage.md#常见问题)，不要盲点或格式化。

## 开发与验证

| 位置 | 内容 |
| --- | --- |
| [devices/zizhan.toml](devices/zizhan.toml) | 本机的外屏、触控、驱动及固件配置 |
| [crates/](crates/) | Rust 工作区，包括 Recovery、界面、硬件服务和打包工具 |
| [scripts/](scripts/) | 准备本地资源、构建、校验镜像和运行测试 |
| [checksums/](checksums/) | 发布镜像、字体和设备资源的 SHA-256 清单 |
| [docs/](docs/) | [构建步骤](docs/build.md)、[使用与回退](docs/usage.md)、[验证记录](docs/validation.md)及[适配说明](docs/port.md) |

仓库保留上游组件测试所需的其他设备配置。此处只发布 `zizhan` 外屏版。原机备份、调试日志和单独提取的设备文件不进入 Git 历史。

## 来源与许可

本项目基于 [kirklin/skyward](https://github.com/kirklin/skyward) 和 [qq631250005-oss 的 MIX Fold 2 适配](https://github.com/kirklin/skyward/pull/145)，按 [AGPL-3.0-or-later](LICENSE) 提供源码。设备固件、系统库和字体的来源与许可见[适配说明](docs/port.md#来源与许可)。
