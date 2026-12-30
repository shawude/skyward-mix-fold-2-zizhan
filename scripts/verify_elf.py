"""Inspect the in-memory AArch64 runtime without executing Android code."""

from io import BytesIO

from elftools.elf.elffile import ELFFile


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _elf(entries, name):
    _require(name in entries, f"缺少 {name}")
    obj = ELFFile(BytesIO(entries[name].data))
    _require(obj.header.e_machine == "EM_AARCH64" and obj.elfclass == 64, f"ELF 架构不符 {name}")
    return obj


def _needed(obj):
    section = obj.get_section_by_name(".dynamic")
    return [tag.needed for tag in section.iter_tags("DT_NEEDED")] if section else []


def _interpreter(obj):
    return next((s.get_interp_name() for s in obj.iter_segments()
                 if s.header.p_type == "PT_INTERP"), None)


def _symbols(obj, exports):
    """Keep symbol versions. An unversioned import can use a default export."""
    labels = {}
    versions = obj.get_section_by_name(".gnu.version")
    section = obj.get_section_by_name(".gnu.version_d" if exports else ".gnu.version_r")
    if section is not None:
        for item, aux in section.iter_versions():
            if exports:
                labels[item.entry.vd_ndx] = next(aux).name
            else:
                for label in aux:
                    labels[label.entry.vna_other] = label.name
    dynsym = obj.get_section_by_name(".dynsym")
    _require(dynsym is not None, "缺少动态符号表")
    for i, symbol in enumerate(dynsym.iter_symbols()):
        entry = symbol.entry
        if (entry.st_shndx != "SHN_UNDEF") != exports:
            continue
        if not symbol.name or entry.st_info.bind == "STB_LOCAL":
            continue
        if exports and entry.st_other.visibility not in ("STV_DEFAULT", "STV_PROTECTED"):
            continue
        if not exports and entry.st_info.bind == "STB_WEAK":
            continue
        index = versions.get_symbol(i).entry.ndx if versions is not None else None
        version = labels.get(index & 0x7fff) if isinstance(index, int) else None
        yield symbol.name, version
        if exports and version and not (index & 0x8000):
            yield symbol.name, None


def verify_runtime(entries):
    binary = _elf(entries, "system/bin/recovery")
    _require(binary.header.e_type == "ET_DYN", "recovery 必须为 PIE")
    loader = _interpreter(binary)
    _require(loader == "/system/bin/linker64" and loader[1:] in entries, "缺少预期的 ELF 解释器")
    init = _elf(entries, "skyward/system-init")
    _require(not _interpreter(init) and not _needed(init), "system-init 需要静态链接")
    names, visited, exports = _needed(binary), set(), set()
    while names:
        name = names.pop()
        if name in visited:
            continue
        visited.add(name)
        lib = _elf(entries, "system/lib64/" + name)
        exports.update(_symbols(lib, True))
        names.extend(_needed(lib))
    refs = set(_symbols(binary, False))
    missing = refs - exports
    _require(not missing, f"无法解析的 ELF 符号 {missing}")
    print(f"  ARM64 PIE，{len(refs)} 个强导入符号均有定义，system-init 已静态链接")
