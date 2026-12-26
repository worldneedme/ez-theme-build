#!/usr/bin/env bash
set -euo pipefail
umask 077
case "$HARK_PARITY_ENGINE" in chromium|webkit) ;; *) exit 78;; esac
began="$(date -u +%s)"
ctl="$GITHUB_WORKSPACE/ci"
p="$RUNNER_TEMP/ez-micro-v2-parity"
h="$GITHUB_WORKSPACE/.ez-parity-private/harness"
export NOTICE_DEPLOY_WORKFLOW="$h/fixture-codec.yml"
export NOTICE_PLAYWRIGHT="$RUNNER_TEMP/ez-faq-playwright/node_modules/playwright"
export NODE_OPTIONS="--require=$h/stock-loopback-proxy.cjs"
export ENGINE="$HARK_PARITY_ENGINE" HARK_MORE_ENGINE="$HARK_PARITY_ENGINE"
unset NOTICE_BASELINE NOTICE_ONLINE NOTICE_BASE_URL IMAGE_OUTPUT HARK_MORE_BASELINE HARK_MORE_ONLY_GATES HARK_PARTICLE_DIST HARK_PARTICLE_OVERRIDE HARK_ROUTE_LATENCY_ONLY WINTER_MATRIX_CAPTURES WINTER_MATRIX_VERSION WINTER_TAP_CAPTURE POPUP_SHOTS
harness_failed=0
theme_diagnostic_failed=0
cd "$p"
grep -Eq '^[a-f0-9]{64}$' candidate-manifest.sha
run(){
  local stage="$1" cap="$2" name="$3"; shift 3
  local sec start end rc project=1
  if ! sec="$(bash "$ctl/hark-parity-budget.sh")"; then
    printf 'HARK_PARITY_PHASE engine=%s phase=%s status=deadline-not-run\n' "$HARK_PARITY_ENGINE" "$stage"
    harness_failed=1; return 0
  fi
  ((sec<=cap)) || sec="$cap"
  start="$(date -u +%s)"
  local log="$p/$stage.raw" script="$h/$name"
  [[ "$stage" != micro ]] || script="$ctl/$name"
  case "$stage" in route|eight_width|calendar|notices) script="$route_h/$name";; esac
  set +e
  env "$@" bash "$ctl/hark-demo-playwright-oci-run-snow-b-r4.sh" "$sec" "$script" >"$log" 2>&1
  rc=$?
  if [[ "$stage" == micro ]]; then
    expected=0
    for view in 1440x900 390x844; do
      if grep -Fxq "DEMO_MICRO_BROWSER engine=$HARK_PARITY_ENGINE viewport=$view copy=pending-success-idle+failure-no-success toast=expired theme=changed pass" "$log"; then
        expected=$((expected+1))
      fi
    done
    if (( expected==2 )); then project=0; fi
    printf 'HARK_FULL_MICRO engine=%s cases=%s\n' "$HARK_PARITY_ENGINE" "$expected"
  else
    python3 "$ctl/hark-parity-project.py" "$stage" "$HARK_PARITY_ENGINE" "$log"
    project=$?
  fi
  if [[ "$stage" == route && "$HARK_PARITY_ENGINE" == webkit ]]; then
    diag_rc=0
    python3 "$ctl/hark-theme-route-diagnostic-receipt.py" "$log" candidate route "$rc" || diag_rc=$?
    printf 'HARK_THEME_ROUTE_RECEIPT original_exit=%s original_projector=%s supplemental_diagnostic=%s\n' "$rc" "$project" "$diag_rc"
    ((diag_rc==0)) || theme_diagnostic_failed=1
  fi
  if [[ "$stage" == calendar ]]; then python3 "$ctl/hark-date-only-landing-receipt.py" "$log" "$HARK_PARITY_ENGINE" || project=1; fi
  case "$stage" in latency|route|notices) python3 "$h/hark-emit-recovery4-proof.py" "$log" 2>/dev/null || true;; esac
  if [[ "$stage" == notices && "$HARK_PARITY_ENGINE" == chromium ]]; then
    python3 "$ctl/hark-demo-touch-proof-snow-b-r4.py" "$log" "$rc" || project=1
  fi
  case "$stage" in eight_width) if ((rc!=0)); then node "$h/hark-winter-diagnostics.cjs" "$p/winter.diag" 2>/dev/null || true; fi;; esac
  set -e
  if [[ "$stage" == notices && "$HARK_PARITY_ENGINE" == chromium && "$rc" != 0 ]]; then
    LC_ALL=C grep -Em1 '^HARK_NOTICE_TAP_DIAGNOSTIC \{"engine":"chromium","width":(320|390|430),"height":(700|844|932),"theme":"(dark|light)","selected":[01],"tapStage":"(input|details|trusted-input)","trace":(null|\{"events":\[(\["(pointerdown|pointerup|pointercancel|lostpointercapture|click)",(-1|0|1),"(touch|mouse|pen|other)"\](,\["(pointerdown|pointerup|pointercancel|lostpointercapture|click)",(-1|0|1),"(touch|mouse|pen|other)"\]){0,15})?\],"counts":\[([01],[01],[01](,[0-9]{1,7}){3})?\],"card":(true|false),"pressed":(true|false),"release":"(peak|settle|none)"\})\}$' "$log" || true
  fi
  end="$(date -u +%s)"
  printf 'HARK_PARITY_PHASE engine=%s phase=%s seconds=%s exit=%s receipt=%s\n' "$HARK_PARITY_ENGINE" "$stage" "$((end-start))" "$rc" "$project"
  ((rc==0 && project==0 && end<=10#$GATE_END)) || harness_failed=1
}
case "$HARK_PARITY_ENGINE/${HARK_WIDTH_SUITE:-}" in chromium/classic|webkit/classic|webkit/static) ;;*) exit 78;;esac
if [[ "$HARK_WIDTH_SUITE" != static ]]; then
run latency 240 smoke-hark-notice-route.cjs HARK_ROUTE_LATENCY_ONLY=1
# Adapt immutable inputs in the temporary harness only; nothing is shipped.
route_h="$RUNNER_TEMP/hark-sleigh-retry-route"
install -d -m 700 "$route_h"
cp -a "$h/." "$route_h/"
chmod u+w "$route_h"/{paper-winter-inspect,smoke-hark-notice-route,smoke-hark-winter-composition,smoke-demo-oldlayout-calendar}.cjs
python3 "$ctl/adapt-hark-route.py" "$route_h"
printf '%s  %s\n' 5acca8013b13704feeaf890daef7e0f14d26449e1434ddab6061f762ae8ce8df "$route_h/smoke-demo-oldlayout-calendar.cjs" aac6f5479e92a915cf85cf77a77437109fbe1d69a9d6f973944cdd7863d5052f "$route_h/smoke-hark-notice-route.cjs" 4d3cac5712c4de6d99cce3a5c0ac0ef77fc6a62aded2802d05122f804bc07c98 "$route_h/smoke-hark-winter-composition.cjs" | sha256sum --strict --status -c
python3 "$ctl/hark-adapt-classic-snow-b-r4.py" "$route_h"
python3 "$ctl/hark-adapt-combined-calendar-r2.py" "$route_h"
if [[ "$HARK_PARITY_ENGINE" == webkit ]]; then python3 "$ctl/hark-theme-route-diagnostic-adapt.py" "$route_h/smoke-hark-notice-route.cjs"; fi
python3 "$ctl/hark-adapt-date-only-natural-landing-r1.py" "$route_h"
run route 1140 smoke-hark-notice-route.cjs
printf '%s  %s\n' f70b4f8d05a4f0c9abc9cccbfc10f83f82f9dee90816910bc58cd035a4c9cd4b "$ctl/hark-demo-notice-touch-snow-b-r4.py" | sha256sum --strict --status -c
chmod u+w "$route_h/smoke-hark-real-announcement-recovery4.cjs"
python3 "$ctl/hark-demo-notice-touch-snow-b-r4.py" "$route_h"
printf '%s  %s\n' 0e74eaad92f91502e2a9a0b03b50151949b2d4e510837c70a8473cdeaa23d20c "$route_h/smoke-hark-real-announcement-recovery4.cjs" | sha256sum --strict --status -c
run notices 1140 smoke-hark-real-announcement-recovery4.cjs
run eight_width 1140 smoke-hark-winter-composition.cjs HARK_WINTER_DIAGNOSTIC_FILE="$p/winter.diag"
run calendar 1140 smoke-demo-oldlayout-calendar.cjs
run micro 1140 hark-full-micro.cjs
left="$(bash "$ctl/hark-parity-budget.sh")"
((left<=48)) || left=48
env -u NODE_OPTIONS bash "$ctl/hark-demo-playwright-oci-run-snow-b-r4.sh" "$left" "$ctl/hark-header-seam.cjs" >"$p/header-seam.raw" 2>&1 || {
  grep '^HARK_SEAM engine=' "$p/header-seam.raw" || true
  printf 'HARK_SEAM result=fail\n'
  exit 1
}
test "$(grep -c '^HARK_SEAM engine=.* result=pass$' "$p/header-seam.raw")" = 4
grep '^HARK_SEAM engine=.* result=pass$' "$p/header-seam.raw"
fi
if [[ "$HARK_PARITY_ENGINE" == chromium || "$HARK_WIDTH_SUITE" == static ]]; then
# Assemble only the immutable demo session fixture prefix, then append the
# dedicated read-only static contract, superseding traversal at the owner's instruction.
printf '%s  %s\n' 194adec9c13fc71fbf03524dd467830d45e32938433de56fa2fa9e8128a7831a "$ctl/hark-demo-static-open-prefix-snow-b-r4.cjs" | sha256sum --strict --status -c
cp "$ctl/hark-demo-static-open-prefix-snow-b-r4.cjs" "$RUNNER_TEMP/hark-sleigh-composed.cjs"
printf '%s  %s\n' f4879fbbf2e2002f7e37c61d0fcf967c387c163db99f2bda1756883c0f0a4c0e "$ctl/hark-demo-static-atomic-witness-snow-b-r4.cjs" | sha256sum --strict --status -c
cat "$ctl/hark-demo-static-atomic-witness-snow-b-r4.cjs" >> "$RUNNER_TEMP/hark-sleigh-composed.cjs"
if [[ "$HARK_WIDTH_SUITE" == static ]]; then
  timeout --signal=TERM --kill-after=2s 92 python3 "$ctl/hark-combined-static-host-quiescence.py" candidate static-sleigh
fi
left="$(bash "$ctl/hark-parity-budget.sh")"
((left<=75)) || left=75
bash "$ctl/hark-demo-playwright-oci-run-snow-b-r4.sh" "$left" "$RUNNER_TEMP/hark-sleigh-composed.cjs" >"$p/sleigh-loop.raw" 2>&1 || {
  grep -E '^HARK_(SLEIGH_STATIC|STATIC_OPEN|STATIC_OPEN_QUERY|STATIC_ATOMIC_READY) ' "$p/sleigh-loop.raw" || true
  exit 1
}
test "$(grep -c '^HARK_SLEIGH_STATIC engine=.* result=pass$' "$p/sleigh-loop.raw")" = 6
python3 - "$p/sleigh-loop.raw" "$HARK_PARITY_ENGINE" <<'PY'
import json,sys
from pathlib import Path
rows=[json.loads(x[len('HARK_STATIC_ATOMIC_READY '):]) for x in Path(sys.argv[1]).read_text().splitlines() if x.startswith('HARK_STATIC_ATOMIC_READY ')]
assert len(rows)==20 and {(x['width'],x['theme'],x['mode']) for x in rows}=={(w,t,m) for w,t in ((320,'light'),(390,'light'),(390,'dark'),(1440,'light'),(1440,'dark')) for m in ('normal','cold-reduced','live-normal','live-reduced')}
for x in rows:
 assert x['engine']==sys.argv[2] and x['maxCount']==1 and x['readyMs']<=2500
 c=x['lastCard']; assert all(c[k] is True for k in ('loaded','fadeDone','identity','portal','aligned')) and c['opacity']>=.99
 if x['mode'] in ('normal','cold-reduced'):
  assert x['readyMs']>=1000 and x['readyFrames']>=6
 else:
  assert x['initialCount']==1 and x['zeroFrames']==0 and x['nodeChanges']==0
print('HARK_STATIC_ATOMIC_GATE rows=20 exact_identity=1 same_node_live=1')
PY
grep -E '^HARK_(STATIC_OPEN |STATIC_OPEN_QUERY |STATIC_ATOMIC_READY )' "$p/sleigh-loop.raw"

grep '^HARK_SLEIGH_STATIC engine=.* result=pass$' "$p/sleigh-loop.raw"
fi
ended="$(date -u +%s)"
printf 'HARK_CLASSIC_STATUS engine=%s suite=%s product_gate=%s theme_diagnostic_gate=%s\n' "$HARK_PARITY_ENGINE" "$HARK_WIDTH_SUITE" "$harness_failed" "$theme_diagnostic_failed"
((harness_failed==0 && theme_diagnostic_failed==0 && ended<=10#$GATE_END)) || exit 1
python3 - "$began" "$ended" "$(cat "$p/candidate-manifest.sha")" "$(sha256sum "$p/dist/index.html" | cut -d' ' -f1)" "$(cat "$p/candidate-wire.sha")" <<'PY'
import os,json,sys
env=os.environ
p={'repo':'worldneedme/ez-theme-build','run':int(env['GITHUB_RUN_ID']),'attempt':int(env['GITHUB_RUN_ATTEMPT']),'sha':env['GITHUB_SHA'],
   'start':int(env['GATE_START']),'end':int(env['GATE_END']),'began':int(sys.argv[1]),'ended':int(sys.argv[2]),
   'input':'c3f7cdf13e6921867ebf55c4c3610bd3af82c997','source':'dab8256f0402ef71d8c7e6f498f5d8901d7b1b0f',
   'engine':env['HARK_PARITY_ENGINE'],'mode':'compiled_no_deploy','phases':(['static_sleigh_pose'] if env['HARK_WIDTH_SUITE']=='static' else ['latency','route','notices','eight_width','calendar','micro','header_seam']+(['static_sleigh_pose'] if env['HARK_PARITY_ENGINE']=='chromium' else [])),'build_manifest':sys.argv[3],'index':sys.argv[4],'wire':sys.argv[5]}
assert p['attempt']==1 and p['engine'] in ('chromium','webkit')
with open(env['GITHUB_OUTPUT'],'a',encoding='utf-8') as f:f.write('proof='+json.dumps(p,separators=(',',':'))+'\n')
PY
