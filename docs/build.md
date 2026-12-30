# 从源码构建外屏版

本流程在 Linux x86_64 或 WSL 2 中构建 `zizhan` 外屏版，不连接手机。脚本只生成和校验镜像，不写入设备分区。

## 1. 准备环境

| 工具 | 本版使用的版本 |
| --- | --- |
| Rust | 1.100.0，目标为 `aarch64-linux-android` |
| Android NDK | r29（29.0.14206865），目标 API 30 |
| Python | 推荐 3.11 或更新版本 |
| 其他 | Git、C/C++ 编译工具、LZ4 命令行、curl、sha256sum |

以下以 Ubuntu 为例。请先安装 [rustup](https://rustup.rs/) 和 [Android NDK r29](https://github.com/android/ndk/releases/tag/r29)，并将 `ANDROID_NDK_HOME` 设为包含 `source.properties` 的 NDK 实际目录。使用 WSL 时建议将源码放在 Linux 文件系统中。

```bash
sudo apt-get update
sudo apt-get install -y git build-essential pkg-config curl lz4 python3 python3-venv
git clone https://github.com/shawude/skyward-mix-fold-2-zizhan.git
cd skyward-mix-fold-2-zizhan
rustup toolchain install 1.100.0 --profile minimal --target aarch64-linux-android
export ANDROID_NDK_HOME="$HOME/Android/Sdk/ndk/29.0.14206865"
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r scripts/requirements.txt
```

## 2. 准备原厂底包

从同版本线刷包 `zizhan_images_V13.1.6.0.SLRCNXM_20220804.0000.00_12.0_cn_61bb16117b.tgz` 中提取 `images/recovery.img`，或使用刷写前备份的相同原厂镜像。原厂镜像应为 100 MiB，SHA-256 见[校验记录](validation.md#镜像校验)。示例将其保存在仓库外的 `../stock/recovery.img`。

构建始终需要原厂 Recovery。已刷入 Skyward 的分区不能再作为原厂底包。

## 3. 准备设备资源

任选一种方式。脚本只读本地输入，先校验全部资源，再写入缺少的文件。若已存在的文件内容不同，脚本会退出并保留原件。

### 方式 A · 从本项目发布的镜像提取

在 [Releases](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases/tag/v0.6.1-zizhan.1) 下载镜像并放入 `../downloads/`。以下步骤会提取十份设备文件和 MiSans 字体。

```bash
(cd ../downloads && sha256sum -c ../skyward-mix-fold-2-zizhan/checksums/SHA256SUMS)
python3 scripts/prepare_inputs.py --image ../downloads/Skyward-0.6.1-zizhan-V13.1.6.0-outer.img
```

### 方式 B · 使用同版本系统分区

将原厂 `system_a`、`vendor_a`、`vendor_dlkm_a` 分区解包到本地目录。示例根目录为 `../partitions/`，包含以下路径。系统库也支持 `system/system/lib64/` 的布局。

| 相对目录 | 所需文件 |
| --- | --- |
| `system/lib64/` | `libbinder.so`、`libvintf.so`、`android.hidl.token@1.0.so` |
| `vendor/firmware/` | `st_fts_l18.ubin`、`st_fts_l18_sec.ftb`、`stm_fts_production_limits_pri.csv`、`stm_fts_production_limits_sec.csv` |
| `vendor_dlkm/lib/modules/` | `xiaomi_touch.ko`、`fts_touch_spi_pri.ko`、`fts_touch_spi_sec.ko` |

```bash
python3 scripts/prepare_inputs.py --partitions ../partitions
bash scripts/fetch_font.sh
```

字体脚本从固定的上游提交获取 MiSans。已有同版字体时直接校验。设备文件和字体分别按 [inputs.sha256](../checksums/inputs.sha256) 与 [font.sha256](../checksums/font.sha256) 检查。

## 4. 构建与校验

```bash
bash scripts/build.sh ../stock/recovery.img
```

脚本按 `Cargo.lock` 构建 ARM64 Recovery、静态 `system-init` 和主机打包工具，再核对原厂镜像、AVB 摘要、镜像头、ramdisk、驱动、外屏配置及 ELF 依赖。校验通过后才会生成最终文件。默认输出为 `out/Skyward-0.6.1-zizhan-V13.1.6.0-outer.img`，第二个参数可指定新路径。输出文件已存在时脚本会停止。

仅复核成品可执行以下命令。

```bash
python3 scripts/verify_image.py out/Skyward-0.6.1-zizhan-V13.1.6.0-outer.img ../stock/recovery.img
(cd out && sha256sum -c ../checksums/SHA256SUMS)
```

本次在新的源码目录重建后，镜像与真机验证版逐字节一致。不同编译器、压缩工具或构建选项仍可能影响结果。摘要不同时请先核查环境和输入来源。

## 5. 只跑主机测试

只跑测试时无需原厂镜像、设备文件或手机。Rust 界面测试需要 MiSans，脚本测试使用合成的临时文件。

```bash
bash scripts/fetch_font.sh
python3 -m unittest discover -s scripts/tests -v
bash scripts/test.sh
```

## 发布维护

常规发布只需上传已校验的镜像和 `SHA256SUMS`。网络不稳定时，仓库所有者可以把同一镜像的 gzip 文件按顺序切分到发布草稿，文件名为 `<镜像名>.gz.part-000`、`<镜像名>.gz.part-001` 等，再手动运行 [Assemble draft image](../.github/workflows/assemble.yml)。工作流逐段校验，并核对重组后 100 MiB 镜像与仓库记录的 SHA-256。它仅向草稿添加 `.verified` 候选文件。维护者复核后移除分段，恢复正式文件名，再发布。

[返回首页](../README.md) · [使用与回退](usage.md) · [验证记录](validation.md)
