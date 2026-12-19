#!/usr/bin/env bash
set -euo pipefail
umask 077
tmp=$(mktemp "${RUNNER_TEMP:?}/parent-ingress.XXXXXX")
trap 'rm -f -- "$tmp"' EXIT
[[ -n "${SOURCE_READ_KEY:-}" ]] || exit 1
printf '%s\n' "$SOURCE_READ_KEY" > "$tmp"
unset SOURCE_READ_KEY
fingerprint=$(ssh-keygen -y -P '' -f "$tmp" 2>/dev/null | ssh-keygen -E sha256 -lf - 2>/dev/null | awk '{print $2}')
[[ "$fingerprint" == SHA256:TJeIPuqd1l/+OEU7bhlKBTRGYuZWbWmBx1RVxIzlD3s ]]
printf 'HARK_PARITY_INGRESS fingerprint_match=1\n'
