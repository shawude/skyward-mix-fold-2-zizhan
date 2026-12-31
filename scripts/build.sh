#!/usr/bin/env bash
# OS2 branch. All compilation happens on GitHub-hosted Linux runners.
# This offline step consumes checked artifacts, factory files and a local key.
set -euo pipefail
umask 077
if (( $# != 4 )); then
    echo "Usage: $0 STOCK_RECOVERY CLOUD_INPUT SIGNING_KEY NEW_OUTPUT_DIR" >&2
    exit 2
fi
stock=$(realpath -e -- "$1")
cloud=$(realpath -e -- "$2")
key=$(realpath -e -- "$3")
dest=$(realpath -m -- "$4")
[[ -f "$stock" && -d "$cloud" && -f "$key" && ! -e "$dest" ]]
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
sha256sum -c checksums/inputs.sha256
sha256sum -c checksums/font.sha256
echo "1148eef77950168a8aae6ff7e7c9ba53b8703527bb557d156da1ce2096760752  $stock" |sha256sum -c -
[[ "$(cat "$cloud/runtime/SOURCE")" == "$(cat "$cloud/host/SOURCE")" ]]
[[ "$(cat "$cloud/runtime/SOURCE")" == 'faa9c8e5b885dbdb1d793fe056335a110337bdc9' ]]
(cd "$cloud" && sha256sum -c "$root/checksums/cloud.sha256")
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
install -m 0700 "$cloud/host/skyward-pack" "$work/skyward-pack"
"$work/skyward-pack" recovery --stock "$stock" \
    --binary "$cloud/runtime/skyward" --system-init "$cloud/runtime/system-init" \
    --config devices/zizhan.toml --font resources/fonts/MiSansVF.ttf \
    --mono resources/fonts/KirkMono-Regular.ttf --mono-license resources/fonts/KirkMono-OFL.txt \
    --out "$work/staged.img"
python3 - "$work" <<'PY'
import struct
import sys
from pathlib import Path
p = Path(sys.argv[1])
data = (p / "staged.img").read_bytes()
if len(data) != 104857600 or data[-64:-60] != b"AVBf" or data[:8] != b"ANDROID!":
    raise ValueError("invalid recovery partition")
size = struct.unpack_from(">Q", data, len(data)-52)[0]
ramdisk = struct.unpack_from("<I", data, 12)[0]
if size != 4096 + (ramdisk + 4095) // 4096 * 4096:
    raise ValueError("unexpected ramdisk size")
(p / "recovery.img").write_bytes(data[:size])
PY
(
    cd "$work"
    openssl pkey -in "$key" -pubout -out avb.pub.pem
    avbtool add_hash_footer --image recovery.img --partition_name recovery \
        --partition_size 104857600 --algorithm SHA256_RSA4096 --key "$key" \
        --hash_algorithm sha256 --salt "$(sha256sum recovery.img |cut -d' ' -f1)" \
        --rollback_index 1 --rollback_index_location 0
    avbtool verify_image --image recovery.img --key avb.pub.pem
)
python3 scripts/verify_image.py "$work/recovery.img" "$stock"
mkdir -p -- "$(dirname "$dest")"
mkdir -- "$dest"
install -m 0644 "$work/recovery.img" "$work/avb.pub.pem" "$dest/"
(cd "$dest" && sha256sum recovery.img avb.pub.pem > SHA256SUMS)
