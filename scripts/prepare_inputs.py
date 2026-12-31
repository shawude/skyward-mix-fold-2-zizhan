#!/usr/bin/env python3
"""从本地 Skyward 镜像或已核对的 HyperOS 和 SDK 31 兼容资源准备 zizhan 构建资源。"""

import argparse
import hashlib
import re
import struct
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FONT = "resources/fonts/MiSansVF.ttf"

# Only these names may become output files. Neither a manifest nor a ramdisk
# entry supplies a destination path.
GROUPS = (
    ("modules", "vendor/lib/modules", "vendor_dlkm/lib/modules",
     ("fts_touch_spi_pri.ko", "fts_touch_spi_sec.ko", "xiaomi_touch.ko")),
    ("firmware", "system/etc/firmware", "vendor/firmware",
     ("st_fts_l18.ubin", "st_fts_l18_sec.ftb",
      "stm_fts_production_limits_pri.csv", "stm_fts_production_limits_sec.csv")),
    ("lib64", "system/lib64", "system/lib64",
     ("android.hidl.token@1.0.so", "libbinder.so", "libvintf.so")),
)
INPUTS = {
    f"resources/{group}/zizhan/{name}": (f"{image}/{name}", f"{partition}/{name}")
    for group, image, partition, names in GROUPS for name in names
}


COMPAT = (
    "system/bin/servicemanager",
    "system/bin/hwservicemanager",
    "system/etc/selinux/plat_service_contexts",
    "system/etc/selinux/plat_hwservice_contexts",
    "system/etc/vintf/manifest.xml",
    "system/etc/vintf/manifest/android.system.keystore2-service.xml",
)
INPUTS.update({
    "resources/compat/zizhan/" + name: (name, "compat/" + name)
    for name in COMPAT
})


def local(root, relative):
    path = root / relative
    if path.resolve() != path or not path.is_relative_to(root):
        raise ValueError(f"路径越界或经过链接：{path}")
    return path


def manifest(path, allowed):
    hashes = {}
    for line in path.read_text(encoding="ascii").splitlines():
        digest, _, name = line.partition("  ")
        if name not in allowed or name in hashes or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError(f"{path.name} 包含无效或重复的条目：{name!r}")
        hashes[name] = digest
    if len(hashes) != len(allowed):
        raise ValueError(f"{path.name} 缺少条目：{sorted(set(allowed) - hashes.keys())}")
    return hashes


def from_partitions(root, relative):
    path = local(root, relative)
    if relative.startswith("system/") and not path.exists():
        path = local(root, "system/" + relative)
    if not path.is_file() or path.stat().st_size > 8 * 1024**2:
        raise ValueError(f"分区文件缺失或大小异常：{path}")
    return path.read_bytes()


def prepare(root, *, image=None, partitions=None):
    root = root.resolve()
    hashes = manifest(local(root, "checksums/inputs.sha256"), INPUTS)
    if image is not None:
        import verify_image
        import lz4.block

        hashes.update(manifest(local(root, "checksums/font.sha256"), {FONT}))
        try:
            entries = verify_image.image_info(image, False)[3]
        except (struct.error, lz4.block.LZ4BlockError) as exc:
            raise ValueError(f"镜像解包失败：{exc}") from exc
        data = {dest: verify_image.file(entries, src) for dest, (src, _) in INPUTS.items()}
        data[FONT] = verify_image.file(entries, "skyward/MiSansVF.ttf")
    else:
        source = partitions.resolve(strict=True)
        data = {dest: from_partitions(source, src) for dest, (_, src) in INPUTS.items()}

    # Validate the whole set, including existing files, before the first write.
    pending = {}
    for name, blob in data.items():
        if hashlib.sha256(blob).hexdigest() != hashes[name]:
            raise ValueError(f"输入摘要不匹配：{name}")
        path = local(root, name)
        if not path.exists():
            pending[path] = blob
        elif not path.is_file() or path.stat().st_size != len(blob) or path.read_bytes() != blob:
            raise ValueError(f"已有文件与预期不同，未覆盖：{path}")

    for path, blob in pending.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(blob)
    return len(data), len(pending)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--image", type=Path, help="已下载的 Skyward .img，包含 MiSans 字体")
    source.add_argument("--partitions", type=Path, help="含 system、vendor、vendor_dlkm 和 compat 的目录，不含字体")
    args = parser.parse_args()
    try:
        total, added = prepare(ROOT, image=args.image, partitions=args.partitions)
    except (OSError, ValueError, RuntimeError) as exc:
        sys.exit(f"准备失败：{exc}")
    print(f"已校验 {total} 个文件，新建 {added} 个，保留 {total - added} 个相同文件。")


if __name__ == "__main__":
    main()
