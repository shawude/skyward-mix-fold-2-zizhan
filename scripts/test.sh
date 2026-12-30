#!/usr/bin/env bash
# Run the host-side suite only. It does not communicate with a phone.
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum -c checksums/font.sha256
cargo test --locked --target-dir target/tests \
  -p skyward-binder -p skyward-pack -p skyward-config -p skyward-bootimg \
  -p skyward-ui -p skyward-modules -p skyward-programs -p skyward-sys \
  -p skyward-crypto --no-fail-fast -- --test-threads=5
