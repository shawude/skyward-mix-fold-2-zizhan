# 使用与恢复原厂

本页适用于小米 MIX Fold 2（`22061218C`，`zizhan`）国行 MIUI `V13.1.6.0.SLRCNXM`，Android 12。外屏版使用独立的 A/B Recovery 分区。已安装的设备可直接[进入 Skyward](#进入-skyward)。

> [!WARNING]
> 只在引导加载程序已解锁、机型和系统版本完全匹配时使用。本镜像没有内核，不能通过 `fastboot boot` 试运行。不要把它写入 `boot`、`vendor_boot` 或 `vbmeta`，也不要同时刷写两个槽位。

## 进入 Skyward

保持手机折叠。在 MIUI 中启用 USB 调试，连接已授权的电脑，确认 `adb devices` 只列出一台状态为 `device` 的目标手机，然后运行以下命令。

```sh
adb reboot recovery
```

- **打开内部存储**　按界面提示进入「解密」，完成后在「文件管理」查看内部存储。「挂载」页列出的是 `super` 中的逻辑分区。
- **连接电脑**　在「设置」中检查「文件传输」。使用 MTP 前须先打开内部存储，无须开启「adb 调试」。
- **返回 MIUI**　等待所有写入和传输结束，在「重启」中选择「系统」，保持当前槽位。

首次启动且没有已保存设置时，「文件传输」默认开启，「adb 调试」默认关闭。Recovery 会记住后续选择。开启 Recovery ADB 后，USB 直连的电脑可免确认获得 root 权限。仅在可信电脑上按需开启，完成后关闭。

## 安装前检查

先备份重要数据，并在电脑上保留与当前系统匹配的原厂 Recovery 和校验记录。准备好 Android SDK Platform-Tools 中的 `adb` 和 `fastboot`。用以下命令核对目标设备。

```sh
adb devices
adb shell getprop ro.product.device
adb shell getprop ro.build.version.incremental
adb shell getprop ro.boot.slot_suffix
adb shell getprop ro.boot.flash.locked
```

本文示例的四项返回值依次为 `zizhan`、`V13.1.6.0.SLRCNXM`、`_a`、`0`。**以下写入示例仅覆盖已验证的 A 槽场景。** 如果启动槽不同、输出不完整或设备不匹配，停止操作，不要为套用命令而切换槽位。

对照[验证记录](validation.md)核对镜像 SHA-256。Windows PowerShell 可使用 `Get-FileHash -Algorithm SHA256 文件名`，Linux 可使用 `sha256sum 文件名`。自行编译时，使用对应构建的校验记录并完成镜像结构检查。

## 通过 Fastboot 安装

以下步骤参考 [Skyward 上游安装说明](https://github.com/kirklin/skyward/blob/main/README.zh-CN.md)，明确写出目标槽位。本次真机测试采用分区写入及回读校验，未执行这一整套 Fastboot 流程。

在 MIUI 中运行 `adb reboot bootloader`，进入引导加载程序的 Fastboot 模式。每次写入前都要重新确认设备代号、当前槽位及目标分区大小。

```sh
fastboot devices
fastboot getvar product
fastboot getvar current-slot
fastboot getvar partition-size:recovery_a
```

确认只连接一台目标设备，结果为 `zizhan`、`a`、`0x6400000`（104857600 字节）。在镜像所在目录运行以下命令。

```sh
fastboot flash recovery_a Skyward-0.6.1-zizhan-V13.1.6.0-outer.img
```

仅在写入成功后执行 `fastboot reboot recovery`。如有报错，保留错误信息，停止后续操作。

## 恢复原厂

以下步骤适用于仍在相同 MIUI 版本、只改动过 `recovery_a` 的设备。若系统已升级，应先取得当前版本对应的原厂镜像。

1. 将刷写前保存的原厂 A 槽镜像放在电脑上，确认文件名为 `recovery_a.img`，并核对其 SHA-256 与备份时的记录一致。
2. 进入引导加载程序的 Fastboot 模式，重复上面的设备、槽位和分区大小检查。
3. 在备份目录执行 `fastboot flash recovery_a recovery_a.img`。确认写入成功后，执行 `fastboot reboot` 返回 MIUI。保持 B 槽不变。

## 卡刷时显示「更新未写入完成」

Skyward 会在写入动态分区前检查虚拟 A/B 更新记录。出现这个提示时，请先停止重复刷包。它说明上一次更新的状态尚未解决，无法据此判断刚选的压缩包是否损坏。

1. 保持当前可用槽位，返回系统，等待启动完成后检查系统更新进度。若正在安装或合并，等待结束，不要手动中断。
2. 如果重启后仍提示未完成，要分别核对系统更新引擎、快照状态和当前槽位。仅看到 Boot HAL 的合并状态为 `none`，还不足以确定没有未写完的快照。
3. Android 12 的[启动清理逻辑](https://android.googlesource.com/platform/system/update_engine/+/android-12.0.0_r1/aosp/cleanup_previous_update_action.cc#297)会保留处于 `Initiated` 的更新。确认写入已中断、未开始合并并决定放弃这次更新后，优先使用系统更新器提供的取消功能。保留报错和状态记录供排查。
4. 不要手动清空 `/metadata/ota`、强制合并、切换到未写完的槽位或格式化数据。再次尝试前核对 ROM 的前置固件和安装说明。完整 ROM 可能同时替换内核、Recovery 和底层固件。

更多背景见 [Android 虚拟 A/B 文档](https://source.android.com/docs/core/ota/virtual_ab)。

## 常见问题

| 现象 | 处理方式 |
| --- | --- |
| 空闲一段时间后黑屏 | 默认 120 秒自动息屏。短按一次电源键唤醒，或在「设置」中调整「息屏时间」。 |
| 启动后持续黑屏、反复重载或无法触控 | 保持折叠，不要在看不清界面时继续操作。确认使用外屏版和匹配的系统版本。必要时按上文恢复原厂。 |
| 内屏没有界面，点按没有振动 | 本版固定使用 60 Hz 外屏，已停用会触发界面重启的振动反馈。 |
| 存储未挂载或文件仍不可见 | 先查看「解密」页的具体提示。不要为排障清除数据或格式化。更改锁屏方式或升级系统后需重新验证。 |
| 进入 Recovery 后电脑找不到 ADB 设备 | 检查 Skyward 自己的「adb 调试」开关。MIUI 的 USB 调试授权和 Recovery 的设置相互独立。 |

[返回首页](../README.md) · [验证记录](validation.md)
