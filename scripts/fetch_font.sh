#!/usr/bin/env bash
# Download only the upstream font. A preexisting local file is never replaced.
set -euo pipefail
cd "$(dirname "$0")/.."
font=resources/fonts/MiSansVF.ttf
if [[ ! -e $font ]]; then
    ref=0fcaede880a58df5d119fdee5f913fea77a273ec
    tmp=$(mktemp "$font.XXXXXXXX")
    trap 'rm -f -- "$tmp"' EXIT
    curl --fail --proto '=https' --proto-redir '=https' --location --retry 3 \
        "https://raw.githubusercontent.com/qq631250005-oss/skyward/$ref/$font" -o "$tmp"
    printf '%s  %s\n' "$(cut -d' ' -f1 checksums/font.sha256)" "$tmp" | sha256sum -c -
    chmod 0644 "$tmp"
    ln "$tmp" "$font"
fi
sha256sum -c checksums/font.sha256
