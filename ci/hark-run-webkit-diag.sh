#!/usr/bin/env bash
set -euo pipefail
umask 077
ctl="$GITHUB_WORKSPACE/ci"
p="$RUNNER_TEMP/ez-micro-v2-webkit-diag"
h="$GITHUB_WORKSPACE/.ez-webkit-diag-private/harness"
export NOTICE_DEPLOY_WORKFLOW="$RUNNER_TEMP/notice-deploy-workflow.yml"
export NOTICE_PLAYWRIGHT="$RUNNER_TEMP/ez-faq-playwright/node_modules/playwright"
export NODE_OPTIONS="--require=$h/stock-loopback-proxy.cjs"
export ENGINE=webkit HARK_BLANK_RAF_FIXTURE="$h/native-raf-blank.fixture.html"
unset NOTICE_BASELINE NOTICE_ONLINE NOTICE_BASE_URL IMAGE_OUTPUT HARK_MORE_BASELINE HARK_PARTICLE_DIST HARK_PARTICLE_OVERRIDE HARK_ROUTE_LATENCY_ONLY WINTER_MATRIX_CAPTURES WINTER_MATRIX_VERSION WINTER_TAP_CAPTURE POPUP_SHOTS
cd "$p"
fail=0
cpu(){
 python3 - "$1" "$2" <<'PY'
import os,json,sys
from pathlib import Path
phase,point=sys.argv[1:]
assert phase in ('wide-light','wide-dark','notices') and point in ('start','end')
fields={'phase':phase,'point':point,'load1':round(os.getloadavg()[0],2),'cpus':os.cpu_count()}
try:
 d=dict(z.split() for z in Path('/sys/fs/cgroup/cpu.stat').read_text().splitlines())
 for k in ('usage_usec','nr_throttled','throttled_usec'):
  if k in d and d[k].isdigit():fields[k]=int(d[k])
except (OSError,ValueError):pass
print('HARK_WEBKIT_DIAG_CPU '+json.dumps(fields,separators=(',',':')))
PY
}
run(){
 local stage="$1" script="$2";shift 2
 local budget start stop status receipt
 if ! budget="$(bash "$ctl/hark-parity-budget.sh")"; then
   printf 'HARK_WEBKIT_DIAG_PHASE phase=%s status=deadline-not-run\n' "$stage"
   fail=1;return 0
 fi
 start="$(date -u +%s)"
 cpu "$stage" start
 set +e
 timeout --signal=KILL "$budget" env "$@" node "$h/$script" >"$p/$stage.raw" 2>&1
 status=$?
 python3 "$ctl/hark-project-webkit-diag.py" "$stage" "$p/$stage.raw"
 receipt=$?
 set -e
 cpu "$stage" end
 stop="$(date -u +%s)"
 printf 'HARK_WEBKIT_DIAG_PHASE phase=%s seconds=%s exit=%s receipt=%s\n' "$stage" "$((stop-start))" "$status" "$receipt"
 ((status==0 && receipt==0 && stop<=10#$GATE_END)) || fail=1
}
run wide-light wide-diag.cjs HARK_WIDE_DIAG_THEME=light HARK_WINTER_DIAGNOSTIC_FILE="$p/wide-light.safe"
run wide-dark wide-diag.cjs HARK_WIDE_DIAG_THEME=dark HARK_WINTER_DIAGNOSTIC_FILE="$p/wide-dark.safe"
run notices notice-diag.cjs
if ((fail==0)); then echo 'HARK_WEBKIT_DIAG_RESULT red=0 scope=diagnostic release_approved=0';else
 echo 'HARK_WEBKIT_DIAG_RESULT red=1 scope=diagnostic release_approved=0'
 exit 1
fi
