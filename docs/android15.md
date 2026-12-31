# Skyward 0.6.1 外屏测试版 · Android 15

**适用范围为小米 MIX Fold 2 国行 22061218C，代号 zizhan，完整系统版本 OS2.0.10.0.VLRCNXM。** 只知道版本号的数字部分时，请先在手机上核对完整后缀。这是独立的实验版，尚无真机结果。

## 交给持机人的说明

如果拿到 ZIP，请在电脑解压。压缩包只用于传送，不能卡刷。成品 recovery.img 大小为 104857600 字节，SHA-256 如下。

~~~text
c330c5f92a44f4e8d65c111ec51df7dc0a540b770825d35047d6fcf782054555
~~~

在文件夹内用 PowerShell 运行 `Get-FileHash .\recovery.img -Algorithm SHA256`，结果应与上方一致。签名由本次构建的独立测试密钥生成，小米未签发该镜像。

- 这是独立 A/B Recovery 分区镜像，头部版本为 v4，内核来自当前系统。不要用 `fastboot boot` 临时启动，也不要写入 boot、vendor_boot、init_boot 或 vbmeta。
- 先核对引导加载程序状态、当前槽位和系统版本，确认没有更新正在写入或合并。另存个人数据、当前手机的两槽 Recovery 备份和摘要，确认电脑能通过 Fastboot 恢复。条件不全时请暂缓实测。
- 不要同时覆盖两个槽。首次测试只观察画面、进入设置再返回、检查滑动和休眠唤醒。不要输入锁屏密码、安装 ZIP、切换槽位或格式化。
- 如果黑屏，不要在看不见画面的情况下点击。出现 0 MB 或解密失败时，保留错误提示并退出测试。不要通过清数据来排查。
- 保留小米 OTA 证书和原厂升级引擎，A/B 更新先检验签名。这一版不能让未受信任的第三方 ROM 通过原厂签名检查。

## 本版改动与验证边界

| 项目 | 电脑端确认内容 | 仍需真机确认 |
| --- | --- | --- |
| 外屏 | DSI-2、1080 × 2520、panel1 背光、优先 59–61 Hz，无触控振动 | 启动、展开与折叠、休眠唤醒、持续亮屏 |
| 输入 | fts-sec、3 个匹配的内核模块和 4 份触控资源 | 坐标、延迟与边缘响应 |
| 存储 | 沿用厂商挂载表、硬件密钥服务和现有加密流程 | Android 15 数据解密、内部存储和 MTP |
| 系统服务 | 还原两个 Binder 服务管理器及必要的上下文、库文件，强依赖符号可解析 | 真实服务注册、充电和关机重启 |
| 更新 | 原厂安全属性、证书、更新引擎与出厂镜像逐字节一致，写入前再次检查快照 | 未测试任何 OTA 或第三方安装包 |

[GitHub Actions 构建](https://github.com/shawude/skyward-mix-fold-2-zizhan/actions/runs/52983632528) 已完成，877 个主机测试通过。两次离线组装得到同一 SHA-256。没有在手机上运行这些测试。

## 开发者记录

构建源码为 [faa9c8e](https://github.com/shawude/skyward-mix-fold-2-zizhan/tree/faa9c8e5b885dbdb1d793fe056335a110337bdc9)。[Android 15 分支](https://github.com/shawude/skyward-mix-fold-2-zizhan/tree/android15-os2-zizhan) 还提供签名、校验和组装脚本。原项目与修改后的源代码遵循 [AGPL-3.0-or-later](https://github.com/shawude/skyward-mix-fold-2-zizhan/blob/android15-os2-zizhan/LICENSE)。

目标版本可在[固件索引](https://xmfirmwareupdater.com/hyperos/zizhan/stable/OS2.0.10.0.VLRCNXM/)核对。Recovery、驱动和触控资源来自[小米原厂 OTA](https://cdnorg.d.miui.com/OS2.0.10.0.VLRCNXM/zizhan-ota_full-OS2.0.10.0.VLRCNXM-user-15.0-88cb201465.zip)。提取时检验了签名元数据、所读操作及产物摘要，未下载完整 OTA。目标系统是 Android 15，独立的原厂 Recovery 仍使用 SDK 31 运行库。两个管理器、三份运行库、服务上下文和 VINTF 描述取自同机型 V13.1.6.0.SLRCNXM 的 SDK 31 环境。新版本原有的 74 个系统库未被替换。

GitHub 标准 Linux 运行器编译 ARM64 主程序、静态 system-init 和 Linux 打包器，云端不接收手机备份或签名私钥。校验和离线封装需要 Linux、Python 3、lz4、pyelftools、OpenSSL 及 AOSP avbtool。下载构建产物后，将 skyward-os2-host 和 skyward-os2-runtime 分别解压到同一目录下的 host/ 和 runtime/。

仓库的 `checksums/inputs.sha256` 固定 16 个资源。用 `scripts/prepare_inputs.py --image` 从已校验的本版成品恢复资源，或使用 `--partitions` 指向含 vendor、vendor_dlkm、system/lib64 和 compat/system 的本地资源目录。后者需另行运行 `scripts/fetch_font.sh`。compat/system 取自上述同机型 SDK 31 原厂 Recovery，三份库取自其对应系统。

~~~bash
python3 scripts/prepare_inputs.py --image /path/to/verified/recovery.img
bash scripts/build.sh /path/to/os2/stock-recovery.img /path/to/cloud-input /private/signing.pem /path/to/new-output
python3 scripts/verify_image.py /path/to/new-output/recovery.img /path/to/os2/stock-recovery.img
cd /path/to/new-output
avbtool verify_image --image recovery.img --key avb.pub.pem
~~~

组装脚本只接受这次云编译版本和已核对的二进制摘要。自建版本应独立审查新源码提交和产物，更新对应摘要，并另用自己的 RSA 4096 位签名密钥。使用不同密钥会产生不同镜像摘要。
