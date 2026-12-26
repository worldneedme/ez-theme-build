#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$GITHUB_ACTIONS" == true && "$RUNNER_ENVIRONMENT" == github-hosted && "$HARK_THEME_ROUTE_LANE" =~ ^(old|candidate)$ ]]
w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"; h="$w/.geom-proof/harness"
[[ "$w" == "$(realpath "$w")" && "$t" == "$(realpath "$t")" && -O "$t" && "$w$t" != *,* ]]
[[ "$(git -C "$w/.geom-proof" rev-parse HEAD)" == c3f7cdf13e6921867ebf55c4c3610bd3af82c997 ]]
[[ -z "$(git -C "$w/.geom-proof" status --porcelain)" ]]
if git -C "$w/.geom-proof" config --local --get core.sshCommand >/dev/null 2>&1 || git -C "$w/.geom-proof" config --local --get-regexp '^http\..*\.extraheader$' >/dev/null 2>&1; then exit 78;fi
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
node="$(readlink -f "$(command -v node)")"
[[ -x "$node" && "$("$node" --version)" == v22.24.0 && "$node" != *,* ]]
old="$w/.geom-prior-dist/dist"; after="$t/shop-period-after"; pkg="$t/ez-faq-playwright"
[[ "$(git -C "$w/.geom-prior-dist" rev-parse HEAD)" == 693ed4577efe8ca05bc4d57ca0f6d4cde2f88e83 ]]
[[ "$(cat "$old/SOURCE_COMMIT")" == 30b41888af7080c6dff8793ecd0c6e49819456c1 && "$(cat "$old/BUILD_RUN_ID")" == 51944505187 ]]
python3 "$w/ci/hark-geometry-prior-proof.py" "$old" "$w/.geom-proof/FILE_SHA256SUMS" stamped
case "$HARK_THEME_ROUTE_LANE" in
 old) [[ ! -e "$after" && ! -L "$after" ]];dist="$old";idx=b4f82b5d9388669dd5b47152b95ae65973055f8200f00ab06a84ca06c713b6cb ;;
 candidate) dist="$after";idx=d59a43116a09ce8e09cca7b953e9525c52545281fba40c5ee174f817997a96b7 ;;
esac
for x in "$dist" "$pkg" "$h" "$h/fixture-codec.yml" "$h/stock-loopback-proxy.cjs"; do [[ -e "$x" && ! -L "$x" && "$x" != *,* ]];done
[[ "$HARK_THEME_ROUTE_INDEX" == "$idx" && "$(sha256sum "$dist/index.html"|cut -d' ' -f1)" == "$idx" ]]
rt="$t/hark-theme-route-diagnostic"; route_h="$rt/adapted"; p="$rt/work"
[[ ! -e "$rt" && ! -L "$rt" ]];mkdir -m 700 "$rt" "$p" "$route_h"
cleanup(){ [[ "$rt" == "$t"/hark-theme-route-diagnostic && ! -L "$rt" ]] && rm -rf -- "$rt"; }
trap cleanup EXIT
# No browser setup delay or host quiescence here; preserve original full route order.
run(){
 local stage="$1" cap="$2" script="$3"
 local sec rc=0 proj=0 diag=0 shadow name raw
 sec="$(bash "$w/ci/hark-parity-budget.sh")" || { printf 'HARK_THEME_ROUTE_PHASE lane=%s stage=%s result=deadline-not-run\n' "$HARK_THEME_ROUTE_LANE" "$stage"; return 1; }
 ((sec<=cap)) || sec="$cap"
 shadow=$(mktemp -d "$rt/io.XXXXXXXX") || return 1
 mkdir -p -- "$shadow/hark-theme-route-diagnostic/work/dist" "$shadow/hark-theme-route-diagnostic/adapted" "$shadow/ez-faq-playwright" || return 1
 name="hark-theme-route-$GITHUB_RUN_ID-$HARK_THEME_ROUTE_LANE-$stage"
 raw="$rt/$stage.raw"
 args=(--rm --name "$name" --platform linux/amd64 --pull never --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g --network none --workdir "$p"
  --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8 --env CI=true --env GITHUB_ACTIONS=true
  --env "GITHUB_WORKSPACE=$w" --env "RUNNER_TEMP=$t" --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
  --env HARK_PARITY_ENGINE=webkit --env ENGINE=webkit --env HARK_MORE_ENGINE=webkit
  --env "NOTICE_DEPLOY_WORKFLOW=$h/fixture-codec.yml" --env "NOTICE_PLAYWRIGHT=$pkg/node_modules/playwright" --env "NODE_OPTIONS=--require=$h/stock-loopback-proxy.cjs"
  --mount "type=bind,src=$shadow,dst=$t"
  --mount "type=bind,src=$dist,dst=$p/dist,readonly"
  --mount "type=bind,src=$h,dst=$h,readonly"
  --mount "type=bind,src=$pkg,dst=$pkg,readonly"
  --mount "type=bind,src=$node,dst=/hark/node,readonly")
 if [[ "$stage" == latency ]];then
  [[ "$script" == "$h/smoke-hark-notice-route.cjs" ]] || return 78
  args+=(--env HARK_ROUTE_LATENCY_ONLY=1)
 else
  [[ "$stage" == route && "$script" == "$route_h/smoke-hark-notice-route.cjs" ]] || return 78
  args+=(--mount "type=bind,src=$route_h,dst=$route_h,readonly")
 fi
 timeout --signal=TERM --kill-after=2s "$sec" docker run "${args[@]}" --entrypoint /usr/bin/timeout "$image" --signal=KILL "$sec" /hark/node "$script" >"$raw" 2>&1 || rc=$?
 docker rm -f "$name" >/dev/null 2>&1 || true
 python3 "$w/ci/hark-parity-project.py" "$stage" webkit "$raw" || proj=$?
 python3 "$h/hark-emit-recovery4-proof.py" "$raw" 2>/dev/null || true
 python3 "$w/ci/hark-theme-route-diagnostic-receipt.py" "$raw" "$HARK_THEME_ROUTE_LANE" "$stage" "$rc" || diag=$?
 rm -rf -- "$shadow";rm -f -- "$raw"
 printf 'HARK_THEME_ROUTE_PHASE lane=%s stage=%s original_exit=%s original_receipt=%s diagnostic_receipt=%s deployment=0 production=0\n' "$HARK_THEME_ROUTE_LANE" "$stage" "$rc" "$proj" "$diag"
 ((rc==0 && proj==0 && diag==0))
}
# Same dedicated latency phase before building the original exact adapted full route.
failed=0
run latency 240 "$h/smoke-hark-notice-route.cjs" || failed=1
cp -a "$h/." "$route_h/"
chmod u+w "$route_h"/{paper-winter-inspect,smoke-hark-notice-route,smoke-hark-winter-composition,smoke-demo-oldlayout-calendar}.cjs
python3 "$w/ci/adapt-hark-route.py" "$route_h"
printf '%s  %s\n' 5acca8013b13704feeaf890daef7e0f14d26449e1434ddab6061f762ae8ce8df "$route_h/smoke-demo-oldlayout-calendar.cjs" aac6f5479e92a915cf85cf77a77437109fbe1d69a9d6f973944cdd7863d5052f "$route_h/smoke-hark-notice-route.cjs" 4d3cac5712c4de6d99cce3a5c0ac0ef77fc6a62aded2802d05122f804bc07c98 "$route_h/smoke-hark-winter-composition.cjs" | sha256sum --strict --status -c
python3 "$w/ci/hark-adapt-classic-snow-b-r4.py" "$route_h"
python3 "$w/ci/hark-adapt-combined-calendar-r2.py" "$route_h"
python3 "$w/ci/hark-theme-route-diagnostic-adapt.py" "$route_h/smoke-hark-notice-route.cjs"
"$node" --check "$route_h/smoke-hark-notice-route.cjs"
run route 1140 "$route_h/smoke-hark-notice-route.cjs" || failed=1
bash "$w/ci/hark-parity-budget.sh" >/dev/null || failed=1
printf 'HARK_THEME_ROUTE_DIAGNOSTIC_SUMMARY lane=%s exact_index=%s result=%s original_order=latency-route original_theme_wait=1 deployment=0 production=0 release_eligible=0\n' "$HARK_THEME_ROUTE_LANE" "$idx" "$([[ $failed == 0 ]] && echo pass || echo fail)"
[[ "$failed" == 0 ]]
