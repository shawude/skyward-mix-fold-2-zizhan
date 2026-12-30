# Skyward Recovery for Xiaomi MIX Fold 2 (`zizhan`, Cover Display Edition)

[![Host tests](https://github.com/shawude/skyward-mix-fold-2-zizhan/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/shawude/skyward-mix-fold-2-zizhan/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/shawude/skyward-mix-fold-2-zizhan?include_prereleases&label=release)](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases)
[![License](https://img.shields.io/badge/license-AGPL--3.0--or--later-blue.svg)](LICENSE)

**English** | [简体中文](README.zh-CN.md)

Unofficial [Skyward 0.6.1](https://github.com/kirklin/skyward) recovery port tailored for the **Xiaomi MIX Fold 2 (`zizhan`)** running China MIUI 13 (`V13.1.6.0.SLRCNXM`, Android 12). It locks output and touch input to the cover display so you can operate Recovery, decrypt/mount internal storage, and reboot back to MIUI while the device stays folded—even on units with a damaged inner screen.

[Download Release](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases/tag/v0.6.1-zizhan.1) · [Usage & Rollback (中文)](docs/usage.md) · [Build from Source (中文)](docs/build.md) · [Validation Report (中文)](docs/validation.md) · [Porting Notes (中文)](docs/port.md) · [Changelog (中文)](CHANGELOG.md)

> [!IMPORTANT]
> - Validated **only** on China-region Xiaomi MIX Fold 2 (`22061218C` / `zizhan`) running MIUI `V13.1.6.0.SLRCNXM` (Android 12, active slot `A`).
> - Always verify your device codename, firmware version, and active slot, and back up your stock `recovery` partition before flashing.
> - This image contains **no kernel** and **cannot** be live-booted with `fastboot boot`. Never flash it to `boot`, `vendor_boot`, or `vbmeta`.

## Compatibility & Feature Status

| Item | Specification / Status |
| --- | --- |
| **Device** | Xiaomi MIX Fold 2 (`22061218C`, codename `zizhan`) |
| **Target Firmware** | MIUI `V13.1.6.0.SLRCNXM` (China) · Android 12 (API 31) |
| **Display** | Cover display only · `1080 × 2520` · `60 Hz` · `440 dpi` (`DSI-2` / `panel1-backlight`) |
| **Partition & Image** | Dedicated A/B `recovery` · `100 MiB` (`104857600` bytes) · Android Boot Image Header v4 |
| **Verified** | ✅ Slot A boot, cover touch input, screen-off wake, `/data` & `/sdcard` mount, reboot to MIUI |
| **Untested** | ⚠️ Other firmware versions, other lock-screen types, slot B boot, OTA, custom ROM flashing, MTP/WLAN/backup/dual-boot |
| **Unsupported** | ❌ Inner/cover display switching, touch haptics (disabled to avoid UI restarts on stock vibrator driver) |

## Quick Start

1. **Download & Verify**
   - Download `Skyward-0.6.1-zizhan-V13.1.6.0-outer.img` and `SHA256SUMS` from [Releases](https://github.com/shawude/skyward-mix-fold-2-zizhan/releases). GitHub auto-generated `Source code` archives are for development only.
   - Verify the image digest against [checksums/SHA256SUMS](checksums/SHA256SUMS).
2. **Pre-Flight Check & Install**
   - Follow [Pre-Installation Checks](docs/usage.md#2-安装前核验) to confirm bootloader unlock status, firmware version, active slot, and partition size.
   - Flash **only** to the matching `recovery` slot (see [Fastboot Installation](docs/usage.md#3-通过-fastboot-安装)).
3. **Boot & Basic Operations**
   - Keep the phone folded and run `adb reboot recovery` from an authorized host.
   - To access internal storage, use **Decrypt (解密)**; the **Mount (挂载)** page manages dynamic partitions inside `super`.
   - The cover display turns off automatically after **120 seconds** of inactivity—press the power button once to wake it.
   - Recovery ADB is disabled by default on first boot; MTP is controlled independently in Settings.

If the screen stays black, touch does not respond, or storage fails to mount, consult [Troubleshooting](docs/usage.md#7-常见问题排查) before attempting any destructive actions.

## Documentation

Detailed guides are maintained in Simplified Chinese:

| Document | Description |
| --- | --- |
| [docs/usage.md](docs/usage.md) | Pre-flight checks, Fastboot installation, daily usage, stock recovery rollback, Virtual A/B troubleshooting, and FAQ |
| [docs/build.md](docs/build.md) | Reproducible Linux/WSL 2 build pipeline, local binary input preparation, image verification, host tests, and release assembly |
| [docs/validation.md](docs/validation.md) | On-device verification report, image/ELF/AVB inspection results, host test counts, and read-only verification commands |
| [docs/port.md](docs/port.md) | Technical porting notes: cover display & touch stack, Android 12 Binder/KeyMint/FBE adaptations, and third-party licensing |
| [CHANGELOG.md](CHANGELOG.md) | Release history and notable changes |

## Repository Layout

```text
.
├── checksums/          # SHA-256 manifests for release image, device inputs, and MiSans font
├── crates/             # Upstream-aligned Rust workspace (recovery, UI, hardware services, packer)
├── devices/            # Device profiles (upstream fixtures retained; zizhan.toml is the active target)
├── docs/               # User, build, validation, and porting documentation
├── resources/fonts/    # Bundled KirkMono font and OFL license
├── scripts/            # Input preparation, build, image/ELF verification, and host test scripts
└── .github/            # CI workflows and device-specific issue / PR templates
```

> [!NOTE]
> Other device TOML files under `devices/` are retained solely for upstream workspace tests; this repository only builds and releases the `zizhan` cover-display image. Personal device backups, raw logs, and extracted proprietary binaries are never committed to Git.

## Credits & License

- Built on [kirklin/skyward](https://github.com/kirklin/skyward) and [qq631250005-oss's MIX Fold 2 port (PR #145)](https://github.com/kirklin/skyward/pull/145).
- Source code is licensed under [AGPL-3.0-or-later](LICENSE).
- Provenance and licensing of third-party fonts, vendor firmware, kernel modules, and system libraries are documented in [docs/port.md](docs/port.md#4-上游来源与开源许可合规).

## Disclaimer

Flashing recovery images involves inherent risk. You are solely responsible for verifying compatibility, backing up stock partitions and user data, and any consequences of modifying your device.
