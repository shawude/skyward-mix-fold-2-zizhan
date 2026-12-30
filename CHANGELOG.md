# 版本变更记录（Changelog）

本项目所有重要变更均记录于此文件。文档格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 规范，版本号采用 `v<上游 Skyward 版本>-zizhan.<修订号>` 格式。

## [Unreleased]

- 暂无未发布变更。

## [v0.6.1-zizhan.1] - 2026-12-30

首个面向小米 MIX Fold 2（`22061218C`，`zizhan`）国行 MIUI `V13.1.6.0.SLRCNXM`（Android 12）的 Skyward 0.6.1 外屏适配版本。

### Added

- **外屏显示与触控支持**：固定启用 `1080 × 2520`、`60 Hz` 外屏输出（`DSI-2` / `panel1-backlight`），适配外屏触控（`fts-sec`）与息屏唤醒。
- **Android 12 系统服务与存储解密**：补齐 Android 12 运行库及 Binder / HIDL 兼容配置，在验证机上支持 `/data` 与 `/sdcard` 挂载。
- **构建与验证工具链**：新增本地资源准备（`scripts/prepare_inputs.py`）、自动化构建（`scripts/build.sh`）、镜像与 ELF 校验（`scripts/verify_image.py`、`scripts/verify_elf.py`）及主机离线测试脚本（`scripts/test.sh`）。
- **CI 与发布支持**：新增主机测试工作流（`ci.yml`）、草稿镜像分段重组工作流（`assemble.yml`）及设备专用 Issue / PR 模板。

### Changed

- **停用触摸振动反馈**：因原厂振动驱动不兼容当前点击波形，默认关闭触摸振动以确保界面稳定。

### Fixed

- **修复点按引发的界面重启**：通过固定外屏 60 Hz 模式及停用不兼容振动反馈，消除操作点按触发的界面进程退出问题。

### Security

- **默认关闭 Recovery ADB**：首次启动且无已保存设置时，Recovery 内置 ADB 调试默认关闭，降低未授权物理接入风险。

---

相关文档：[真机验证与边界说明](docs/validation.md) · [安装与回退指南](docs/usage.md) · [源码构建指南](docs/build.md)

[Unreleased]: https://github.com/shawude/skyward-mix-fold-2-zizhan/compare/v0.6.1-zizhan.1...HEAD
[v0.6.1-zizhan.1]: https://github.com/shawude/skyward-mix-fold-2-zizhan/releases/tag/v0.6.1-zizhan.1
