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
  env "$@" bash "$ctl/hark-playwright-oci-run.sh" "$sec" "$script" >"$log" 2>&1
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
  case "$stage" in latency|route|notices) python3 "$h/hark-emit-recovery4-proof.py" "$log" 2>/dev/null || true;; esac
  case "$stage" in eight_width) if ((rc!=0)); then node "$h/hark-winter-diagnostics.cjs" "$p/winter.diag" 2>/dev/null || true; fi;; esac
  set -e
  if [[ "$stage" == notices && "$HARK_PARITY_ENGINE" == chromium && "$rc" != 0 ]]; then
    LC_ALL=C grep -Em1 '^HARK_NOTICE_TAP_DIAGNOSTIC \{"engine":"chromium","width":390,"height":844,"theme":"dark","selected":1,"tapStage":"(input|details|trusted-input)","trace":(null|\{"events":\[(\["(pointerdown|pointerup|pointercancel|lostpointercapture|click)",(-1|0|1),"(touch|mouse|pen|other)"\](,\["(pointerdown|pointerup|pointercancel|lostpointercapture|click)",(-1|0|1),"(touch|mouse|pen|other)"\]){0,15})?\],"counts":\[([01],[01],[01](,[0-9]{1,7}){3})?\],"card":(true|false),"pressed":(true|false),"release":"(peak|settle|none)"\})\}$' "$log" || true
  fi
  end="$(date -u +%s)"
  printf 'HARK_PARITY_PHASE engine=%s phase=%s seconds=%s exit=%s receipt=%s\n' "$HARK_PARITY_ENGINE" "$stage" "$((end-start))" "$rc" "$project"
  ((rc==0 && project==0 && end<=10#$GATE_END)) || harness_failed=1
}
run latency 240 smoke-hark-notice-route.cjs HARK_ROUTE_LATENCY_ONLY=1
# Adapt immutable inputs in the temporary harness only; nothing is shipped.
route_h="$RUNNER_TEMP/hark-sleigh-retry-route"
install -d -m 700 "$route_h"
cp -a "$h/." "$route_h/"
chmod u+w "$route_h"/{paper-winter-inspect,smoke-hark-notice-route,smoke-hark-winter-composition,smoke-demo-oldlayout-calendar}.cjs
python3 "$ctl/adapt-hark-route.py" "$route_h"
printf '%s  %s\n' 34254a9157c5e8890185d1e9d9c132ec81a7b5e0a60deda8368b774128d42797 "$ctl/adapt-hark-screen-edge-stationary.py" eda57a182ffe001c33fd89ba9353c717ca206d95c947640aaf11c36f3cad497c "$ctl/adapt-hark-winter-edge-input-v2.py" | sha256sum --strict --status -c
python3 "$ctl/adapt-hark-screen-edge-stationary.py" "$route_h"
python3 "$ctl/adapt-hark-winter-edge-input-v2.py" "$route_h"
printf '%s  %s\n' 1ae4fccf2e2eb5fe6ec5978d1f5131900ff4f027ed1e0031b305df3fca42b7c4 "$route_h/smoke-demo-oldlayout-calendar.cjs" fda4f0b2a9a9a937f9d93bc55bf2069a9aa910c058d93f8b18e9871f90240014 "$route_h/smoke-hark-notice-route.cjs" 2cad54ec0ef5e0ac641e158d768dad05f340b363c2718ee6c3258961c18f21b4 "$route_h/smoke-hark-winter-composition.cjs" | sha256sum --strict --status -c
run route 1140 smoke-hark-notice-route.cjs
printf '%s  %s\n' 56731fbe6b33a295771e1644f0d928084f63678b3c96c3f3404b800eea153c86 "$ctl/adapt-hark-notice-touch.py" | sha256sum --strict --status -c
chmod u+w "$route_h/smoke-hark-real-announcement-recovery4.cjs"
python3 "$ctl/adapt-hark-notice-touch.py" "$route_h"
printf '%s  %s\n' 45b1bd4fc6efaf5e3d3b3a10b2a442ccb978f441ac564229716712512485541c "$route_h/smoke-hark-real-announcement-recovery4.cjs" | sha256sum --strict --status -c
run notices 1140 smoke-hark-real-announcement-recovery4.cjs
run eight_width 1140 smoke-hark-winter-composition.cjs HARK_WINTER_DIAGNOSTIC_FILE="$p/winter.diag"
run calendar 1140 smoke-demo-oldlayout-calendar.cjs
run micro 1140 hark-full-micro.cjs
left="$(bash "$ctl/hark-parity-budget.sh")"
((left<=48)) || left=48
env -u NODE_OPTIONS bash "$ctl/hark-playwright-oci-run.sh" "$left" "$ctl/hark-header-seam.cjs" >"$p/header-seam.raw" 2>&1 || {
  grep '^HARK_SEAM engine=' "$p/header-seam.raw" || true
  printf 'HARK_SEAM result=fail\n'
  exit 1
}
test "$(grep -c '^HARK_SEAM engine=.* result=pass$' "$p/header-seam.raw")" = 4
grep '^HARK_SEAM engine=.* result=pass$' "$p/header-seam.raw"
# Assemble only the immutable demo session fixture prefix, then append the
# dedicated read-only loop contract. The separate dynamic gate does not share the rest-pose projection.
left="$(bash "$ctl/hark-parity-budget.sh")"
((left<=75)) || left=75
printf '%s  %s\n' 68e1e687d5ba1cc3ccacc9f129f51f79c55e5d97cf8c266cee173cfe6057d3d6 "$ctl/hark-full-micro.cjs" | sha256sum --strict --status -c
sed '/^const microMain=/,$d' "$ctl/hark-full-micro.cjs" > "$RUNNER_TEMP/hark-sleigh-composed.cjs"
printf '%s  %s\n' cfa6385db5e0d6bb4fb59ce69105297345f267d94d732d59c68a120c294ce794 "$ctl/hark-screen-edge-cycle-wrap-witness-body.cjs" | sha256sum --strict --status -c
cat "$ctl/hark-screen-edge-cycle-wrap-witness-body.cjs" >> "$RUNNER_TEMP/hark-sleigh-composed.cjs"
bash "$ctl/hark-playwright-oci-run.sh" "$left" "$RUNNER_TEMP/hark-sleigh-composed.cjs" >"$p/sleigh-loop.raw" 2>&1 || {
  grep '^HARK_SLEIGH_LOOP ' "$p/sleigh-loop.raw" || true
  exit 1
}
test "$(grep -c '^HARK_SLEIGH_LOOP engine=.* result=pass$' "$p/sleigh-loop.raw")" = 4
grep '^HARK_SLEIGH_LOOP engine=.* result=pass$' "$p/sleigh-loop.raw"
grep '^HARK_SLEIGH_LIVE_OBJECTS engine=' "$p/sleigh-loop.raw" || true
ended="$(date -u +%s)"
((harness_failed==0 && ended<=10#$GATE_END)) || exit 1
python3 - "$began" "$ended" "$(cat "$p/candidate-manifest.sha")" "$(sha256sum "$p/dist/index.html" | cut -d' ' -f1)" <<'PY'
import os,json,sys
env=os.environ
p={'repo':'worldneedme/ez-theme-build','run':int(env['GITHUB_RUN_ID']),'attempt':int(env['GITHUB_RUN_ATTEMPT']),'sha':env['GITHUB_SHA'],
   'start':int(env['GATE_START']),'end':int(env['GATE_END']),'began':int(sys.argv[1]),'ended':int(sys.argv[2]),
   'input':'c3f7cdf13e6921867ebf55c4c3610bd3af82c997','source':'0111c5a62f425778a1b9769413e9921cefd74503',
   'engine':env['HARK_PARITY_ENGINE'],'mode':'compiled_no_deploy','phases':['latency','route','notices','eight_width','calendar','micro','header_seam','screen_edge_loop'],'build_manifest':sys.argv[3],'index':sys.argv[4]}
assert p['attempt']==1 and p['engine'] in ('chromium','webkit')
with open(env['GITHUB_OUTPUT'],'a',encoding='utf-8') as f:f.write('proof='+json.dumps(p,separators=(',',':'))+'\n')
PY
