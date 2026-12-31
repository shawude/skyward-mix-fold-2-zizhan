# Skyward Recovery · Xiaomi MIX Fold 2 · Android 15

[简体中文](README.zh-CN.md) · [Build and validation notes in Chinese](docs/android15.md) · [GitHub Actions](https://github.com/shawude/skyward-mix-fold-2-zizhan/actions/runs/52983632528)

Experimental cover-display build for **zizhan, China OS2.0.10.0.VLRCNXM**. No physical-device testing has been performed on this release. The kernel-free recovery image is signed with a project test key. The Android 12 release on main is incompatible with this target.

- ARM64 Skyward, static system-init and the Linux packer are built on standard GitHub runners. Factory inputs and signing keys stay offline.
- The device tree targets DSI-2 at 1080 × 2520, prefers 60 Hz and accepts fts-sec touch input.
- The recovery retains the original OTA certificate store and update engine. Encrypted storage, suspend and updates remain unverified.

[Source](crates/) · [Device configuration](devices/zizhan.toml) · [Checksums](checksums/) · [License](LICENSE)
