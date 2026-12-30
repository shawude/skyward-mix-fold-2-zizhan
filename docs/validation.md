# 验证记录

2026-12-30 在一台小米 MIX Fold 2（`22061218C`，代号 `zizhan`）上验证了 Skyward 0.6.1 外屏版。测试系统为国行 MIUI `V13.1.6.0.SLRCNXM`（Android 12，API 31），活动槽为 A。

## 真机结果

| 检查项 | 观察结果 |
| --- | --- |
| 分区写入 | 写入前备份两个 Recovery 分区并逐一比对摘要。仅写入 `recovery_a`，写入后回读结果与成品一致，`recovery_b` 保持原厂摘要。 |
| 外屏显示 | 最终版启动到简体中文界面，外屏输出为 1080 × 2520、60 Hz，使用 `DSI-2` 和 `panel1-backlight`。 |
| 触控与息屏 | 60 Hz 修订版实测点按、滑动、返回正常，未再复现点按引发的界面重启。息屏后模拟短按电源键，背光和外屏输出恢复。最终版确认已打开 `fts-sec` 输入设备。 |
| 系统服务 | 最终版启动后，服务管理器、KeyMint、Gatekeeper 和启动控制服务均在运行。 |
| 数据挂载 | 最终版重启后，文件系统检查返回 0。挂载表显示 `/data` 与 `/sdcard` 均可用，Skyward 报告当前配置下没有仍锁定的用户。 |
| 返回系统 | MIUI 启动完成，原有 root 可用。复核当前槽仍为 A，两个 Recovery 分区的摘要均符合预期。已关闭临时启用的 Recovery ADB。 |

**验证边界**　仅验证了上述固件、当前锁屏配置及 A 槽启动。未测试其他系统版本、其他锁屏方式、B 槽启动、完整 Fastboot 安装或原厂回退流程。WLAN 联网、MTP 文件传输、OTA、刷入其他 ROM、备份还原和双系统均未做端到端验证。内屏切换和触摸振动不在本版支持范围内。

## 镜像校验

下列 SHA-256 对应本次测试的具体文件。重新编译时，工具链、构建路径和压缩器版本都可能影响结果。

| 文件 | SHA-256 |
| --- | --- |
| `Skyward-0.6.1-zizhan-V13.1.6.0-outer.img` | `9d9a5b8ef43bd11786c796bc545b11a7e715e38e2d42e1020a2ae9c7837a1bdd` |
| 同版本原厂 `recovery.img` | `0fe7dcebcef1c0ec11bb6efccaed192fb0f67acede21ddbc32c989741149e1da` |

- 镜像大小为 100 MiB（104857600 字节），Android 启动镜像头为 v4，内核长度为 0。最终版压缩 ramdisk 长度为 48461211 字节。
- 经校验，AVB 哈希描述符指向 `recovery`，摘要匹配，回滚索引与原厂一致。该构建未签名，摘要仅用于检查文件一致性。
- `recovery.fstab` 与原厂相同，三份触控模块和四份触控固件的摘要匹配。外屏驱动依赖主屏驱动，因此镜像保留两者，界面只接收外屏触控。
- Recovery 主程序为 AArch64 PIE，解释器为 `/system/bin/linker64`。递归检查共享库后，206 个强导入符号均有对应定义。辅助程序 `system-init` 为静态链接的 AArch64 ELF。

## 主机测试

使用 Rust 1.100.0 和 Android NDK r29，面向 `aarch64-linux-android`、API 30 构建。以下为 Linux 主机上指定组件的测试结果。总计 **741 项通过，0 项失败**。

| 组件 | 通过数 |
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

另有 5 项本地资源脚本测试，涵盖分区目录布局、重复导入、摘要异常、已有文件保护及链接路径限制。

准备好[主机测试环境](build.md#5-只跑主机测试)后，可在仓库根目录复跑。

```sh
python3 -m unittest discover -s scripts/tests -v
bash scripts/test.sh
```

## 复核真机结果

按[使用说明](usage.md)进入 Skyward，打开「解密」页并完成内部存储挂载。若需用电脑复核，仅在连接可信电脑时暂时开启「adb 调试」。下列命令只检查系统状态，无须列出个人文件。

```sh
adb shell getprop ro.boot.slot_suffix
adb shell getprop init.svc.recovery
adb shell cat /sys/class/drm/card0-DSI-2/enabled
adb shell df -h /data /sdcard
adb shell sha256sum /dev/block/by-name/recovery_a /dev/block/by-name/recovery_b
```

本次观察到 `_a`、`running` 和 `enabled`。两个存储路径对应同一 F2FS 数据卷。请将分区摘要分别与实际刷入的镜像、刷写前的 B 槽备份比对。完成后关闭「adb 调试」。

[返回首页](../README.md) · [构建与校验](build.md)
