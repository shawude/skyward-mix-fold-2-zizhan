> **Android 12 archive.** These notes only apply to MIUI 13. For this branch, see [Android 15](android15.md).

# 真机验证与测试报告

[首页（English）](../README.md) · [首页（简体中文）](../README.zh-CN.md) · [安装与回退](usage.md) · [源码构建](build.md) · [适配说明](port.md)

本报告记录了 `v0.6.1-zizhan.1` 外屏版在实机环境、成品镜像结构与主机自动化测试中的全部验证结果及适用边界。

## 目录

- [1. 测试环境概览](#1-测试环境概览)
- [2. 真机功能验证矩阵](#2-真机功能验证矩阵)
- [3. 成品镜像与结构校验](#3-成品镜像与结构校验)
- [4. 主机自动化测试结果](#4-主机自动化测试结果)
- [5. 真机状态复核指南](#5-真机状态复核指南)

---

## 1. 测试环境概览

| 项目 | 测试环境详情 |
| --- | --- |
| 验证日期 | `2026-12-30` |
| 测试机型 | Xiaomi MIX Fold 2（`22061218C`，代号 `zizhan`） |
| 系统版本 | 国行 MIUI `V13.1.6.0.SLRCNXM`（Android 12，API 31） |
| 活动槽位 | `A`（`_a`） |
| 构建工具链 | Rust `1.100.0` + Android NDK `r29`（`aarch64-linux-android`，API 30） |

---

## 2. 真机功能验证矩阵

### 2.1 实测结果

| 验证项 | 状态 | 观察结果 |
| --- | :---: | --- |
| 分区写入与保留 | ✅ 通过 | 写入前备份双槽 Recovery 并逐一比对摘要；仅写入 `recovery_a`，回读校验与成品一致，`recovery_b` 保持原厂摘要 |
| 外屏显示输出 | ✅ 通过 | 最终版成功启动至简体中文界面，外屏输出 `1080 × 2520 @ 60 Hz`，使用 `DSI-2` 连接器与 `panel1-backlight` 背光 |
| 触控与息屏唤醒 | ✅ 通过 | 60 Hz 修订版实测点按、滑动、返回均正常，未再复现点按触发的界面重启；息屏后模拟短按电源键可恢复背光与显示；最终版确认已打开 `fts-sec` 输入设备 |
| 底层系统服务 | ✅ 通过 | 最终版启动后，服务管理器（ServiceManager）、KeyMint、Gatekeeper 及启动控制服务均处于运行状态 |
| 内部存储挂载 | ✅ 通过 | 最终版重启后文件系统检查返回 `0`；挂载表确认 `/data` 与 `/sdcard` 均可用，Skyward 报告当前配置下无锁定用户 |
| 返回 MIUI 系统 | ✅ 通过 | 正常启动返回 MIUI，原有 root 权限可用；复核当前槽位仍为 A，双槽 Recovery 摘要符合预期；已关闭临时启用的 Recovery ADB |

### 2.2 验证边界与未覆盖项

> [!IMPORTANT]
> - **已验证边界**：仅覆盖上述国行固件（`V13.1.6.0.SLRCNXM`）、测试设备当时的锁屏配置及 **A 槽启动**。
> - **未做端到端验证（⚠️）**：其他 MIUI / Android 版本、其他锁屏加密方式、B 槽启动、完整 Fastboot 刷入流程、恢复原厂回退流程、WLAN 联网、MTP 文件传输、OTA 更新、卡刷其他 ROM、备份还原及双系统功能。
> - **不在支持范围内（❌）**：内外屏切换、触摸振动反馈。

---

## 3. 成品镜像与结构校验

### 3.1 文件摘要

以下 SHA-256 对应本次真机测试使用的具体文件。自行重新编译时，工具链版本、构建路径或压缩器差异均可能影响最终摘要。

| 文件 | SHA-256 |
| --- | --- |
| `Skyward-0.6.1-zizhan-V13.1.6.0-outer.img` | `9d9a5b8ef43bd11786c796bc545b11a7e715e38e2d42e1020a2ae9c7837a1bdd` |
| 同版本原厂 `recovery.img` | `0fe7dcebcef1c0ec11bb6efccaed192fb0f67acede21ddbc32c989741149e1da` |

### 3.2 镜像与二进制检查清单

- **镜像规格**：总大小 `100 MiB`（`104857600` 字节），Android 启动镜像头 `v4`，内核长度为 `0`，最终版压缩 ramdisk 长度为 `48461211` 字节。
- **AVB 元数据**：AVB 哈希描述符指向 `recovery` 分区，摘要校验匹配，回滚索引与原厂一致。本构建未签名，摘要仅用于完整性校验。
- **配置与驱动**：`recovery.fstab` 与原厂完全一致；3 份触控内核模块与 4 份触控固件摘要匹配。因外屏驱动依赖主屏驱动，镜像同时保留两者，但界面仅接收外屏（`fts-sec`）触控事件。
- **ELF 与动态链接**：
  - Recovery 主程序为 AArch64 PIE，解释器为 `/system/bin/linker64`；递归检查所有共享库后，**206 个强导入符号**均有明确定义。
  - 辅助程序 `system-init` 为静态链接的 AArch64 ELF。

---

## 4. 主机自动化测试结果

在 Linux 主机上运行指定 Rust 组件测试套件，总计 **741 项通过，0 项失败**。

| Crate 组件 | 通过数 |
| --- | ---: |
| `skyward-binder` | 29 |
| `skyward-bootimg` | 7 |
| `skyward-config` | 29 |
| `skyward-crypto` | 57 |
| `skyward-modules` | 13 |
| `skyward-pack` | 7 |
| `skyward-programs`（含 15 项集成测试） | 32 |
| `skyward-sys` | 52 |
| `skyward-ui` | 515 |
| **合计** | **741** |

此外，本地资源准备脚本包含 **5 项 Python 单元测试**（`scripts/tests/`），覆盖分区目录布局解析、重复导入幂等性、摘要异常处理、已有文件防覆盖保护及符号链接路径限制。

按[主机测试环境](build.md#5-仅运行主机测试)完成准备后，可在仓库根目录复跑全部测试：

```bash
python3 -m unittest discover -s scripts/tests -v
bash scripts/test.sh
```

---

## 5. 真机状态复核指南

按[使用指南](usage.md#4-日常使用指南)进入 Skyward 并完成「解密」挂载后，如需在电脑端做只读状态复核，请仅在连接可信电脑时临时开启「adb 调试」，并执行以下只读命令（不涉及列出个人文件）：

```bash
adb shell getprop ro.boot.slot_suffix
adb shell getprop init.svc.recovery
adb shell cat /sys/class/drm/card0-DSI-2/enabled
adb shell df -h /data /sdcard
adb shell sha256sum /dev/block/by-name/recovery_a /dev/block/by-name/recovery_b
```

**预期观察结果**：

- `ro.boot.slot_suffix` 返回 `_a`
- `init.svc.recovery` 返回 `running`
- `/sys/class/drm/card0-DSI-2/enabled` 返回 `enabled`
- `/data` 与 `/sdcard` 均挂载且指向同一 F2FS 数据卷
- `recovery_a` 与 `recovery_b` 的 SHA-256 分别匹配实际刷入的成品镜像与刷写前备份的原厂 B 槽摘要

> [!IMPORTANT]
> 复核完成后，请立即在 Skyward「设置」中关闭「adb 调试」。

---

[返回首页](../README.zh-CN.md) · [安装与回退](usage.md) · [源码构建](build.md)
