#!/usr/bin/env python3
"""只读校验 MIX Fold 2 (zizhan) HYPEROS OS2.0.10.0.VLRCNXM 的 Skyward Recovery。

运行 python3 scripts/verify_image.py Skyward.img stock.img
环境为 Python 3.9+、lz4 和 pyelftools。Python 3.9/3.10 还需 tomli。
只读取指定的两个文件，不提取到磁盘，不执行镜像内程序，不连接手机。
"""
import argparse
import hashlib
import re
import stat
import struct
import sys
from pathlib import Path
from typing import NamedTuple

if __name__ == "__main__" and sys.platform == "win32":
    for console in (sys.stdout, sys.stderr):
        if hasattr(console, "reconfigure") and not console.isatty():
            console.reconfigure(encoding="utf-8")

try:
    import lz4.block
except ImportError:
    sys.exit("缺少依赖，请运行 python -m pip install lz4")
try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        sys.exit("缺少依赖，请运行 python -m pip install tomli")


HYPEROS = "OS2.0.10.0.VLRCNXM"
STOCK = "1148eef77950168a8aae6ff7e7c9ba53b8703527bb557d156da1ce2096760752"
FIRMWARE = {
    "st_fts_l18.ubin": "8dab076cd3083a5e5591183ef07b488b5531e1444022cce89e2e8a60a08aab2e",
    "st_fts_l18_sec.ftb": "13bf3f637c30b9193850f72887db0818b90dddef06cb4b40f77daa2b0e1c5b2d",
    "stm_fts_production_limits_pri.csv": "a813e87ccb86c263daa8e371f7e8756060a68a25bb261a16fa7256a2e2521778",
    "stm_fts_production_limits_sec.csv": "870a609f9afc992ecddc737348922d5b526562a2be91c7b407c06c4cbc80e48a",
}
# 按 init 的加载顺序列出 vendor_dlkm 中的原厂文件。
DRIVERS = {
    "xiaomi_touch": "5d5c0cb47bdd0d4711a2c53faf7741f3397d4e3387f6fc6ca8212667c8db2384",
    "fts_touch_spi_pri": "a4669092bff667dee6af4fb189fe0ada64015222b0f805ec2cfc4a4507f7dfca",
    "fts_touch_spi_sec": "ecd0a9b79a0b70c5df87031f6023df128b2695678dcdbfa625c0e9c4b7e96200",
}
PAGE = 4096
SIZE = 100 * 1024 * 1024
RECOVERY = "system/bin/recovery"
QCOM = "init.recovery.qcom.rc"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def align(n, unit=PAGE):
    return (n + unit - 1) // unit * unit


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_avb(image, body_size, stock):
    """按 AVB 大端字段读取 footer、vbmeta 及 recovery 的哈希描述符。"""
    magic, major, minor, original, offset, size, reserved = struct.unpack(
        ">4sIIQQQ28s", image[-64:]
    )
    check((magic, major, minor) == (b"AVBf", 1, 0) and not any(reserved), "AVB footer 无效")
    check(original == body_size and offset == align(original), "AVB 原始长度或偏移不匹配")
    check(256 <= size <= 65536 and offset + align(size) <= SIZE - PAGE, "vbmeta 越界")
    check(image.count(b"\0", offset + size, SIZE - 64) == SIZE - 64 - offset - size,
          "vbmeta 与 footer 之间有额外数据")
    vb = image[offset:offset + size]
    check(vb[:4] == b"AVB0", "vbmeta 标识错误")
    auth, aux, signature = struct.unpack_from(">QQI", vb, 12)
    check(auth + aux + 256 == size and auth % 64 == aux % 64 == 0, "vbmeta 分块无效")
    check((signature == 1 and auth > 0) if stock else (signature == 2 and auth > 0),
          "AVB 算法与预期不符")
    first, length, rollback, flags, location = struct.unpack_from(">QQQII", vb, 96)
    check(flags == 0 and location == 0, "AVB flags 或 rollback index location 不符")
    check(first + length <= aux and length % 8 == 0, "AVB 描述符范围无效")
    pos = 256 + auth + first
    end = pos + length
    found = 0
    while pos < end:
        check(end - pos >= 16, "AVB 描述符头截断")
        tag, n = struct.unpack_from(">QQ", vb, pos)
        pos += 16
        check(n % 8 == 0 and pos + n <= end, "AVB 描述符越界")
        data = vb[pos:pos + n]
        pos += n
        if tag == 0 and stock:
            continue  # 原厂属性已由整镜像 SHA-256 绑定。
        check(tag == 2 and n >= 116, "AVB 出现非预期的描述符")
        covered, alg, name_len, salt_len, hash_len, options = struct.unpack_from(">Q32s4I", data)
        check(covered == original and alg.rstrip(b"\0") == b"sha256", "AVB 哈希覆盖范围或算法错误")
        check((name_len, salt_len, hash_len, options) == (8, 32, 32, 0)
              and n == align(116 + name_len + salt_len + hash_len, 8), "AVB 哈希描述符长度或选项错误")
        check(data[116:124] == b"recovery", "AVB 分区名不是 recovery")
        salt, expected = data[124:156], data[156:188]
        content = memoryview(image)[:covered]
        if not stock:
            check(salt == hashlib.sha256(content).digest(), "Skyward 的 AVB 盐值与镜像不匹配")
        digest = hashlib.sha256(salt)
        digest.update(content)
        check(digest.digest() == expected, "AVB recovery 摘要不符")
        found += 1
    check(found == 1, "AVB recovery 哈希描述符缺失或重复")
    return rollback


def expand(data):
    """解析 Android 内核所用的 legacy LZ4，限制解压后占用。"""
    check(data[:4] == b"\x02\x21\x4c\x18", "ramdisk 不是 legacy LZ4")
    result = bytearray()
    pos = 4
    while pos < len(data):
        check(pos + 4 <= len(data), "LZ4 块头截断")
        n, = struct.unpack_from("<I", data, pos)
        pos += 4
        if not n and pos == len(data):
            break
        check(0 < n <= 9 * 1024**2 and pos + n <= len(data), "LZ4 数据块越界")
        block = lz4.block.decompress(data[pos:pos + n], uncompressed_size=8 * 1024**2)
        check(len(result) + len(block) <= 256 * 1024**2, "ramdisk 超过 256 MiB 限制")
        result.extend(block)
        pos += n
    return result


class Entry(NamedTuple):
    mode: int
    data: bytes


def parse_cpio(raw):
    result = {}
    pos = 0
    while pos + 110 <= len(raw):
        header = raw[pos:pos + 110]
        check(header[:6] == b"070701" and re.fullmatch(rb"[0-9a-fA-F]{104}", header[6:]),
              "newc 文件头无效")
        mode, size, n = (int(header[k:k + 8], 16) for k in (14, 54, 94))
        pos += 110
        check(1 < n <= 4096 and pos + n <= len(raw) and raw[pos + n - 1] == 0, "newc 名称无效")
        name = raw[pos:pos + n - 1].decode("utf-8")
        pos = align(pos + n, 4)
        check(pos + size <= len(raw), f"newc 文件截断 {name}")
        if name == "TRAILER!!!":
            check(size == 0 and not any(raw[pos:]), "newc 结束标记后有额外数据")
            return result
        check("\0" not in name and not {"", ".", ".."}.intersection(name.split("/")),
              f"newc 非规范路径 {name!r}")
        check(name not in result and len(result) < 16384, f"newc 重名或条目过多 {name}")
        result[name] = Entry(mode, bytes(memoryview(raw)[pos:pos + size]))
        pos = align(pos + size, 4)
    raise ValueError("newc 缺少结束标记")


def file(entries, name, executable=False):
    entry = entries.get(name)
    check(entry and stat.S_ISREG(entry.mode) and entry.data, f"文件缺失、为空或类型错误 {name}")
    check(not executable or entry.mode & 0o111, f"缺少执行权限 {name}")
    return entry.data


def elf(entries, name):
    data = file(entries, name, True)
    check(len(data) >= 64 and data[:7] == b"\x7fELF\x02\x01\x01", f"非 ELF64 小端程序 {name}")
    kind, machine, version, entry, phoff = struct.unpack_from("<HHIQQ", data, 16)
    ehsize, phsize, number = struct.unpack_from("<HHH", data, 52)
    check(kind in (2, 3) and machine == 183 and version == 1, f"非 AArch64 程序 {name}")
    check(ehsize == 64 and phsize == 56 and 0 < number < 1024
          and phoff + number * phsize <= len(data), f"ELF 段表无效 {name}")
    executable = False
    for i in range(number):
        typ, flags, offset, addr, _, length, mem, _ = struct.unpack_from("<II6Q", data, phoff + i * phsize)
        check(offset + length <= len(data), f"ELF 段越界 {name}")
        if typ == 1 and flags & 1 and addr <= entry < addr + min(length, mem):
            executable = True
        if typ == 3:
            check(data[offset:offset + length] == b"/system/bin/linker64\0", f"ELF 解释器路径不符 {name}")
            file(entries, "system/bin/linker64", True)
    check(executable, f"ELF 入口不在可执行段内 {name}")
    return sha(data)


def image_info(path, stock):
    check(path.is_file() and path.stat().st_size == SIZE, f"{path} 应为 100 MiB 普通文件")
    with path.open("rb") as stream:
        image = stream.read(SIZE + 1)
    check(len(image) == SIZE, "读取时镜像大小发生变化")
    total = sha(image)
    if stock:
        check(total == STOCK, f"原厂 recovery 与 {HYPEROS} 的参考 SHA-256 不符")
    kernel, length, _, header = struct.unpack_from("<4I", image, 8)
    version, = struct.unpack_from("<I", image, 40)
    sigsize, = struct.unpack_from("<I", image, 1580)
    check(image[:8] == b"ANDROID!" and version == 4 and header == 1584, "Android v4 镜像头无效")
    check(kernel == 0 and 0 < length < SIZE - PAGE, "必须是无内核的独立 recovery")
    check(sigsize == 0, "v4 boot signature 长度不符")
    body = PAGE + align(length) + align(sigsize)
    check(body < SIZE and not any(image[PAGE + length:PAGE + align(length)]), "ramdisk 边界或补齐错误")
    rollback = verify_avb(image, body, stock)
    entries = parse_cpio(expand(image[PAGE:PAGE + length]))
    for name in ("system/bin/init", "system/bin/adbd", "system/bin/fastbootd"):
        file(entries, name, True)
    for name in (QCOM, "system/etc/recovery.fstab", "prop.default", "system/etc/init/hw/init.rc"):
        file(entries, name)
    binary = elf(entries, RECOVERY)
    print(f"{path.name}  SHA-256 {total}")
    print(f"  v4  100 MiB  kernel=0  AVB SHA-256  rollback={rollback}  CPIO {len(entries)} 项")
    stable_header = image[:12] + image[16:1580] + image[1584:PAGE]
    return stable_header, rollback, binary, entries


def verify_touch(entries):
    paths = [f"/vendor/lib/modules/{name}.ko" for name in DRIVERS]
    for path, expected_sha in zip(paths, DRIVERS.values()):
        check(sha(file(entries, path[1:])) == expected_sha, f"触控模块不符 {path}")
    for name, expected_sha in FIRMWARE.items():
        check(sha(file(entries, "system/etc/firmware/" + name)) == expected_sha, f"触控固件不符 {name}")
    action, loaded, brightness = [], [], []
    for line in file(entries, QCOM).decode("utf-8").splitlines():
        words = line.partition("#")[0].split()
        if not words:
            continue
        if words[0] in ("on", "service", "import"):
            action = words
        elif words[0] == "insmod" and len(words) > 1 and words[1] in paths:
            check(action == ["on", "early-boot"], f"模块加载阶段错误 {words[1]}")
            loaded.append(words[1])
        elif words[0] == "write" and len(words) > 1 and words[1].startswith("/sys/class/backlight/"):
            brightness.append((action, words[1:]))
    check(loaded == paths, f"{QCOM} 缺少触控模块或加载顺序错误")
    check(brightness == [(["on", "init"], ["/sys/class/backlight/panel1-backlight/brightness", "200"])],
          f"{QCOM} 的外屏背光设置不符")


def verify_build(entries):
    for name in ("skyward/MiSansVF.ttf", "skyward/KirkMono-Regular.ttf", "skyward/KirkMono-OFL.txt",
                 "system/etc/init/skyward-mtp.rc", "system/etc/task_profiles.json"):
        file(entries, name)
    elf(entries, "skyward/system-init")
    for command in ("7za", "avbctl", "resetprop", "unzip", "zstd"):
        link = entries.get("system/bin/" + command)
        check(link and stat.S_ISLNK(link.mode) and link.data == b"recovery", f"命令链接不符 {command}")
    cfg = tomllib.loads(file(entries, "skyward/device.toml").decode("utf-8"))
    expected = {
        "device": {"codename": "zizhan", "ab": True, "os_version_prop": "ro.build.version.incremental"},
        "display": {"width": 1080, "height": 2520, "density": 440,
                    "connector": "DSI-2", "backlight": "panel1-backlight"},
        "touch": {"name": "fts-sec"},
        "stock": {"version": HYPEROS, "recovery": STOCK},
    }
    for section, pairs in expected.items():
        for key, value in pairs.items():
            check(cfg.get(section, {}).get(key) == value, f"设备配置不符 [{section}] {key}")
    modules = cfg.get("modules", {})
    for key, required in (("sources", {"vendor_boot", "vendor_dlkm"}), ("load", set(DRIVERS))):
        values = modules.get(key, [])
        check(isinstance(values, list) and required.issubset(values), f"设备配置缺失 [modules] {key}")
    raw = {"path": "/sys/class/touch/touch_dev/enable_touch_raw", "value": "0"}
    check(raw in cfg["touch"].get("writes", []), "外屏触控配置缺少 enable_touch_raw=0")
    verify_touch(entries)
    check("haptics" not in cfg, "外屏版未启用触摸振动")
    check(b"service recovery /system/bin/recovery" in file(entries, "system/etc/init/hw/init.rc"), "启动入口不符")
    check(b"ro.product.system.device=zizhan" in file(entries, "prop.default"), "原厂属性中的机型不符")
    from verify_elf import verify_runtime
    from prepare_inputs import INPUTS, FONT, ROOT, manifest
    verify_runtime(entries)
    expected_hashes = manifest(ROOT / "checksums/inputs.sha256", INPUTS)
    for dest, (src, _) in INPUTS.items():
        check(sha(file(entries, src)) == expected_hashes[dest], f"设备文件不符 {src}")
    font_hash = manifest(ROOT / "checksums/font.sha256", {FONT})[FONT]
    check(sha(file(entries, "skyward/MiSansVF.ttf")) == font_hash, "字体摘要不符")
    print(f"  zizhan  {HYPEROS}  DSI-2  panel1-backlight  fts-sec  4 份触控固件与 3 个原厂模块均一致")


def verify(candidate, stock):
    header, rollback, binary, original = image_info(stock, True)
    reference_fstab = file(original, "system/etc/recovery.fstab")
    preserved = {name: file(original, name) for name in (
        "prop.default", "system/etc/security/otacerts.zip", "system/bin/update_engine_sideload",
        "system/etc/init/hw/init.rc", "system/bin/init"
    )}
    del original
    built_header, built_index, built_binary, entries = image_info(candidate, False)
    check(header == built_header, "原厂固定镜像头字段发生变化")
    check(rollback == built_index, "rollback index 与原厂不同")
    check(binary != built_binary, "recovery 仍为原厂程序")
    check(reference_fstab == file(entries, "system/etc/recovery.fstab"), "原厂 recovery.fstab 发生变化")
    for path, expected in preserved.items():
        check(file(entries, path) == expected, f"原厂保护或启动文件发生变化 {path}")
    check(sha(preserved["system/etc/security/otacerts.zip"]) ==
          "1e706ea135c3428d20753a0c2a24916b7a3bb14eefdfb63d804b690a3703c32e", "OTA 证书异常")
    for svc in ("servicemanager", "hwservicemanager"):
        elf(entries, "system/bin/" + svc)
        check(("service " + svc + " /system/bin/" + svc).encode() in
              file(entries, "system/etc/init/" + svc + ".rc"), "服务声明错误 " + svc)
    verify_build(entries)
    print("静态校验通过。另请用 avbtool 和随附公钥验证签名。此检查不执行真机测试。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skyward", type=Path, help="Skyward 成品镜像")
    parser.add_argument("stock", type=Path, help="对应版本原厂 recovery 镜像")
    args = parser.parse_args()
    try:
        verify(args.skyward, args.stock)
    except (OSError, ValueError, TypeError, AttributeError, struct.error, lz4.block.LZ4BlockError) as exc:
        sys.exit(f"校验失败，{exc}")
