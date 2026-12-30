# 适配说明

本分支专用于小米 MIX Fold 2（`zizhan`）国行 MIUI `V13.1.6.0.SLRCNXM`。2026-12-30 完成的外屏版将原有 Android 15 适配调整为 Android 12，并保留上游 Cargo 工作区，便于比较修改。

## 外屏和触控

- 显示配置指定 `DSI-2` 和 `panel1-backlight`。选屏时还要核对 1080 × 2520 模式。如果连接器枚举顺序变化，可按分辨率识别外屏。只有内屏可用时，界面不会退回内屏。
- 使用外屏首选的 60 Hz 模式，避免唤醒时再次切换刷新率。振动驱动不接受本版的点击波形，反馈会导致界面进程退出，因此关闭了触摸振动。
- 外屏控制器为 `fts-sec`。`fts_touch_spi_sec` 依赖主屏驱动 `fts_touch_spi_pri`，因此启动时同时加载两个模块。输入事件只接受外屏控制器。
- 打包时将三份驱动及四份固件放入 ramdisk，启动脚本先设置外屏背光，再按依赖顺序加载触控驱动。

## 系统服务和存储

- 使用当前固件自带的服务管理器，挂载 binderfs，补齐三份 Android 12 运行库。匹配本版系统的 Binder 协议、HIDL 服务和 VNDK 快照名称。
- 从分区根目录及 `etc` 目录读取厂商的设备节点规则。系统服务使用 MIUI 定义的用户和组。
- 按 Android 12 的原生存储格式识别旧版布局，沿用平台的 KeyMint、文件加密和身份验证流程。仅验证了测试设备当时的锁屏配置，不能据此推断其他锁屏方式也能正常挂载。
- Recovery ADB 首次默认关闭。MTP 是独立开关。实测范围见[验证记录](validation.md)。

## 来源与许可

| 项目 | 来源及说明 |
| --- | --- |
| Skyward | [kirklin/skyward](https://github.com/kirklin/skyward)，[AGPL-3.0-or-later](../LICENSE) |
| 起始版本 | [qq631250005-oss/skyward 的 zizhan 分支](https://github.com/qq631250005-oss/skyward/commit/0fcaede880a58df5d119fdee5f913fea77a273ec)，对应 [PR #145](https://github.com/kirklin/skyward/pull/145) |
| Android 12 兼容性参考 | AOSP 的 [Parcel.cpp](https://android.googlesource.com/platform/frameworks/native/+/android-12.0.0_r1/libs/binder/Parcel.cpp)、[KeyStorage.cpp](https://android.googlesource.com/platform/system/vold/+/android-12.0.0_r1/KeyStorage.cpp) 和 [FsCrypt.cpp](https://android.googlesource.com/platform/system/vold/+/android-12.0.0_r1/FsCrypt.cpp) |
| KirkMono | 继承上游字体和 [SIL Open Font License](../resources/fonts/KirkMono-OFL.txt) |
| MiSans、厂商固件、内核模块及系统库 | 取自上游构建资源或匹配版本的 MIUI。权利归相应权利人，各自许可适用。Git 中仅保存这些文件的摘要和准备步骤，发布镜像中包含运行所需组件。 |

[返回首页](../README.md) · [构建与校验](build.md)
