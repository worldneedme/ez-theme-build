#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_RUN_ATTEMPT" == 1 && "$GITHUB_JOB" == arm ]]
case "$HARK_PARITY_ENGINE" in chromium|webkit) ;;*) exit 78;;esac
case "$OLD_SPLIT_ARM" in global|320-light|390-dark|390-light|1440-light|1440-dark|ordinary) ;;*) exit 78;;esac
[[ "$OLD_SPLIT_JOB" == old_${HARK_PARITY_ENGINE}_${OLD_SPLIT_ARM//-/_} ]]
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; ctl="$w/v2-control/ci"
tmp=$(mktemp -d "$t/hark-old-arm.XXXXXXXX")
script="$t/hark-sleigh-baseline.cjs"
[[ ! -e "$script" && ! -L "$script" ]]
trap 'rm -f -- "$script"; [[ "$tmp" == "$t"/hark-old-arm.* && ! -L "$tmp" ]] && rm -rf -- "$tmp"' EXIT
export HARK_OLD_JOB="$OLD_SPLIT_JOB"
export NOTICE_ONLINE=1 NOTICE_BASE_URL=https://ez1105-hark-demo.vercel.app NOTICE_PLAYWRIGHT=/tmp/pw-hark-e2e/node_modules/playwright
export NOTICE_DEPLOY_WORKFLOW="$w/v2-proof/harness/fixture-codec.yml"
unset NODE_OPTIONS HARK_STATIC_ARM HARK_ROUTE_LATENCY_ONLY
fixture="$ctl/hark-full-micro.cjs"; prefix="$ctl/hark-static-online-open-diagnostic-r3.cjs"; edge="$ctl/hark-snow-static-online-atomic-witness-r3.cjs"
printf '%s  %s\n' 68e1e687d5ba1cc3ccacc9f129f51f79c55e5d97cf8c266cee173cfe6057d3d6 "$fixture" 28039560bd336f03181d22d8a667edbdbe6ab4af329462efc47822d6cf75a614 "$prefix" 53da446fea0f16c3158d75b46cbe3285c122281b9456d3f09b26e4d3c9b1e55a "$edge" | sha256sum --strict --status -c
cat "$prefix" "$edge" >"$script"
python3 "$ctl/hark-combined-cold-diagnostics-r2.py" "$script"
python3 "$ctl/hark-static-profile-r6-adapter.py" "$script"
if [[ "$HARK_PARITY_ENGINE" == webkit ]]; then python3 "$ctl/hark-fixed-old-same-process-prewarm-r4.py" "$script"; fi
if [[ "$HARK_PARITY_ENGINE" == webkit && "$OLD_SPLIT_ARM" == 1440-* ]]; then python3 "$ctl/hark-fixed-old-negative-adapter.py" "$script"; fi
node --check "$script"
python3 "$ctl/hark-fixed-old-anchor-bytes.py" "$tmp/before.json"
if [[ "$HARK_PARITY_ENGINE" == webkit ]]; then bash "$ctl/hark-fixed-old-infra-prewarm-r3.sh"; fi
read -r start_utc start_ns < <(python3 -c 'import time;print(time.time_ns()//1000000,time.monotonic_ns())')
deadline_ns=$((start_ns+75000000000))
formal_arm(){
  local arm="$1" out="$2" now remaining rc=0
  now=$(python3 -c 'import time;print(time.monotonic_ns())')
  remaining=$(((deadline_ns-now)/1000000000))
  ((remaining>=1)) || { printf 'HARK_OLD_SPLIT_ARM result=fail reason=shared75_deadline\n'; return 1; }
  HARK_STATIC_ARM="$arm" bash "$ctl/hark-fixed-live-oci-r4.sh" "$remaining" "$script" >"$out" 2>&1 || rc=$?
  python3 "$ctl/hark-fixed-old-profile-prewarm-receipt-r4.py" "$out" "$HARK_PARITY_ENGINE" "$arm" "$rc"
  if ((rc)); then
    python3 "$ctl/hark-fixed-old-arm-failure.py" "$out" "$HARK_PARITY_ENGINE" "$OLD_SPLIT_ARM" "$arm" "$rc" || true
    return "$rc"
  fi
  python3 - "$out" "$HARK_PARITY_ENGINE" "$arm" <<'PY'
import os,runpy,sys
from pathlib import Path
P=runpy.run_path(str(Path(os.environ['GITHUB_WORKSPACE'])/'v2-control/ci/hark-fixed-old-split-proof-r3.py'))
P['checkrows'](P['project'](sys.argv[1],sys.argv[2],sys.argv[3]),sys.argv[2],sys.argv[3])
PY
}
supp="-"
if [[ "$OLD_SPLIT_ARM" != global ]]; then supp="$tmp/supplement.raw"; formal_arm global "$supp"; fi
formal_arm "$OLD_SPLIT_ARM" "$tmp/primary.raw"
read -r formal_end_utc formal_end_ns < <(python3 -c 'import time;print(time.time_ns()//1000000,time.monotonic_ns())')
(( formal_end_ns>start_ns && formal_end_ns<=deadline_ns ))
python3 "$ctl/hark-fixed-old-anchor-bytes.py" "$tmp/after.json"
python3 - "$tmp" "$start_utc" "$start_ns" "$formal_end_utc" "$formal_end_ns" <<'PY'
import json,os,sys
from pathlib import Path
p=Path(sys.argv[1]);before=json.loads((p/'before.json').read_text());after=json.loads((p/'after.json').read_text())
d=dict(engine=os.environ['HARK_PARITY_ENGINE'],arm=os.environ['OLD_SPLIT_ARM'],source='7b7318f5debc84ae59ad3f319092f1d4b35aea87',priorId='dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk',index_before=before['index'],index_after=after['index'],seam_before=before['seam'],seam_after=after['seam'],start_utc_ms=int(sys.argv[2]),start_monotonic_ns=int(sys.argv[3]),formal_end_utc_ms=int(sys.argv[4]),formal_end_monotonic_ns=int(sys.argv[5]))
(p/'meta.json').write_text(json.dumps(d,separators=(',',':')))
PY
python3 "$ctl/hark-fixed-old-split-proof-r3.py" "$tmp/primary.raw" "$supp" "$tmp/meta.json"
