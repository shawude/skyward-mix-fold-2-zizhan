#!/usr/bin/env bash
# Build and validate on the host. No USB, ADB or Fastboot commands run here.
set -euo pipefail
if (( $# < 1 || $# > 2 )); then
    echo "Usage: $0 ORIGINAL_RECOVERY.img [OUTPUT.img]" >&2
    exit 2
fi
stock=$(realpath -e -- "$1")
root=$(cd "$(dirname "$0")/.." && pwd)
out=$(realpath -m -- "${2:-$root/out/Skyward-0.6.1-zizhan-V13.1.6.0-outer.img}")
[[ -f $stock && ! -e $out ]] || { echo "Need a regular stock image and a new output path" >&2; exit 1; }
cd "$root"
command -v lz4 >/dev/null || { echo "Install the lz4 CLI" >&2; exit 1; }
python3 -c 'import lz4.block, elftools'
python3 - "$stock" <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, 'scripts')
from verify_image import image_info
image_info(Path(sys.argv[1]), True)
from prepare_inputs import INPUTS
folder = Path("resources/firmware/zizhan")
expected = {Path(p) for p in INPUTS if Path(p).parent == folder}
if set(folder.iterdir()) != expected or any(f.is_symlink() or not f.is_file() for f in expected):
    sys.exit("Unexpected or missing firmware files in " + str(folder))
PY
sha256sum --strict -c checksums/inputs.sha256
sha256sum --strict -c checksums/font.sha256
ndk="${ANDROID_NDK_HOME:?Set ANDROID_NDK_HOME to NDK r29}"
grep -Eq '^Pkg.Revision[[:space:]]*=[[:space:]]*29\.' "$ndk/source.properties" || { echo 'NDK r29 required' >&2; exit 1; }
bin="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin"
export CC_aarch64_linux_android="$bin/aarch64-linux-android30-clang"
export CXX_aarch64_linux_android="$bin/aarch64-linux-android30-clang++"
export AR_aarch64_linux_android="$bin/llvm-ar"
export RANLIB_aarch64_linux_android="$bin/llvm-ranlib"
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER="$CC_aarch64_linux_android"
export CARGO_TARGET_AARCH64_LINUX_ANDROID_AR="$AR_aarch64_linux_android"
export RUSTUP_TOOLCHAIN=1.100.0
unset RUSTFLAGS CARGO_ENCODED_RUSTFLAGS
rustc --version | grep -F 'rustc 1.100.0 '
cargo build --locked --release --target-dir target --target aarch64-linux-android -p skyward
RUSTFLAGS='-C target-feature=+crt-static' cargo build --locked --release \
    --target aarch64-linux-android -p skyward-system-init --target-dir target/system-init
cargo build --locked --release -p skyward-pack --target-dir target/host
mkdir -p -- "$(dirname "$out")"
tmp=$(mktemp "$out.XXXXXXXX")
trap 'rm -f -- "$tmp"' EXIT
target/host/release/skyward-pack recovery --stock "$stock" \
    --binary target/aarch64-linux-android/release/skyward \
    --system-init target/system-init/aarch64-linux-android/release/system-init \
    --config devices/zizhan.toml --font resources/fonts/MiSansVF.ttf \
    --mono resources/fonts/KirkMono-Regular.ttf --mono-license resources/fonts/KirkMono-OFL.txt \
    --out "$tmp"
python3 scripts/verify_image.py "$tmp" "$stock"
chmod 0644 "$tmp"
ln -- "$tmp" "$out"
sha256sum "$out"
