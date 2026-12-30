# 版本记录

## [v0.6.1-zizhan.1](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases/tag/v0.6.1-zizhan.1) · 2026-12-30

首个针对国行 MIUI `V13.1.6.0.SLRCNXM` 的外屏版本。

- 固定使用 1080 × 2520、60 Hz 外屏，适配背光、触控和息屏唤醒。
- 修复点按触发的界面重启，停用与本机驱动不兼容的振动反馈。
- 补齐 Android 12 系统服务依赖，在验证机上成功挂载 `/data` 和 `/sdcard`。
- Recovery 的 ADB 调试默认关闭。加入构建、镜像校验和离线测试脚本。

[适用范围和限制](docs/validation.md) · [安装与回退](docs/usage.md)
