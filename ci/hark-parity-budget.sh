#!/usr/bin/env bash
set -euo pipefail
# No fallback budget, no extension, no use of checkout timestamps as wall clock.
[[ "${GATE_START:-}" =~ ^[0-9]{10}$ && "${GATE_END:-}" =~ ^[0-9]{10}$ ]] || exit 78
now=$(date -u +%s)
(( 10#$GATE_END-10#$GATE_START == 1140 && now>=10#$GATE_START && now<10#$GATE_END )) || exit 124
printf '%s\n' "$((10#$GATE_END-now))"
