> **Android 12 archive.** These notes only apply to MIUI 13. For this branch, see [Android 15](android15.md).

# 技术架构与移植说明

[首页（English）](../README.md) · [首页（简体中文）](../README.zh-CN.md) · [安装与回退](usage.md) · [源码构建](build.md) · [真机验证](validation.md)

本文档记录小米 MIX Fold 2（`zizhan`）国行 MIUI `V13.1.6.0.SLRCNXM` 外屏版的关键适配决策、硬件子系统配置、Android 12 兼容改造以及上游来源与许可合规说明。

## 目录

- [1. 移植概述](#1-移植概述)
- [2. 外屏显示与输入子系统](#2-外屏显示与输入子系统)
- [3. 系统服务、Binder 与存储解密](#3-系统服务binder-与存储解密)
- [4. 上游来源与开源许可合规](#4-上游来源与开源许可合规)

---

## 1. 移植概述

本分支专用于国行小米 MIX Fold 2（`zizhan`）MIUI `V13.1.6.0.SLRCNXM`（Android 12，API 31）。于 `2026-12-30` 完成的外屏版在社区已有的 Android 15 适配基础上向下兼容回移植至 Android 12，并完整保留上游 Cargo 工作区结构，便于与上游 `kirklin/skyward` 对比差异和同步维护。

核心设备配置集中定义在 [devices/zizhan.toml](../devices/zizhan.toml)。

---

## 2. 外屏显示与输入子系统

### 2.1 显示与背光

- **外屏锁定策略**：显示配置指定连接器 `DSI-2` 与背光节点 `panel1-backlight`（最大亮度 `4095`），并在选屏时同步校验 `1080 × 2520` 分辨率模式。即使 DRM 连接器枚举顺序发生变化，仍可按分辨率准确识别外屏；当仅内屏可用时，界面不会回退至内屏输出。
- **固定刷新率**：固定使用外屏首选的 `60 Hz` 模式，避免息屏唤醒过程中再次触发刷新率切换。
- **停用触摸振动**：本机原厂振动驱动不接受当前版本的点击波形，触发振动反馈会导致界面进程退出，因此本版显式关闭触摸振动。

### 2.2 触控驱动与固件

- **外屏输入过滤**：外屏触控控制器为 `fts-sec`，界面输入层仅接收来自外屏控制器的事件，并在初始化时向 `/sys/class/touch/touch_dev/enable_touch_raw` 写入 `0`。
- **驱动依赖链**：外屏触控模块 `fts_touch_spi_sec.ko` 依赖主屏驱动 `fts_touch_spi_pri.ko`，两者均依赖 `xiaomi_touch.ko`。
- **Ramdisk 打包与加载顺序**：打包阶段将 3 份触控内核模块与 4 份厂商触控固件写入 ramdisk；启动初始化阶段先配置外屏背光，再在挂载 `super` 之前按依赖顺序加载触控模块。

---

## 3. 系统服务、Binder 与存储解密

- **Android 12 运行时对齐**：使用当前固件自带的服务管理器（ServiceManager），挂载 `binderfs`，并补齐 3 份 Android 12 系统运行库（`libbinder.so`、`libvintf.so`、`android.hidl.token@1.0.so`），以匹配本版固件的 Binder 协议、HIDL 服务接口及 VNDK 快照名称。
- **设备节点与权限模型**：同时从分区根目录及 `etc` 目录加载厂商 `ueventd` 规则，系统服务按 MIUI 定义的用户与用户组运行。
- **存储解密与加密布局**：按 Android 12 原生存储格式识别旧版布局，沿用平台 KeyMint、FBE 文件加密及 Gatekeeper 身份验证流程。
  > [!NOTE]
  > 当前仅在测试机当时的锁屏配置下完成验证，不能据此推断所有锁屏方式均能正常解密挂载。
- **默认调试与传输策略**：首次启动时 Recovery ADB 默认关闭，MTP 文件传输为独立开关。实测覆盖范围详见[验证记录](validation.md)。

---

## 4. 上游来源与开源许可合规

| 项目 / 组件 | 来源与许可说明 |
| --- | --- |
| Skyward 上游项目 | [kirklin/skyward](https://github.com/kirklin/skyward)，按 [AGPL-3.0-or-later](../LICENSE) 许可开源 |
| `zizhan` 适配起点 | [qq631250005-oss/skyward 的 zizhan 分支](https://github.com/qq631250005-oss/skyward/commit/0fcaede880a58df5d119fdee5f913fea77a273ec)（对应 [PR #145](https://github.com/kirklin/skyward/pull/145)） |
| Android 12 兼容参考 | AOSP `android-12.0.0_r1`：[Parcel.cpp](https://android.googlesource.com/platform/frameworks/native/+/android-12.0.0_r1/libs/binder/Parcel.cpp)、[KeyStorage.cpp](https://android.googlesource.com/platform/system/vold/+/android-12.0.0_r1/KeyStorage.cpp)、[FsCrypt.cpp](https://android.googlesource.com/platform/system/vold/+/android-12.0.0_r1/FsCrypt.cpp) |
| KirkMono 字体 | 继承自上游，遵循 [SIL Open Font License](../resources/fonts/KirkMono-OFL.txt) |
| MiSans、厂商固件、内核模块与系统库 | 取自上游构建资源或同版本 MIUI 固件，版权与许可均归各自权利人所有。本 Git 仓库**仅保存这些文件的 SHA-256 摘要清单与本地准备脚本**，不包含原文件；发布镜像中包含运行所需的对应组件。 |

---

[返回首页](../README.zh-CN.md) · [源码构建](build.md) · [真机验证](validation.md)
