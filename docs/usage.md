> **Android 12 archive.** These notes only apply to MIUI 13. For this branch, see [Android 15](android15.md).

# 安装、使用与回退指南

[首页（English）](../README.md) · [首页（简体中文）](../README.zh-CN.md) · [源码构建](build.md) · [真机验证](validation.md) · [适配说明](port.md)

本指南适用于运行国行 MIUI `V13.1.6.0.SLRCNXM`（Android 12，API 31）的**小米 MIX Fold 2（`22061218C`，代号 `zizhan`）**。已安装本外屏版的设备可直接跳至[日常使用指南](#4-日常使用指南)。

## 目录

- [1. 适用范围与前置条件](#1-适用范围与前置条件)
- [2. 安装前核验](#2-安装前核验)
- [3. 通过 Fastboot 安装](#3-通过-fastboot-安装)
- [4. 日常使用指南](#4-日常使用指南)
- [5. 恢复原厂 Recovery](#5-恢复原厂-recovery)
- [6. 异常处理：卡刷提示「更新未写入完成」](#6-异常处理卡刷提示更新未写入完成)
- [7. 常见问题排查](#7-常见问题排查)

---

## 1. 适用范围与前置条件

在执行任何写入操作前，请确认满足以下全部条件：

- **机型与系统完全一致**：Xiaomi MIX Fold 2（`zizhan`），国行 MIUI `V13.1.6.0.SLRCNXM`。
- **Bootloader 已解锁**：`ro.boot.flash.locked` 返回 `0`。
- **主机工具就绪**：电脑已安装最新版 Android SDK Platform-Tools（包含 `adb` 与 `fastboot`）。
- **备份已完成**：已备份个人重要数据，并在电脑上妥善保存与当前系统版本匹配的原厂 `recovery` 分区镜像及其 SHA-256 校验记录。

> [!CAUTION]
> - 本镜像**不含内核**，不能通过 `fastboot boot` 临时启动。
> - 切勿将本镜像写入 `boot`、`vendor_boot` 或 `vbmeta` 分区。
> - 切勿同时刷写 `recovery_a` 与 `recovery_b` 两个槽位，始终保留另一槽位原厂状态作为安全冗余。

---

## 2. 安装前核验

### 2.1 核对设备信息

在 MIUI 中开启 USB 调试并连接已授权电脑，依次执行以下命令：

```bash
adb devices
adb shell getprop ro.product.device
adb shell getprop ro.build.version.incremental
adb shell getprop ro.boot.slot_suffix
adb shell getprop ro.boot.flash.locked
```

请对照下表核验输出结果：

| 检查项 | 预期值（已验证场景） | 说明 |
| --- | --- | --- |
| `adb devices` | 仅列出一台状态为 `device` 的目标设备 | 避免多台设备导致误刷 |
| `ro.product.device` | `zizhan` | 机型代号必须完全一致 |
| `ro.build.version.incremental` | `V13.1.6.0.SLRCNXM` | 系统版本必须完全一致 |
| `ro.boot.slot_suffix` | `_a` | **本文写入示例仅覆盖已验证的 A 槽场景** |
| `ro.boot.flash.locked` | `0` | 确认 Bootloader 处于已解锁状态 |

> [!WARNING]
> 如果当前活动槽位不是 `_a`、命令输出不完整或任一字段不匹配，请**立即停止操作**。切勿为了套用下方示例命令而手动切换活动槽位。

### 2.2 校验镜像完整性

对照[验证记录](validation.md#3-成品镜像与结构校验)或 [checksums/SHA256SUMS](../checksums/SHA256SUMS) 核对已下载镜像的 SHA-256 摘要：

**Windows（PowerShell）：**

```powershell
Get-FileHash -Algorithm SHA256 .\Skyward-0.6.1-zizhan-V13.1.6.0-outer.img
```

**Linux / macOS（Bash）：**

```bash
sha256sum -c SHA256SUMS
```

如使用自行编译的镜像，请核对对应构建生成的摘要，并确认已通过 `scripts/verify_image.py` 结构校验。

---

## 3. 通过 Fastboot 安装

> [!NOTE]
> 以下 Fastboot 刷入流程参考 [Skyward 上游安装说明](https://github.com/kirklin/skyward/blob/main/README.zh-CN.md)并显式指定目标槽位。本次真机测试采用分区写入及回读校验，未在真机上完整执行这套 Fastboot 命令流程。

1. 在 MIUI 中执行命令重启至 Bootloader（Fastboot 模式）：

   ```bash
   adb reboot bootloader
   ```

2. 写入前再次核对设备代号、当前槽位与目标分区大小：

   ```bash
   fastboot devices
   fastboot getvar product
   fastboot getvar current-slot
   fastboot getvar partition-size:recovery_a
   ```

   确认仅连接一台目标设备，且返回值与下表完全一致：

   | 变量 | 预期返回值 |
   | --- | --- |
   | `product` | `zizhan` |
   | `current-slot` | `a` |
   | `partition-size:recovery_a` | `0x6400000`（`104857600` 字节，即 `100 MiB`） |

3. 在镜像所在目录刷入 `recovery_a`：

   ```bash
   fastboot flash recovery_a Skyward-0.6.1-zizhan-V13.1.6.0-outer.img
   ```

4. **仅在刷入返回成功后**，重启进入 Recovery：

   ```bash
   fastboot reboot recovery
   ```

   若写入过程中出现任何报错，请完整保留终端输出并停止后续操作。

---

## 4. 日常使用指南

### 4.1 进入 Skyward

保持手机折叠状态。在 MIUI 中开启 USB 调试并连接已授权电脑，确认 `adb devices` 仅列出一台状态为 `device` 的目标手机后执行：

```bash
adb reboot recovery
```

### 4.2 核心功能操作

- **访问内部存储**：按界面提示进入「解密」，验证通过后即可在「文件管理」中浏览内部存储。注意：「挂载」页仅用于管理 `super` 分区内的动态逻辑分区。
- **连接电脑传输文件（MTP）**：在「设置」中检查「文件传输」开关。使用 MTP 前需先完成内部存储解密，无需开启「adb 调试」。
- **息屏与唤醒**：默认空闲 **120 秒** 后外屏自动熄灭，短按一次电源键即可唤醒；息屏时长可在「设置」中调整。
- **安全返回 MIUI**：等待所有文件写入和传输操作完全结束后，在「重启」菜单中选择「系统」，保持当前槽位不变。

### 4.3 Recovery ADB 安全须知

首次启动且不存在已保存配置时，「文件传输」默认开启，「adb 调试」默认关闭；Skyward 会持久化保存你的后续更改。

> [!WARNING]
> 开启 Recovery 的「adb 调试」后，通过 USB 直连的电脑可**免确认直接获得 root 权限**。请仅在可信电脑上按需临时开启，使用完毕后及时关闭。

---

## 5. 恢复原厂 Recovery

以下步骤适用于仍在相同 MIUI 版本且仅修改过 `recovery_a` 的设备。若系统已完成升级，请先获取当前系统版本对应的原厂 Recovery 镜像。

1. 将刷写前备份的原厂 A 槽镜像置于电脑本地（例如命名为 `recovery_a.img`），核对其 SHA-256 摘要与备份记录一致。
2. 重启进入 Bootloader（Fastboot 模式），重复[第 3 节](#3-通过-fastboot-安装)中的 `fastboot devices` 及三项 `getvar` 检查。
3. 在备份目录刷回原厂镜像：

   ```bash
   fastboot flash recovery_a recovery_a.img
   ```

4. 确认写入成功后重启返回 MIUI（保持 B 槽不变）：

   ```bash
   fastboot reboot
   ```

---

## 6. 异常处理：卡刷提示「更新未写入完成」

Skyward 在写入动态分区前会检查虚拟 A/B（Virtual A/B）更新状态。出现此提示时请**立即停止重复刷包**——该提示表明上一次更新的状态尚未清理或合并完成，并不能据此判断当前选择的刷机包已损坏。

1. **优先返回系统完成更新**：保持当前可用槽位不变，重启进入系统，等待系统启动后检查更新进度。如系统正在安装或合并快照，请耐心等待其自然完成，切勿手动中断。
2. **排查残留状态**：若重启后依然提示未完成，需分别核对系统更新引擎（`update_engine`）、快照状态与当前槽位。仅观察到 Boot HAL 的合并状态为 `none`，并不足以证明不存在未写完的快照。
3. **取消中断的更新**：Android 12 的[启动清理逻辑](https://android.googlesource.com/platform/system/update_engine/+/android-12.0.0_r1/aosp/cleanup_previous_update_action.cc#297)会保留处于 `Initiated` 状态的更新。确认写入已中断、尚未进入合并阶段且决定放弃该次更新后，优先通过系统更新器自带的取消功能处理，并保留报错与状态日志以便排查。
4. **再次尝试前核对前置条件**：确认目标 ROM 的底包/固件要求及官方安装说明。完整 ROM 包可能同时覆盖内核、Recovery 与底层固件。

> [!CAUTION]
> 切勿手动清空 `/metadata/ota`、强行触发合并、切换到未写完的槽位或盲目格式化数据。更多机制细节请参阅 [Android 虚拟 A/B 官方文档](https://source.android.com/docs/core/ota/virtual_ab)。

---

## 7. 常见问题排查

| 现象 | 原因说明 | 建议处理方式 |
| --- | --- | --- |
| 空闲一段时间后外屏黑屏 | 默认开启 120 秒自动息屏 | 短按一次电源键唤醒；可在「设置」中调整「息屏时间」 |
| 启动后持续黑屏、反复重载或触控无响应 | 机型/固件不匹配或环境异常 | 保持手机折叠，切勿在盲操状态下点击界面；确认使用的是外屏版且固件版本匹配，必要时按[第 5 节](#5-恢复原厂-recovery)恢复原厂 |
| 内屏无画面，或点按无振动反馈 | 本版按设计固定仅输出 60 Hz 外屏，且已停用与原厂驱动不兼容的触摸振动 | 属正常预期行为，无需排查 |
| 存储未挂载或文件列表不可见 | 内部存储尚未解密或锁屏配置未适配 | 前往「解密」页查看具体提示；**切勿**为排障清除数据或格式化；修改锁屏方式或升级系统后需重新验证 |
| 进入 Recovery 后电脑找不到 ADB 设备 | MIUI 系统层的 USB 调试授权与 Recovery 内置设置相互独立，且后者默认关闭 | 按需在 Skyward「设置」中手动开启「adb 调试」，完成后及时关闭 |

---

[返回首页](../README.zh-CN.md) · [源码构建](build.md) · [真机验证](validation.md)
