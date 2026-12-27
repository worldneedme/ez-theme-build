#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ "$RUNNER_ENVIRONMENT" == github-hosted && "$GITHUB_ACTIONS" == true && "$GITHUB_RUN_ATTEMPT" == 1 ]]
[[ $# == 2 && $1 =~ ^[0-9]{1,4}$ && $1 -ge 1 && $1 -le 1200 && ${HARK_STATIC_ARM:-} == global && ${HARK_PARITY_ENGINE:-} == chromium ]]
sec=$1; script="$(realpath -- "$2")"; base="$(basename "$script")"; w="$GITHUB_WORKSPACE"; t="$RUNNER_TEMP"
[[ -f "$script" && ! -L "$2" ]]
case "$script" in "$t"/hark-sleigh-early.cjs|"$t"/hark-sleigh-live.cjs) ;; *) exit 78;; esac
image='mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2'
[[ "$(docker image inspect --format '{{.Id}} {{.Os}}/{{.Architecture}}' "$image")" == 'sha256:4967572bb0de50a2eab9cbfd8dbc573933f9eea87fa1ca11eeb746322225aed5 linux/amd64' ]]
nodebin=$(readlink -f "$(command -v node)"); [[ -x "$nodebin" && "$("$nodebin" --version)" == v22.24.0 ]]
shadow=$(mktemp -d "$t/hark-fixed-oci.XXXXXXXX"); name=hark-fixed-$GITHUB_RUN_ID-$(basename "$shadow")
cleanup(){ docker rm -f "$name" >/dev/null 2>&1 || true; [[ "$shadow" == "$t"/hark-fixed-oci.* && ! -L "$shadow" ]] && rm -rf -- "$shadow"; }
trap cleanup EXIT
in="$shadow/in"; out="$shadow/out"; mkdir -m 700 -- "$in" "$out" "$in/node_modules" "$out/ez-faq-playwright" "$out/ez-faq-playwright/node_modules" "$in/v2-historic" "$in/v2-historic/harness"
install -m 0600 -T "$script" "$in/$base"
install -m 0400 -T "$w/v2-control/ci/hark-candidate-global-launch.cjs" "$in/hark-candidate-global-launch.cjs"
python3 - "$in/$base" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text();a="({chromium,webkit})[which].launch()";assert s.count(a)==1 and "__harkGlobalLaunch" not in s;s="const __harkGlobalLaunch=require('./hark-candidate-global-launch.cjs');\n"+s.replace(a,"__harkGlobalLaunch(({chromium,webkit})[which])");p.write_text(s);p.chmod(0o400)
PY
node --check "$in/$base"
printf '%s\n' '{"EncryptedClientHelloEnabled":false}' >"$shadow/hark-ech.json";chmod 0444 "$shadow/hark-ech.json"
[[ "$(sha256sum "$shadow/hark-ech.json" | cut -d' ' -f1)" == efe9bfb50210db68e78c44625c4047f4f23fdf467e7e91a266dfda35e617f0e8 ]]
copydep(){ local dep="$(dirname "$script")/$1"; [[ -f "$dep" && ! -L "$dep" ]]; install -m 0400 -T "$dep" "$in/$1"; }
case "$base" in
 smoke-hark-notice-route.cjs) copydep hark-recovery-failure.cjs; copydep paper-winter-inspect.cjs ;;
 smoke-hark-real-announcement-recovery4.cjs) copydep hark-recovery-failure.cjs ;;
 smoke-hark-winter-composition.cjs) copydep hark-winter-diagnostics.cjs; copydep paper-winter-inspect-drain.cjs; copydep hark-winter-timed-capture.cjs ;;
 hark-demo-width-matrix-snow-b-r4.cjs) copydep hark-ui-gates.cjs ;;
esac
historical="$w/v2-historic/harness/notice-fixture.readonly"
currentcodec="$w/v2-proof/harness/fixture-codec.yml"
printf '%s  %s\n' 1e4c201ec5474b170997691b738aa315102b96b2a902c918ae35c93b38248bd3 "$historical" c779d66fb800c835063a2cf46446da5746fe0113cf55f20ffdbb1e1dedfc5e4d "$currentcodec" | sha256sum --strict --status -c
install -m 0400 -T "$historical" "$in/v2-historic/harness/notice-fixture.readonly"
install -m 0400 -T "$historical" "$in/notice-deploy-workflow.yml"
install -m 0400 -T "$currentcodec" "$in/fixture-codec.yml"
: > "$out/notice-deploy-workflow.yml"
args=(--rm --name "$name" --log-driver none --label "io.hark.live-run=$GITHUB_RUN_ID" --platform linux/amd64 --pull never
 --init --read-only --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges
 --ipc private --shm-size 1g --tmpfs /tmp:rw,nosuid,nodev,mode=1777,size=1g
 --network none --workdir /hark-in --env HOME=/tmp --env PATH=/hark:/usr/bin:/bin --env TZ=UTC --env LANG=C.UTF-8
 --env GITHUB_ACTIONS=true --env CI=true --env RUNNER_ENVIRONMENT=github-hosted --env GITHUB_WORKSPACE=/hark-in --env RUNNER_TEMP=/hark-out
 --env PLAYWRIGHT_BROWSERS_PATH=/ms-playwright --env NOTICE_PLAYWRIGHT=/tmp/pw-hark-e2e/node_modules/playwright
 --mount "type=bind,src=$shadow/hark-ech.json,dst=/etc/chromium/policies/managed/hark-ech.json,readonly" --mount "type=bind,src=$shadow/hark-ech.json,dst=/etc/opt/chrome_for_testing/policies/managed/hark-ech.json,readonly"
 --mount "type=bind,src=$in,dst=/hark-in,readonly" --mount "type=bind,src=$out,dst=/hark-out"
 --mount "type=bind,src=$nodebin,dst=/hark/node,readonly"
 --mount "type=bind,src=/tmp/pw-hark-e2e/node_modules,dst=/tmp/pw-hark-e2e/node_modules,readonly"
 --mount "type=bind,src=/tmp/pw-hark-e2e/node_modules,dst=/hark-in/node_modules,readonly"
 --mount "type=bind,src=/tmp/pw-hark-e2e/node_modules,dst=/hark-out/ez-faq-playwright/node_modules,readonly"
 --mount "type=bind,src=$in/notice-deploy-workflow.yml,dst=/hark-out/notice-deploy-workflow.yml,readonly")
codec=""
if [[ -v NOTICE_DEPLOY_WORKFLOW ]];then
 case "$NOTICE_DEPLOY_WORKFLOW" in
  "$historical") codec=/hark-in/v2-historic/harness/notice-fixture.readonly ;;
  "$currentcodec") codec=/hark-in/fixture-codec.yml ;;
  *) exit 78;;
 esac
 args+=(--env "NOTICE_DEPLOY_WORKFLOW=$codec")
fi
for k in ENGINE HARK_PARITY_ENGINE HARK_MORE_ENGINE HARK_STATIC_ARM NOTICE_ONLINE NOTICE_BASELINE HARK_ROUTE_LATENCY_ONLY WINTER_ONLINE HARK_WIDTH_ONLINE HARK_UI_ONLY HARK_WIDTH_EXPECTED_INDEX EXPECTED_COMBINED_INDEX_SHA NOTICE_BASE_URL DEMO_URL DEPLOY_ID QR_LOCAL_ROUNDS QR_LOCAL_EXPECT_PATCH QR_LOCAL_CASE; do
 [[ -v "$k" ]] || continue; v="${!k}"
 case "$k" in
  ENGINE|HARK_PARITY_ENGINE|HARK_MORE_ENGINE) [[ "$v" == chromium || "$v" == webkit ]] ;;
  HARK_STATIC_ARM) case "$v" in global|320-light|390-dark|390-light|1440-light|1440-dark|ordinary) ;;*) exit 78;;esac ;;
  NOTICE_BASE_URL|DEMO_URL) [[ "$v" == https://ez1105-hark-demo.vercel.app ]] ;;
  HARK_WIDTH_EXPECTED_INDEX|EXPECTED_COMBINED_INDEX_SHA) [[ "$v" == a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47 ]] ;;
  DEPLOY_ID)
    [[ "$v" =~ ^dpl_[A-Za-z0-9]+$ && "$v" != dpl_HR5byZdXj8aby7j73Z4WCNhQL8fk && -f /tmp/demo_targets.json && ! -L /tmp/demo_targets.json ]]
    jq -e --arg v "$v" '.deploy_id==$v and .source_commit=="de8a5faba80e11a6c713b44f7e5b1cfab2129603" and .expected_index_sha=="a113a792b4009f4fa261a4c2ea8c0af197819fa39c6af1c90ae0ed787e733c47"' /tmp/demo_targets.json >/dev/null ;;
  QR_LOCAL_ROUNDS) [[ "$v" == 12 || "$v" == 6 ]] ;;
  QR_LOCAL_CASE) [[ "$v" == mixed ]] ;;
  WINTER_ONLINE) [[ "$v" == true ]] ;;
  *) [[ "$v" == 0 || "$v" == 1 ]] ;;
 esac
 args+=(--env "$k=$v")
done
if [[ -v HARK_WINTER_DIAGNOSTIC_FILE ]];then
 [[ "$HARK_WINTER_DIAGNOSTIC_FILE" == "$t/v2-winter-chromium" || "$HARK_WINTER_DIAGNOSTIC_FILE" == "$t/v2-winter-webkit" ]]
 args+=(--env HARK_WINTER_DIAGNOSTIC_FILE=/hark-out/winter-diag)
fi
case "$base" in
 hark-demo-snow-live-notice-release.cjs|hark-demo-snow-live-shop-release.cjs)
  mkdir "$out/shop-period-before"; args+=(--mount "type=bind,src=$t/hark-oci-wire-shop-period-before,dst=/hark-out/shop-period-before,readonly") ;;
 hark-snow-b-live-run.cjs)
  mkdir "$out/snow-period-before"; args+=(--mount "type=bind,src=$t/hark-oci-wire-snow-period-before,dst=/hark-out/snow-period-before,readonly") ;;
esac
# NONE of the host's credential environment or private repository roots are mounted.
rc=0
timeout --signal=TERM --kill-after=2 "$sec" docker run "${args[@]}" --entrypoint /usr/bin/timeout "$image" --signal=KILL "$sec" /hark/node "/hark-in/$base" || rc=$?
if [[ -v HARK_WINTER_DIAGNOSTIC_FILE && -f "$out/winter-diag" && ! -L "$out/winter-diag" ]];then
 [[ "$(stat -c %s "$out/winter-diag")" -le 512 && ! -e "$HARK_WINTER_DIAGNOSTIC_FILE" ]]
 install -m 0600 -T "$out/winter-diag" "$HARK_WINTER_DIAGNOSTIC_FILE"
fi
((rc==0)) || exit "$rc"
case "$base" in
 hark-demo-width-matrix-snow-b-r4.cjs) if [[ ${HARK_UI_ONLY:-0} == 1 ]];then exportdirs=hark-ui-evidence;else exportdirs=hark-width-visual;fi ;;
 hark-demo-snow-live-notice-release.cjs) exportdirs=hark-notice-ink-evidence ;;
 hark-demo-snow-live-shop-release.cjs) exportdirs=hark-shop-period-evidence ;;
 hark-snow-b-live-run.cjs) exportdirs='hark-snow-b-evidence hark-snow-b-frames' ;;
 *) exportdirs="" ;;
esac
for dir in $exportdirs;do
 [[ -d "$out/$dir" && ! -L "$out/$dir" && ! -e "$t/$dir" ]]
 python3 "$w/v2-control/ci/hark-live-oci-output-r4.py" "$out/$dir" "$t/$dir"
done
printf 'HARK_CANDIDATE_GLOBAL_CH_OCI_GATE file=%s result=pass full141=1 network_none=1 no_browser_credentials=1\n' "$base"
