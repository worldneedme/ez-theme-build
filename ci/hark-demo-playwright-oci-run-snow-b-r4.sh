#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted ]]
[[ $# == 2 && $1 =~ ^[1-9][0-9]{0,3}$ && $1 -le 1140 ]]
sec=$1; script=$(realpath -- "$2")
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
expected='sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64'
[[ $(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image") == "$expected" ]]
w=$GITHUB_WORKSPACE; t=$RUNNER_TEMP
[[ $w == "$(realpath "$w")" && $t == "$(realpath "$t")" && -O $t ]]
[[ "$w$t" != *','* && $GITHUB_RUN_ID =~ ^[1-9][0-9]*$ ]]
case "$HARK_PARITY_ENGINE" in chromium|webkit) ;;*) exit 78;;esac
case "$script" in
 "$w"/ci/hark-full-micro.cjs|"$w"/ci/hark-header-seam.cjs|"$w"/ci/hark-demo-width-matrix-snow-b-r4.cjs|\
 "$t"/hark-sleigh-composed.cjs|\
 "$w"/.ez-parity-private/harness/smoke-hark-notice-route.cjs|\
 "$t"/hark-sleigh-retry-route/smoke-hark-notice-route.cjs|\
 "$t"/hark-sleigh-retry-route/smoke-hark-real-announcement-recovery4.cjs|\
 "$t"/hark-sleigh-retry-route/smoke-hark-winter-composition.cjs|\
 "$t"/hark-sleigh-retry-route/smoke-demo-oldlayout-calendar.cjs) ;;
 *) exit 78;;
esac
h="$w/.ez-parity-private/harness"; p="$t/ez-micro-v2-parity"
[[ $(pwd -P) == "$p" && -f "$script" && ! -L "$2" ]]
node=$(readlink -f -- "$(command -v node)")
[[ -x $node && $node != *','* && $("$node" --version) == v22.24.0 ]]
[[ -d "$t/ez-faq-playwright" && -f "$t/notice-deploy-workflow.yml" ]]
shadow=$(mktemp -d -- "$t/hark-oci-io.XXXXXXXX")
name=hark-$GITHUB_RUN_ID-${shadow##*.}
mkdir -- "$shadow/ez-micro-v2-parity" "$shadow/ez-faq-playwright"
: > "$shadow/notice-deploy-workflow.yml"
if [[ -d "$t/hark-sleigh-retry-route" ]]; then mkdir -- "$shadow/hark-sleigh-retry-route"; fi
if [[ -f "$t/hark-sleigh-composed.cjs" ]]; then : > "$shadow/hark-sleigh-composed.cjs"; fi
cleanup(){
 docker rm -f "$name" >/dev/null 2>&1 || true
 [[ "$shadow" == "$t"/hark-oci-io.* && ! -L "$shadow" ]] && rm -rf -- "$shadow"
}
trap cleanup EXIT
args=(--rm --name "$name" --label "io.hark.ci-run=$GITHUB_RUN_ID" --platform linux/amd64 --pull never
 --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges
 --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g
 --network none --workdir "$p"
 --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8
 --env GITHUB_ACTIONS=true --env CI=true --env "GITHUB_WORKSPACE=$w" --env "RUNNER_TEMP=$t"
 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env "HARK_PARITY_ENGINE=$HARK_PARITY_ENGINE")
mount_ro(){ [[ -e "$1" && ! -L "$1" && "$1" != *','* ]]; args+=(--mount "type=bind,src=$1,dst=${2:-$1},readonly"); }
args+=(--mount "type=bind,src=$shadow,dst=$t" --mount "type=bind,src=$p,dst=$p")
mount_ro "$node" /hark/node
mount_ro "$w/ci"; mount_ro "$h"
mount_ro "$t/notice-deploy-workflow.yml"; mount_ro "$t/ez-faq-playwright"
[[ ! -d "$t/hark-sleigh-retry-route" ]] || mount_ro "$t/hark-sleigh-retry-route"
[[ ! -f "$t/hark-sleigh-composed.cjs" ]] || mount_ro "$t/hark-sleigh-composed.cjs"
for k in ENGINE HARK_MORE_ENGINE HARK_ROUTE_LATENCY_ONLY HARK_MORE_ONLY_GATES HARK_MORE_BASELINE NOTICE_BASELINE NOTICE_ONLINE HARK_WIDTH_ONLINE HARK_UI_ONLY WINTER_ONLINE HARK_WIDTH_EXPECTED_INDEX HARK_SG_BASELINE_INDEX HARK_WINTER_DIAGNOSTIC_FILE NOTICE_DEPLOY_WORKFLOW NOTICE_PLAYWRIGHT NOTICE_BASE_URL NODE_OPTIONS; do
 [[ -v $k ]] || continue; v=${!k}
 case "$k" in
 ENGINE|HARK_MORE_ENGINE) [[ $v == "$HARK_PARITY_ENGINE" ]];;
 NOTICE_BASE_URL) [[ $v == https://ez1105-hark-demo.vercel.app ]];;
 NOTICE_PLAYWRIGHT) [[ $v == "$t/ez-faq-playwright/node_modules/playwright" ]];;
 NOTICE_DEPLOY_WORKFLOW) [[ $v == "$h/fixture-codec.yml" || $v == "$t/notice-deploy-workflow.yml" ]];;
 NODE_OPTIONS) [[ $v == "--require=$h/stock-loopback-proxy.cjs" ]];;
 HARK_WINTER_DIAGNOSTIC_FILE) [[ $v == "$p/winter.diag" ]];;
 HARK_WIDTH_EXPECTED_INDEX|HARK_SG_BASELINE_INDEX) [[ $v =~ ^[a-f0-9]{64}$ ]];;
 WINTER_ONLINE) [[ $v == true || $v == false ]];;
 *) [[ $v == 0 || $v == 1 ]];;
 esac
 args+=(--env "$k=$v")
done
# Timeout still bounds wall time, including Docker create. Container timeout
# also prevents an orphan if the outer CLI is interrupted.
rc=0
timeout --signal=TERM --kill-after=2 "$sec" docker run "${args[@]}" \
 --entrypoint /usr/bin/timeout "$image" --signal=KILL "$sec" /hark/node "$script" || rc=$?
((rc==0)) || exit "$rc"
# Existing JS validates names, file types, counts and PNG dimensions before
# exiting zero. Only its named screenshot directory can cross this boundary.
for d in hark-ui-evidence hark-width-visual; do
 [[ -e "$shadow/$d" ]] || continue
 [[ -d "$shadow/$d" && ! -L "$shadow/$d" && ! -e "$t/$d" && ! -L "$t/$d" ]]
 mv -T -- "$shadow/$d" "$t/$d"
done
