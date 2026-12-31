> **Android 12 archive.** These notes only apply to MIUI 13. For this branch, see [Android 15](android15.md).

# 从源码构建与校验指南

[首页（English）](../README.md) · [首页（简体中文）](../README.zh-CN.md) · [安装与回退](usage.md) · [真机验证](validation.md) · [适配说明](port.md)

本指南说明如何在 Linux `x86_64` 或 WSL 2 环境中从源码离线构建并校验 `zizhan` 外屏版 Recovery 镜像。整个流程**不连接手机**，脚本仅在本地生成和校验镜像，不会执行任何 USB、ADB 或 Fastboot 分区写入操作。

## 目录

- [1. 环境要求与初始化](#1-环境要求与初始化)
- [2. 准备原厂 Recovery 底包](#2-准备原厂-recovery-底包)
- [3. 准备设备二进制资源与字体](#3-准备设备二进制资源与字体)
- [4. 构建与镜像校验](#4-构建与镜像校验)
- [5. 仅运行主机测试](#5-仅运行主机测试)
- [6. 发布维护：草稿镜像分段重组](#6-发布维护草稿镜像分段重组)

---

## 1. 环境要求与初始化

### 1.1 工具链版本要求

| 组件 | 要求版本 / 目标 | 说明 |
| --- | --- | --- |
| 操作系统 | Linux `x86_64` 或 WSL 2 | 推荐 Ubuntu 24.04；WSL 下请将仓库放在 Linux 文件系统中 |
| Rust | `1.100.0`（目标 `aarch64-linux-android`） | 通过 `rustup` 安装，严格按 `Cargo.lock` 锁定依赖 |
| Android NDK | `r29`（`29.0.14206865`），目标 API 30 | `ANDROID_NDK_HOME` 须指向包含 `source.properties` 的目录 |
| Python | 3.11 或更新版本 | 配合 `scripts/requirements.txt`（`lz4`、`pyelftools`） |
| 系统基础工具 | `git`、`build-essential`、`pkg-config`、`curl`、`lz4`、`sha256sum` | 用于编译、校验与压缩解包 |

### 1.2 初始化步骤（以 Ubuntu 为例）

请先安装 [rustup](https://rustup.rs/) 与 [Android NDK r29](https://github.com/android/ndk/releases/tag/r29)，再执行以下命令准备构建环境：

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

---

## 2. 准备原厂 Recovery 底包

从同版本国行线刷包 `zizhan_images_V13.1.6.0.SLRCNXM_20220804.0000.00_12.0_cn_61bb16117b.tgz` 中提取 `images/recovery.img`，或使用刷写前备份的相同原厂镜像。

- 预期大小：`100 MiB`（`104857600` 字节）
- 预期 SHA-256：`0fe7dcebcef1c0ec11bb6efccaed192fb0f67acede21ddbc32c989741149e1da`（详见[校验记录](validation.md#3-成品镜像与结构校验)）
- 建议存放于仓库目录之外（后文示例使用 `../stock/recovery.img`）。

> [!IMPORTANT]
> 构建始终需要**原厂未修改的 Recovery 镜像**作为底包。已刷入 Skyward 的分区不能再作为原厂底包使用。

---

## 3. 准备设备二进制资源与字体

以下两种方式任选其一。准备脚本仅读取本地输入，会先校验全部资源摘要，再写入缺失文件；若目标位置已存在内容不一致的文件，脚本会直接退出并保留原件。

### 方式 A：从本项目已发布的镜像提取

从 [Releases](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases/tag/v0.6.1-zizhan.1) 下载镜像及 `SHA256SUMS` 并放入 `../downloads/`，执行以下命令可一次性提取 10 份设备文件与 MiSans 字体：

```bash
(cd ../downloads && sha256sum -c ../skyward-mix-fold-2-zizhan/checksums/SHA256SUMS)
python3 scripts/prepare_inputs.py --image ../downloads/Skyward-0.6.1-zizhan-V13.1.6.0-outer.img
```

### 方式 B：从同版本原厂系统分区提取

将同版本原厂 `system_a`、`vendor_a`、`vendor_dlkm_a` 分区解包到本地目录（示例根目录为 `../partitions/`，同时兼容 `system/system/lib64/` 目录布局）：

| 相对目录 | 所需文件 |
| --- | --- |
| `system/lib64/` | `libbinder.so`、`libvintf.so`、`android.hidl.token@1.0.so` |
| `vendor/firmware/` | `st_fts_l18.ubin`、`st_fts_l18_sec.ftb`、`stm_fts_production_limits_pri.csv`、`stm_fts_production_limits_sec.csv` |
| `vendor_dlkm/lib/modules/` | `xiaomi_touch.ko`、`fts_touch_spi_pri.ko`、`fts_touch_spi_sec.ko` |

执行资源提取与字体获取脚本：

```bash
python3 scripts/prepare_inputs.py --partitions ../partitions
bash scripts/fetch_font.sh
```

`scripts/fetch_font.sh` 会从固定的上游提交获取 `MiSansVF.ttf`（若本地已有同版本文件则直接校验）。所有设备文件与字体分别按 [checksums/inputs.sha256](../checksums/inputs.sha256) 与 [checksums/font.sha256](../checksums/font.sha256) 进行严格校验。

---

## 4. 构建与镜像校验

### 4.1 一键构建

```bash
bash scripts/build.sh ../stock/recovery.img
```

**命令用法**：`scripts/build.sh ORIGINAL_RECOVERY.img [OUTPUT.img]`

- 默认输出路径为 `out/Skyward-0.6.1-zizhan-V13.1.6.0-outer.img`，可通过第二个参数指定新路径。
- 为防止误覆盖，若目标输出文件已存在，脚本会直接退出。

**内部执行流水线**：

1. 检查原厂底包合法性、`resources/firmware/zizhan/` 目录完整性以及 `inputs.sha256` / `font.sha256` 校验和。
2. 核验 `ANDROID_NDK_HOME` 为 NDK r29 且 `rustc` 为 `1.100.0`。
3. 按 `Cargo.lock` 依次编译：
   - ARM64 Recovery 主程序（`skyward`）
   - 静态链接辅助程序（`skyward-system-init`，`+crt-static`）
   - 主机打包工具（`skyward-pack`）
4. 调用 `skyward-pack` 打包生成临时镜像，并通过 `scripts/verify_image.py` 校验镜像头、AVB 摘要、ramdisk、触控驱动与固件、外屏配置及 ELF 依赖。
5. 全部校验通过后原子落地为最终文件并输出 SHA-256 摘要。

### 4.2 单独复核成品镜像

```bash
python3 scripts/verify_image.py out/Skyward-0.6.1-zizhan-V13.1.6.0-outer.img ../stock/recovery.img
(cd out && sha256sum -c ../checksums/SHA256SUMS)
```

> [!NOTE]
> **关于可复现性**：在全新克隆的源码目录中按上述环境重建，所得镜像与真机验证版逐字节一致。但不同的编译器小版本、压缩工具或环境变量仍可能导致输出字节变化；若摘要不同，请优先核查工具链版本与输入文件来源。

---

## 5. 仅运行主机测试

仅运行主机测试时，无需准备原厂底包、设备二进制资源或连接手机。Rust UI 测试依赖 MiSans 字体，Python 脚本测试使用合成的临时夹具：

```bash
bash scripts/fetch_font.sh
python3 -m unittest discover -s scripts/tests -v
bash scripts/test.sh
```

---

## 6. 发布维护：草稿镜像分段重组

常规发布直接上传已校验的成品镜像与 `SHA256SUMS` 即可。

当网络环境不稳定导致大文件上传容易中断时，仓库所有者可采用草稿分段重组流程：

1. 将同一份成品镜像经 `gzip` 压缩后按顺序切分，命名为 `<镜像名>.gz.part-000`、`<镜像名>.gz.part-001` 等，上传至现有的 GitHub Draft Release。
2. 在 Actions 中手动触发 [Assemble draft image](../.github/workflows/assemble.yml)，填入该草稿的 numeric `draft_id`。
3. 工作流会自动逐段下载并校验 GitHub Asset 摘要，解压重组为精确 `100 MiB`（`104857600` 字节）的镜像，并与仓库 `checksums/SHA256SUMS` 中的记录比对。
4. 校验通过后，工作流仅会向该草稿追加 `<镜像名>.verified` 候选文件，不会自动发布。
5. 维护者人工复核后删除所有 `.gz.part-*` 分段，将 `.verified` 恢复为正式文件名并正式发布。

---

[返回首页](../README.zh-CN.md) · [安装与回退](usage.md) · [真机验证](validation.md)
